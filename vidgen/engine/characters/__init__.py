from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import ImageColor
from scipy.interpolate import PchipInterpolator

from ..core import V, align, lathe, lerp, roll, rot, tilt, unit, up
from .faces import EXPRESSIONS as EXPRESSIONS
from .faces import ROWS, acting, face_rows, legacy
from .presets import _STYLES, _WARDROBES
from ..asset_geometry import paint
from .presets import CharacterSpec as CharacterSpec
from .explainer import accessories, glasses
from .human import FIGURES, SKIRTS, arm, earrings, hairstyle, leg, neck, nose, skirt, solve, torso
from .santa import santa_costume, santa_limb
from .reindeer import reindeer as reindeer


@lru_cache(None)
def _rgb(value):
    return np.array(ImageColor.getrgb(value)) / 255


def _material(m, spec, expression, act=None):
    who = _STYLES.index(spec.style)
    expression = expression or spec.expression
    if expression not in EXPRESSIONS:
        raise ValueError(f"Unknown expression {expression!r}")
    # A plain expression keeps the two-part key. Acting adds its values.
    key = (spec, expression, act) if act else (spec, expression)
    if key not in m.materials:
        m.materials.append(key)
    return who, m.materials.index(key)


def _palette(m, cast):
    """Rows per material: codes, eight colours, then the face from faces.PARAMS."""
    data = np.zeros((18, ROWS, 3), "f4")
    if len(m.materials) > len(data):
        raise ValueError("At most 18 distinct materials in one frame")
    for j, (spec, expression, *act) in enumerate(m.materials):
        act = act[0] if act else None
        data[j, 0] = (
            _STYLES.index(spec.style),
            # The seven original moods keep this code. Newer faces pass the
            # nearest one for the winter cast and are drawn from rows 9 up.
            legacy(expression, act) + 8 * _WARDROBES.index(spec.wardrobe),
            cast.index(spec) + 1 if spec in cast else 0,
        )
        data[j, 9:] = face_rows(spec, expression, act)
        data[j, 1:9] = [
            _rgb(c)
            for c in (
                spec.skin,
                spec.body,
                spec.clothes,
                spec.hair,
                spec.hat,
                spec.cheek,
                spec.eyes,
                spec.mouth,
            )
        ]
    return data


@lru_cache(None)
def head_form():
    # Draw rings from chin to crown with a short flat, a rolling jaw and inset temples.
    a = np.linspace(0, pi, 47)
    y = -0.508 * np.cos(a)
    r = np.sqrt(
        PchipInterpolator(
            [-0.508, -0.502, -0.48, -0.435, -0.36, -0.25, -0.145, -0.06, 0.04, 0.16, 0.29, 0.43, 0.509],
            np.square([0, 0.094, 0.192, 0.287, 0.375, 0.455, 0.501, 0.513, 0.496, 0.464, 0.401, 0.262, 0]),
        )(y)
    )
    q = lathe(r, y, 73)
    q[:, :, 2] *= 0.974
    uv = q / V(0.51, 0.47, 0.49)
    return q, uv, np.exp(-(((y[:, None] + 0.208) / 0.154) ** 2))


def _skull(m, head, H, who, spec, slot):
    q, uv, cheek = head_form()
    view = H.T @ unit(m.eye - head)
    across = unit(V(view[2], 0, -view[0]))
    side = q @ across
    # Push out the receding cheek in profile, fading continuously through front view.
    turn = -view[0]
    bulge = cheek * (0.023 * turn + 0.011 * side + 0.034 * side * turn**2) + 0.007 * np.sin(
        8 * q[:, :, 1] + who
    ) * np.abs(side)
    p = q + bulge[:, :, None] * across
    p[:, :, 1] += 0.019 * q[:, :, 0] * sin(who * 2 + 0.6)

    p *= V(0.962 * spec.ratio / 1.05, 0.935, 0.962)
    m.add(p @ H.T + head, 4, slot, uv=uv)


@dataclass(frozen=True)
class Rig:
    """Proportions pose() uses, in rig units from the hip, before scale."""

    legs: float  # hip height above the ground
    width: float  # torso half width
    shoulder: float  # shoulder half width
    shoulder_y: float  # shoulder height above the hip
    neck: float  # extra head height
    upper: float  # shoulder to elbow
    fore: float  # elbow to hand
    rest: tuple  # resting hand as (side, up from the hip, forward)
    sway: float  # resting hand bob
    phase: float  # idle sway phase
    ik: bool  # two-bone limbs with real elbows and knees

    @property
    def reach(self):
        """Longest shoulder-to-hand distance before the arm stretches."""
        return self.upper + self.fore

    @property
    def head(self):
        """Head centre above the hip."""
        return 1.49 + self.neck


