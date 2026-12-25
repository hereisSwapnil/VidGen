from math import sin

import numpy as np

from .. import characters as actors
from .. import props
from ..asset_geometry import Frame
from ..core import ease
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    beacon,
)


def radiation_beam(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Travelling pulse on parallel rays."""
    f = Frame(m, o, yaw, scale)
    for i in range(5):
        y = 0.29 + i * 0.29
        f.line((-1.61, y, 0), (1.61, y, 0), 0.017, color, glow=True)
        beacon(f, (-1.6 + 3.2 * ((t + i * 0.12) % 1), y, 0), 0.083, color)


def heat_wave(m, t, o, *, yaw=0, scale=1, color=RED):
    """Micro · Rising ripples suggesting hot air."""
    f = Frame(m, o, yaw, scale)
    for x in (-0.76, 0, 0.76):
        f.path(
            [(x + 0.14 * sin(6 * y - 6 * t), y, 0) for y in np.linspace(0, 2.31, 31)],
            0.039,
            color,
        )


def dehydration(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Water bear contracts as droplets leave."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 2, t)
    f.moving(actors.tardigrade, t, (0, 0, 0), curl=u, color=color)
    for d in (-1, 1):
        f.place(props.water_droplet, (d * (0.71 + u), 0.8 + u, 0), 0.39 - 0.35 * u)


def regeneration(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Micro · Expanding cell with a luminous perimeter."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 2, t)
    f.moving(actors.cell_mascot, t, (0, 1 - u, 0), 0.35 + 0.65 * u, color=color)
    f.ring((0, 1, 0), 0.64 + 0.45 * u, 0.036, GOLD, glow=True)


def scale_comparison(m, o, *, yaw=0, scale=1, color=BLUE, ratio=3):
    """Micro · Relative size of two spheres. Ratio is illustrative."""
    f = Frame(m, o, yaw, scale)
    if ratio <= 0:
        raise ValueError("Expected positive ratio")
    f.ball((-0.49, 0.32, 0), 0.32, color)
    f.ball((0.32 * ratio, 0.32 * ratio, 0), 0.32 * ratio, GOLD)
    f.box((0.32 * ratio - 0.49, -0.03, 0), (0.98 + 0.64 * ratio, 0.06, 0.38), INK)


def microscope_zoom(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Specimen grows inside a circular field."""
    f = Frame(m, o, yaw, scale)
    f.ring((0, 1.7, 0), 1.62, 0.074, INK)
    f.moving(
        actors.bacteria, t, (-0.24, 1.27, 0), 0.16 + 0.62 * ease(0, 2, t), color=color
    )
