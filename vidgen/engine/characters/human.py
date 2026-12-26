"""Human detail for the bean rig: builds, necks, hands, skirts and hairstyles.

Everything here is opt-in through CharacterSpec.build, .hairstyle and the
dress, skirt and kurta wardrobes. Hair is closed geometry in head coordinates,
so it shades as one material and never shows a back face.
"""

from dataclasses import dataclass
from math import cos, pi, sin

import numpy as np
from scipy.interpolate import PchipInterpolator

from ..asset_geometry import paint
from ..core import V, align, lathe, normals, roll, roundmesh, triangles, unit, up

SKIRTS = ("dress", "skirt", "kurta")
_LONG_SLEEVES = ("cardigan", "hoodie", "coat", "jacket", "uniform", "kurta")


@dataclass(frozen=True)
class Figure:
    legs: float  # hip height
    shoulder: float  # half shoulder width
    neck: float  # extra head height above the classic rig
    radii: tuple  # torso profile, hip to collar
    heights: tuple
    depth: float
    arm: float  # sleeve radius
    limb: float  # bare forearm radius
    trousers: str
    upper: float  # shoulder to elbow
    fore: float  # elbow to wrist
    thigh: float  # leg radius at the hip


_KID = ((0.003, 0.18, 0.262, 0.31, 0.336, 0.326, 0.3, 0.27, 0.19, 0.001),
        (0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.86, 0.98, 1.08, 1.12))  # fmt: skip
FIGURES = {
    "woman": Figure(
        1.14, 0.262, 0.07,
        (0.003, 0.2, 0.29, 0.336, 0.352, 0.318, 0.272, 0.266, 0.296, 0.312, 0.286, 0.2, 0.12, 0.001),
        (0, 0.003, 0.03, 0.09, 0.2, 0.36, 0.5, 0.58, 0.72, 0.86, 0.97, 1.05, 1.1, 1.136),
        0.8, 0.062, 0.043, "#34304e", 0.6, 0.58, 0.092,
    ),
    "man": Figure(
        1.2, 0.35, 0.075,
        (0.003, 0.2, 0.285, 0.33, 0.348, 0.35, 0.372, 0.392, 0.38, 0.3, 0.15, 0.001),
        (0, 0.003, 0.03, 0.08, 0.22, 0.5, 0.74, 0.88, 0.97, 1.05, 1.1, 1.136),
        0.8, 0.076, 0.05, "#2a3150", 0.64, 0.62, 0.105,
    ),
    "girl": Figure(0.86, 0.25, 0.03, *_KID, 0.82, 0.058, 0.041, "#3b3a66", 0.56, 0.54, 0.085),
    "boy": Figure(0.86, 0.262, 0.03, *_KID, 0.84, 0.06, 0.043, "#2e3a5c", 0.56, 0.54, 0.09),
}  # fmt: skip


def solve(a, b, upper, lower, pole):
    """Middle joint of a two-bone limb from a to b, bending toward pole.

    A target past full reach stretches both bones, so explicit hand and foot
    targets are always met. Returns the joint and the stretch factor.
    """
    d = b - a
    n = float(np.linalg.norm(d))
    stretch = max(1.0, n / (0.999 * (upper + lower)))
    upper, lower = upper * stretch, lower * stretch
    n = max(n, abs(upper - lower) + 1e-4, 1e-4)
    u = d / n if np.linalg.norm(d) > 1e-6 else -up
    x = (upper * upper - lower * lower + n * n) / (2 * n)
    side = pole - u * (pole @ u)
    if np.linalg.norm(side) < 1e-6:
        side = np.cross(u, [1.0, 0.0, 0.0])
    return a + u * x + unit(side) * max(upper * upper - x * x, 0.0) ** 0.5, stretch


def bone(m, a, b, r0, r1, material, n=13):
    """A straight tapered segment."""
    d = b - a
    q = lathe([r0, r1], [0, max(float(np.linalg.norm(d)), 1e-4)], n)
    m.add(q @ align(d if np.linalg.norm(d) > 1e-6 else up).T + a, *material)


