from math import cos, pi, sin

import numpy as np

from .. import characters as actors
from .. import props
from ..asset_geometry import Frame
from ..core import ease
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    RED,
    SKY,
    beacon,
    trail,
)


def heartbeat_pulse(m, t, o, *, yaw=0, scale=1, color=RED):
    """Medical · Two quick pulse peaks drive the heart scale."""
    f = Frame(m, o, yaw, scale)
    u = t % 1
    s = (
        1
        + 0.15 * np.exp(-(((u - 0.16) / 0.066) ** 2))
        + 0.09 * np.exp(-(((u - 0.4) / 0.09) ** 2))
    )
    f.place(props.heart_model, (0, 0, 0), s, color=color)
    f.ring((0, 0.8, 0), 0.8 + 0.46 * u, 0.021, color)


def blood_flow(m, t, o, *, yaw=0, scale=1, color=RED):
    """Medical · Cells in an open stream moving toward +X."""
    f = Frame(m, o, yaw, scale)
    for i in range(12):
        f.ball(
            (
                ((i * 0.43 + t * 1.4) % 5) - 2.5,
                0.64 + 0.34 * sin(i * 4 + t),
                0.22 * cos(i),
            ),
            (0.24, 0.18, 0.1),
            color,
        )


def nerve_impulse(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Pulse along a single axon."""
    f = Frame(m, o, yaw, scale)
    f.place(props.nerve_cell, (0, 0, 0))
    beacon(f, (-1 + 3 * (t % 1), 0.9, 0.21), 0.139, color)


def brain_signal(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Signal crossing the two lobes."""
    f = Frame(m, o, yaw, scale)
    f.place(props.brain_model, (0, 0, 0))
    trail(
        f,
        [
            (-0.8, 0.77, 0.64),
            (-0.4, 1.28, 0.7),
            (0, 0.87, 0.9),
            (0.45, 1.17, 0.72),
            (0.8, 0.84, 0.6),
        ],
        t,
        color,
    )


def hormone_release(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Messenger particles radiate from a source."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 1.33, 0), 0.43, GREEN)
    for i in range(12):
        a = i * pi / 6
        r = 0.44 + 0.79 * ((t + i * 0.21) % 1)
        f.ball((r * sin(a), 1.33 + r * cos(a), 0), 0.078, color)


def cell_division(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Two daughter cells separate over two seconds."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 2, t)
    for d in (-1, 1):
        f.ball((d * (0.03 + u), 0.87, 0), 0.84 - 0.22 * u, color)
        f.ball((d * (0.03 + u), 0.87, 0.67 - 0.17 * u), 0.22, BLUE)


def germ_spread(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Expanding cluster of bacteria."""
    f = Frame(m, o, yaw, scale)
    for i in range(6):
        f.moving(
            actors.bacteria,
            t + i,
            (cos(i * 1.047) * (0.4 + t % 1), 1.5 + sin(i * 1.047) * (0.4 + t % 1), 0),
            0.26,
            color=color,
        )


def immune_response(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Surrounding cells approach a spiked particle."""
    f = Frame(m, o, yaw, scale)
    f.moving(actors.virus, t, (0, 0.96, 0), 0.63)
    for i in range(6):
        r = 1.24 - 0.47 * ease(0, 1, t)
        f.ball((r * sin(i * pi / 3), 1.56 + r * cos(i * pi / 3), 0), 0.24, color)


def x_ray_cutaway(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Illustrative rib scan with moving sweep."""
    f = Frame(m, o, yaw, scale)
    f.place(props.x_ray_screen, (0, 0, 0))
    f.box((0, 2.25 * (t % 1), 0.23), (2, 0.057, 0.03), color)


def transparent_body_cutaway(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Dithered schematic body with beating heart."""
    f = Frame(m, o, yaw, scale)
    start = len(m.v)
    f.place(props.human_body_mannequin, (0, 0, 0), color=color)
    for row in m.v[start:]:
        row[:, 9] = 19
    f.place(props.lungs_model, (0, 1.88, 0), 0.51)
    f.place(props.heart_model, (0.1, 2, 0.15), 0.34 + 0.025 * sin(8 * t))


def medical_scan_overlay(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Moving scan line between four registration marks."""
    f = Frame(m, o, yaw, scale)
    for x in (-1, 1):
        for d in (-1, 1):
            f.path(
                [
                    (0.71 * x, 1.4 + 1.3 * d, 0),
                    (x, 1.4 + 1.3 * d, 0),
                    (x, 1.4 + 1.01 * d, 0),
                ],
                0.035,
                color,
            )
    f.line(
        (-1, 1.4 + 1.2 * sin(t * 3), 0),
        (1, 1.4 + 1.2 * sin(t * 3), 0),
        0.024,
        color,
        glow=True,
    )
