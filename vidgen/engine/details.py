"""Small shared motifs for modular explainer sets."""

import numpy as np
from .asset_geometry import paint

INK = "#172b44"
WHITE = "#eef5f6"
BLUE = "#187eae"
GOLD = "#ffb938"
RED = "#e45647"
STEEL = "#93b0bf"
GREEN = "#259973"
SKY = "#6bd3e6"
WOOD = "#ac693d"


def eye(f, p, r):
    x, y, z = p
    f.ball(p, (r, 1.15 * r, 0.79 * r), INK)
    f.ball((x - 0.25 * r, y + 0.37 * r, z + 0.69 * r), r * 0.255, WHITE)
    f.ball((x + 0.34 * r, y - 0.31 * r, z + 0.69 * r), r * 0.12, SKY)


def face(f, x, y, z, s=1):
    for d in (-1, 1):
        f.ball((x + d * 0.15 * s, y, z), (0.067 * s, 0.093 * s, 0.056 * s), INK)
        f.ball(
            (x + (d * 0.15 - 0.016) * s, y + 0.034 * s, z + 0.047 * s), 0.019 * s, WHITE
        )
        f.ball(
            (x + d * 0.244 * s, y - 0.081 * s, z - 0.002 * s),
            (0.059 * s, 0.023 * s, 0.015 * s),
            "#f78375",
        )
    f.path(
        [
            (x + a * s, y + (1.78 * a * a - 0.16) * s, z + 0.018 * s)
            for a in np.linspace(-0.17, 0.17, 9)
        ],
        0.017 * s,
        INK,
    )


def wheel(f, x, y, z, r):
    f.ball((x, y, z), (0.42 * r, r, r), INK)
    for d in (-1, 1):
        for i in range(6):
            a = i * np.pi / 3
            f.ball(
                (x + d * 0.446 * r, y + 0.27 * r * np.cos(a), z + 0.27 * r * np.sin(a)),
                0.047 * r,
                INK,
            )
        f.ball((x + d * 0.35 * r, y, z), (0.12 * r, 0.51 * r, 0.51 * r), STEEL)


def panel(f, x, y, z, w, h, color):
    f.box((x, y, z), (w, h, 0.09), INK)
    f.box((x, y, z + 0.052), (0.9 * w, 0.82 * h, 0.022), color)
    for i in range(3):
        f.box(
            (x - 0.1 * w, y + (0.2 - 0.2 * i) * h, z + 0.069),
            ((0.55 - 0.1 * i) * w, 0.07 * h, 0.015),
            WHITE,
        )


def cloud(f, x, y, z, r, color=WHITE):
    for a, b, c in (
        (-0.59, 0, 0.43),
        (0, 0.14, 0.63),
        (0.55, 0.04, 0.49),
        (0.07, -0.13, 0.52),
    ):
        f.ball((x + a * r, y + b * r, z), np.array([c, c * 0.75, c * 0.84]) * r, color)


def tree(f, x, y, z, r, color=GREEN):
    f.cylinder((x, y, z), 0.11 * r, 1.4 * r, WOOD)
    for i in range(3):
        f.cylinder(
            (x, y + r * (0.7 + i * 0.46), z),
            r * (0.8 - 0.16 * i),
            1.13 * r,
            color,
            top=0.03 * r,
        )


def beacon(f, p, r, color):
    f.mesh.ball(f.point(p), r * f.scale, 90, paint(color)[1], f.axes)


def trail(f, points, t, color, r=0.035):
    """Draw a path with a moving marker, timed by segment."""
    f.path(points, r, color)
    a = (t % 1) * (len(points) - 1)
    i = min(int(a), len(points) - 2)
    p = np.array(points[i]) + (a - i) * np.subtract(points[i + 1], points[i])
    f.ball(p, 3 * r, GOLD)
    return f.point(p)
