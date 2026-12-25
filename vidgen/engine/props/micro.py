from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame, paint
from ..core import V, roll, rot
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
    u = np.linspace(0, np.pi, 22)
    f.turned((0, 0, 0), (0.61 * np.sin(u) * np.sin(u / 2) ** 0.9 + 0.002)[::-1],
             (1.4 * (0.5 + 0.5 * np.cos(u)) ** 0.8)[::-1], color, n=36)
    f.ball((-0.2, 0.52, 0.36), (0.06, 0.13, 0.03), WHITE, rot(-0.5))
    f.ball((-0.13, 0.33, 0.4), 0.03, WHITE)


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
