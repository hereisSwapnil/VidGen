"""Shot grammar. Frame subjects by name instead of typing camera coordinates.

Every helper returns a ready ``Shot``. A subject is a ground position, a callable
``position(t)`` or a ``Subject``. Framing is given as the world height visible at the
subject, so the same call works for the vertical 9:16 frame and for 16:9.
"""

from dataclasses import dataclass, replace
from math import atan2, cos, pi, sin, tan

import numpy as np

from ..core import V, unit, up
from . import Shot, metrics

HEAD = 2.85  # head centre above the ground for the stock rig at scale 1
VERTICAL = 9 / 16
# Seconds of keys kept beyond a cut by the moves that resample a shot. Plain framings
# keep the engine convention of two clamped keys: an exactly linear move has no real
# jerk, so the camera check would then measure spline noise.
PAD = 0.45
EASE = 0.2  # default Shot.sd for the helpers, in seconds

# World height visible at the subject, face height from the top of the frame, lens.
# The caption band covers 58-79% of a vertical frame, so faces sit in the upper 45%.
FRAMINGS = {
    "extreme_close_up": (1.85, 0.4, 26),
    "close_up": (2.6, 0.37, 30),
    "medium": (3.7, 0.33, 36),
    "full": (5.4, 0.3, 42),
    "wide": (8.5, 0.36, 48),
    "establishing": (14.0, 0.42, 54),
}
# In a horizontal frame the height, not the width, limits how close the camera may sit.
LANDSCAPE = {
    "extreme_close_up": (1.25, 0.46, 26),
    "close_up": (1.8, 0.42, 30),
    "medium": (2.9, 0.36, 36),
    "full": (4.6, 0.36, 42),
    "wide": (7.0, 0.42, 48),
    "establishing": (11.0, 0.45, 54),
}


@dataclass
class Subject:
    """Someone or something to frame. ``at`` is a ground point or ``position(t)``."""

    at: object
    facing: object = None  # yaw in radians or ``yaw(t)``. None faces a partner or +Z.
    height: float = HEAD
    scale: float = 1.0
    name: str = ""

    def ground(self, t):
        return np.asarray(self.at(t) if callable(self.at) else self.at, float)

    def head(self, t):
        return self.ground(t) + up * self.height * self.scale

    def yaw(self, t, toward=None):
        if self.facing is not None:
            return self.facing(t) if callable(self.facing) else self.facing
        if self.travelling(t):
            # Someone travelling faces where they are going.
            d = self.ground(t + 0.1) - self.ground(t - 0.1)
            return atan2(d[0], d[2])
        if toward is not None:
            d = toward - self.ground(t)
            if np.hypot(d[0], d[2]) > 1e-6:
                return atan2(d[0], d[2])
        return 0.0

    def travelling(self, t):
        if not callable(self.at):
            return False
        d = self.ground(t + 0.1) - self.ground(t - 0.1)
        return bool(np.hypot(d[0], d[2]) > 0.02)

    @property
    def moving(self):
        return callable(self.at) or callable(self.facing)


def subject(x, **args):
    """Wrap a point, a callable or an existing Subject."""
    if isinstance(x, Subject):
        return replace(x, **args) if args else x
    return Subject(x, **args)


def actor(spec, at, facing=None, scale=1.0, name=None):
    """Subject for a character spec, with the head height of its build and size."""
    from ..animation.acting import head_height

    total = scale * getattr(spec, "height", 1.0)
    return Subject(at, facing, head_height(spec) / getattr(spec, "height", 1.0), total, name or spec.name)


def _table(aspect):
    return FRAMINGS if aspect < 1 else LANDSCAPE


def _direction(azimuth, elevation):
    c = cos(elevation)
    return V(sin(azimuth) * c, sin(elevation), cos(azimuth) * c)


