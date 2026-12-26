from math import sin

import numpy as np

from ..asset_geometry import Frame
from ..core import V, roll, rot, tilt
from ..details import BLUE, GLASS, GOLD, GREEN, INK, RED, SKY, STEEL, WHITE, wheel
from .craft import hull


def _hull(f, c, length=7.6, beam=2.7):
    hull(f, length, beam, 1.05, c, deck="#d9c9a8")
    f.rbox((0, 1.55, -2.7), (1.9, 1.0, 1.4), WHITE, radius=0.14)
    f.rbox((0, 1.72, -2.7), (1.95, 0.4, 1.45), GLASS, radius=0.1)
    f.rbox((0, 2.1, -2.7), (2.1, 0.12, 1.6), INK, radius=0.06)
    f.rbox((0.985, 1.3, -2.9), (0.04, 0.5, 0.3), INK, radius=0.02)


def research_boat(m, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Survey vessel with mast, radar and open foredeck."""
    f = Frame(m, o, yaw, scale)
    _hull(f, color)
    f.capsule((0, 2.1, -2.7), (0, 3.55, -2.7), 0.06, INK, r2=0.04)
    f.rbox((0, 3.0, -2.7), (1.4, 0.1, 0.2), GOLD, radius=0.05)
    f.ball((0, 3.6, -2.7), 0.24, WHITE)
    f.torus((0, 3.38, -2.7), 0.14, 0.03, RED, axis=(0, 1, 0))
    for d in (-1, 1):
        f.torus((d * 0.99, 1.42, -2.35), 0.21, 0.06, RED, axis=(1, 0, 0))
        # Bow rail on posts, following the sheer of the hull.
        rail = [(d * x, 1.5, z) for x, z in ((1.28, -0.6), (1.2, 0.9), (0.9, 2.1), (0.3, 3.2))]
        f.tube(rail, 0.03, STEEL, axis=(0, 1, 0), finish="metal")
        for x, y, z in rail:
            f.capsule((x, 1.02, z), (x, 1.5, z), 0.025, STEEL, finish="metal")
    f.rbox((0, 1.25, 0.6), (0.9, 0.42, 1.1), GOLD, radius=0.1)
    f.capsule((0.3, 1.4, 1.5), (0.3, 2.3, 2.2), 0.05, INK)
    f.line((0.3, 2.3, 2.2), (0.3, 1.5, 2.3), 0.012, INK)
    return f.anchors(deck=(0, 1.03, 1.9), helm=(0, 1.03, -1.7), bow=(0, 1.2, 3.6))


def cargo_ship(m, o, *, yaw=0, scale=1, color=RED):
    """Nature · Container vessel facing +Z."""
    f = Frame(m, o, yaw, scale)
    _hull(f, color)
    f.drum((0, 2.5, -3.0), 0.22, 0.7, color, axis=(0, 1, 0))
    f.drum((0, 2.82, -3.0), 0.235, 0.12, INK, axis=(0, 1, 0))
    for i in range(3):
        for j in range(3):
            for k in range(2):
                x, y, z = (i - 1) * 0.72, 1.34 + k * 0.63, j * 1.15 - 1.15
                c = (BLUE, GOLD, GREEN, RED)[(i + j + k) % 4]
                f.rbox((x, y, z), (0.68, 0.59, 1.09), c, radius=0.035)
                for n in range(-2, 3):
                    f.box((x, y, z + n * 0.2), (0.69, 0.5, 0.03), c)
    return f.anchors(deck=(0, 1.03, 2.6), bridge=(0, 2.16, -2.7), bow=(0, 1.2, 3.6))


def submarine(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Submersible with inspection ports and periscope."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.92, 0), (1, 0.91, 2.67), color)
    f.rbox((0, 1.86, 0.1), (0.62, 0.9, 1.2), color, radius=0.26)
    f.path([(0, 2.26, 0.1), (0, 2.83, 0.1), (0, 2.83, 0.48)], 0.09, INK)
    f.ball((0, 2.83, 0.1), 0.09, INK)
    f.ball((0, 2.83, 0.5), (0.1, 0.1, 0.05), SKY)
    for d in (-1, 1):
        for i in range(-2, 3):
            x, z = 0.98 * d * np.sqrt(1 - (i * 0.23) ** 2), i * 0.61
            f.ball((x, 1, z), (0.07, 0.19, 0.19), SKY)
            f.torus((x, 1, z), 0.2, 0.045, INK, axis=(1, 0, 0.26 * i * d))
        f.rbox((d * 0.7, 0.9, -2.1), (1.2, 0.1, 0.6), STEEL, radius=0.05)
        f.rbox((d * 0.36, 1.9, 0.1), (0.5, 0.07, 0.5), STEEL, radius=0.035)
    f.rbox((0, 1.35, -2.15), (0.1, 1.1, 0.55), STEEL, radius=0.05)
    f.turned((0, 0.92, -2.55), [0.2, 0.14, 0.001], [0, 0.25, 0.4], INK, tilt(-np.pi / 2))
    for i in range(3):
        a = i * 2 * np.pi / 3
        f.rbox((0.22 * np.sin(a), 0.92 + 0.22 * np.cos(a), -2.75), (0.16, 0.42, 0.03),
               STEEL, roll(-a) @ rot(0.5), radius=0.015)
    f.ball((0, 0.7, 2.5), (0.22, 0.2, 0.12), WHITE)
    return f.anchors(hatch=(0, 2.31, 0.1), nose=(0, 0.92, 2.67), periscope=(0, 2.83, 0.5))


def survey_vehicle(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Off-road instrument truck with roof antenna."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 1.02, 0), (2.06, 0.84, 3.7), color, radius=0.22)
    f.rbox((0, 0.62, 0), (1.8, 0.3, 3.3), INK, radius=0.1)
    f.rbox((0, 1.78, -0.15), (1.94, 0.9, 2.1), color, radius=0.2)
    f.rbox((0, 1.8, 0.9), (1.62, 0.56, 0.08), GLASS, radius=0.04)
    f.rbox((0, 1.8, -1.2), (1.62, 0.56, 0.08), GLASS, radius=0.04)
    f.rbox((0, 2.27, -0.15), (1.7, 0.07, 1.8), INK, radius=0.03)
    for d in (-1, 1):
        for z, w in ((0.32, 0.8), (-0.62, 0.86)):
            f.rbox((d * 0.955, 1.8, z), (0.08, 0.54, w), GLASS, radius=0.04)
        for z in (-1.15, 1.15):
            wheel(f, d * 0.98, 0.56, z, 0.56, width=0.46)
            f.torus((d * 1.0, 0.56, z), 0.7, 0.09, INK, axis=(1, 0, 0), start=0.5,
                    fraction=0.5, segments=20)
        f.ball((d * 0.7, 1.08, 1.84), (0.2, 0.2, 0.08), WHITE)
        f.torus((d * 0.7, 1.08, 1.85), 0.21, 0.03, INK)
        f.rbox((d * 0.72, 1.1, -1.845), (0.36, 0.2, 0.06), RED, radius=0.03)
        f.capsule((d * 0.45, 0.7, 1.95), (d * 0.45, 1.3, 1.95), 0.04, INK)
        f.box((d * 1.033, 1.0, -0.15), (0.012, 0.6, 0.025), INK)
        f.capsule((d * 0.85, 2.3, -1.05), (d * 0.85, 2.3, 0.75), 0.035, STEEL,
                  finish="metal")
    f.capsule((-0.75, 1.3, 1.95), (0.75, 1.3, 1.95), 0.04, INK)
    f.rbox((0, 0.72, 1.86), (2.0, 0.26, 0.2), INK, radius=0.09)
    f.rbox((0, 0.72, -1.86), (2.0, 0.26, 0.2), INK, radius=0.09)
    f.rbox((0, 1.08, 1.855), (0.8, 0.22, 0.05), INK, radius=0.025)
    f.torus((0, 1.25, -1.97), 0.36, 0.13, INK, axis=(0, 0, 1))
    f.drum((0, 1.25, -1.94), 0.24, 0.12, STEEL, axis=(0, 0, 1), finish="metal")
    f.box((0, 1.3, 0.3), (2.07, 0.14, 0.9), WHITE)
    f.capsule((0, 2.3, 0), (0, 3.19, 0), 0.035, STEEL, finish="metal")
    f.ball((0, 3.19, 0), (0.36, 0.13, 0.36), WHITE)
    f.ball((0, 3.3, 0), 0.06, RED)
    return f.anchors(driver=(-0.45, 1.45, 0.1), roof=(0, 2.31, -0.15),
                     dish=(0, 3.19, 0), tailgate=(0, 0, -2.3))


def excavator(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Tracked excavator. Bucket anchor follows the moving boom."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.rbox((d * 0.9, 0.42, 0), (0.56, 0.84, 3.7), INK, radius=0.27)
        for j in range(5):
            wheel(f, d * 1.1, 0.4, j * 0.72 - 1.44, 0.3, width=0.34)
        for j in range(13):
            f.box((d * 0.9, 0.845, j * 0.26 - 1.56), (0.5, 0.03, 0.1), "#2c3f58")
    f.drum((0, 0.94, 0), 0.85, 0.2, INK, axis=(0, 1, 0))
    f.rbox((0, 1.42, -0.3), (2.3, 0.78, 2.9), color, radius=0.18)
    f.rbox((0, 1.5, -1.72), (2.2, 0.95, 0.5), INK, radius=0.2)
    for i in range(4):
        f.box((0.62, 1.3 + 0.12 * i, -1.2), (1.07, 0.04, 0.8), INK)
    f.rbox((-0.56, 2.4, 0.3), (1.02, 1.3, 1.46), color, radius=0.15)
    f.rbox((-0.56, 2.45, 1.0), (0.8, 0.92, 0.08), GLASS, radius=0.04)
    for x in (-1.04, -0.08):
        f.rbox((x, 2.45, 0.3), (0.08, 0.92, 1.1), GLASS, radius=0.04)
    f.rbox((-0.56, 3.08, 0.3), (1.1, 0.1, 1.54), INK, radius=0.05)
    f.capsule((0.72, 1.8, -1.1), (0.72, 2.5, -1.1), 0.07, STEEL, finish="metal")
    s = sin(t * 2)
    a = V(0.46, 3.1 + 0.48 * s, 1.51)
    b = V(0.46, 1.15 + 0.52 * s, 3.3)
    pivot = V(0.46, 1.7, 0.7)
    f.capsule(pivot, a, 0.22, color, r2=0.17)
    f.capsule(a, b, 0.16, color, r2=0.12)
    f.ball(pivot, 0.27, STEEL)
    f.ball(a, 0.24, STEEL)
    f.capsule((0.46, 1.55, 1.15), pivot * 0.45 + a * 0.55 + V(0, -0.12, 0.12), 0.07,
              STEEL, finish="metal")
    f.capsule(a * 0.75 + pivot * 0.25 + V(0, 0.2, 0), a * 0.5 + b * 0.5 + V(0, 0.12, -0.1),
              0.06, STEEL, finish="metal")
    f.rbox(b, (1.39, 0.56, 0.71), INK, tilt(-0.4), radius=0.14)
    for i in range(5):
        f.cone(b + tilt(-0.4) @ V((i - 2) * 0.3, -0.2, 0.33), 0.07, 0.24, STEEL)
    return {"bucket": f.point(b), "cab": f.point((-0.56, 1.85, 0.3))}