@lru_cache(None)
def rig(spec):
    """The one source for limb lengths, shoulders and resting hands of a character."""
    who = _STYLES.index(spec.style)
    legs = {4: 1.184, 5: 1.59, 6: 1.48}.get(who, 1.36)
    width = 0.54 if spec.style == "santa" else {4: 0.50, 5: 0.31, 7: 0.417}.get(who, 0.36)
    sway = min(who, 13)
    fig = FIGURES.get(spec.build)
    if spec.style == "santa":
        return Rig(legs, width, 0.39, 0.872, 0, 0.48, 0.48, (width + 0.136, 0.036, 0.094), 0.05, sway, False)
    shoulder = fig.shoulder if fig else min(0.39, width * 0.92)
    upper, fore = (fig.upper, fig.fore) if fig else (0.58, 0.58)
    # Arms hang just short of straight, a little out from the hip.
    out = 0.13 if fig else width + 0.136 - shoulder
    drop = ((0.985 * (upper + fore)) ** 2 - out * out - 0.06**2) ** 0.5
    rest = (shoulder + out, 0.872 - drop, 0.094)
    if fig:
        return Rig(fig.legs, shoulder + 0.03, shoulder, 0.872, fig.neck, upper, fore, rest, 0.012, sway, True)
    return Rig(legs, width, shoulder, 0.872, 0, upper, fore, rest, 0.02, sway, True)


def mitten(m, hand, elbow, d, B):
    arm = unit(hand - elbow)
    m.ball(hand, 0.083, 8, 2)
    m.ball(hand + B[:, 0] * (-0.064 * d) + B[:, 2] * 0.039, 0.042, 8, 2, n=10, m=7)
    m.ball(hand - 0.072 * arm, (0.071, 0.024, 0.071), 11, 1, align(arm), 12, 7)


def fringe(m, q, B, o, k, c):
    for j in range(6):
        a = lerp(q[-1, 0], q[-1, 1], (j + 0.5) / 6)
        b = a + unit(a - lerp(q[-2, 0], q[-2, 1], (j + 0.5) / 6)) * (0.084 + 0.016 * sin(4 * j))
        m.rod(o + B @ a, o + B @ b, 0.009, k, c, 7)


def outfit(m, hip, B, head, H, spec, expression=None, *, gaze=None, talk=0.0, blink=0.0, blend=None):
    who, slot = _material(m, spec, expression, acting(gaze, talk, blink, blend))
    m.shape(
        hip,
        [0.001, 0.249, 0.327, 0.365, 0.382, 0.347, 0.33, 0.31, 0.23, 0.001],
        [0, 0.001, 0.02, 0.067, 0.135, 0.82, 0.954, 1.04, 1.09, 1.1],
        5,
        slot,
        B,
        49,
        0.81,
    )
    _skull(m, head, H, who, spec, slot)
    _winter(m, head, H, who, slot)


def _winter(m, head, H, who, slot):
    if who == 1:
        _hair(m, head, H, who, slot)
    elif who == 2:
        m.shape(
            head,
            [0.01, 0.50, 0.53, 0.52, 0.45, 0.27, 0.01],
            [0.148, 0.148, 0.23, 0.46, 0.548, 0.59, 0.594],
            6,
            slot,
            H,
            49,
        )
        m.shape(head, [0.01, 0.592, 0.613, 0.606, 0.01], [0.115, 0.115, 0.163, 0.252, 0.252], 7, slot, H, 49)
    else:
        m.shape(
            head,
            [0.02, 0.52, 0.513, 0.471, 0.403, 0.28, 0.13, 0.01],
            [0.206, 0.206, 0.31, 0.397, 0.47, 0.516, 0.531, 0.534],
            6,
            slot,
            H,
            61,
            0.913,
        )
        m.shape(
            head,
            [0.01, 0.563, 0.58, 0.58, 0.564, 0.42, 0.001],
            [0.154, 0.154, 0.184, 0.28, 0.293, 0.297, 0.297],
            7,
            slot,
            H,
            61,
            0.935,
        )
        m.ball(head + H @ V(-0.078, 0.529, 0), 0.071, 6, slot, H, 21, 15)