def _place(point, view, face, direction, fov, lead=0.0, aspect=VERTICAL, floor=0.3):
    """Camera for one moment. ``point`` lands ``face`` of the way down the frame."""
    lens = tan(np.deg2rad(fov) / 2)
    distance = view / (2 * lens)
    right = unit(np.cross(-direction, up))
    rise = np.cross(right, -direction)
    aim = point - rise * ((1 - 2 * face) * view / 2) - right * (lead * view * aspect / 2)
    eye = aim + direction * distance
    if eye[1] < floor:
        eye = eye + up * (floor - eye[1])
    return eye, aim


def _times(start, end, sampled, pad, step=0.25):
    if not end > start:
        raise ValueError("A shot needs end > start")
    if not sampled:
        return [start - pad, start, end, end + pad] if pad else [start, end]
    n = max(2, int(np.ceil((end - start + 2 * pad) / step)) + 1)
    return list(np.linspace(start - pad, end + pad, n))


def _build(name, start, end, view, *, sampled=False, pad=PAD, framing="", focus="", **shot_args):
    """``view(t, u)`` returns ``(eye, aim, fov[, bank])``. ``u`` runs 0-1 over the shot."""
    keys = []
    for t in _times(start, end, sampled, pad):
        eye, aim, *rest = view(t, (t - start) / (end - start))
        keys.append((float(t), tuple(map(float, eye)), tuple(map(float, aim)), *map(float, rest)))
    # Helpers ease at the cut. A wider filter keeps that ease's jerk peak under the review limit at any timing.
    shot_args.setdefault("sd", EASE)
    shot = Shot(name, start, keys, **shot_args)
    shot.framing = framing or name
    shot.focus = focus
    shot.end = end
    return shot


