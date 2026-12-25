"""Santa's accessories follow the standard head, torso and limb transforms."""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import paint
from ..core import V, align, roll, unit


def santa_costume(m, spec, h, H, body, B):
    fur, beard = paint(spec.clothes), paint(spec.hair)
    m.ball(h(0, -0.045, -0.164), (0.526, 0.493, 0.392), *beard, H, n=25, m=16)
    # A bent stocking cap with a fluffy brim and a hanging pompom.
    # Keep the first ring level with the brim as the tip folds over.
    rings = []
    a = np.linspace(0, 2 * pi, 33)
    circle = np.stack([np.sin(a), np.zeros_like(a), np.cos(a)], axis=1)
    for x, y, z, r, angle in [
        (0, 0.238, 0, 0.49, 0),
        (0, 0.36, 0, 0.473, 0),
        (0.026, 0.485, -0.01, 0.409, 0.16),
        (0.096, 0.584, -0.025, 0.32, 0.42),
        (0.206, 0.642, -0.05, 0.236, 0.85),
        (0.34, 0.666, -0.07, 0.178, 1.47),
        (0.478, 0.634, -0.09, 0.14, 2.06),
        (0.572, 0.549, -0.09, 0.112, 2.52),
        (0.636, 0.419, -0.09, 0.074, 2.89),
        (0.65, 0.32, -0.09, 0.028, pi),
    ]:
        rings.append(h(x, y, z) + r * circle @ (H @ roll(-angle)).T)
    m.add(np.array(rings), *paint(spec.hat))
    m.ball(h(0, 0.24, 0), (0.527, 0.102, 0.516), *fur, H, n=26)
    m.ball(h(0.65, 0.32, -0.09), 0.164, *fur)
    for j in range(20):
        a = 2 * pi * j / 20
        m.ball(
            h(0.463 * sin(a), 0.235 + 0.025 * sin(a), 0.44 * cos(a)),
            (0.115, 0.106, 0.115),
            *fur,
            n=10,
            m=7,
        )
    # Leave the mouth and upper cheeks visible for expression and lighting cues.
    for d in (-1, 1):
        m.ball(h(0.43 * d, -0.19, 0.035), (0.132, 0.28, 0.21), *beard, H @ roll(-d * 0.27))
        m.ball(h(0.285 * d, -0.39, 0.236), (0.203, 0.235, 0.188), *beard, H)
        m.ball(h(0.128 * d, -0.143, 0.461), (0.16, 0.05, 0.07), *beard, H @ roll(-d * 0.16))
        m.ball(h(0.14 * d, -0.49, 0.31), (0.163, 0.244, 0.156), *beard, H)
    m.ball(h(0, -0.56, 0.329), (0.171, 0.238, 0.159), *beard, H)
    m.ball(h(0, -0.102, 0.49), (0.081, 0.061, 0.072), *paint(spec.cheek), H)
    m.box(body(0, 0.43, 0.457), (0.303, 0.213, 0.055), 48, R=B)
    m.box(body(0, 0.43, 0.489), (0.198, 0.122, 0.02), *paint("#271828"), B)
    m.ball(body(0, 0.619, 0.438), 0.04, 48)


def santa_limb(m, spec, start, joint, end, axes, side, boot=False):
    suit, leather = paint(spec.body), paint("#291d34")
    radius = 0.15 if boot else 0.126
    m.ball(start, radius, *suit)
    m.rod(start, joint, radius, *suit)
    m.ball(joint, radius, *suit)
    direction = unit(joint - end)
    cuff = end + direction * (0.39 if boot else 0.155)
    m.rod(joint, cuff, radius, *suit)
    m.ball(cuff, (radius + 0.025, 0.081, radius + 0.025), *paint(spec.clothes), align(direction))
    if boot:
        m.rod(cuff, end + direction * 0.085, 0.13, *leather)
        m.ball(end + axes @ V(0.038 * side, 0.078, 0.087), (0.144, 0.119, 0.229), *leather, axes)
    else:
        m.ball(end, 0.133, *leather)
        m.ball(end + axes @ V(-0.105 * side, 0.032, 0.06), 0.065, *leather)