def torso(m, hip, B, slot, fig):
    m.shape(hip, fig.radii, fig.heights, 5, slot, B, 41, fig.depth)


def skirt(m, t, hip, B, slot, spec, fig, w, phase):
    """A lathed skirt below the waist. Its coordinates continue the torso's."""
    waist = 0.53 if fig else 0.42
    r0 = (float(np.interp(waist, fig.heights, fig.radii)) if fig else 1.03 * w) + 0.014
    hem, flare = {"dress": (-0.6, 0.5), "skirt": (-0.42, 0.47), "kurta": (-0.5, 0.37)}[spec.wardrobe]
    if spec.build in ("girl", "boy"):
        hem, flare = 0.62 * hem, 0.92 * flare
    y = np.linspace(hem, waist, 12)
    u = (waist - y) / (waist - hem)
    r = r0 + (flare - r0) * u ** (0.7 if spec.wardrobe != "kurta" else 0.45)
    a = np.linspace(0, 2 * pi, 49)
    # Soft pleats grow toward a hem that sways a little with the walk cycle.
    ripple = 0.022 * u[:, None] * np.sin(9 * a + 0.5 * np.sin(3 * t + phase))
    if spec.wardrobe == "kurta":
        ripple *= 0.3
    rr = r[:, None] * (1 + ripple)
    q = np.stack((rr * np.sin(a), np.broadcast_to(y[:, None], rr.shape), 0.84 * rr * np.cos(a)), 2)
    q = np.concatenate((q[:1] * V(0.02, 1, 0.02), q))
    m.add(q @ B.T + hip, 5, slot, uv=q)


def neck(m, hip, B, head, spec, fig):
    base = hip + B @ V(0, 0.99, 0.02)
    m.rod(base, head - 0.3 * (head - base), 0.1 if spec.build == "man" else 0.085, *paint(spec.skin), 13)


def hand(m, wrist, arm, d, B, color):
    """A palm, four fingers and a thumb that points across the body."""
    R = align(arm)
    across = R[:, 0] if R[:, 0] @ B[:, 0] * -d > 0 else -R[:, 0]
    skin = paint(color)
    palm = wrist + 0.03 * arm
    m.ball(palm, (0.066, 0.078, 0.042), *skin, R, 13, 9)
    for j in range(4):
        x = (j - 1.5) * 0.033
        tip = palm + R @ V(x, 0.084 - 0.012 * abs(j - 1.4), 0)
        m.ball(tip, (0.02, 0.044, 0.021), *skin, R @ roll(-0.12 * (j - 1.5)), 9, 7)
    m.ball(palm + across * 0.066 + arm * 0.012 + R[:, 2] * 0.012, (0.022, 0.045, 0.023),
           *skin, R @ roll(0.7 * (1 if across @ R[:, 0] < 0 else -1)), 9, 7)  # fmt: skip


def arm(m, sh, elbow, wrist, d, B, spec, fig):
    """Upper arm and forearm with a sleeve, a cuff and a hand."""
    cloth, skin, r = paint(spec.body), paint(spec.skin), fig.arm
    fore = unit(wrist - elbow)
    m.ball(sh, r * 1.08, *cloth)
    if spec.wardrobe in _LONG_SLEEVES:
        bone(m, sh, elbow, r * 1.05, r * 0.9, cloth)
        m.ball(elbow, r * 0.9, *cloth, n=11, m=8)
        cuff = wrist - 0.07 * fore
        bone(m, elbow, cuff, r * 0.9, r * 0.8, cloth)
        m.ball(cuff, (r * 0.92, 0.03, r * 0.92), *paint(spec.clothes), align(fore))
        bone(m, cuff, wrist, fig.limb * 0.9, fig.limb * 0.86, skin, 11)
    else:
        mid = sh + 0.46 * (elbow - sh)
        bone(m, sh, mid, r * 1.05, r * 0.98, cloth)
        m.ball(mid, (r, 0.028, r), *paint(spec.clothes), align(elbow - sh))
        bone(m, mid, elbow, fig.limb * 1.08, fig.limb, skin)
        m.ball(elbow, fig.limb, *skin, n=11, m=8)
        bone(m, elbow, wrist, fig.limb, fig.limb * 0.84, skin)
    hand(m, wrist, fore, d, B, spec.skin)


