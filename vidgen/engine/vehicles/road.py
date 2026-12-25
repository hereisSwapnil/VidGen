"""Everyday road vehicles. Origins sit on the ground under the middle, facing +Z."""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame
from ..core import tilt
from ..details import GLASS, GOLD, GREEN, INK, RED, STEEL, WHITE, wheel

LAMP = "#fff3c4"
AMBER = "#ff9d2e"
TAIL = "#d92d2d"
SEAT = "#3a4257"


def _lamp(f, p, size, color, lit):
    f.ball(p, size, color, finish="glow" if lit else "paint")


def _arch(f, x, y, z, r, color):
    """Fender flare over a wheel on the local X axis."""
    f.torus((x, y, z), r, 0.085, color, axis=(1, 0, 0), start=0.5, fraction=0.5,
            segments=20)


def _plate(f, z, y=0.56):
    f.box((0, y, z), (0.62, 0.17, 0.03), WHITE)
    f.box((0, y, z + 0.016 * np.sign(z)), (0.4, 0.05, 0.004), INK)


def car(m, o, *, yaw=0, scale=1, color=RED, roof=True, spin=0, lights=False,
        sign=None):
    """Road · Compact car facing +Z. roof=False opens the cabin, sign adds a taxi light."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.86, 0), (2.5, 0.84, 5.5), color, radius=0.3)
    f.rbox((0, 0.42, 0), (2.3, 0.3, 5.1), INK, radius=0.1)
    for z, s in ((2.72, 1), (-2.72, -1)):
        f.rbox((0, 0.52, z), (2.42, 0.26, 0.24), STEEL, radius=0.11, finish="metal")
        _plate(f, z + s * 0.125)
    f.rbox((0, 0.9, 2.745), (1.0, 0.2, 0.06), INK, radius=0.03)
    for i in range(4):
        f.box((0, 0.84 + 0.04 * i, 2.78), (0.9, 0.012, 0.01), STEEL)
    for d in (-1, 1):
        _lamp(f, (d * 0.86, 0.95, 2.71), (0.27, 0.17, 0.09), LAMP, lights)
        f.ball((d * 1.13, 0.72, 2.6), (0.09, 0.07, 0.1), AMBER)
        f.rbox((d * 0.84, 0.98, -2.735), (0.56, 0.17, 0.07), TAIL, radius=0.035,
               finish="glow" if lights else "paint")
        for z in (-1.7, 1.7):
            wheel(f, d * 1.17, 0.5, z, 0.5, spin=spin)
            _arch(f, d * 1.2, 0.5, z, 0.63, color)
        # Door seams, sill and handles read in profile and three-quarter views.
        for z in (-1.12, 0.88):
            f.box((d * 1.253, 0.9, z), (0.012, 0.62, 0.025), INK)
        f.box((d * 1.253, 0.6, -0.12), (0.012, 0.025, 2.0), INK)
        f.rbox((d * 1.262, 1.13, 0.52), (0.035, 0.055, 0.24), STEEL, radius=0.017)
        f.ball((d * 1.34, 1.42, 0.86), (0.1, 0.12, 0.17), color)
        f.capsule((d * 1.2, 1.34, 0.86), (d * 1.3, 1.4, 0.86), 0.035, INK)
    if roof:
        f.rbox((0, 1.68, -0.35), (2.2, 0.96, 3.0), color, radius=0.26)
        f.rbox((0, 1.7, 1.13), (1.86, 0.58, 0.09), GLASS, radius=0.045)
        f.rbox((0, 1.7, -1.83), (1.86, 0.58, 0.09), GLASS, radius=0.045)
        for d in (-1, 1):
            for z, w in ((0.36, 1.1), (-1.0, 1.26)):
                f.rbox((d * 1.085, 1.7, z), (0.09, 0.56, w), GLASS, radius=0.045)
            f.capsule((d * 0.12, 1.45, 1.19), (d * 0.62, 1.58, 1.19), 0.014, INK)
        f.capsule((0.6, 2.16, -1.2), (0.6, 2.5, -1.5), 0.02, INK)
        top = 2.16
    else:
        f.rbox((0, 1.26, -0.5), (2.26, 0.12, 2.9), INK, radius=0.06)
        f.rbox((0, 1.62, 1.02), (2.0, 0.66, 0.06), GLASS, tilt(-0.32), radius=0.03,
               finish="glass")
        for d in (-1, 1):
            f.capsule((d * 1.0, 1.26, 1.13), (d * 1.0, 1.95, 0.9), 0.045, STEEL,
                      finish="metal")
            f.rbox((d * 0.56, 1.25, -0.25), (0.86, 0.2, 0.9), SEAT, radius=0.09,
                   finish="fabric")
            f.rbox((d * 0.56, 1.68, -0.72), (0.86, 0.9, 0.2), SEAT, tilt(-0.12),
                   radius=0.1, finish="fabric")
        f.capsule((-1.0, 1.95, 0.9), (1.0, 1.95, 0.9), 0.045, STEEL, finish="metal")
        f.rbox((0, 1.25, -1.45), (1.98, 0.22, 0.8), SEAT, radius=0.1, finish="fabric")
        f.rbox((0, 1.62, -1.84), (1.98, 0.7, 0.2), SEAT, radius=0.1, finish="fabric")
        f.capsule((-0.56, 1.3, 0.95), (-0.56, 1.52, 0.6), 0.035, INK)
        f.torus((-0.56, 1.55, 0.55), 0.24, 0.035, INK, axis=(0, 0.53, -0.85))
        top = 1.32
    if sign:
        f.rbox((0, top + 0.13, -0.2), (0.8, 0.26, 0.32), sign, radius=0.1,
               finish="glow" if lights else "paint")
    return f.anchors(
        driver=(-0.56, 1.35, -0.25),
        passenger=(0.56, 1.35, -0.25),
        rear_seat=(0, 1.36, -1.45),
        wheel=(-0.56, 1.55, 0.55),
        door=(-2.0, 0, 0.1),
        roof=(0, top, -0.35),
        hood=(0, 1.28, 1.9),
        trunk=(0, 1.28, -2.3),
    )


def _bus(f, color, length, lights, stripe=WHITE):
    """Shared single-deck body. Returns the half length."""
    h = length / 2
    f.rbox((0, 1.92, 0), (2.7, 2.76, length), color, radius=0.32)
    f.rbox((0, 0.5, 0), (2.5, 0.32, length - 0.5), INK, radius=0.1)
    f.rbox((0, 3.36, -0.6), (1.7, 0.2, length * 0.34), WHITE, radius=0.09)
    for d in (-1, 1):
        f.rbox((d * 1.345, 2.42, -0.15), (0.07, 0.98, length - 1.5), GLASS, radius=0.035)
        f.rbox((d * 1.352, 1.62, 0), (0.05, 0.2, length - 0.7), stripe, radius=0.025)
        n = int((length - 1.5) // 1.3)
        for i in range(1, n):
            z = -0.15 + (i / n - 0.5) * (length - 1.5)
            f.box((d * 1.37, 2.42, z), (0.04, 1.0, 0.1), color)
        for z in (-0.32 * length, 0.3 * length):
            wheel(f, d * 1.24, 0.56, z, 0.56)
            _arch(f, d * 1.29, 0.56, z, 0.7, color)
        _lamp(f, (d * 0.95, 0.98, h - 0.02), (0.26, 0.16, 0.08), LAMP, lights)
        f.ball((d * 1.18, 0.74, h - 0.1), (0.09, 0.07, 0.09), AMBER)
        f.rbox((d * 0.98, 1.0, -h + 0.01), (0.34, 0.5, 0.07), TAIL, radius=0.035,
               finish="glow" if lights else "paint")
        f.capsule((d * 1.3, 2.9, h - 0.25), (d * 1.62, 2.55, h + 0.1), 0.035, INK)
        f.rbox((d * 1.64, 2.38, h + 0.1), (0.1, 0.42, 0.2), INK, radius=0.05)
    # Passenger door on the +X side with two glazed leaves.
    for z in (0.3 * length - 1.82, 0.3 * length - 1.27):
        f.rbox((1.362, 1.72, z), (0.05, 2.1, 0.52), INK, radius=0.025)
        f.rbox((1.385, 2.1, z), (0.03, 1.1, 0.4), GLASS, radius=0.015)
    f.rbox((0, 2.3, h - 0.01), (2.34, 1.24, 0.09), GLASS, radius=0.045)
    f.rbox((0, 2.5, -h + 0.01), (2.2, 0.8, 0.09), GLASS, radius=0.045)
    for d in (-1, 1):
        f.capsule((d * 0.2, 1.74, h + 0.05), (d * 0.9, 2.2, h + 0.05), 0.018, INK)
    for z, s in ((h, 1), (-h, -1)):
        f.rbox((0, 0.56, z), (2.6, 0.3, 0.22), STEEL, radius=0.1, finish="metal")
        _plate(f, z + s * 0.115, 0.58)
    return h


def city_bus(m, o, *, yaw=0, scale=1, color="#e8503a", lights=False):
    """Road · Single-deck city bus facing +Z with doors on +X and a lit route board."""
    f = Frame(m, o, yaw, scale)
    h = _bus(f, color, 8.6, lights)
    f.rbox((0, 3.06, h + 0.01), (1.9, 0.3, 0.07), INK, radius=0.03)
    for x, w in ((-0.62, 0.34), (-0.1, 0.5), (0.5, 0.5)):
        f.box((x, 3.06, h + 0.05), (w, 0.1, 0.012), GOLD, finish="glow")
    return f.anchors(
        door=(2.1, 0, 0.3 * 8.6 - 1.55),
        driver=(-0.6, 1.9, h - 1.0),
        roof=(0, 3.3, 0),
        stop=(2.4, 0, h),
    )


def auto_rickshaw(m, o, *, yaw=0, scale=1, color="#f6c21c", hood=INK, spin=0,
                  lights=False):
    """Road · Three-wheeled auto rickshaw with an open cabin and cloth hood."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.62, -0.3), (1.9, 0.2, 3.3), INK, radius=0.09)
    f.rbox((0, 1.0, 1.36), (1.46, 0.92, 0.9), color, radius=0.36)
    f.rbox((0, 0.98, -1.25), (1.96, 0.9, 1.5), color, radius=0.26)
    f.rbox((0, 0.92, -1.26), (1.99, 0.2, 1.3), GREEN, radius=0.09)
    f.rbox((0, 1.92, 1.3), (1.34, 0.86, 0.06), GLASS, tilt(-0.2), radius=0.03,
           finish="glass")
    for d in (-1, 1):
        f.capsule((d * 0.68, 1.42, 1.4), (d * 0.76, 2.5, 1.02), 0.05, color)
        f.capsule((d * 0.9, 1.4, -1.9), (d * 0.9, 2.5, -1.8), 0.05, INK)
        f.capsule((d * 0.9, 1.4, -0.4), (d * 0.84, 2.5, -0.3), 0.04, INK)
        wheel(f, d * 0.92, 0.38, -1.3, 0.38, spin=spin)
        _arch(f, d * 0.96, 0.38, -1.3, 0.5, color)
        f.rbox((d * 0.55, 1.2, 1.76), (0.2, 0.12, 0.08), AMBER, radius=0.04)
        f.rbox((d * 0.7, 1.05, -2.0), (0.3, 0.16, 0.06), TAIL, radius=0.03)
    f.capsule((-0.74, 2.42, 1.04), (0.74, 2.42, 1.04), 0.05, color)
    f.rbox((0, 2.56, -0.4), (1.98, 0.2, 3.1), hood, radius=0.1, finish="fabric")
    f.rbox((0, 1.95, -1.94), (1.9, 1.2, 0.14), hood, radius=0.07, finish="fabric")
    f.rbox((0, 2.05, -2.02), (0.9, 0.42, 0.03), GLASS, radius=0.015)
    f.rbox((0, 1.16, 0.2), (0.9, 0.22, 0.7), SEAT, radius=0.1, finish="fabric")
    f.rbox((0, 1.62, -0.2), (1.0, 0.8, 0.16), SEAT, radius=0.08, finish="fabric")
    f.rbox((0, 1.3, -1.1), (1.7, 0.24, 0.9), SEAT, radius=0.11, finish="fabric")
    f.rbox((0, 1.75, -1.62), (1.7, 0.8, 0.2), SEAT, radius=0.1, finish="fabric")
    wheel(f, 0, 0.38, 1.5, 0.38, spin=spin, width=0.5)
    f.rbox((0, 0.8, 1.5), (0.36, 0.14, 0.86), color, radius=0.07)
    f.capsule((0, 1.3, 1.0), (0, 1.62, 0.78), 0.04, INK)
    f.capsule((-0.42, 1.64, 0.76), (0.42, 1.64, 0.76), 0.035, STEEL, finish="metal")
    for d in (-1, 1):
        f.capsule((d * 0.3, 1.64, 0.76), (d * 0.45, 1.64, 0.76), 0.05, INK)
    _lamp(f, (0, 1.18, 1.82), (0.19, 0.19, 0.08), LAMP, lights)
    f.torus((0, 1.18, 1.8), 0.2, 0.03, STEEL, finish="metal")
    _plate(f, -2.02, 0.72)
    out = f.anchors(
        driver=(0, 1.28, 0.2),
        passenger=(0, 1.43, -1.1),
        step=(1.4, 0, -0.3),
        roof=(0, 2.66, -0.4),
    )
    out["grips"] = [f.point((-0.4, 1.64, 0.76)), f.point((0.4, 1.64, 0.76))]
    return out


