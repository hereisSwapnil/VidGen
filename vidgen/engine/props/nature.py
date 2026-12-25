from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame, paint
from ..core import V, roll
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    STEEL,
    WHITE,
    WOOD,
)


def compass(m, o, *, yaw=0, scale=1, color=RED, heading=0):
    """Nature · Upright compass dial. Heading is in radians."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.72, 0), (0.7, 0.7, 0.11), WHITE)
    f.ring((0, 0.72, 0), 0.67, 0.057, INK)
    for i in range(16):
        a = i * pi / 8
        f.box(
            (0.56 * sin(a), 0.72 + 0.56 * cos(a), 0.091),
            (0.026, 0.099, 0.02),
            INK,
            roll(-a),
        )
    for d in (-1, 1):
        f.line(
            (0, 0.72, 0.13),
            (0.48 * d * sin(heading), 0.72 + 0.48 * d * cos(heading), 0.13),
            0.062,
            color if d == 1 else INK,
        )
    f.ball((0, 0.72, 0.13), 0.088, GOLD)


def geological_map(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Schematic geological zones and a marked fault."""
    f = Frame(m, o, yaw, scale)
    f.place(props.map_board, (0, 0, 0), 1.5, color=color)
    for j in range(3):
        f.path(
            [
                (x, 0.66 + 0.19 * j + 0.22 * sin(4 * x), 0.14)
                for x in np.linspace(-1, 1, 20)
            ],
            0.023,
            GOLD,
        )
    f.line((-0.8, 0.31, 0.17), (0.88, 1.44, 0.17), 0.031, RED)


def rock_sample(m, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Irregular mineral sample with contrasting inclusions."""
    f = Frame(m, o, yaw, scale)
    m.ball(
        f.point((0, 0.44, 0)),
        V(0.81, 0.51, 0.64) * scale,
        *paint(color),
        f.axes,
        n=7,
        m=5,
    )
    for i in range(6):
        f.ball(
            (0.47 * cos(i), 0.51 + 0.24 * sin(i), 0.46),
            (0.159, 0.113, 0.069),
            WOOD if i % 2 else WHITE,
        )


def rock_layer_slice(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Stratified sample block with exposed bands."""
    f = Frame(m, o, yaw, scale)
    for i, c in enumerate((INK, color, STEEL, GOLD, color, GREEN)):
        f.box((0, 0.14 + i * 0.28, 0), (2.66, 0.28, 1.25), c)


def fault_line_model(m, o, *, yaw=0, scale=1, color=WOOD, slip=0.44):
    """Nature · Two displaced blocks with an adjustable vertical slip."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.place(rock_layer_slice, (d * 1.36, (d + 1) * slip / 2, 0), color=color)


def volcano_model(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Truncated cone with lava-filled crater."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0, 0), 1.8, 1.88, color, top=0.52)
    f.cylinder((0, 1.87, 0), 0.48, 0.026, RED)
    for i in range(5):
        a = i * 1.26
        f.line(
            (0.51 * sin(a), 1.89, 0.51 * cos(a)),
            (1.32 * sin(a), 0.73, 1.32 * cos(a)),
            0.04,
            GOLD,
            glow=True,
        )


def seismograph(m, o, *, yaw=0, scale=1, color=RED):
    """Nature · Needle suspended above a trace strip."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.11, 0), (2.8, 0.22, 1.34), INK)
    f.box((0, 0.24, 0), (2.55, 0.04, 1.13), WHITE)
    f.path(
        [
            (x, 0.28, 0.39 * sin(28 * x) * np.exp(-3 * x * x))
            for x in np.linspace(-1.2, 1.2, 101)
        ],
        0.018,
        color,
    )
    f.path([(-1.32, 0.16, 0), (-1.32, 1.21, 0), (0, 1.2, 0), (0, 0.3, 0)], 0.046, STEEL)


def survey_marker(m, o, *, yaw=0, scale=1, color=RED):
    """Nature · Striped survey stake. The base marks the measured point."""
    f = Frame(m, o, yaw, scale)
    for i in range(8):
        f.cylinder((0, i * 0.26, 0), 0.056, 0.26, color if i % 2 else WHITE)
    f.box((0.31, 1.84, 0), (0.61, 0.39, 0.05), color)


def telescope(m, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Tripod-mounted observing tube."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        f.line(
            (0.74 * sin(i * 2.1), 0, 0.74 * cos(i * 2.1)), (0, 1.43, 0), 0.051, STEEL
        )
    f.line((0, 1.16, -0.72), (0, 1.91, 0.95), 0.228, color)
    f.ball((0, 1.91, 0.95), (0.228, 0.22, 0.09), INK)


def weather_instrument(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Spinning anemometer on a tripod mast."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0, 0), 0.54, 0.13, INK)
    f.line((0, 0, 0), (0, 2.5, 0), 0.054, STEEL)
    for i in range(3):
        a = t * 4 + 2 * pi * i / 3
        p = (0.64 * sin(a), 2.5, 0.64 * cos(a))
        f.line((0, 2.5, 0), p, 0.035, INK)
        f.ball(p, 0.15, color)