def leg(m, thigh, knee, ankle, spec, fig):
    """Thigh and shin with a knee, tapering to the ankle."""
    bare = spec.wardrobe in SKIRTS and spec.wardrobe != "kurta" and not spec.legs
    slim = bare or (spec.legs and spec.wardrobe in SKIRTS)
    color = paint(spec.skin if bare else spec.legs or fig.trousers)
    r = fig.thigh * (0.7 if slim else 1)
    m.ball(thigh, r, *color)
    bone(m, thigh, knee, r, r * 0.76, color)
    m.ball(knee, r * 0.76, *color, n=11, m=8)
    bone(m, knee, ankle, r * 0.76, r * (0.5 if slim else 0.6), color)


def nose(m, head, H, slot):
    """A small skin bump so three-quarter and profile views keep a face.

    It shares the head material at a fixed skin coordinate and adds no outline
    shell, so the head mask and the ratio check see the bare skull only.
    """
    q = roundmesh(11, 8)
    size = V(0.05, 0.046, 0.06)
    p = (q * size) @ H.T + head + H @ V(0, -0.085, 0.438)
    a = np.empty((*p.shape[:2], 11), "f4")
    a[..., :3], a[..., 3:6], a[..., 6:9] = p, unit(q / size) @ H.T, V(0, -0.2, 0)
    a[..., 9], a[..., 10] = 4, slot
    m.v.append(a.reshape(-1, 11))
    m.i.append(triangles(*p.shape[:2]) + m.count)
    m.count += p.shape[0] * p.shape[1]


def earrings(m, h, H, spec):
    gem = paint(spec.earrings)
    for d in (-1, 1):
        m.ball(h(d * 0.478, -0.2, 0.05), 0.038, *gem, H, 11, 8)
        m.ball(h(d * 0.486, -0.262, 0.05), (0.024, 0.036, 0.024), *gem, H, 9, 7)


# ---------------------------------------------------------------- hairstyles


def _curtain(m, place, kind, slot, top, bottom, a0, rows, *, wave=0.012, inner=0.13, low=None):
    """A thick fall of hair around the back of the head, open at the face.

    rows maps head height to outer radius. The opening is a0 radians either
    side of the nose at head height and low below the jaw, so the face stays
    clear in three-quarter view while long hair still rests on the shoulders.
    Both cut edges thin out and tuck in toward the skull, and the back is
    fuller than the sides so the profile has depth.
    """
    y = np.linspace(bottom, top, 16)[:, None]
    radius = PchipInterpolator(*zip(*sorted(rows)))(y)
    start = a0 if low is None else low + (a0 - low) * np.clip((y + 0.78) / 0.5, 0, 1)
    s = np.linspace(0, 1, 33)[None]
    a = start + s * (2 * pi - 2 * start)
    edge = np.clip(np.minimum(s, 1 - s) / 0.16, 0, 1) ** 0.6
    back = 0.5 - 0.5 * np.cos(2 * pi * s)  # 0 beside the face, 1 at the nape
    out = radius * (1 + 0.07 * back**2 + 2 * wave * np.sin(5 * a + 4 * y))
    # Tuck the edges in beside the cheeks, more so at head height.
    tuck = np.clip((y + 0.5) / 0.3, 0.35, 1)
    out = out - (1 - edge) * tuck * (out - 0.505)
    thick = inner * (0.12 + 0.88 * edge)
    ends = np.minimum(1, (y[-1] - y) / 0.08 + 0.05) * np.minimum(1, (y - y[0]) / 0.14 + 0.06) ** 0.7
    mid = out - 0.5 * thick
    ro, ri = mid + 0.5 * thick * ends, mid - 0.5 * thick * ends
    rad = np.concatenate((ro, ri[:, ::-1], ro[:, :1]), 1)
    ring = np.concatenate((a, a[:, ::-1], a[:, :1]), 1)
    q = np.stack((rad * np.sin(ring), np.broadcast_to(y, rad.shape), rad * np.cos(ring)), 2)
    # A soft S along the length keeps the fall from reading as a flat board.
    q[:, :, 2] -= 0.05 * np.sin(2.6 * (y - top)) * np.clip((top - y) / 0.5, 0, 1)
    m.add(place(q), kind, slot, uv=q)