def scooter(m, o, *, yaw=0, scale=1, color="#2aa6a1", spin=0, lights=False):
    """Road · Step-through scooter on its stand. Returns seat, pillion, grips and feet."""
    f = Frame(m, o, yaw, scale)
    for z in (-1.05, 1.08):
        wheel(f, 0, 0.4, z, 0.4, width=0.36, spin=spin)
    f.rbox((0, 0.5, 0.1), (0.66, 0.13, 1.1), color, radius=0.06)
    f.box((0, 0.57, 0.1), (0.5, 0.012, 0.9), INK)
    f.rbox((0, 1.02, 0.74), (0.78, 1.12, 0.17), color, tilt(-0.24), radius=0.08)
    f.rbox((0, 0.86, 1.08), (0.3, 0.13, 0.84), color, radius=0.065)
    f.capsule((0, 0.5, 1.05), (0, 1.74, 0.6), 0.06, INK)
    f.ball((0, 1.74, 0.66), (0.27, 0.2, 0.25), color)
    _lamp(f, (0, 1.74, 0.86), (0.16, 0.14, 0.07), LAMP, lights)
    f.torus((0, 1.74, 0.85), 0.165, 0.025, STEEL, finish="metal")
    f.capsule((-0.5, 1.86, 0.56), (0.5, 1.86, 0.56), 0.04, STEEL, finish="metal")
    for d in (-1, 1):
        f.capsule((d * 0.36, 1.86, 0.56), (d * 0.54, 1.86, 0.56), 0.058, INK)
        f.capsule((d * 0.3, 1.86, 0.56), (d * 0.46, 2.2, 0.5), 0.016, STEEL)
        f.ball((d * 0.47, 2.24, 0.5), (0.1, 0.075, 0.03), INK)
        f.ball((d * 0.3, 1.28, 0.9), (0.07, 0.07, 0.05), AMBER)
    f.rbox((0, 0.84, -0.72), (0.72, 0.66, 1.34), color, radius=0.3)
    f.rbox((0, 1.22, -0.58), (0.52, 0.2, 1.24), SEAT, radius=0.1, finish="fabric")
    f.rbox((0, 1.02, -1.4), (0.34, 0.12, 0.06), TAIL, radius=0.03,
           finish="glow" if lights else "paint")
    f.capsule((-0.3, 1.2, -1.3), (0.3, 1.2, -1.3), 0.025, STEEL, finish="metal")
    f.capsule((0.38, 0.46, -0.45), (0.38, 0.52, -1.4), 0.075, STEEL, r2=0.06,
              finish="metal")
    for d in (-1, 1):
        f.capsule((d * 0.12, 0.5, -0.2), (d * 0.3, 0.03, -0.3), 0.025, INK)
    f.box((0, 0.74, -1.44), (0.3, 0.14, 0.02), WHITE)
    out = f.anchors(
        seat=(0, 1.32, -0.35),
        pillion=(0, 1.32, -0.95),
        feet=(0, 0.58, 0.1),
        left_grip=(-0.45, 1.86, 0.56),
        right_grip=(0.45, 1.86, 0.56),
    )
    out["grips"] = [out["left_grip"], out["right_grip"]]
    return out