def _soft(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def framed(
    name,
    start,
    end,
    who,
    framing="medium",
    *,
    angle=0.35,
    elevation=0.04,
    toward=None,
    move=0.05,
    swing=0.0,
    lift=0.0,
    lead=0.0,
    bank=0.0,
    view=None,
    face=None,
    fov=None,
    aspect=VERTICAL,
    settle=False,
    target=None,
    pad=0.0,
    **shot_args,
):
    """The general single-subject shot behind most helpers.

    ``angle`` is the camera position around the subject measured from their front,
    ``elevation`` its height angle. ``move`` pushes in by that share of the distance
    over the shot (negative pulls back), ``swing`` arcs and ``lift`` cranes in radians.
    ``settle`` eases the move to rest instead of drifting through the cut.
    """
    who = subject(who)
    h, f, lens = _table(aspect)[framing] if framing in _table(aspect) else _table(aspect)["medium"]
    h, f, lens = view or h, f if face is None else face, fov or lens
    h *= who.scale
    partner = None if toward is None else subject(toward)

    def at(t, u):
        if settle:
            u = _soft(u)
        point = who.head(t) if target is None else np.asarray(target(t) if callable(target) else target, float)
        yaw = who.yaw(t, None if partner is None else partner.ground(t))
        direction = _direction(yaw + angle + swing * u, elevation + lift * u)
        eye, aim = _place(point, h * (1 - move * u), f, direction, lens, lead, aspect)
        return eye, aim, lens, bank

    return _build(
        name, start, end, at, sampled=who.moving or bool(swing or lift or settle) or callable(target),
        pad=pad, framing=framing, focus=who.name, **shot_args,
    )


def establishing(name, start, end, who, **args):
    """Place and people, small in the frame. Open a film or a new location with it."""
    args = {"angle": 0.5, "elevation": 0.16, "move": 0.06, **args}
    return framed(name, start, end, who, "establishing", **args)


def wide(name, start, end, who, **args):
    """Whole body with room around it."""
    args = {"angle": 0.4, "elevation": 0.08, **args}
    return framed(name, start, end, who, "wide", **args)


def full(name, start, end, who, **args):
    """Head to toe."""
    return framed(name, start, end, who, "full", **args)


def medium(name, start, end, who, **args):
    """Waist up. The default for speech and gestures."""
    return framed(name, start, end, who, "medium", **args)


def close_up(name, start, end, who, **args):
    """Head and shoulders for a reaction or a decision."""
    args = {"angle": 0.3, "elevation": 0.0, "move": 0.04, **args}
    return framed(name, start, end, who, "close_up", **args)


def extreme_close_up(name, start, end, who, **args):
    """The face fills the frame. Keep it for the strongest beat."""
    args = {"angle": 0.22, "elevation": 0.0, "move": 0.03, **args}
    return framed(name, start, end, who, "extreme_close_up", **args)


def low_angle(name, start, end, who, **args):
    """Hero shot from below. The subject towers."""
    args = {"angle": 0.3, "elevation": -0.42, "face": 0.3, "move": 0.07, **args}
    shot = framed(name, start, end, who, args.pop("framing", "full"), **args)
    shot.framing = "low_angle"
    return shot


def high_angle(name, start, end, who, **args):
    """Looking down. The subject seems small or cornered."""
    args = {"angle": 0.3, "elevation": 0.62, "face": 0.4, **args}
    shot = framed(name, start, end, who, args.pop("framing", "full"), **args)
    shot.framing = "high_angle"
    return shot


def top_down(name, start, end, who, **args):
    """Map view from 80 degrees. Never exactly vertical."""
    who = subject(who)
    args = {"angle": 0.0, "elevation": 1.4, "face": 0.45, "view": 9.0, "target": who.ground, "move": 0.04, **args}
    args["elevation"] = min(args["elevation"], 1.48)
    shot = framed(name, start, end, who, "wide", **args)
    shot.framing = "top_down"
    return shot


def dutch(name, start, end, who, degrees=12, **args):
    """A banked frame for unease. Pass ``framing`` to change the size."""
    shot = framed(name, start, end, who, args.pop("framing", "medium"), bank=degrees, **args)
    shot.framing = "dutch"
    return shot


def dolly_in(name, start, end, who, amount=0.4, **args):
    """Travel toward the subject and settle. ``amount`` is the share of distance covered."""
    args = {"settle": True, **args}
    shot = framed(name, start, end, who, args.pop("framing", "medium"), move=amount, **args)
    shot.framing = "dolly_in"
    return shot


push_in = dolly_in


def pull_back(name, start, end, who, amount=1.6, rise=0.22, **args):
    """Start close and reveal the surroundings. ``amount`` multiplies the visible height."""
    args = {"settle": True, "angle": 0.3, "elevation": 0.02, **args}
    shot = framed(
        name, start, end, who, args.pop("framing", "close_up"), move=-amount, lift=rise, **args
    )
    shot.framing = "pull_back"
    return shot


def orbit(name, start, end, who, sweep=1.2, **args):
    """Arc around the subject by ``sweep`` radians. Negative sweeps the other way."""
    args = {"move": 0.0, "angle": -sweep / 2, **args}
    shot = framed(name, start, end, who, args.pop("framing", "full"), swing=sweep, **args)
    shot.framing = "orbit"
    return shot


arc = orbit


def crane(name, start, end, who, rise=0.75, **args):
    """Rise over the subject. A negative ``rise`` starts high and comes down."""
    low = args.pop("elevation", 0.02 if rise > 0 else -rise + 0.02)
    args = {"settle": True, "move": -0.25 if rise > 0 else 0.25, "face": 0.4, **args}
    shot = framed(name, start, end, who, args.pop("framing", "full"), elevation=low, lift=rise, **args)
    shot.framing = "crane"
    return shot


def tracking(name, start, end, path, *, angle=0.62, lead=0.25, heading=None, **args):
    """Travel with a moving subject. ``path`` is ``position(t)``.

    ``angle`` is measured from the direction of travel: 0 backs away ahead of the
    subject, pi/2 rides alongside and pi follows from behind. ``lead`` leaves room
    in front of them.
    """
    who = subject(path)
    if heading is None:
        d = who.ground(end) - who.ground(start)
        heading = atan2(d[0], d[2]) if np.hypot(d[0], d[2]) > 1e-6 else who.yaw(start)
    side = -1 if sin(angle) >= 0 else 1
    args = {"move": 0.0, "elevation": 0.05, **args}
    shot = framed(
        name, start, end, replace(who, facing=heading), args.pop("framing", "full"),
        angle=angle, lead=side * lead * abs(sin(angle)), **args,
    )
    if not who.moving:
        raise ValueError("tracking expects position(t)")
    shot.framing = "tracking"
    return shot


follow = tracking


def two_shot(name, start, end, a, b, *, side=1, angle=0.0, elevation=0.05, move=0.05,
             margin=1.5, fov=40, face=0.34, bank=0.0, aspect=VERTICAL, pad=0.0, **shot_args):
    """Both subjects, seen square to the line between them. ``side`` picks the bank of that line."""
    a, b = subject(a), subject(b)

    def at(t, u):
        pa, pb = a.head(t), b.head(t)
        line = pb - pa
        gap = np.hypot(line[0], line[2])
        normal = unit(V(-line[2], 0, line[0])) * side if gap > 1e-6 else V(0, 0, 1.0)
        base = atan2(normal[0], normal[2])
        width = gap * abs(cos(angle)) + margin * max(a.scale, b.scale) * 1.15
        view = max(width / aspect, 3.3 * max(a.scale, b.scale)) * (1 - move * u)
        eye, aim = _place((pa + pb) / 2, view, face, _direction(base + angle, elevation), fov, 0, aspect)
        return eye, aim, fov, bank

    return _build(name, start, end, at, sampled=a.moving or b.moving, pad=pad,
                  framing="two_shot", focus=f"{a.name}+{b.name}", **shot_args)


def over_shoulder(name, start, end, who, over, *, side=1, back=2.6, out=1.3, rise=0.3,
                  fov=34, move=0.05, bank=0.0, pad=0.0, **shot_args):
    """``who`` seen past the shoulder of ``over``. Keep ``side`` fixed in a conversation."""
    who, over = subject(who), subject(over)

    def at(t, u):
        target, near = who.head(t), over.head(t)
        line = target - near
        line[1] = 0
        line = unit(line)
        normal = V(-line[2], 0, line[0]) * side
        s = over.scale
        eye = near - line * back * s * (1 - move * u) + normal * out * s + up * rise * s
        aim = target - up * 0.3 * who.scale + normal * 0.28 * who.scale
        return eye, aim, fov, bank

    return _build(name, start, end, at, sampled=who.moving or over.moving, pad=pad,
                  framing="over_shoulder", focus=who.name, **shot_args)


def rack(name, start, end, a, b, *, at=None, duration=0.9, side=1, back=4.2, out=1.6,
         fov=36, pad=PAD, **shot_args):
    """Hold a near subject, then pull aim and focus to the far one at ``at``."""
    a, b = subject(a), subject(b)
    at = (start + end) / 2 if at is None else at

    def view(t, u):
        near, far = a.head(t), b.head(t)
        line = far - near
        line[1] = 0
        line = unit(line)
        normal = V(-line[2], 0, line[0]) * side
        eye = near - line * back * a.scale + normal * out * a.scale + up * 0.12 * a.scale
        w = _soft((t - at + duration / 2) / duration)
        return eye, near + (far - near) * w - up * 0.25, fov

    return _build(name, start, end, view, sampled=True, pad=pad, framing="rack",
                  focus=f"{a.name}>{b.name}", **shot_args)


def pov(name, start, end, viewer, target, *, fov=52, ahead=0.62, sway=0.02, pad=PAD, **shot_args):
    """What ``viewer`` sees when looking at ``target``. A point or a subject."""
    viewer = subject(viewer)
    seen = target if isinstance(target, Subject) or callable(target) else None
    fixed = None if seen is not None else np.asarray(target, float)

    def view(t, u):
        if fixed is not None:
            aim = fixed
        elif isinstance(seen, Subject):
            aim = seen.head(t)
        else:
            aim = np.asarray(seen(t), float)
        head = viewer.head(t)
        line = unit(aim - head)
        eye = head + line * ahead * viewer.scale + up * sway * sin(2.1 * t)
        return eye, aim, fov

    return _build(name, start, end, view, sampled=True, pad=pad, framing="pov",
                  focus=viewer.name, **shot_args)


def _resample(shot, end, change, pad=PAD, step=0.125, **shot_args):
    end = getattr(shot, "end", None) if end is None else end
    if end is None:
        end = shot.keys[-1][0]
    n = max(2, int(np.ceil((end - shot.start + 2 * pad) / step)) + 1)
    keys = []
    for t in np.linspace(shot.start - pad, end + pad, n):
        a = shot.spline(t)
        eye, aim, fov, bank = change(float(t), a[:3], a[:3] + unit(a[3:6]) * a[6], a[7], a[8])
        keys.append((float(t), tuple(map(float, eye)), tuple(map(float, aim)), float(fov), float(bank)))
    new = replace(shot, keys=keys, **shot_args)
    new.framing, new.focus, new.end = getattr(shot, "framing", shot.name), getattr(shot, "focus", ""), end
    return new


def _wobble(t, seed, rates=(0.37, 0.61, 0.97)):
    # Slow sines stay far below the frame rate, so jerk has no single-frame peaks.
    return sum(sin(2 * pi * r * t + 1.7 * seed + 2.3 * i * (seed + 1)) / (i + 1) for i, r in enumerate(rates)) / 1.83


def handheld(shot, end=None, amount=1.0, seed=0):
    """Add a deterministic operator sway to any shot. ``amount`` 1 is subtle, 3 is urgent."""

    def change(t, eye, aim, fov, bank):
        reach = np.linalg.norm(aim - eye)
        e = V(_wobble(t, seed), _wobble(t, seed + 3), _wobble(t, seed + 5)) * 0.035 * amount
        a = V(_wobble(t, seed + 7), _wobble(t, seed + 11), 0) * 0.012 * amount * reach
        return eye + e, aim + a, fov, bank + 0.5 * amount * _wobble(t, seed + 13)

    new = _resample(shot, end, change)
    new.framing = "handheld"
    return new


def banked(shot, degrees=12, end=None):
    """Tilt the horizon of an existing shot."""
    return _resample(shot, end, lambda t, eye, aim, fov, bank: (eye, aim, fov, bank + degrees))


def _swing(eye, aim, angle):
    d = aim - eye
    c, s = cos(angle), sin(angle)
    return eye + V(c * d[0] + s * d[2], d[1], -s * d[0] + c * d[2])


def whip_pan(out, into, cut=None, *, duration=0.42, angle=1.25, end=None):
    """Join two shots with a fast pan across the cut. Returns the two new shots.

    The outgoing camera accelerates sideways into the cut and the incoming one
    arrives from the same direction and settles. Both get high shutter counts.
    """
    cut = into.start if cut is None else cut
    run = duration + 0.75  # keep turning well past the cut so the speed never dips inside the shot
    rate = angle / duration

    def leave(t, eye, aim, fov, bank):
        return eye, _swing(eye, aim, rate * max(0.0, t - (cut - duration))), fov, bank

    def arrive(t, eye, aim, fov, bank):
        return eye, _swing(eye, aim, -rate * max(0.0, cut + duration - t)), fov, bank

    a = _resample(out, cut, leave, pad=run, step=0.07, rush=out.rush + ((cut - duration, cut + 0.05),))
    b = _resample(into, end, arrive, pad=run, step=0.07, rush=into.rush + ((cut - 0.05, cut + duration),))
    return (
        _keep(replace(a, keys=[k for k in a.keys if k[0] >= out.start - PAD]), a),
        _keep(replace(b, keys=[k for k in b.keys if k[0] <= b.end + PAD]), b),
    )


def _keep(new, old):
    new.framing, new.focus, new.end = old.framing, old.focus, old.end
    return new


def validate(shots, length, fps=30):
    """Camera limits for a list of shots, as the review check computes them."""
    report = {}
    starts = [round(s.start * fps) for s in shots] + [round(length * fps)]
    for shot, a, b in zip(shots, starts, starts[1:]):
        v = metrics(shot, np.arange(a, b) / fps)
        v["passed"] = bool(v["isolated_jerk_pct"] < 5 and v["isolated_rotation_deg"] < 0.1)
        report[shot.name] = v
    return report


# The shot vocabulary of story.json. Every name a beat may carry maps to one helper.
SHOT_HELPERS = {
    "establishing": establishing,
    "wide": wide,
    "medium": medium,
    "close_up": close_up,
    "extreme_close_up": extreme_close_up,
    "two_shot": two_shot,
    "over_shoulder": over_shoulder,
    "low_angle": low_angle,
    "high_angle": high_angle,
    "top_down": top_down,
    "push_in": push_in,
    "pull_back": pull_back,
    "orbit": orbit,
    "tracking": tracking,
    "crane": crane,
    "whip_pan": whip_pan,
    "dutch": dutch,
    "handheld": handheld,
    "rack": rack,
    "pov": pov,
}


def shot_for(name):
    """The helper for a story.json ``shot`` name, so a scene can build from the beat plan.

    Most helpers take ``(name, start, end, subject)``. two_shot, over_shoulder, rack and
    pov take two subjects, tracking takes ``position(t)``, and handheld and whip_pan wrap
    shots that already exist.
    """
    try:
        return SHOT_HELPERS[name]
    except KeyError:
        raise ValueError(f"Unknown shot {name!r}. Use " + ", ".join(SHOT_HELPERS)) from None


_GROUP = ("two_shot", "wide", "high_angle", "orbit", "crane")
_MENU = {
    "calm": ("medium", "close_up", "over_shoulder", "full", "low_angle"),
    "emotional": ("close_up", "extreme_close_up", "dolly_in", "over_shoulder"),
    "tense": ("dutch", "dolly_in", "close_up", "handheld", "low_angle"),
    "action": ("tracking", "handheld", "low_angle", "full", "wide"),
    "reveal": ("pull_back", "crane", "high_angle", "wide"),
    "hero": ("low_angle", "dolly_in", "orbit", "medium"),
    "group": _GROUP,
}
_SIZE = dict(extreme_close_up=0, close_up=1, dolly_in=1, over_shoulder=2, medium=2, dutch=2,
             handheld=2, low_angle=3, full=3, tracking=3, pull_back=3, two_shot=3, orbit=3,
             high_angle=4, crane=4, wide=4, establishing=5, top_down=5)


def coverage(beats, subjects, end, *, pace=3.5, shortest=1.4, side=1, establish=True,
             reestablish=22.0, seed=0, prefix="", light="noon", **shot_args):
    """Plan a varied, continuous shot list from beat times.

    ``beats`` is ``[(start, focus[, mood]), ...]`` in time order. ``focus`` names one
    subject, a pair, or None for everyone. ``mood`` is calm, emotional, tense, action,
    reveal, hero or group. ``subjects`` maps names to points, callables or ``Subject``.

    Cuts land on beat starts. Beats longer than about 1.6 x ``pace`` get extra angles
    and beats shorter than ``shortest`` ride on the previous shot. The camera stays on
    one ``side`` of the line between the first two subjects, so screen direction holds.
    Consecutive shots never share a framing. ``light`` is a name or ``light(time)``.
    """
    cast = {k: subject(v, name=k) for k, v in subjects.items()}
    if not cast:
        raise ValueError("coverage needs at least one subject")
    names = list(cast)
    rows = []
    for row in sorted(beats, key=lambda r: r[0]):
        t, focus, *mood = row
        focus = names if focus in (None, "all") else [focus] if isinstance(focus, str) else list(focus)
        for n in focus:
            if n not in cast:
                raise ValueError(f"Unknown subject {n!r}")
        rows.append([float(t), focus, mood[0] if mood else ("group" if len(focus) > 1 else "calm")])
    if not rows or rows[0][0] > 1e-6:
        rows.insert(0, [0.0, names, "group"])
    rows[0][0] = 0.0

    # Cut list: merge beats that are too short, split beats that are too long.
    cuts = []
    for (t, focus, mood), nxt in zip(rows, rows[1:] + [[end, None, None]]):
        if cuts and t - cuts[-1][0] < shortest:
            continue
        span = nxt[0] - t
        if end - t < shortest and cuts:
            continue
        parts = max(1, int(round(span / pace))) if span > 1.6 * pace else 1
        for j in range(parts):
            cuts.append((t + span * j / parts, focus, mood, j))

    def centre(t):
        return sum(cast[n].ground(t) for n in names) / len(names)

    def line(t):
        if len(names) < 2:
            a = cast[names[0]]
            yaw = a.yaw(t)
            return V(cos(yaw), 0, -sin(yaw))
        d = cast[names[1]].ground(t) - cast[names[0]].ground(t)
        d[1] = 0
        return unit(d) if np.linalg.norm(d) > 1e-6 else V(1.0, 0, 0)

    def partner(name, focus):
        others = [n for n in focus if n != name] or [n for n in names if n != name]
        return cast[others[0]] if others else None

    def single_angle(who, other, t, spread):
        # Azimuth from the subject's front that keeps the camera on the chosen side of the line.
        ax = line(t)
        normal = V(-ax[2], 0, ax[0]) * side
        if other is None or who.facing is not None or who.travelling(t):
            # Alone or travelling: stay in front of them, on the camera's side of the line.
            yaw = who.yaw(t)
            left = V(cos(yaw), 0, -sin(yaw))
            return (0.2 + spread) * (1 if normal @ left >= 0 or len(names) < 2 and side > 0 else -1)
        to = other.ground(t) - who.ground(t)
        to[1] = 0
        to = unit(to)
        # Faces flatten past about 40 degrees off their front, so stay near the eyeline.
        want = unit(to * cos(0.2 + spread) + normal * sin(0.2 + spread))
        return atan2(want[0], want[2]) - who.yaw(t, other.ground(t))

    shots, last, used, since = [], None, {}, 0.0
    for i, ((t, focus, mood, part), nxt) in enumerate(zip(cuts, cuts[1:] + [(end,)])):
        stop = nxt[0]
        lamp = light(t) if callable(light) else light
        group = len(focus) > 1
        menu = list(_MENU.get(mood, _MENU["calm"]))
        if group and mood not in ("group", "reveal"):
            menu = list(_GROUP)
        key = tuple(focus)
        # Walk down the menu as a subject is revisited, so coverage tightens over time.
        turn = used.get((key, mood), 0) + part
        order = menu[turn % len(menu):] + menu[: turn % len(menu)]
        opening = i == 0 and establish
        if opening:
            order = ["establishing"] + order
        elif t - since > reestablish and mood in ("calm", "group"):
            # Remind the viewer of the geography, but never in the middle of a feeling.
            order = ["wide" if group else "full"] + order
        who = cast[focus[0]]
        other = partner(focus[0], focus)
        kind = None
        for candidate in order:
            if candidate == last:
                continue
            if candidate == "over_shoulder" and (
                other is None or np.linalg.norm(other.ground(t) - who.ground(t)) > 6 * who.scale
            ):
                continue
            if candidate == "tracking" and not who.moving:
                continue
            if candidate == "two_shot" and len(focus) != 2:
                continue
            kind = candidate
            break
        kind = kind or ("medium" if last != "medium" else "full")
        used[(key, mood)] = used.get((key, mood), 0) + (not opening)
        name = f"{prefix}{i + 1:02d}-{kind}-{'+'.join(focus) if len(focus) < 3 else 'all'}"
        spread = 0.18 + 0.32 * ((i * 7 + seed * 3) % 5) / 4
        args = dict(light=lamp, **shot_args)
        everyone = Subject(centre, facing=lambda t: atan2(*(V(-line(t)[2], 0, line(t)[0]) * side)[[0, 2]]),
                           name="all")
        if kind == "two_shot":
            shot = two_shot(name, t, stop, cast[focus[0]], cast[focus[1]], side=_bank(cast, focus, names, side), **args)
        elif kind == "over_shoulder":
            shot = over_shoulder(name, t, stop, who, other, side=_over(who, other, line(t), side, t), **args)
        elif group:
            width = max(np.linalg.norm(cast[n].ground(t) - centre(t)) for n in focus) * 2 + 2.5
            make = dict(establishing=establishing, wide=wide, high_angle=high_angle, orbit=orbit, crane=crane,
                        pull_back=pull_back).get(kind, wide)
            extra = dict(angle=(spread - 0.3) * 0.8)
            fit = dict(establishing=14.0, pull_back=5.4).get(kind, 6.5)
            extra["view"] = max(width / VERTICAL, fit)
            if kind == "orbit":
                extra["sweep"] = 0.5 * (1 if i % 2 else -1)
                extra["angle"] = -extra["sweep"] / 2
            if kind == "pull_back":
                extra["framing"] = "full"
            shot = make(name, t, stop, everyone, **extra, **args)
        else:
            a = single_angle(who, other, t, spread)
            base = dict(angle=a, toward=other)
            if kind == "tracking":
                travel = who.ground(stop) - who.ground(t)
                heading = atan2(travel[0], travel[2])
                ax = line(t)
                normal = V(-ax[2], 0, ax[0]) * side
                left = V(cos(heading), 0, -sin(heading))
                # Ride ahead of the walker on the camera's side of the line.
                shot = tracking(name, t, stop, who, angle=0.62 * (1 if normal @ left >= 0 else -1),
                                heading=heading, **args)
            elif kind == "handheld":
                shot = handheld(medium(name, t, stop, who, **base, **args), stop, 1.6, seed + i)
            elif kind == "orbit":
                sweep = 0.55 * side
                shot = orbit(name, t, stop, who, sweep=sweep, **{**base, "angle": a - sweep / 2}, **args)
            else:
                make = dict(medium=medium, close_up=close_up, extreme_close_up=extreme_close_up, full=full,
                            wide=wide, low_angle=low_angle, high_angle=high_angle, dutch=dutch,
                            dolly_in=dolly_in, pull_back=pull_back, crane=crane, establishing=establishing)[kind]
                if kind == "dutch":
                    base["degrees"] = 9 * side * (1 if i % 2 else -1)
                shot = make(name, t, stop, who, **base, **args)
        shot.framing = kind
        shot.mood = mood
        shot.size = _SIZE.get(kind, 3)
        if kind in ("establishing", "wide", "full", "two_shot", "high_angle", "crane", "pull_back"):
            since = t
        shots.append(shot)
        last = kind
    return shots


def _bank(cast, focus, names, side):
    # two_shot measures its side from focus[0] to focus[1]. Flip when the pair is reversed.
    if len(names) < 2:
        return side
    a, b = names[0], names[1]
    d = cast[b].ground(0) - cast[a].ground(0)
    e = cast[focus[1]].ground(0) - cast[focus[0]].ground(0)
    return side if d[0] * e[0] + d[2] * e[2] >= 0 else -side


def _over(who, other, ax, side, t):
    # over_shoulder measures its side from the near subject toward the far one.
    d = who.ground(t) - other.ground(t)
    return side if d[0] * ax[0] + d[2] * ax[2] >= 0 else -side