def _strand(m, place, kind, slot, points, radii, n=22):
    """A round tapered lock swept through head-space points, capped at both ends."""
    points = np.asarray(points, float)
    s = np.linspace(0, 1, len(points))
    u = np.linspace(0, 1, n)
    line = PchipInterpolator(s, points)
    p, tangent = line(u), unit(line(u, 1))
    r = np.interp(u, s, radii) * np.minimum(1, np.minimum(u, 1 - u) / 0.08 + 0.03) ** 0.5
    side = unit(np.cross(tangent, [1.0, 0.0, 0.0] if abs(tangent[0, 0]) < 0.9 else [0.0, 0.0, 1.0]))
    other = np.cross(tangent, side)
    ang = np.linspace(0, 2 * pi, 13)[None, :, None]
    q = p[:, None] + r[:, None, None] * (side[:, None] * np.cos(ang) + other[:, None] * np.sin(ang))
    world = place(q)
    if np.sum(normals(world) * (world - world.mean(1, keepdims=True))) < 0:
        q, world = q[:, ::-1], world[:, ::-1]
    m.add(world, kind, slot, uv=q)


def _fringe(m, ball, lean=0.0):
    for j in range(5):
        x = (j - 2) * 0.15 + lean
        z = 0.47 * max(0.05, 1 - 0.42 - (x / 0.49) ** 2) ** 0.5
        ball((x, 0.335 - 0.07 * abs(j - 2 + 2 * lean) ** 1.3 * 0.5, z + 0.035), (0.125, 0.105, 0.075), roll(-0.25 * (j - 2)))


