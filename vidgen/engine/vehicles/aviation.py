from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
from ..core import roll, rot, tilt
from .road import _bus
from ..details import (
    BLUE,
    GLASS,
    GOLD,
    INK,
    RED,
    STEEL,
    WHITE,
    panel,
    wheel,
)


def _jet(f, c):
    f.ball((0, 0.6, 0), (0.56, 0.56, 0.91), c)
    f.ball((0, 0.6, 0.68), (0.46, 0.46, 0.088), INK)
    f.ring((0, 0.6, 0.72), 0.48, 0.054, STEEL)
    for a in np.arange(12) * pi / 6:
        f.line(
            (0.08 * sin(a), 0.6 + 0.08 * cos(a), 0.79),
            (0.41 * sin(a + 0.3), 0.6 + 0.41 * cos(a + 0.3), 0.78),
            0.032,
            STEEL,
        )
    f.ball((0, 0.6, 0.86), 0.119, WHITE)
    f.ring((0, 0.6, 0.72), 0.423, 0.018, GOLD)
    f.turned((0, 0.6, -0.62), [0.42, 0.36, 0.2, 0.001], [0, 0.22, 0.52, 0.6], STEEL,
             tilt(-pi / 2), finish="metal")


def jet_engine(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Turbofan nacelle with intake blades facing forward."""
    f = Frame(m, o, yaw, scale)
    _jet(f, color)


def passenger_airplane(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Twin-engine airliner facing +Z. Origin beneath the engines."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 1.25, 0), (0.91, 0.94, 5.63), WHITE)
    f.ball((0, 1.02, 0), (0.895, 0.77, 5.48), color)
    f.ball((0, 1.49, 4.99), (0.454, 0.247, 0.484), STEEL)
    f.ball((0, 1.49, 5.03), (0.413, 0.225, 0.47), INK)
    for d in (-1, 1):
        for j in range(-7, 8):
            z = 0.48 * j
            f.ball(
                (d * 0.886 * np.sqrt(1 - (z / 5.63) ** 2), 1.54, z),
                (0.054, 0.095, 0.125),
                INK,
            )
        f.box((d * 2.79, 1.15, -0.54), (4.88, 0.14, 1.25), STEEL, rot(d * 0.34))
        f.box((d * 5.04, 1.33, -1.35), (0.09, 0.58, 1.16), color, roll(-d * 0.29))
        f.box((d * 1.16, 1.54, -4.46), (2.11, 0.117, 0.72), color, rot(d * 0.36))
        for j in range(3):
            x = 1.46 + j * 1.04
            f.box(
                (d * x, 1.224, -0.61 - 0.354 * (x - 1.46)),
                (0.96, 0.018, 0.29),
                WHITE,
                rot(d * 0.34),
            )
        f.ball((d * 5.08, 1.62, -1.32), 0.085, RED if d < 0 else "#21cc92")
        f.line((d * 0.13, 1.33, 5.45), (d * 0.07, 1.63, 5.36), 0.024, WHITE)
        f.place(jet_engine, (d * 2.12, 0, 0.15), 0.93, color=color)
    f.box((0, 2.13, -4.4), (0.17, 2.28, 1.13), color, tilt(-0.38))
    return {"nose": f.point((0, 1.25, 5.63)), "tail": f.point((0, 1.25, -5.63))}


def airplane_side_profile(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Airliner rotated into profile for a front-facing camera."""
    f = Frame(m, o, yaw, scale)
    return f.place(passenger_airplane, (0, 0, 0), yaw=pi / 2, color=color)


def airplane_top_view(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Plan view. Place the camera above the wing center looking down."""
    f = Frame(m, o, yaw, scale)
    return f.place(passenger_airplane, (0, 0, 0), color=color)


def airplane_cross_section(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Open fuselage slice with cabin deck and baggage hold."""
    f = Frame(m, o, yaw, scale)
    for z in (-0.82, 0.82):
        f.ring((0, 3.49, z), 3.4, 0.095, WHITE, 56)
    for a in np.linspace(0, 2 * pi, 24, endpoint=False):
        x, y = 3.4 * sin(a), 3.49 + 3.4 * cos(a)
        f.line((x, y, -0.82), (x, y, 0.82), 0.049, STEEL)
    f.box((0, 2.21, 0), (6.35, 0.14, 1.65), STEEL)
    for x in (-2.04, -0.84, 0.84, 2.04):
        f.place(props.airplane_seat, (x, 2.28, 0), 0.8, color=color)
        f.place(props.suitcase, (x * 0.64, 0.72, 0), 0.55)


def airplane_cockpit(m, o, *, yaw=0, scale=1, color=INK):
    """Aviation · Flight deck instrument console with twin yokes."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 1, 0), (4.6, 2, 1), color, radius=0.14)
    f.rbox((0, 2.03, 0.14), (4.74, 0.12, 1.4), "#2c4160", radius=0.06)
    for x in (-1.53, -0.51, 0.51, 1.53):
        panel(f, x, 1.51, 0.52, 0.91, 0.68, BLUE)
    for i in range(8):
        x = (i - 3.5) * 0.5
        f.torus((x, 0.86, 0.5), 0.15, 0.03, STEEL, finish="metal")
        f.ball((x, 0.86, 0.49), (0.14, 0.14, 0.03), WHITE)
        a = 0.7 * i
        f.line((x, 0.86, 0.53), (x + 0.1 * sin(a), 0.86 + 0.1 * cos(a), 0.53), 0.012, RED)
    f.rbox((0, 0.45, 0.9), (0.7, 0.9, 0.9), color, radius=0.12)
    for i, x in enumerate((-0.2, -0.07, 0.07, 0.2)):
        f.capsule((x, 0.9, 0.95), (x, 1.18, 0.82 + 0.06 * i), 0.025, STEEL, finish="metal")
        f.ball((x, 1.2, 0.81 + 0.06 * i), 0.055, WHITE if i % 2 else RED)
    for x in (-1.1, 1.1):
        f.capsule((x, 1, 0.5), (x, 1, 0.98), 0.066, STEEL, finish="metal")
        f.tube(
            [(x - 0.3, 1.26, 1), (x - 0.28, 1.02, 1), (x, 0.98, 1), (x + 0.28, 1.02, 1),
             (x + 0.3, 1.26, 1)],
            0.052,
            INK,
        )
    return f.anchors(pilot=(-1.1, 0, 1.9), copilot=(1.1, 0, 1.9),
                     left_yoke=(-1.1, 1.1, 1.0), right_yoke=(1.1, 1.1, 1.0))


def helicopter(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Aviation · Rotorcraft with time-driven blades and twin skids."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 1.21, 0), (1, 0.92, 1.63), color)
    f.ball((0, 1.33, 0.74), (0.9, 0.72, 0.98), GLASS)
    f.capsule((0, 1.15, 0.6), (0, 1.75, 1.55), 0.03, color)
    f.capsule((0, 1.3, -1.0), (0, 1.66, -4.0), 0.3, color, r2=0.1)
    f.slab([(0, 1.6, -3.5), (0, 2.5, -4.25), (0, 2.5, -4.0), (0, 1.75, -3.0)], 0.08, color)
    f.rbox((0, 1.62, -3.3), (1.3, 0.06, 0.42), color, radius=0.03)
    f.rbox((0, 1.95, -0.25), (0.8, 0.4, 1.3), color, radius=0.2)
    f.drum((0, 2.3, 0), 0.09, 0.5, STEEL, axis=(0, 1, 0), finish="metal")
    f.ball((0, 2.56, 0), (0.2, 0.09, 0.2), INK)
    for a in (0, pi / 2):
        f.rbox((0, 2.54, 0), (6.6, 0.05, 0.22), INK, rot(17 * t + a), radius=0.025)
        f.rbox((0.21, 1.66, -4), (0.07, 1.21, 0.13), RED, tilt(24 * t + a), radius=0.03)
    f.drum((0.16, 1.66, -4), 0.07, 0.2, STEEL, finish="metal")
    for d in (-1, 1):
        f.tube(
            [(d * 0.71, 0.3, 1.62), (d * 0.71, 0.09, 1.3), (d * 0.71, 0.07, 0),
             (d * 0.71, 0.07, -1.43)],
            0.065,
            INK,
            axis=(1, 0, 0),
        )
        for z in (-0.65, 0.65):
            f.capsule((d * 0.71, 0.07, z), (d * 0.46, 0.77, z), 0.05, STEEL, finish="metal")
        f.box((d * 0.93, 1.1, -0.2), (0.012, 0.7, 0.025), INK)
        f.ball((d * 0.66, 1.62, -3.3), 0.05, RED if d < 0 else "#21cc92")
    f.ball((0, 0.5, 1.3), (0.14, 0.1, 0.1), WHITE)
    return f.anchors(pilot=(0, 1.0, 0.6), door=(1.6, 0, 0), rotor=(0, 2.56, 0),
                     hook=(0, 0.3, 0))


def airport_shuttle_bus(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Apron bus with glazed sides and front destination board."""
    f = Frame(m, o, yaw, scale)
    h = _bus(f, color, 5.6, False)
    f.place(props.airport_sign, (0, 2.87, h + 0.03), 0.42)
    return f.anchors(door=(2.1, 0, 0.3 * 5.6 - 1.55), roof=(0, 3.3, 0))
