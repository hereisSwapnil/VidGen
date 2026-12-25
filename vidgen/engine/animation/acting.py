"""Body performance. Reusable actions layered into one ``perform`` call per actor.

An action is a pure function of absolute time that returns a ``Body``: a pose delta
that is zero outside its window. Add bodies together, then draw them with ``perform``.
Feet stay on their plants unless an action lifts them, and every lift lands on a new
plant ID, so the contact check holds.

Torso points are ``(side, up from the hip, forward)`` in rig units. Sides are -1 and +1
in the order ``pose`` uses for ``hands`` and ``feet``.
"""

import inspect
from dataclasses import dataclass, field
from math import atan2, ceil, cos, exp, hypot, pi, sin

import numpy as np

from .. import characters as _characters
from ..characters import pose
from ..core import V, ease, lerp, rot, roll, sat, tilt, unit, up

try:
    from ..characters.presets import _EXPRESSIONS, _STYLES
except ImportError:  # pragma: no cover - presets always ship with the engine
    _EXPRESSIONS, _STYLES = ("neutral", "smile"), ()

# Limb lengths, shoulders and resting hands come from engine.characters.rig(spec),
# the same numbers pose() draws with, so gestures and hand reports cannot drift.
_HOME = V(0.194, 0, 0.056)

# Nearest installed look when a face is missing from this build.
_FALLBACK = {
    "happy": ("smile",),
    "laugh": ("happy", "squint", "smile"),
    "angry": ("determined",),
    "scared": ("shocked", "surprised"),
    "worried": ("sad",),
    "shocked": ("surprised",),
    "thinking": ("confused", "neutral"),
    "smirk": ("smile",),
    "wink": ("smile",),
    "cry": ("sad",),
    "sleepy": ("blink", "neutral"),
    "confused": ("thinking", "neutral"),
    "disgusted": ("squint", "sad"),
    "love": ("happy", "smile"),
    "talk": ("neutral",),
    "determined": ("neutral",),
    "squint": ("smile",),
    "surprised": ("neutral",),
    "sad": ("neutral",),
    "blink": ("neutral",),
}
_CLOSED = ("blink", "squint", "laugh", "sleepy", "wink", "cry", "love")


def expressions():
    """Expression names the installed character module can draw."""
    return tuple(getattr(_characters, "EXPRESSIONS", None) or getattr(_characters.presets, "_EXPRESSIONS", _EXPRESSIONS))


def expression(name, default="neutral"):
    """``name`` if installed, else the nearest installed look."""
    have = expressions()
    seen = set()
    queue = [name]
    while queue:
        x = queue.pop(0)
        if x in have:
            return x
        if x not in seen:
            seen.add(x)
            queue.extend(_FALLBACK.get(x, ()))
    return default if default in have else have[0]


def _pose_args():
    try:
        p = inspect.signature(_characters.pose).parameters
    except (TypeError, ValueError):  # pragma: no cover
        return set(), False
    return set(p), any(v.kind is v.VAR_KEYWORD for v in p.values())


def supports(arg):
    """Whether the installed ``pose`` accepts this keyword, such as gaze, talk or blink."""
    names, anything = _pose_args()
    return anything or arg in names


@dataclass
class Body:
    """A pose delta. Add bodies to layer actions."""

    shift: np.ndarray = field(default_factory=lambda: np.zeros(3))  # pelvis, actor frame
    yaw: float = 0.0
    turn: float = 0.0
    nod: float = 0.0
    lean: float = 0.0
    bank: float = 0.0
    hands: tuple = ((), ())  # per side, layers of (torso point, weight)
    reach: tuple = ((), ())  # per side, layers of (world point, weight)
    feet: tuple = (None, None)  # per side, (offset, plant count or None, yaw offset)
    look: tuple = ()  # layers of (world point, weight)
    expression: str = ""
    strength: float = 0.0  # how strongly this action claims the face
    shrug: float = 0.0  # 0-1 shoulder lift
    floor: float = 0.0  # 0-1 seat on the ground, whatever the leg length

    def __add__(self, other):
        if other is None or other == 0:
            return self
        feet = []
        for a, b in zip(self.feet, other.feet):
            if a is None or b is None:
                feet.append(a if b is None else b)
            else:
                plant = None if a[1] is None or b[1] is None else a[1] + b[1]
                feet.append((a[0] + b[0], plant, a[2] + b[2]))
        face = other if other.expression and other.strength >= self.strength else self
        return Body(
            self.shift + other.shift,
            self.yaw + other.yaw,
            self.turn + other.turn,
            self.nod + other.nod,
            self.lean + other.lean,
            self.bank + other.bank,
            tuple(a + b for a, b in zip(self.hands, other.hands)),
            tuple(a + b for a, b in zip(self.reach, other.reach)),
            tuple(feet),
            self.look + other.look,
            face.expression,
            face.strength if face.expression else 0.0,
            min(1.0, self.shrug + other.shrug),
            min(1.0, self.floor + other.floor),
        )

    __radd__ = __add__


