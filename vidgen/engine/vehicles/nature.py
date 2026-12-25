from math import sin

import numpy as np

from ..asset_geometry import Frame
from ..core import V, tilt
from ..details import BLUE, GOLD, GREEN, INK, RED, STEEL, WHITE, wheel


def _hull(f, c):
    f.ball((0, 0.61, 0), (1.36, 0.61, 3.51), c)
    f.box((0, 1, 0), (2.27, 0.21, 5.24), WHITE)
    f.box((0, 1.51, -1.71), (1.93, 0.85, 1.32), WHITE)
    f.box((0, 1.7, -1.71), (1.99, 0.35, 1.4), INK)


def research_boat(m, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Survey vessel with mast, radar and open foredeck."""
    f = Frame(m, o, yaw, scale)
    _hull(f, color)
    f.line((0, 1.81, -1.7), (0, 3.31, -1.7), 0.057, INK)
    f.box((0, 2.81, -1.7), (1.4, 0.12, 0.22), GOLD)
    f.ball((0, 3.22, -1.7), 0.24, WHITE)
    for d in (-1, 1):
        f.ring((d * 0.54, 1.36, -1), 0.21, 0.057, RED)


def cargo_ship(m, o, *, yaw=0, scale=1, color=RED):
    """Nature · Container vessel facing +Z."""
    f = Frame(m, o, yaw, scale)
    _hull(f, color)
    for i in range(3):
        for j in range(3):
            for k in range(2):
                f.box(
                    ((i - 1) * 0.72, 1.41 + k * 0.63, j * 1.15 - 0.5),
                    (0.68, 0.59, 1.09),
                    (BLUE, GOLD, GREEN, RED)[(i + j + k) % 4],
                )


def submarine(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Submersible with inspection ports and periscope."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.92, 0), (1, 0.91, 2.67), color)
    f.box((0, 1.89, 0), (0.61, 0.81, 1.14), color)
    f.path([(0, 2.26, 0), (0, 2.83, 0), (0, 2.83, 0.38)], 0.106, INK)
    for d in (-1, 1):
        for i in range(-2, 3):
            f.ball(
                (0.98 * d * np.sqrt(1 - (i * 0.23) ** 2), 1, i * 0.61),
                (0.074, 0.19, 0.19),
                INK,
            )
    f.box((0, 0.91, -2.14), (2.78, 0.12, 0.62), STEEL)


def survey_vehicle(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Off-road instrument truck with roof antenna."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.81, 0), (2, 0.88, 3.51), color)
    f.box((0, 1.54, 0.32), (1.94, 0.81, 1.9), INK)
    f.box((0, 2, 0.32), (2.09, 0.11, 2.04), color)
    for d in (-1, 1):
        for z in (-1.13, 1.13):
            wheel(f, d, 0.48, z, 0.48)
        f.box((d * 0.71, 0.88, 1.78), (0.35, 0.24, 0.07), WHITE)
    f.line((0, 2, 0), (0, 3.19, 0), 0.04, STEEL)
    f.ball((0, 3.19, 0), (0.36, 0.13, 0.36), WHITE)


def excavator(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Tracked excavator. Bucket anchor follows the moving boom."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.box((d * 0.88, 0.4, 0), (0.55, 0.77, 3.6), INK)
        for j in range(5):
            wheel(f, d * 1.07, 0.39, j * 0.68 - 1.36, 0.32)
    f.box((0, 1, 0), (2.25, 0.54, 2.5), color)
    f.box((-0.54, 1.85, -0.21), (0.91, 1.35, 1.64), INK)
    f.box((-0.54, 2.56, -0.21), (1.02, 0.15, 1.76), color)
    a = V(0.46, 3.1 + 0.48 * sin(t * 2), 1.51)
    b = V(0.46, 1.15 + 0.52 * sin(t * 2), 3.3)
    f.path([(0.46, 1.1, 0), a, b], 0.21, color)
    f.ball(a, 0.24, STEEL)
    f.box(b, (1.39, 0.56, 0.71), INK, tilt(-0.4))
    return {"bucket": f.point(b)}