def _hair(m, head, H, who, slot):
    # A swept hairline that dips at the temples and wraps around the nape.
    a = np.linspace(0, 2 * pi, 81)
    side = 1 if who in (1, 5) else -1
    line = (
        0.295
        + 0.026 * np.cos(4 * a + 0.8 * side)
        - 0.305 * (1 - np.cos(a))
        - 0.12 * np.exp(-(((np.cos(a) - 0.34) / 0.14) ** 2))
    )
    angle = np.linspace(0, 1, 16)[:, None] * np.arccos(line / 0.53)
    q = np.stack(
        (0.546 * np.sin(angle) * np.sin(a), 0.535 * np.cos(angle), 0.525 * np.sin(angle) * np.cos(a)), 2
    )[::-1]
    q = np.concatenate((q[:1] * 0.865, q))
    m.add(q @ H.T + head, 6, slot, uv=q)


def pose(
    m,
    t,
    spec,
    o,
    yaw=0,
    turn=0,
    nod=0,
    lean=0,
    bank=0,
    feet=None,
    bob=0,
    hands=None,
    id=None,
    expression=None,
    scale=1,
    *,
    gaze=None,
    talk=0.0,
    blink=0.0,
    blend=None,
    shrug=0.0,
    _rig=False,
):
    """Build one character. Returns the head centre and head axes.

    Face acting, all optional and layered on the expression:
    gaze=(x, y) moves the pupils, each from -1 to 1, +x to the character's left
    and +y up. talk is 0..1 mouth openness for speech. blink is 0..1 lid
    closure. blend=(name, weight) cross-fades toward a second expression.
    shrug is 0..1 shoulder lift. Limb lengths and resting hands come from rig().
    """
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Expected positive finite scale")
    act = acting(gaze, talk, blink, blend)
    if not _rig:
        scale = scale * spec.height
    if scale != 1:
        # Pose in rig units, keeping explicit hand and foot targets in world space.
        o = np.asarray(o)

        def local(p):
            return (p - o) / scale

        def world(p):
            return o + p * scale

        local_feet = None if feet is None else [(local(p), *rest) for p, *rest in feet]
        local_hands = (
            None if hands is None else [None if p is None else local(p) for p in hands]
        )
        start, soles, contacts = len(m.v), len(m.soles), len(m.contacts)
        eye = m.eye
        try:
            m.eye = local(eye)
            head, H = pose(
                m,
                t,
                spec,
                V(0, 0, 0),
                yaw,
                turn,
                nod,
                lean,
                bank,
                local_feet,
                bob,
                local_hands,
                id,
                expression,
                gaze=gaze,
                talk=talk,
                blink=blink,
                blend=blend,
                shrug=shrug,
                _rig=True,
            )
        finally:
            m.eye = eye
        for vertices in m.v[start:]:
            vertices[:, :3] = world(vertices[:, :3])
        m.soles[soles:] = [(world(a), world(b)) for a, b in m.soles[soles:]]
        m.contacts[contacts:] = [
            (name, d, anchor, world(a), world(b))
            for name, d, anchor, a, b in m.contacts[contacts:]
        ]
        return world(head), H
    who, slot = _material(m, spec, expression, act)
    o = np.asarray(o)
    A = rot(yaw)
    B = A @ roll(bank) @ tilt(lean)
    R = rig(spec)
    phase = R.phase
    H = A @ rot(turn) @ roll(bank * 1.1 + 0.043 * sin(t * 4 + phase)) @ tilt(nod)
    L, w = R.legs, R.width
    fig = FIGURES.get(spec.build)
    hip = o + A @ V(0.031 * sin(t * 4 + phase), L + 0.014 * sin(t * 6 + phase) + bob, 0)
    head = hip + B @ V(0, 1.49 + (fig.neck if fig else 0), 0.082)
    if fig:
        torso(m, hip, B, slot, fig)
        neck(m, hip, B, head, spec, fig)
    else:
        m.shape(
            hip,
            w * V(0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001),
            [0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136],
            5,
            slot,
            B,
            33,
            0.84,
        )
    if spec.wardrobe in SKIRTS:
        skirt(m, t, hip, B, slot, spec, fig, w, phase)
    _skull(m, head, H, who, spec, slot)

    def h(x, y, z):
        return head + H @ V(x, y, z)

    def body(x, y, z):
        return hip + B @ V(x, y, z)

    if spec.style == "santa":
        santa_costume(m, spec, h, H, body, B)
    elif spec.hairstyle and who != 14:
        hairstyle(m, t, head, H, B, who, slot, spec, lambda: _hair(m, head, H, who, slot), phase)
    elif spec.wardrobe and who in (13, 16):
        _hair(m, head, H, who, slot)
        if who == 13:
            for j in range(11):
                a = j * 2 * pi / 11
                m.ball(
                    h(0.407 * sin(a), 0.34 + 0.041 * cos(3 * a), 0.333 * cos(a)),
                    (0.176, 0.174, 0.174),
                    6,
                    slot,
                    H,
                    19,
                    13,
                )
            m.ball(h(0, 0.44, 0), (0.389, 0.178, 0.354), 6, slot, H)
        else:
            m.ball(
                h(-0.083, 0.325, 0.267),
                (0.36, 0.15, 0.204),
                6,
                slot,
                H @ roll(0.23),
                25,
                13,
            )
    elif who == 13:
        a = np.linspace(0, 1.6 * pi, 24)
        q = np.stack(
            (
                0.095 - 0.094 * np.cos(a) * np.exp(-0.15 * a),
                0.574 + 0.087 * np.sin(a) * np.exp(-0.12 * a),
                a * 0,
            ),
            1,
        )
        prev = h(0, 0.448, 0)
        for p in q:
            tip = head + H @ p
            m.rod(prev, tip, 0.022, 17, slot, 9)
            m.ball(tip, 0.022, 17, slot, n=8, m=6)
            prev = tip
    elif who == 14:
        m.shape(
            head,
            [0.01, 0.5, 0.477, 0.39, 0.29, 0.145, 0.01],
            [0.199, 0.2, 0.323, 0.445, 0.501, 0.534, 0.54],
            6,
            slot,
            H,
            49,
        )
        m.shape(
            head,
            [0.01, 0.51, 0.51, 0.499, 0.01],
            [0.171, 0.171, 0.229, 0.311, 0.311],
            7,
            slot,
            H,
            49,
        )
    elif spec.accessory == "pilot":
        _hair(m, head, H, who, slot)
    elif who == 15:
        _hair(m, head, H, who, slot)
        for d in (-1, 1):
            m.ball(
                h(d * 0.185 + 0.041, 0.349 - 0.031 * d, 0.24),
                (0.277 - 0.046 * d, 0.129, 0.222),
                6,
                slot,
                H @ roll(-d * 0.364),
                33,
                17,
            )
    elif who == 16:
        pass
    elif who <= 2:
        _winter(m, head, H, who, slot)
    elif who == 4:
        m.shape(
            head,
            [0.01, 0.507, 0.518, 0.496, 0.438, 0.32, 0.19, 0.01],
            [0.152, 0.152, 0.234, 0.316, 0.426, 0.469, 0.487, 0.494],
            6,
            slot,
            H,
            41,
        )
        m.shape(
            head, [0.01, 0.54, 0.554, 0.548, 0.01], [0.084, 0.084, 0.147, 0.252, 0.256], 7, slot, H, 41, 0.93
        )
        a = np.linspace(0, 1, 18)
        p = np.stack((0.07 + 0.574 * a, 0.39 + 0.139 * np.sin(a * pi) - 0.155 * a, -0.05 * a), 1)
        ang = np.linspace(0, 2 * pi, 18)
        q = p[:, None, :] + ((0.216 * (1 - a) + 0.039) * np.minimum(1, a * 6))[:, None, None] * (
            np.stack((np.sin(a * 2.15), np.cos(a * 2.15), a * 0), 1)[:, None, :] * np.cos(ang)[None, :, None]
            + V(0, 0, 1) * np.sin(ang)[:, None]
        )
        q[0] = p[0]
        q[-1] = p[-1]
        m.add(q @ H.T + head, 6, slot, uv=q)
        pom = h(0.675, 0.192 + 0.052 * sin(16 * t), -0.039)
        m.ball(pom, 0.148, 7, slot, H)
        for j in range(10):
            m.ball(
                pom + H @ V(0.114 * cos(j * 0.628), 0.114 * sin(j * 0.628), 0.011), 0.048, 7, slot, H, 9, 7
            )
    elif who == 3:
        m.shape(
            head,
            [0.02, 0.478, 0.497, 0.462, 0.418, 0.274, 0.001],
            [0.144, 0.144, 0.276, 0.462, 0.599, 0.691, 0.737],
            6,
            slot,
            H,
            43,
        )
        m.ball(h(0, 0.213, 0.232), V(0.478, 0.057, 0.372), 7, slot, H, 39)
        for d in (-1, 1):
            m.ball(h(d * 0.46, 0.052, -0.023), V(0.059, 0.224, 0.205), 6, slot, H)
            m.ball(h(d * 0.492, 0.018, 0.015), V(0.038, 0.142, 0.125), 7, slot, H)
        m.ball(h(0, 0.39, 0.493), (0.087, 0.096, 0.029), 48, R=H)
        m.ball(h(0, 0.39, 0.513), (0.056, 0.064, 0.019), 59, R=H)
        for a in range(3):
            m.box(h(0, 0.39, 0.535), (0.084, 0.012, 0.008), 57, 0, H @ roll(a * pi / 3))
        m.shape(
            hip,
            [0.16, 0.386, 0.421, 0.419, 0.377, 0.03],
            [0.82, 0.848, 0.913, 1.04, 1.124, 1.14],
            6,
            _material(m, CharacterSpec("scarf", "scarf"), None)[1],
            B,
            35,
            0.93,
        )
        for j in range(2):
            a = np.linspace(0, 1, 16)[:, None]
            tail = np.hstack(
                (
                    0.29 + a * (0.57 + j * 0.21),
                    0.98 - a * (0.41 + j * 0.15) + 0.09 * np.sin(a * 7 - t * 9) * a,
                    -0.06 - 0.18 * a,
                )
            )
            q = np.stack((tail, tail + 0.16 * up), 1)
            m.add(q @ B.T + hip, 16, 12, uv=q, closed=False)
            fringe(m, q, B, hip, 32, 0)
    elif who == 7:
        m.shape(
            head,
            [0.01, 0.446, 0.475, 0.49, 0.514, 0.52, 0.486, 0.348, 0.01],
            [0.216, 0.216, 0.25, 0.69, 0.718, 0.895, 0.981, 1.037, 1.05],
            6,
            slot,
            H,
            49,
        )
        m.shape(head, [0.01, 0.477, 0.48, 0.01], [0.213, 0.213, 0.311, 0.311], 7, slot, H, 49)
    elif who in [5, 6, 8]:
        _hair(m, head, H, who, slot)
        if who in [5, 6]:
            for d in [-1, 1]:
                m.ball(body(0.103 * d, 0.857, 0.288), (0.126, 0.082, 0.067), 32, R=B @ roll(d * 0.174))
            m.ball(body(0, 0.857, 0.339), 0.071, 48)
            if who == 5:
                for j in range(3):
                    m.box(
                        body(0.102 + j * 0.036, 0.704 + 0.013 * (j % 2), 0.23),
                        (0.054, 0.095, 0.028),
                        57,
                        0,
                        B @ roll(0.47),
                    )
                m.box(body(0.142, 0.655, 0.24), (0.161, 0.035, 0.027), 35, 0, B)
                m.ball(body(-0.152, 0.316, 0.242), (0.084, 0.084, 0.032), 48, R=B)
                m.ball(body(-0.152, 0.316, 0.27), (0.066, 0.066, 0.013), 57, R=B)
                for x, y in [(0.019, 0.032), (-0.035, 0.007)]:
                    m.rod(body(-0.152, 0.316, 0.284), body(-0.152 + x, 0.316 + y, 0.284), 0.006, 35, 0, 6)
                for j in range(10):
                    u = j / 9
                    m.ball(
                        body(-0.15 + 0.18 * u, 0.387 + 0.121 * u - 0.07 * sin(u * pi), 0.238 + 0.045 * u),
                        0.014,
                        48,
                        n=8,
                        m=5,
                    )
        else:
            m.rod(body(-0.344, 0.93, 0.199), body(0.31, 0.06, 0.24), 0.068, 35)
    else:
        if who == 9:
            q = lathe(
                [0.01, 0.507, 0.525, 0.508, 0.42, 0.287, 0.01],
                [0.207, 0.207, 0.336, 0.469, 0.598, 0.698, 0.722],
                49,
            )
            q[:, :, 2] += 0.077 * np.sin(q[:, :, 1] * 5)
            q[:, :, 1] -= 0.169 * q[:, :, 2]
            m.add(q @ H.T + head, 6, slot, uv=q)
            m.shape(
                h(0, 0, 0.119),
                [0.01, 0.491, 0.498, 0.487, 0.01],
                [0.192, 0.192, 0.216, 0.242, 0.242],
                7,
                slot,
                H,
                49,
                1.22,
            )
        elif who == 10:
            m.shape(
                head,
                [0.01, 0.478, 0.478, 0.444, 0.355, 0.217, 0.01],
                [0.224, 0.224, 0.378, 0.478, 0.556, 0.589, 0.601],
                6,
                slot,
                H,
                53,
            )
            m.shape(
                head,
                [0.01, 0.531, 0.571, 0.579, 0.522, 0.01],
                [0.202, 0.202, 0.222, 0.255, 0.25, 0.25],
                7,
                slot,
                H,
                55,
            )
        else:
            m.shape(
                head,
                [0.01, 0.464, 0.463, 0.447, 0.412, 0.01],
                [0.286, 0.286, 0.36, 0.541, 0.603, 0.62],
                6,
                slot,
                H,
                45,
            )
            m.shape(
                head,
                [0.01, 0.642, 0.722, 0.721, 0.624, 0.01],
                [0.272, 0.272, 0.301, 0.327, 0.316, 0.316],
                7,
                slot,
                H,
                57,
            )
    if spec.hairstyle and who == 14:
        hairstyle(m, t, head, H, B, who, slot, spec, None, phase)
    if spec.wardrobe:
        # Soft cuffs and collar follow the torso. Footwear follows each contact.
        if not fig:
            m.ball(body(0, 1.01, 0), (0.329, 0.087, 0.28), *paint(spec.clothes), B)
        elif spec.wardrobe != "dress":
            r = float(np.interp(0.99, fig.heights, fig.radii))
            m.ball(body(0, 1.0, 0), (r * 1.04, 0.062, r * 0.9), *paint(spec.clothes), B)
        if spec.wardrobe == "hoodie":
            m.ball(body(0, 0.946, -0.19), (0.4, 0.205, 0.23), *paint(spec.body), B)
            for d in (-1, 1):
                m.rod(
                    body(0.105 * d, 0.98, 0.257),
                    body(0.137 * d, 0.708, 0.29),
                    0.014,
                    *paint("#fff1ca"),
                )
                m.ball(body(0.137 * d, 0.708, 0.29), 0.024, *paint(spec.clothes))
        if spec.accessory == "child":
            m.ball(h(0, 0.583, 0), 0.122, *paint(spec.clothes), H)
    if spec.accessory:
        fitted = body
        if fig:
            # Badges, buttons and straps were placed on the classic torso.
            def fitted(x, y, z):
                r = float(np.interp(y, fig.heights, fig.radii))
                k = r / (0.36 * float(np.interp(y, [0.25, 0.53, 0.9, 1.02], [1.056, 1.01, 0.934, 0.87])))
                return body(x * k, y, z * (k * fig.depth / 0.84 if abs(z) > 0.12 else 1))

        accessories(m, spec, h, H, fitted, B)
    if spec.glasses:
        glasses(m, h, H, paint(spec.glasses))
    if spec.earrings:
        earrings(m, h, H, spec)
    if fig:
        nose(m, head, H, slot)
    for i, d in enumerate([-1, 1]):
        foot, anchor, *angle = (
            (o + A @ V(0.194 * d, 0, 0.056 * d), 0) if feet is None else feet[i]
        )
        footA = angle[0] if angle else A
        toe = foot + footA @ V(0.086 * d, 0, 0.205)
        ankle = foot + up * 0.041
        thigh = body(d * 0.144, 0.06, 0)
        if spec.style == "santa":
            knee = (thigh + ankle) * 0.5 + A @ V(
                0.033 * d, 0, 0.081 + max(0.0, L - np.linalg.norm(thigh - ankle)) * 0.59
            )
            santa_limb(m, spec, thigh, knee, ankle, footA, d, boot=True)
        else:
            # Two bones that stand almost straight and fold at a knee that
            # points where the foot does, a little outward.
            half = 0.504 * (L + 0.02)
            knee, _ = solve(thigh, ankle, half, half, footA @ V(0.06 * d, 0.1, 1))
            if fig:
                leg(m, thigh, knee, ankle, spec, fig)
            else:
                for a, b in ((thigh, knee), (knee, ankle)):
                    m.rod(a, b, 0.033, 8, d, 11)
                m.ball(knee, 0.033, 8, d, n=9, m=7)
        if spec.wardrobe:
            center = (foot + toe) * 0.5
            shoe = footA @ rot(0.32 * d)
            if fig:
                # A rounded heel and toe cap give the shoe some volume.
                dark = paint(spec.hat if spec.wardrobe == "hoodie" else "#252037")
                m.ball(foot + footA @ V(0.012 * d, 0.1, 0.01), (0.092, 0.092, 0.1), *dark, shoe, 15, 9)
                m.ball(toe + footA @ V(-0.012 * d, 0.075, -0.03), (0.098, 0.07, 0.1), *dark, shoe, 15, 9)
            m.ball(
                center + up * 0.041,
                (0.099, 0.041, 0.198),
                *paint("#fff2d5"),
                shoe,
                21,
                11,
            )
            m.ball(
                center + up * 0.092,
                (0.096, 0.078, 0.19),
                *paint(spec.hat if spec.wardrobe == "hoodie" else "#252037"),
                shoe,
                21,
                11,
            )
            m.box(
                center + up * 0.157, (0.113, 0.021, 0.034), *paint(spec.clothes), shoe
            )
        elif who == 4:
            m.ball(
                (foot + toe) / 2 + up * 0.089,
                (0.123, 0.058, 0.21),
                15,
                4,
                footA @ rot(d * 0.31),
                17,
                11,
            )
            m.ball(toe + up * 0.144, 0.073, 7, slot)
            m.ball(
                foot + footA @ V(0.028 * d, 0.145, 0.081),
                (0.113, 0.041, 0.087),
                7,
                slot,
                footA,
            )
        elif spec.style != "santa":
            m.rod(ankle, toe + up * 0.041, 0.041, 8, d)
            m.ball(toe + up * 0.041, 0.041, 8, d, n=9, m=7)
        m.soles.append((foot, toe))
        if anchor is not None:
            m.contacts.append((id or spec.name, d, anchor, foot, toe))
        lift = min(1.0, max(0.0, shrug))
        sh = body((R.shoulder - 0.025 * lift) * d, R.shoulder_y + 0.1 * lift, 0.034)
        hand = (
            hands[i]
            if hands is not None and hands[i] is not None
            else body(d * R.rest[0], R.rest[1] + R.sway * sin(5 * t + d), R.rest[2])
        )
        if spec.style == "santa":
            bend = V(0.108 * d, -0.18 if hand[1] > hip[1] + 0.3 else -0.02, -0.127)
            santa_limb(m, spec, sh, (sh + hand) / 2 + B @ bend, hand, B, d)
            continue
        # The elbow hangs down, a little out and back, whatever the hand does.
        elbow, _ = solve(sh, hand, R.upper, R.fore, B @ V(0.45 * d, -0.8, -0.35))
        if fig:
            arm(m, sh, elbow, hand, d, B, spec, fig)
        else:
            m.rod(sh, elbow, 0.032, 8, d, 11)
            m.ball(elbow, 0.032, 8, d, n=9, m=7)
            m.rod(elbow, hand, 0.032, 8, d, 11)
            if spec.wardrobe:
                sleeve = sh + 0.81 * (elbow - sh)
                m.rod(sh, sleeve, 0.068, *paint(spec.body))
                m.ball(sh, 0.07, *paint(spec.body))
                m.ball(sleeve, (0.076, 0.046, 0.076), *paint(spec.clothes), align(sh - elbow))
            mitten(m, hand, elbow, d, B)
    return head, H

# medical assets
from .medical import body_mascot as body_mascot
from .medical import brain_mascot as brain_mascot
from .medical import heart_mascot as heart_mascot
from .medical import cell_mascot as cell_mascot
from .medical import blood_cell as blood_cell
from .medical import neuron as neuron
from .medical import bacteria as bacteria
from .medical import virus as virus
from .medical import hormone_particle as hormone_particle
# end medical

# digital assets
from .digital import data_packet as data_packet
from .digital import password_character as password_character
from .digital import robot_assistant as robot_assistant
# end digital

# micro assets
from .micro import tardigrade as tardigrade
from .micro import ant as ant
from .micro import bee as bee
from .micro import mosquito as mosquito
from .micro import small_fish as small_fish
from .micro import bird as bird
from .micro import insect_swarm as insect_swarm
from .micro import animal_base as animal_base
# end micro