def _window(t, start, end, fade_in=0.3, fade_out=0.35):
    if end is None:
        return ease(start, start + fade_in, t)
    fade_in = min(fade_in, (end - start) / 2)
    fade_out = min(fade_out, (end - start) / 2)
    return ease(start, start + fade_in, t) * (1 - ease(end - fade_out, end, t))


def _arrive(u, back=0.1, over=1.0):
    """0 to 1 with a small wind-up first and an overshoot that settles."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    if u < 0.16:
        return -back * sin(pi * u / 0.16)
    v = (u - 0.16) / 0.84
    return 1 - over * exp(-5.5 * v) * cos(7 * v)


def _bump(u):
    return sin(pi * sat(u))


def _hands(point, weight, side=0):
    """Hand layers. ``side`` 0 mirrors the point to both hands."""
    layers = [(), ()]
    for i, d in enumerate((-1, 1)):
        if side in (0, d) and weight > 1e-4:
            layers[i] = ((np.asarray(point, float) * V(d, 1, 1), float(weight)),)
    return tuple(layers)


def _merge(*sets):
    return tuple(sum((s[i] for s in sets), ()) for i in range(2))


def _foot(t, d, moves, lift=0.26):
    """One foot through ``moves``: (lift-off, landing, offset, yaw). Each landing is a new plant."""
    pos, yaw, plant = np.zeros(3), 0.0, 0
    for k, (t0, t1, p, y) in enumerate(moves):
        if t >= t1:
            pos, yaw, plant = np.asarray(p, float), y, k + 1
        elif t > t0:
            u = (t - t0) / (t1 - t0)
            w = u * u * (3 - 2 * u)
            return lerp(pos, np.asarray(p, float), w) + up * lift * sin(pi * u), None, lerp(yaw, y, w)
        else:
            break
    return pos, plant, yaw


def idle(t, seed=0.0, amount=1.0):
    """Breathing and a slow weight shift. Layer it under everything else."""
    s = sin(0.74 * t + seed)
    return Body(
        shift=V(0.04 * s, 0.011 * sin(1.9 * t + 2 * seed), 0.012 * sin(0.53 * t + seed)) * amount,
        bank=0.02 * s * amount,
        turn=0.03 * sin(0.41 * t + 1.3 * seed) * amount,
        nod=0.012 * sin(1.9 * t + 2 * seed - 0.6) * amount,
    )


def nod_yes(t, start, count=2, duration=0.95, depth=0.24):
    """Nod. The chin lifts a little first, then each dip is smaller than the last."""
    u = (t - start) / duration
    if not 0 < u < 1:
        return Body()
    wave = -sin(2 * pi * count * u - 0.5) * exp(-1.6 * u) - 0.48 * (1 - u)
    return Body(nod=depth * _bump(u) ** 0.5 * (0.5 - 0.5 * wave) - 0.05 * _bump(min(1, u * 6)) * (u < 0.17),
                lean=0.03 * _bump(u))


def shake_no(t, start, count=2, duration=1.1, angle=0.36):
    """Shake the head. Eyes close a touch and the swing decays."""
    u = (t - start) / duration
    if not 0 < u < 1:
        return Body()
    return Body(turn=angle * sin(2 * pi * count * u) * (1 - u) ** 0.7 * min(1, u * 8), nod=0.05 * _bump(u))


def shrug(t, start, duration=1.3):
    """Palms out, shoulders up, head tipped."""
    u = (t - start) / duration
    if not 0 < u < 1:
        return Body()
    e = ease(0, 0.28, u) * (1 - ease(0.66, 1, u)) + 0.08 * _bump(u / 0.3) * (u < 0.3)
    return Body(
        shift=V(0, 0.035 * e, 0),
        bank=0.07 * e,
        nod=-0.06 * e,
        turn=0.08 * e,
        hands=_hands(V(0.78, 0.74, 0.3), min(1, e)),
        shrug=sat(e),
    )


def point(t, start, end, target, side=1):
    """Point a straight arm at a world position and look along it."""
    # perform() extends the arm to full reach along the line to the target.
    target = np.asarray(target(t) if callable(target) else target, float)
    w = _arrive((t - start) / 0.42) * (1 - ease(end - 0.4, end, t))
    if abs(w) < 1e-4:
        return Body()
    reach = [(), ()]
    reach[(side + 1) // 2] = ((target, w),)
    return Body(reach=tuple(reach), look=((target, sat(w) * 0.8),), lean=0.04 * w)


def wave(t, start, end, side=1, speed=15.0):
    """Raise a hand and wave it."""
    w = _arrive((t - start) / 0.4) * (1 - ease(end - 0.4, end, t))
    if abs(w) < 1e-4:
        return Body()
    return Body(
        hands=_hands(V(0.7 + 0.2 * sin(speed * (t - start)), 1.88, 0.16), sat(w), side),
        bank=-0.05 * side * w,
        shift=V(0, 0.02 * w, 0),
        shrug=0.35 * sat(w),
    )


def clap(t, start, end, rate=4.0):
    """Clap in front of the chest."""
    w = _window(t, start, end, 0.25, 0.3)
    if w < 1e-4:
        return Body()
    c = 0.5 + 0.5 * cos(2 * pi * rate * (t - start))
    return Body(hands=_hands(V(0.075 + 0.2 * c**2, 0.74, 0.5), w), nod=-0.04 * w, shift=V(0, 0.015 * (1 - c) * w, 0))


def cheer(t, start, count=1, duration=1.1, height=0.5):
    """Crouch, jump with both arms up, land and absorb. Repeat ``count`` times."""
    u = (t - start) / duration
    if not 0 < u < count:
        return Body() if u <= 0 else Body(feet=((np.zeros(3), count, 0.0),) * 2)
    k, u = int(u), u % 1
    if u < 0.3:
        y, air = -0.24 * ease(0, 0.3, u), 0.0
    elif u < 0.36:
        y, air = -0.24 * (1 - ease(0.3, 0.36, u)), 0.0
    elif u < 0.74:
        v = (u - 0.36) / 0.38
        y = air = height * 4 * v * (1 - v)
    else:
        y, air = -0.17 * _bump((u - 0.74) / 0.26) * (1 - 0.3 * (u - 0.74) / 0.26), 0.0
    arms = ease(0.24, 0.42, u) * (1 - ease(0.8, 1, u))
    feet = (up * 0.86 * air, None if air > 0 else k + (u >= 0.74), 0.0)
    return Body(
        shift=V(0, y, 0),
        lean=0.16 * _bump(u / 0.34) * (u < 0.34) - 0.06 * arms,
        nod=-0.14 * arms,
        hands=_hands(V(0.52, 1.98, 0.1), arms),
        shrug=0.6 * arms,
        feet=(feet, feet),
        expression="happy",
        strength=arms,
    )


def facepalm(t, start, end, side=1):
    """Hand over the eyes, head sinking into it."""
    w = _window(t, start, end, 0.4, 0.45)
    if w < 1e-4:
        return Body()
    return Body(
        hands=_hands(V(0.04, 1.46, 0.63), w, side),
        nod=0.3 * w,
        lean=0.09 * w,
        shift=V(0, -0.03 * w, 0),
        expression="blink",
        strength=w,
    )


def think(t, start, end, side=1):
    """Hand to chin, other arm folded under it, eyes drifting up and away."""
    w = _window(t, start, end, 0.45, 0.4)
    if w < 1e-4:
        return Body()
    return Body(
        hands=_merge(_hands(V(0.1, 1.09, 0.53), w, side), _hands(V(0.1, 0.5, 0.4), w, -side)),
        turn=0.2 * side * w,
        nod=-0.09 * w + 0.02 * sin(1.3 * t) * w,
        bank=0.05 * side * w,
        expression="thinking",
        strength=w,
    )


def look_at(t, start, target, end=None, lead=0.45, weight=1.0):
    """Turn the head to a world position, with a small wind-up and a settle."""
    target = np.asarray(target(t) if callable(target) else target, float)
    w = _arrive((t - start) / lead, 0.07) * weight
    if end is not None:
        w *= 1 - ease(end - 0.4, end, t)
    return Body(look=((target, w),)) if abs(w) > 1e-4 else Body()


def lean_in(t, start, end, amount=0.26):
    """Lean toward a listener or a clue. Feet stay put."""
    w = _window(t, start, end, 0.45, 0.45)
    return Body(lean=amount * w, shift=V(0, -0.02 * w, 0.1 * w), nod=-0.45 * amount * w)


def recoil(t, start, duration=1.1):
    """Startle: snap back with hands up, wobble, then recover."""
    u = (t - start) / duration
    if not 0 < u < 1:
        return Body()
    s = ease(0, 0.13, u) * (1 - ease(0.5, 1, u))
    ring = 0.07 * sin(20 * u) * exp(-6 * u)
    return Body(
        lean=-0.3 * s + ring,
        shift=V(0, 0.07 * _bump(u / 0.3) * (u < 0.3), -0.15 * s),
        nod=-0.13 * s,
        hands=_hands(V(0.46, 1.2, 0.44), s),
        shrug=s,
        expression="shocked",
        strength=s,
    )


def slump(t, start, end=None):
    """Shoulders drop, head hangs."""
    w = _window(t, start, end, 0.7, 0.5)
    if w < 1e-4:
        return Body()
    return Body(
        lean=0.17 * w,
        nod=0.3 * w,
        shift=V(0, -0.08 * w, -0.03 * w),
        hands=_hands(V(0.36, -0.27, 0.2), w),
        expression="sad",
        strength=w,
    )


def angry(t, start, end, stomp=True, side=1):
    """Fists down, chest forward and one stamped foot."""
    w = _window(t, start, end, 0.25, 0.4)
    if w < 1e-4 and t < start:
        return Body()
    feet = [None, None]
    dip = 0.0
    if stomp:
        a, b = start + 0.05, start + 0.42
        v = sat((t - a) / (b - a))
        if 0 < v < 1:
            lift = 0.34 * (ease(0, 0.6, v) - ease(0.78, 1, v) ** 2)
            feet[(side + 1) // 2] = (V(0, lift, -0.05 * sin(pi * v)), None, 0.0)
        else:
            feet[(side + 1) // 2] = (np.zeros(3), int(v >= 1), 0.0)
        dip = -0.07 * exp(-9 * (t - b)) * (t >= b)
        feet[(1 - side) // 2] = (np.zeros(3), 0, 0.0)
    return Body(
        lean=0.1 * w,
        nod=0.07 * w,
        shift=V(0, dip, 0.02 * w),
        hands=_hands(V(0.56, -0.16, -0.08), w),
        shrug=0.5 * w,
        feet=tuple(feet),
        expression="angry",
        strength=w,
    )


def hands_on_hips(t, start, end):
    """Akimbo."""
    w = _window(t, start, end)
    return Body(hands=_hands(V(0.4, 0.13, 0.13), w), lean=-0.03 * w)


def sit(t, start, rise=None, drop=0.5, back=0.5, duration=0.9):
    """Sit on something about ``drop`` below the hips and ``back`` behind the heels.

    Feet never move. Pass ``rise`` to stand again at that time.
    """
    down = ease(start, start + duration, t)
    w = down if rise is None else down * (1 - ease(rise, rise + duration, t))
    if w < 1e-4:
        return Body()
    moving = _bump((t - start) / duration) if rise is None or t < rise else _bump((t - rise) / duration)
    return Body(
        shift=V(0, -drop * w, -back * w),
        lean=0.36 * moving - 0.04 * w,
        nod=-0.2 * moving,
        hands=_hands(V(0.25, 0.1, 0.44), w),
    )


def stand(t, start, drop=0.5, back=0.5, duration=0.9):
    """Rise from a seat. The mirror of ``sit`` for an actor who starts seated."""
    return sit(t, start - 1e6, start, drop, back, duration)


def hold(t, start, end, at=(0.3, 0.5, 0.46), side=1):
    """Keep one hand, or both with ``side=0``, at a torso point. Attach the prop to the returned hand."""
    w = _window(t, start, end, 0.35, 0.35)
    return Body(hands=_hands(V(*at), w, side))


def pick_up(t, start, at, duration=1.3, side=1, low=1.0, release=None, carry=(0.3, 0.5, 0.46)):
    """Bend to a world position, grab at 45% of ``duration`` and lift into a carry.

    ``low`` is 1 for the ground and 0 for a shelf. The hand keeps the carry until
    ``release``. Use ``grab_time`` for the moment the prop should attach.
    """
    at = np.asarray(at, float)
    u = (t - start) / duration
    if u <= 0:
        return Body()
    down = ease(0, 0.42, u) * (1 - ease(0.5, 1, u))
    held = ease(0.45, 1, u)
    gone = 0.0 if release is None else ease(release, release + 0.4, t)
    reach = [(), ()]
    reach[(side + 1) // 2] = ((at, ease(0.05, 0.42, u) * (1 - ease(0.45, 0.8, u))),)
    return Body(
        shift=V(0, -0.56 * low * down, 0.05 * down),
        lean=0.7 * low * down + 0.12 * (1 - low) * down - 0.04 * held * (1 - gone),
        nod=0.12 * down,
        reach=tuple(reach),
        hands=_hands(V(*carry), held * (1 - gone), side),
        look=((at, 0.8 * (1 - ease(0.45, 0.9, u))),),
    )


def grab_time(start, duration=1.3):
    """When ``pick_up`` closes on the prop."""
    return start + 0.45 * duration


def hand_over(t, start, to, duration=1.4, side=1):
    """Offer or take something at a world position. Both actors use the same ``to``.

    The hands meet at ``start + duration / 2``.
    """
    to = np.asarray(to(t) if callable(to) else to, float)
    u = (t - start) / duration
    if not 0 < u < 1:
        return Body()
    w = ease(0.08, 0.42, u) * (1 - ease(0.6, 0.95, u))
    reach = [(), ()]
    reach[(side + 1) // 2] = ((to, w),)
    return Body(reach=tuple(reach), lean=0.1 * w, look=((to, 0.7 * w),))


def attach(t, grab, hand, home, release=None, dest=None):
    """Where a prop is: at ``home`` before ``grab``, in ``hand`` after, at ``dest`` after ``release``."""
    if t < grab:
        return np.asarray(home, float)
    if release is not None and t >= release:
        return np.asarray(hand if dest is None else dest, float)
    return np.asarray(hand, float)


def travel_distance(steps, stride):
    """Ground covered by ``sneak``, ``carry`` or ``push`` with this many steps."""
    return max(0.0, steps - 1.5) * stride if steps > 1 else 0.0


def _travel(t, start, steps, stride, cadence, lift, lead=1, swing=0.86):
    """Step from a standing stance to a standing stance. Returns feet, pelvis travel and step phase."""
    if steps < 2:
        return ((np.zeros(3), 0, 0.0),) * 2, 0.0, 0.0
    period = 1 / cadence
    moves = {-1: [], 1: []}
    for k in range(steps):
        d = lead if k % 2 == 0 else -lead
        z = (min(k, steps - 2) + 0.5) * stride
        moves[d].append((start + k * period, start + (k + swing) * period, V(0, 0, z), 0.0))
    feet = []
    for d in (-1, 1):
        p, plant, yaw = _foot(t, d, moves[d], lift)
        feet.append((p, plant, yaw))
    u = sat((t - start) / (steps * period))
    # Stand centred over the final stance, which sits at the last landing.
    total = (steps - 1.5) * stride
    go = lerp(u, u * u * (3 - 2 * u), 0.6)
    return tuple(feet), total * go, (t - start) * cadence if 0 < u < 1 else 0.0


def sneak(t, start, steps=6, stride=0.46, cadence=1.7):
    """Tiptoe forward: crouched, high knees, hands tucked. Ends ``travel_distance`` ahead."""
    feet, z, phase = _travel(t, start, steps, stride, cadence, 0.34)
    w = _window(t, start - 0.25, start + steps / cadence + 0.25, 0.3, 0.4)
    step = sin(pi * phase) ** 2
    return Body(
        shift=V(0.05 * sin(pi * phase) * w, -0.17 * w + 0.06 * step, z),
        lean=0.2 * w,
        nod=-0.14 * w,
        bank=0.05 * sin(pi * phase) * w,
        turn=0.22 * sin(pi * phase * 0.5) * w,
        hands=_hands(V(0.24, 0.72, 0.42 + 0.04 * step), w),
        feet=feet,
    )


def carry(t, start, end, steps=0, stride=0.62, cadence=1.9, at=(0.27, 0.52, 0.5)):
    """Hold a load in both arms, optionally walking ``steps`` steps from ``start``."""
    w = _window(t, start - 0.3, end, 0.3, 0.4)
    feet, z, phase = _travel(t, start, steps, stride, cadence, 0.2)
    step = sin(pi * phase) ** 2
    return Body(
        shift=V(0, 0.045 * step - 0.03 * w, z),
        lean=-0.07 * w,
        bank=0.04 * sin(pi * phase),
        hands=_hands(V(at[0], at[1] + 0.025 * step, at[2]), w),
        feet=feet if steps > 1 else (None, None),
    )


def push(t, start, end, steps=0, stride=0.4, cadence=1.5):
    """Brace both palms forward and drive from the legs, optionally stepping."""
    w = _window(t, start - 0.3, end, 0.35, 0.4)
    feet, z, phase = _travel(t, start, steps, stride, cadence, 0.16)
    step = sin(pi * phase) ** 2
    strain = 0.03 * sin(9 * t)
    return Body(
        shift=V(0, -0.14 * w + 0.03 * step, z + 0.05 * w),
        lean=(0.34 + strain) * w,
        nod=-0.2 * w,
        hands=_hands(V(0.24, 0.78, 0.76), w),
        feet=feet if steps > 1 else (None, None),
        expression="determined",
        strength=w,
    )


def skid(t, start, distance=1.0, duration=0.8):
    """Stop from a run: heels dig in, the body rocks back and then over the toes.

    Start it where the run ends. The actor comes to rest ``distance`` ahead.
    """
    u = (t - start) / duration
    if u <= 0:
        return Body()
    v = sat(u / 0.62)
    slide = distance * (1 - (1 - v) ** 2.2)
    rock = -0.34 * (1 - ease(0, 0.75, u)) * ease(0, 0.1, u) + 0.16 * _bump((u - 0.62) / 0.5) * (u > 0.62)
    arms = (1 - ease(0.55, 1.15, u)) * ease(0, 0.12, u)
    foot = (V(0, 0, slide), None if v < 1 else 1, 0.0)
    lead = (V(0, 0, slide + 0.22 * (1 - ease(0.7, 1.2, u))), None if u < 1.2 else 1, 0.0)
    return Body(
        shift=V(0, -0.16 * _bump(u / 1.1) * (u < 1.1), slide + 0.1 * (1 - ease(0.6, 1.2, u))),
        lean=rock,
        hands=_merge(_hands(V(0.72, 0.8, 0.35), arms, 1), _hands(V(0.66, 0.55, -0.2), arms, -1)),
        feet=(foot, lead),
        expression="surprised",
        strength=arms,
    )


def turn_around(t, start, angle=pi, duration=1.0):
    """Step around to a new heading. The head leads and the feet follow in pairs."""
    stages = max(1, ceil(abs(angle) / 1.7))
    first = 1 if angle > 0 else -1
    part = duration / (2 * stages)
    moves = {-1: [], 1: []}
    for k in range(stages):
        a = angle * (k + 1) / stages
        for j, d in enumerate((first, -first)):
            home = _HOME * V(d, 1, d)
            t0 = start + (2 * k + j) * part
            moves[d].append((t0 + 0.04 * part, t0 + 0.96 * part, rot(a) @ home - home, a))
    feet = tuple(_foot(t, d, moves[d], 0.17) for d in (-1, 1))
    u = (t - start) / duration
    w = ease(0.06, 0.94, u)
    return Body(
        yaw=angle * w,
        turn=0.42 * first * _bump(u) * (1 - u) * 1.8 * (0 < u < 1),
        bank=-0.05 * first * _bump(u),
        shift=V(0, -0.04 * _bump(u), 0),
        feet=feet,
    )


def dance(t, start, end, bpm=116.0):
    """A bouncing two-step groove on planted feet."""
    w = _window(t, start, end, 0.4, 0.5)
    if w < 1e-4:
        return Body()
    p = (t - start) * bpm / 60
    s = sin(pi * p)
    layers = []
    for d in (-1, 1):
        lift = 0.5 + 0.5 * d * s
        layers.append(_hands(V(0.6 + 0.1 * lift, 0.3 + 1.1 * lift, 0.3), w, d))
    return Body(
        shift=V(0.1 * s * w, -0.09 * abs(sin(pi * p)) ** 1.5 * w, 0),
        bank=0.08 * s * w,
        turn=0.2 * sin(pi * p / 2) * w,
        nod=0.07 * cos(2 * pi * p) * w,
        hands=_merge(*layers),
        expression="happy",
        strength=w * 0.6,
    )


def fall(t, start, get_up=None, duration=0.75, rise=1.2):
    """Windmill, drop onto the seat and lie propped on the hands. Feet stay planted.

    Pass ``get_up`` for the time the actor starts to rise again.
    """
    u = (t - start) / duration
    if u <= 0:
        return Body()
    down = ease(0.22, 0.9, u) ** 1.6
    bounce = 0.07 * exp(-7 * max(0, u - 0.9)) * abs(sin(9 * max(0, u - 0.9)))
    arms = _bump(u / 0.5) * (u < 0.5)
    back = 1.0
    if get_up is not None:
        r = (t - get_up) / rise
        back = 1 - ease(0.1, 1, r)
        lift = _bump(r) * (0 < r < 1)
    else:
        lift = 0.0
    w = down * back
    # The heels slide out as the seat lands, and step back under on the way up.
    moves = [(start + 0.2 * duration, start + 0.8 * duration, V(0, 0, 0.26), 0.0)]
    if get_up is not None:
        moves.append((get_up + 0.35 * rise, get_up + 0.8 * rise, np.zeros(3), 0.0))
    feet = tuple(_foot(t, d, [(a + 0.04 * (d > 0), b, p, y) for a, b, p, y in moves], 0.07) for d in (-1, 1))
    return Body(
        shift=V(0, bounce * w, -0.5 * w),
        floor=w,
        lean=-0.16 * arms - 0.62 * w + 0.5 * lift,
        nod=-0.25 * arms + 0.34 * w * back,
        hands=_merge(
            _hands(V(0.72, 1.4, 0.1), arms * (1 - down)),
            _hands(V(0.5, -0.05, -0.5), ease(0.5, 0.9, u) * back),
        ),
        feet=feet,
        expression="shocked" if u < 1.3 else "sad",
        strength=max(arms, w),
        shrug=arms * (1 - down),
    )


def talk_gesture(t, talk, side=0, size=1.0):
    """Hands and head that beat with speech. ``talk`` is a ``Talk`` or a 0-1 level."""
    if isinstance(talk, Talk):
        energy, beat, k = talk.energy(t), talk.beat(t), talk.index(t)
    else:
        energy, beat, k = float(talk), 0.5 + 0.5 * sin(7.3 * t), int(t / 1.7)
    if energy < 1e-3:
        return Body()
    active = side or (1 if sin(k * 0.9 + 0.4) > -0.2 else -1)
    sets = [_hands(V(0.4, 0.5 + 0.2 * beat, 0.44 + 0.08 * beat) * V(1, size, 1), energy, active)]
    if sin(k * 0.37) > 0.3:
        sets.append(_hands(V(0.44, 0.42 + 0.14 * beat, 0.4), energy * 0.8, -active))
    return Body(
        hands=_merge(*sets),
        nod=(0.035 * beat - 0.02) * energy,
        lean=0.035 * energy,
        turn=0.05 * sin(1.1 * t) * energy,
    )


class Talk:
    """Mouth openness, speech energy and word accents from word timings."""

    def __init__(self, words, rate=5.4, attack=0.045, release=0.1):
        rows = sorted((float(w["s"]), float(w["e"])) for w in words)
        self.s = np.array([r[0] for r in rows])
        self.e = np.array([r[1] for r in rows])
        self.rate, self.attack, self.release = rate, attack, release

    def index(self, t):
        return int(np.searchsorted(self.s, t, "right")) - 1

    def __call__(self, t):
        """Mouth openness 0-1. One flap per syllable-length slice of each word."""
        best = 0.0
        i = self.index(t + self.attack)
        for j in (i - 1, i):
            if 0 <= j < len(self.s):
                s, e = self.s[j], self.e[j]
                gate = ease(s - self.attack, s + self.attack, t) * (1 - ease(e - 0.02, e + self.release, t))
                n = max(1, round((e - s) * self.rate))
                flap = abs(sin(pi * n * sat((t - s) / max(e - s, 1e-3))))
                loud = 0.72 + 0.28 * abs(sin(j * 12.9898))
                best = max(best, gate * loud * (0.3 + 0.7 * flap**0.8))
        return float(best)

    def energy(self, t, span=0.4):
        """Smooth 0-1 level of how much is being said around ``t``."""
        if not len(self.s):
            return 0.0
        a, b = t - span, t + span
        cover = np.clip(np.minimum(self.e, b) - np.maximum(self.s, a), 0, None).sum() / (2 * span)
        return float(sat(cover * 1.35))

    def beat(self, t):
        """Accent 0-1 that jumps on each word and decays, stronger on long words."""
        i = self.index(t)
        if i < 0:
            return 0.0
        return float(min(1.0, 0.45 + 1.6 * (self.e[i] - self.s[i])) * exp(-4.5 * (t - self.s[i])))

    def speaking(self, t):
        return self.energy(t, 0.2) > 0.15


def talk_envelope(clock, beat=None, **args):
    """``Talk`` for one beat, several beats or the whole take. ``clock`` may be a word list."""
    words = getattr(clock, "words", clock)
    if beat is not None:
        keep = {beat} if isinstance(beat, str) else set(beat)
        words = [w for w in words if w.get("beat") in keep]
    return Talk(words, **args)


def blink_amount(t, every=3.3, seed=0.0, length=0.14):
    """0-1 eyelid closure. Blinks are irregular but repeat exactly for a seed."""
    k = int(np.floor(t / every))
    best = 0.0
    for j in (k - 1, k, k + 1):
        at = (j + 0.5 + 0.34 * sin(j * 7.31 + seed * 3.7)) * every
        best = max(best, 1 - abs(t - at) / (length / 2))
        if sin(j * 3.1 + seed) > 0.72:  # an occasional double blink
            best = max(best, 1 - abs(t - at - 0.27) / (length / 2))
    return max(0.0, best)


def emote(t, cues, blink=True, every=3.3, seed=0.0):
    """Expression name at ``t`` from ``[(time, name), ...]`` with automatic blinks.

    Names missing from this build fall back to the nearest installed look. A blink
    also lands on each change of expression, the way a thought changes.
    """
    if isinstance(cues, str):
        cues = [(0, cues)]
    cues = sorted(cues, key=lambda c: c[0])
    name = cues[0][1] if cues else "neutral"
    change = None
    for at, x in cues:
        if at <= t:
            if x != name:
                change = at
            name = x
    name = expression(name)
    if blink and name not in _CLOSED and "blink" in expressions():
        if blink_amount(t, every, seed) > 0.35 or (change is not None and 0 <= t - change < 0.1):
            return "blink"
    return name


def emote_blend(t, cues, fade=0.22):
    """``(name, (next_name, weight) or None)`` so a build with face blending cross-fades cues."""
    if isinstance(cues, str):
        return expression(cues), None
    cues = sorted(cues, key=lambda c: c[0])
    if not cues:
        return expression("neutral"), None
    name, blend = cues[0][1], None
    for at, x in cues:
        if t >= at + fade / 2:
            name = x
        elif t > at - fade / 2 and x != name:
            blend = (expression(x), ease(at - fade / 2, at + fade / 2, t))
            break
    return expression(name), blend


def head_height(spec, scale=1.0):
    """Head centre above the ground for this character, for camera subjects."""
    r = _characters.rig(spec)
    return (r.legs + r.head) * scale * getattr(spec, "height", 1.0)


class Performance:
    """What ``perform`` drew. Unpacks like ``pose``: ``head, axes = perform(...)``."""

    def __init__(self, head, axes, hands, origin, yaw, expression, body):
        self.head, self.axes, self.hands = head, axes, hands
        self.origin, self.yaw, self.expression, self.body = origin, yaw, expression, body

    def __iter__(self):
        return iter((self.head, self.axes))

    def hand(self, side=1):
        return self.hands[(side + 1) // 2]

    @property
    def between_hands(self):
        return (self.hands[0] + self.hands[1]) / 2


def perform(m, t, spec, o, yaw=0, *actions, face=None, look=None, talk=None, blink=True, **pose_args):
    """Draw one actor for one moment from layered actions.

    ``actions`` are ``Body`` values or callables ``action(t)``. ``face`` is an
    expression name or ``[(time, name), ...]`` for ``emote``. ``look`` is a world point
    the eyes and head hold. ``talk`` is a 0-1 mouth level or a ``Talk``, which also
    adds speech gestures. Other keywords go to ``pose``. Returns a ``Performance``
    with the world hand positions for props.
    """
    scale = pose_args.get("scale", 1) * getattr(spec, "height", 1.0)
    o = np.asarray(o, float)
    body = Body()
    for a in actions:
        if a is not None:
            body = body + (a(t) if callable(a) else a)
    mouth = None
    if talk is not None:
        mouth = float(talk(t)) if callable(talk) else float(talk)
        if isinstance(talk, Talk):
            body = body + talk_gesture(t, talk)
        body = body + Body(nod=0.03 * mouth)
    if look is not None:
        point = look(t) if callable(look) else look
        body = Body(look=((np.asarray(point, float), 1.0),)) + body

    R = _characters.rig(spec)
    length, neck, phase = R.legs, R.neck, R.phase
    lift = sat(body.shrug)
    base = rot(yaw)
    heading = yaw + body.yaw
    A = rot(heading)
    seat = sat(body.floor)
    bob = pose_args.pop("bob", 0) + body.shift[1] - seat * (length - 0.17)
    lean = pose_args.pop("lean", 0) + body.lean
    bank = pose_args.pop("bank", 0) + body.bank
    turn = pose_args.pop("turn", 0) + body.turn
    nod = pose_args.pop("nod", 0) + body.nod
    # On the ground the hips also slide back until the legs lie nearly straight.
    origin = o + scale * (base @ V(body.shift[0], 0, body.shift[2] - seat * (0.6 * length - 0.3)))
    B = A @ roll(bank) @ tilt(lean)
    hip = origin + scale * (A @ V(0.031 * sin(t * 4 + phase), length + 0.014 * sin(t * 6 + phase) + bob, 0))
    head = hip + scale * (B @ V(0, 1.49 + neck, 0.082))

    gaze = None
    for target, w in body.look:
        d = A.T @ (target - head)
        flat = hypot(d[0], d[2])
        if flat < 1e-6 and abs(d[1]) < 1e-6:
            continue
        want_turn = float(np.clip(atan2(d[0], d[2]), -1.25, 1.25))
        want_nod = float(np.clip(-atan2(d[1], max(flat, 1e-6)), -0.5, 0.55))
        turn = lerp(turn, 0.86 * want_turn, w)
        nod = lerp(nod, 0.8 * want_nod, w)
        rest = V(atan2(d[0], d[2]) - 0.86 * want_turn, -atan2(d[1], max(flat, 1e-6)) - 0.8 * want_nod)
        gaze = rest * sat(w) if gaze is None else lerp(gaze, rest, sat(w))

    feet = []
    for i, d in enumerate((-1, 1)):
        offset, plant, spin = body.feet[i] if body.feet[i] is not None else (np.zeros(3), 0, 0.0)
        feet.append((o + scale * (base @ (_HOME * V(d, 1, d) + offset)), plant, rot(yaw + spin)))

    explicit = pose_args.pop("hands", None)
    hands, world = [], []
    for i, d in enumerate((-1, 1)):
        shoulder = hip + scale * (B @ V((R.shoulder - 0.025 * lift) * d, R.shoulder_y + 0.1 * lift, 0.034))
        rest = hip + scale * (B @ V(d * R.rest[0], R.rest[1] + R.sway * sin(5 * t + d), R.rest[2]))
        hand, used = rest, False
        for p, w in body.hands[i]:
            hand, used = lerp(hand, hip + scale * (B @ p), w), True
        for p, w in body.reach[i]:
            far = shoulder + unit(p - shoulder) * min(np.linalg.norm(p - shoulder), 0.97 * R.reach * scale)
            hand, used = lerp(hand, far, w), True
        if explicit is not None and explicit[i] is not None:
            hand, used = np.asarray(explicit[i], float), True
        elif used:
            arm = hand - shoulder
            n = np.linalg.norm(arm)
            if n > 0.985 * R.reach * scale:
                hand = shoulder + arm * (0.985 * R.reach * scale / n)
        hands.append(hand if used else None)
        world.append(hand)

    name = pose_args.pop("expression", None)
    extra = {}
    if name is None:
        if face is not None:
            name, cross = emote_blend(t, face)
            if cross and not supports("blend"):
                name, cross = (cross[0] if cross[1] > 0.5 else name), None
        else:
            cross = None
        if body.expression and body.strength > 0.02:
            # An action takes over the face as it builds and hands it back as it fades.
            acted = expression(body.expression, spec.expression)
            if supports("blend") and "blend" not in pose_args:
                name, cross = name or spec.expression, (acted, sat(body.strength * 1.6))
            elif body.strength > 0.5:
                name, cross = acted, None
        if cross and "blend" not in pose_args:
            extra["blend"] = cross
    lids = blink_amount(t, seed=phase + len(spec.name)) if blink else 0.0
    if supports("blink") and "blink" not in pose_args:
        extra["blink"] = lids
    elif lids > 0.35 and "blink" in expressions() and (name or spec.expression) not in _CLOSED:
        name = "blink"
    if mouth is not None and "talk" not in pose_args:
        if supports("talk"):
            extra["talk"] = mouth
        elif name is None and mouth > 0.5 and "talk" in expressions():
            name = "talk"
    if gaze is not None and supports("gaze") and "gaze" not in pose_args:
        extra["gaze"] = (float(np.clip(gaze[0] / 0.5, -1, 1)), float(np.clip(-gaze[1] / 0.4, -1, 1)))
    if lift > 1e-3 and supports("shrug") and "shrug" not in pose_args:
        extra["shrug"] = lift
    names, anything = _pose_args()
    if not anything:
        pose_args = {k: v for k, v in pose_args.items() if k in names}
    head, H = pose(
        m, t, spec, origin, heading, turn=turn, nod=nod, lean=lean, bank=bank, feet=feet, bob=bob,
        hands=hands if any(h is not None for h in hands) else None, expression=name, **extra, **pose_args,
    )
    return Performance(head, H, world, origin, heading, name or spec.expression, body)


performance = perform
