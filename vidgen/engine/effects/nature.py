from math import cos, sin

import numpy as np

from .. import environments as env
from .. import props
from ..asset_geometry import Frame, paint
from ..core import V, ease
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    WOOD,
    beacon,
    cloud,
)


def ocean_waves(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Moving wave crests crossing local Z."""
    f = Frame(m, o, yaw, scale)
    for i in range(8):
        z = i * 0.62 - 2.2
        f.path(
            [
                (x, 0.39 + 0.27 * sin(z * 2 - t * 3 + x * 0.57), z)
                for x in np.linspace(-3, 3, 22)
            ],
            0.17,
            color if i % 3 else SKY,
        )


def tides(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Shoreline advancing up a sand bank."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.14, -0.77), (3.4, 0.51, 1.86), GOLD)
    f.box((0, 0.09 + 0.17 * sin(2 * t), 0.63), (7, 0.4, 3.24), color)


def island_movement(m, t, o, *, yaw=0, scale=1, color=GREEN, distance=2):
    """Nature · Shift the island against a fixed buoy. Returns its center."""
    f = Frame(m, o, yaw, scale)
    x = distance * (ease(0, 3, t) - 0.5)
    f.place(env.island, (x, 0, 0), 0.69, color=color)
    f.place(props.survey_marker, (0, 0, 2.03), 0.49)
    return {"center": f.point((x, 0, 0))}


def tectonic_plate_movement(m, t, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Converging crust sections with relative vertical motion."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 2, t)
    for d in (-1, 1):
        f.place(
            props.rock_layer_slice, (d * (1.9 - 0.57 * u), d * 0.28 * u, 0), color=color
        )


def earthquake_vibration(m, t, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Shaking block. Use returned anchor for surface props."""
    f = Frame(m, o, yaw, scale)
    p = (0.137 * sin(31 * t), 0.067 * sin(47 * t), 0)
    f.place(props.rock_layer_slice, p, color=color)
    return {"surface": f.point((p[0], p[1] + 1.68, 0))}


def rock_fracture(m, t, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Fragments part from an impact center."""
    f = Frame(m, o, yaw, scale)
    for i in range(7):
        a = i * 2.4
        u = 0.16 + ease(0, 1, t)
        f.place(
            props.rock_sample,
            (cos(a) * u, 0.93 + sin(a) * u, 0.22 * cos(i)),
            0.41,
            color=color,
        )


def lava_flow(m, t, o, *, yaw=0, scale=1, color=RED):
    """Nature · Irregular lava front travelling downhill."""
    f = Frame(m, o, yaw, scale)
    f.place(props.volcano_model, (0, 0, 0))
    for i in range(16):
        u = (t * 0.55 + i / 16) % 1
        beacon(
            f,
            (0.11 * sin(13 * u), 1.88 - 1.81 * u, 0.53 + 1.25 * u),
            0.091,
            color if i % 2 else GOLD,
        )


def smoke_plume(m, t, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Volcanic cloud expanding above a vent."""
    f = Frame(m, o, yaw, scale)
    for i in range(8):
        u = (t * 0.23 + i / 8) % 1
        cloud(f, 0.69 * u + 0.17 * sin(9 * u), 3 * u, 0, 0.21 + 0.71 * u, color)


def ash_cloud(m, t, o, *, yaw=0, scale=1, color=INK):
    """Nature · Drifting ash with falling flecks."""
    f = Frame(m, o, yaw, scale)
    cloud(f, 0.56 * sin(t), 2, 0, 1.67, color)
    for i in range(31):
        f.ball(
            (1.48 * sin(i * 4), 1.84 * ((i * 0.39 - t * 0.41) % 1), cos(i)),
            0.028,
            STEEL,
        )


def erosion(m, t, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Exposed rock and shrinking topsoil."""
    f = Frame(m, o, yaw, scale)
    h = 1.2 - 0.94 * ease(0, 3, t)
    f.box((0, 0.51, 0), (3.46, 1.02, 1.46), STEEL)
    f.box((0, 1.02 + h / 2, 0), (3.46, h, 1.46), color)
    for i in range(9):
        f.ball(
            (1.73 + 0.46 * sin(i) ** 2, 1.36 * ((i * 0.23 - t) % 1), 0.56 * cos(i)),
            0.074,
            color,
        )


def rainfall(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Nature · Looping diagonal raindrops in a local volume."""
    f = Frame(m, o, yaw, scale)
    for i in range(67):
        y = 3.3 * ((i * 0.61 - t * 1.67) % 1)
        x = 2 * sin(i * 3) + 0.16 * y
        f.line((x, y, cos(i)), (x + 0.039, y + 0.24, cos(i)), 0.013, color)


def storm(m, t, o, *, yaw=0, scale=1, color=INK):
    """Nature · Rain cloud and flashing fork of lightning."""
    f = Frame(m, o, yaw, scale)
    cloud(f, 0, 3.54, 0, 2.41, color)
    f.moving(rainfall, t, (0, 0, 0))
    if sin(13 * t) < -0.1:
        f.path(
            [(0.42, 3.4, 1), (-0.31, 2.12, 1), (0.38, 2.12, 1), (-0.28, 0.82, 1)],
            0.068,
            GOLD,
            glow=True,
        )


def fog(m, t, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Layered low haze using dithered transparency."""
    f = Frame(m, o, yaw, scale)
    for i in range(10):
        m.ball(
            f.point((2 * sin(i + t * 0.35), 0.39 + 0.2 * sin(i), cos(i))),
            V(1.43, 0.34, 0.82) * scale,
            19,
            paint(color)[1],
            f.axes,
        )