def hairstyle(m, t, head, H, B, who, slot, spec, cap, phase):
    """Draw spec.hairstyle. cap() draws the shared swept skull cap."""
    style = spec.hairstyle
    kind = 17 if who == 14 else 6  # under a knit hat, hair is plain hair colour
    sway = 0.5 * sin(3.1 * t + phase)

    def place(q, start=-0.42, stop=-0.95):
        # Hair on the skull turns with the head. Lengths below the jaw hang from
        # the shoulders, so a head turn does not swing them through the torso.
        w = np.clip((start - q[..., 1:2]) / (start - stop), 0, 1)
        return head + q @ H.T + w * (q @ B.T - q @ H.T)

    def ball(p, size, R=np.eye(3), n=17, rows=11):
        m.ball(head + H @ V(*p), size, kind, slot, H @ R, n, rows)

    def tie(p, size=0.075):
        m.ball(head + H @ V(*p), size, *paint(spec.clothes), H, 11, 8)

    if who != 14 and style != "balding":
        cap()
    if style == "short":
        ball((-0.083, 0.325, 0.267), (0.36, 0.15, 0.204), roll(0.23), 25, 13)
    elif style == "bob":
        _curtain(m, place, kind, slot, 0.3, -0.52, 1.36,
                 [(0.3, 0.5), (0.1, 0.57), (-0.2, 0.6), (-0.4, 0.6), (-0.52, 0.5)], inner=0.16)  # fmt: skip
        if who != 14:
            _fringe(m, ball)
    elif style == "long":
        _curtain(m, place, kind, slot, 0.3, -1.12, 1.4,
                 [(0.3, 0.5), (0.1, 0.565), (-0.3, 0.58), (-0.7, 0.56), (-1.0, 0.5), (-1.12, 0.4)],
                 wave=0.014, inner=0.16, low=1.05)  # fmt: skip
        if who != 14:
            ball((0.2, 0.33, 0.3), (0.3, 0.13, 0.17), roll(-0.42), 25, 13)
            ball((-0.27, 0.3, 0.26), (0.2, 0.12, 0.16), roll(0.5), 21, 13)
    elif style == "ponytail":
        if who != 14:
            ball((0.12, 0.34, 0.29), (0.34, 0.13, 0.17), roll(-0.3), 25, 13)
        s = 0.07 * sway
        _strand(m, place, kind, slot,
                [(0, 0.3, -0.46), (0, 0.33, -0.66), (s, 0.12, -0.84), (2 * s, -0.25, -0.86), (3 * s, -0.6, -0.76)],
                [0.07, 0.13, 0.165, 0.14, 0.03])  # fmt: skip
        tie((0, 0.32, -0.57), (0.09, 0.09, 0.05))
    elif style == "bun":
        if who != 14:
            ball((0.12, 0.34, 0.29), (0.34, 0.13, 0.17), roll(-0.3), 25, 13)
        ball((0, 0.5, -0.3), (0.23, 0.2, 0.23), n=21, rows=13)
        tie((0, 0.4, -0.22), (0.15, 0.04, 0.15))
    elif style == "braid":
        if who != 14:
            ball((0.2, 0.33, 0.3), (0.3, 0.13, 0.17), roll(-0.42), 25, 13)
            ball((-0.27, 0.3, 0.26), (0.2, 0.12, 0.16), roll(0.5), 21, 13)
        # Over the character's right shoulder and down the chest.
        path = PchipInterpolator(
            [0, 0.3, 0.55, 0.78, 1],
            [(-0.2, -0.3, -0.44), (-0.45, -0.47, -0.2), (-0.43, -0.7, 0.2), (-0.3, -0.98, 0.37), (-0.27, -1.27, 0.38)],
        )
        for j in range(11):
            u = j / 10
            p = path(u) + V(0.022 * (-1) ** j, 0, 0)
            r = 0.105 - 0.035 * u
            m.ball(place(p, -0.3, -0.6), (r, r * 0.78, r * 0.86), kind, slot, B @ roll(0.5 * (-1) ** j), 13, 9)
        m.ball(place(path(1) + V(0, -0.06, 0), -0.3, -0.6), (0.06, 0.035, 0.06), *paint(spec.clothes), B, 11, 8)
        m.ball(place(path(1) + V(0, -0.13, 0), -0.3, -0.6), (0.05, 0.075, 0.05), kind, slot, B, 11, 8)
    elif style == "curls":
        rings = [(0.34, 0.407, 0.176, 11, 0), (0.0, 0.47, 0.185, 8, 1.15), (-0.3, 0.46, 0.18, 7, 1.3)]
        for y, radius, size, count, a0 in rings:
            for j in range(count):
                a = a0 + (2 * pi - 2 * a0) * (j + (0.5 if a0 else 0)) / count
                ball((radius * sin(a), y + 0.04 * cos(3 * a), 0.82 * radius * cos(a) - (0.04 if a0 else 0)),
                     size * (1 + 0.06 * sin(7 * j + y)), n=19, rows=13)  # fmt: skip
        if who != 14:
            ball((0, 0.44, 0), (0.389, 0.178, 0.354))
    elif style == "pigtails":
        if who != 14:
            _fringe(m, ball)
        for d in (-1, 1):
            s = 0.05 * sway
            _strand(m, place, kind, slot,
                    [(d * 0.47, 0.08, -0.08), (d * 0.62, 0.06, -0.1), (d * 0.76 + s, -0.14, -0.1),
                     (d * 0.76 + 2 * s, -0.42, -0.08), (d * 0.7 + 2 * s, -0.62, -0.06)],
                    [0.06, 0.11, 0.15, 0.125, 0.03])  # fmt: skip
            tie((d * 0.55, 0.07, -0.09), (0.05, 0.085, 0.085))
    elif style == "balding":
        _curtain(m, place, kind, slot, 0.2, -0.3, 1.35,
                 [(0.2, 0.47), (0.05, 0.522), (-0.15, 0.52), (-0.3, 0.46)], wave=0.006, inner=0.09)  # fmt: skip