def bicycle(m, o, *, yaw=0, scale=1, color="#e5533d", spin=0, basket=False):
    """Road · City bicycle. spin turns the wheels and cranks. Returns seat, grips, pedals."""
    f = Frame(m, o, yaw, scale)
    r = 0.64
    rear, front = (0, r, -1.02), (0, r, 1.02)
    crank, seat, head, neck = (0, 0.56, -0.16), (0, 1.5, -0.46), (0, 1.56, 0.66), (0, 1.26, 0.74)
    for hub in (rear, front):
        f.torus(hub, r - 0.05, 0.05, INK, axis=(1, 0, 0), flat=0.8, segments=36)
        f.torus(hub, r - 0.11, 0.02, STEEL, axis=(1, 0, 0), finish="metal")
        f.drum(hub, 0.06, 0.16, STEEL, finish="metal", n=12)
        for i in range(12):
            a = spin + i * pi / 6
            tip = (0, hub[1] + (r - 0.11) * cos(a), hub[2] + (r - 0.11) * sin(a))
            f.line((0.05 * (-1) ** i, hub[1], hub[2]), tip, 0.007, STEEL)
    for a, b, w in (
        (crank, seat, 0.042),
        ((0, 1.4, -0.43), (0, 1.47, 0.68), 0.04),
        (crank, neck, 0.045),
        (neck, head, 0.048),
    ):
        f.capsule(a, b, w, color)
    for d in (-1, 1):
        f.capsule((d * 0.07, rear[1], rear[2]), (d * 0.03, crank[1], crank[2]), 0.024, color)
        f.capsule((d * 0.07, rear[1], rear[2]), (d * 0.03, 1.38, -0.44), 0.022, color)
        f.capsule((d * 0.07, front[1], front[2]), (d * 0.04, neck[1], neck[2]), 0.026, color)
        f.capsule((d * 0.2, 1.84, 0.56), (d * 0.42, 1.86, 0.42), 0.03, STEEL,
                  finish="metal")
        f.capsule((d * 0.3, 1.86, 0.48), (d * 0.45, 1.86, 0.4), 0.042, INK)
    f.capsule(head, (0, 1.8, 0.6), 0.03, STEEL, finish="metal")
    f.capsule((-0.2, 1.84, 0.56), (0.2, 1.84, 0.56), 0.03, STEEL, finish="metal")
    f.capsule(seat, (0, 1.66, -0.5), 0.026, STEEL, finish="metal")
    f.rbox((0, 1.71, -0.52), (0.26, 0.1, 0.56), INK, radius=0.05)
    f.ball((0, 1.7, -0.3), (0.07, 0.045, 0.14), INK)
    # Mudguards, chainring and a spinning crank set.
    for hub in (rear, front):
        f.torus(hub, r + 0.05, 0.022, color, axis=(1, 0, 0), start=0.56, fraction=0.34,
                flat=3, segments=16)
    f.drum((0.08, crank[1], crank[2]), 0.17, 0.025, STEEL, finish="metal", n=20)
    f.drum(crank, 0.05, 0.22, INK, n=12)
    pedals = []
    for d in (-1, 1):
        a = spin + (0 if d > 0 else pi)
        end = (d * 0.13, crank[1] + 0.3 * cos(a), crank[2] + 0.3 * sin(a))
        f.capsule((d * 0.11, crank[1], crank[2]), end, 0.022, STEEL, finish="metal")
        f.rbox((d * 0.23, end[1], end[2]), (0.2, 0.045, 0.13), INK, radius=0.02)
        pedals.append(f.point((d * 0.23, end[1] + 0.03, end[2])))
    f.line((0.08, crank[1] + 0.17, crank[2]), (0.08, rear[1] + 0.06, rear[2]), 0.012, INK)
    f.line((0.08, crank[1] - 0.17, crank[2]), (0.08, rear[1] - 0.06, rear[2]), 0.012, INK)
    f.capsule((0.1, 0.5, -0.5), (0.26, 0.03, -0.72), 0.018, STEEL)
    f.ball((0, 1.62, 0.78), (0.07, 0.07, 0.05), LAMP)
    f.ball((0, 1.2, -1.02 - 0.62), (0.05, 0.06, 0.03), TAIL)
    if basket:
        f.rbox((0, 1.6, 1.02), (0.62, 0.4, 0.42), "#c98a4b", radius=0.06, finish="wood")
        f.box((0, 1.805, 1.02), (0.52, 0.01, 0.32), "#6b4424")
    out = f.anchors(
        seat=(0, 1.77, -0.52),
        left_grip=(-0.4, 1.86, 0.43),
        right_grip=(0.4, 1.86, 0.43),
        basket=(0, 1.82, 1.02),
    )
    out["grips"] = [out["left_grip"], out["right_grip"]]
    out["pedals"] = pedals
    return out
