from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame, paint
from ..core import V, roll
from ..details import (
    GOLD,
    GREEN,
    SKY,
    WHITE,
)


def petri_dish(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Shallow culture dish with illustrative colonies."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0, 0), 1.2, 0.17, color)
    for i in range(14):
        f.ball(
            (0.85 * cos(i * 2.4), 0.17, 0.82 * sin(i * 0.63)),
            (0.11, 0.045, 0.11),
            GOLD if i % 2 else GREEN,
        )


def water_droplet(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Tapered droplet with reflective highlight."""
    f = Frame(m, o, yaw, scale)
    m.shape(
        f.point((0, 0, 0)),
        np.array([0.01, 0.34, 0.47, 0.43, 0.19, 0.01]) * scale,
        np.array([0, 0.12, 0.4, 0.65, 1, 1.4]) * scale,
        *paint(color),
        f.axes,
        36,
    )
    f.ball((-0.21, 0.59, 0.38), (0.066, 0.134, 0.033), WHITE)


def ice_crystal(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Six arms with branching crystalline tips."""
    f = Frame(m, o, yaw, scale)
    for i in range(6):
        a = i * pi / 3
        p = V(0, 1, 0)
        f.line(p, p + roll(a) @ V(0, 0.96, 0), 0.043, color)
        for d in (-1, 1):
            f.line(
                p + roll(a) @ V(0, 0.51, 0),
                p + roll(a) @ V(d * 0.26, 0.73, 0),
                0.028,
                color,
            )
