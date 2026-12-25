from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame, paint
from ..core import V, roll, rot
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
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
    u = np.linspace(0, 1, 12)
    radius = 1.8 - 1.28 * u**0.62
    f.turned((0, 0, 0), np.concatenate(([0.001], radius, [0.44, 0.3, 0.001])),
             np.concatenate(([0], 1.88 * u, [1.86, 1.72, 1.7])), color, n=40)
    f.torus((0, 1.88, 0), 0.5, 0.06, color, axis=(0, 1, 0))
    f.ball((0, 1.76, 0), (0.42, 0.06, 0.42), RED, finish="glow")
    f.ball((0, 1.79, 0), (0.24, 0.05, 0.24), GOLD, finish="glow")
    for i in range(5):
        a = i * 1.26
        steps = np.linspace(0, 0.62 + 0.1 * (i % 3), 6)
        wobble = a + 0.12 * np.sin(5 * steps + i)
        r = 1.8 - 1.28 * (1 - steps) ** 0.62 + 0.02
        f.tube(
            [(r[j] * sin(wobble[j]), 1.88 * (1 - steps[j]) + 0.01, r[j] * cos(wobble[j]))
             for j in range(6)],
            [0.07, 0.06, 0.055, 0.05, 0.04, 0.02],
            GOLD if i % 2 else "#ff7a1f",
            axis=(0, 1, 0),
            samples=14,
            finish="glow",
        )
    for i in range(7):
        a = i * 0.9 + 0.3
        f.ball((1.72 * sin(a), 0.1, 1.72 * cos(a)), (0.2, 0.13, 0.17), "#5b3a2a", rot(a))
    return {"crater": f.point((0, 1.9, 0))}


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
        foot = (0.74 * sin(i * 2.1), 0.04, 0.74 * cos(i * 2.1))
        f.capsule(foot, (0, 1.36, 0), 0.04, STEEL, r2=0.055, finish="metal")
        f.ball(foot, (0.07, 0.04, 0.07), INK)
    f.drum((0, 1.42, 0), 0.13, 0.2, INK, axis=(0, 1, 0), n=18)
    axis = V(0, 0.75, 1.67)
    axis = axis / np.linalg.norm(axis)
    mid = V(0, 1.6, 0.1)
    f.drum(mid, 0.2, 1.75, color, axis=axis, bevel=0.1)
    f.drum(mid + axis * 0.93, 0.235, 0.34, color, axis=axis, bevel=0.08)
    f.drum(mid + axis * 1.1, 0.2, 0.02, SKY, axis=axis, bevel=0.02)
    for k in (-0.5, 0.45):
        f.drum(mid + axis * k, 0.212, 0.07, STEEL, axis=axis, finish="metal", bevel=0.05)
    f.drum(mid - axis * 0.97, 0.1, 0.3, INK, axis=axis)
    f.drum(mid - axis * 1.14, 0.075, 0.1, STEEL, axis=axis, finish="metal")
    side = V(0.26, 0.1, 0)
    f.drum(mid + side + axis * 0.1, 0.05, 0.6, INK, axis=axis)
    f.capsule(mid + V(0.14, 0.02, 0), mid + side, 0.025, STEEL)
    return {"eyepiece": f.point(mid - axis * 1.2), "lens": f.point(mid + axis * 1.11)}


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
