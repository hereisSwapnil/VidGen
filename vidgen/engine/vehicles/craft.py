"""Boats, a rocket and a balloon for adventure stories. All face +Z."""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame
from ..core import rot, tilt
from ..details import GOLD, INK, RED, SKY, STEEL, WHITE, WOOD


def hull(f, length, beam, depth, color, *, y=0, stern=0.55, deck=WOOD, trim=WHITE):
    """Lofted displacement hull with a planked deck and rubbing strake.

    The keel sits at `y`, the deck at `y + depth`. `stern` is the transom width
    as a fraction of the beam. Returns a function giving the half beam at z.
    """
    z = np.linspace(-0.5, 0.5, 25)
    half = 0.5 * beam * np.where(
        z < 0.05,
        stern + (1 - stern) * np.sin(np.clip((z + 0.5) / 0.55, 0, 1) * pi / 2),
        np.cos(np.clip((z - 0.05) / 0.45, 0, 1) * pi / 2) ** 0.62,
    )
    half = np.maximum(half, 0.012 * beam)
    rise = y + depth * (0.16 * np.clip((z - 0.1) / 0.4, 0, 1) ** 2)
    u = np.linspace(-pi / 2, pi / 2, 15)
    section = np.stack((np.sin(u), 1 - np.cos(u) ** 0.8), 1)
    grid = np.empty((len(z), len(u), 3))
    grid[:, :, 0] = half[:, None] * section[None, :, 0]
    grid[:, :, 1] = rise[:, None] + (y + depth - rise)[:, None] * section[None, :, 1]
    grid[:, :, 2] = (z * length)[:, None]
    f.surface(grid, color)
    top = y + depth
    plank = np.stack(
        (
            np.stack((-half * 0.97, np.full_like(z, top - 0.03), z * length), 1),
            np.stack((half * 0.97, np.full_like(z, top - 0.03), z * length), 1),
        ),
        1,
    )
    f.surface(plank, deck, finish="wood", flip=True)
    transom = np.stack((grid[0], grid[0] * [0.02, 1, 1] + [0, 0.02, 0]), 0)
    f.surface(transom, color, flip=True)
    for d in (-1, 1):
        f.tube(
            [(d * half[i], top, z[i] * length) for i in range(0, 25, 3)],
            0.045 * beam / 2,
            trim,
            axis=(0, 1, 0),
        )
    f.capsule((-half[0], top, z[0] * length), (half[0], top, z[0] * length),
              0.045 * beam / 2, trim)
    return lambda at: float(np.interp(at / length, z, half))


def sailboat(m, t, o, *, yaw=0, scale=1, color="#2f7fb8", sail=WHITE, sway=1):
    """Water · Small sloop that rocks on absolute time. Returns helm, deck and bow."""
    rock = sway * 0.045 * sin(1.7 * t)
    pitch = sway * 0.03 * sin(1.1 * t + 0.8)
    f = Frame(m, o, yaw, scale)
    f.axes = f.axes @ tilt(pitch) @ np.array(
        [[cos(rock), -sin(rock), 0], [sin(rock), cos(rock), 0], [0, 0, 1]]
    )
    hull(f, 5.2, 1.9, 0.82, color, y=-0.3)
    f.rbox((0, 0.72, -0.2), (1.1, 0.42, 1.5), WHITE, radius=0.14)
    for d in (-1, 1):
        for z in (-0.6, -0.1, 0.4):
            f.ball((d * 0.555, 0.75, z), (0.03, 0.1, 0.14), INK)
    f.capsule((0, 0.5, 0.55), (0, 5.3, 0.55), 0.055, WOOD, r2=0.035, finish="wood")
    f.capsule((0, 1.12, 0.5), (0, 1.12, -2.1), 0.04, WOOD, finish="wood")
    # Mainsail and jib billow to +X and breathe slightly with the same clock.
    puff = 0.26 + 0.05 * sin(2.3 * t)
    a, b = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9), indexing="ij")
    belly = np.sin(pi * a) * np.sin(pi * b * (1 - 0.4 * a))
    main = np.stack(
        (puff * belly, 1.22 + 3.9 * a, 0.47 - 2.5 * b * (1 - a)), 2
    )
    f.surface(main, sail, finish="fabric", two_sided=True)
    jib = np.stack(
        (0.8 * puff * belly, 0.86 + 3.7 * a, 0.62 + 1.75 * b * (1 - a)), 2
    )
    f.surface(jib, sail, finish="fabric", two_sided=True)
    f.line((0, 0.56, 2.42), (0, 4.6, 0.6), 0.012, INK)
    flag = np.stack((0.03 * np.sin(6 * b + 5 * t), 5.2 - 0.22 * a, 0.52 - 0.5 * b), 2)
    f.surface(flag, RED, two_sided=True)
    f.capsule((0, 0.45, -2.2), (0, 0.95, -1.9), 0.035, WOOD, finish="wood")
    f.rbox((0, 0.1, -2.62), (0.06, 0.7, 0.34), WOOD, radius=0.03, finish="wood")
    f.torus((0, 0.62, -2.63), 0.2, 0.06, RED, axis=(0, 0, 1))
    return f.anchors(
        helm=(0, 0.52, -1.6), deck=(0, 0.52, 1.5), bow=(0, 0.6, 2.5), mast=(0, 5.3, 0.55)
    )


def rowboat(m, o, *, yaw=0, scale=1, color="#b5683a", oars=True):
    """Water · Wooden rowing boat with two benches and shipped oars."""
    f = Frame(m, o, yaw, scale)
    half = hull(f, 4.0, 1.7, 0.7, color, y=-0.22, stern=0.7, deck="#8a5330", trim="#e8c48a")
    for z in (-0.9, 0.35):
        f.rbox((0, 0.5, z), (2 * half(z) * 0.98, 0.07, 0.36), "#e8c48a", radius=0.03,
               finish="wood")
    grips = []
    for d in (-1, 1):
        f.torus((d * half(-0.2), 0.56, -0.2), 0.06, 0.02, STEEL, axis=(0, 0, 1),
                finish="metal")
        if oars:
            f.capsule((d * 0.25, 0.62, -0.25), (d * 1.75, 0.5, 0.1), 0.03, WOOD,
                      finish="wood")
            f.rbox((d * 1.95, 0.47, 0.15), (0.6, 0.03, 0.2), WOOD, rot(-d * 0.23),
                   radius=0.015, finish="wood")
        grips.append(f.point((d * 0.25, 0.62, -0.25)))
    out = f.anchors(seat=(0, 0.54, -0.9), bench=(0, 0.54, 0.35), bow=(0, 0.56, 1.9))
    out["grips"] = grips
    return out


def rocket(m, t, o, *, yaw=0, scale=1, color=RED, thrust=0, body=WHITE):
    """Space · Story rocket on three fins. thrust 0-1 lights a flickering exhaust."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0.95, 0), [0.001, 0.56, 0.76, 0.82, 0.82, 0.78], [0, 0, 0.5, 1.2, 2.0, 2.5],
             body, n=40)
    f.turned((0, 3.45, 0), [0.78, 0.63, 0.4, 0.15, 0.001], [0, 0.62, 1.12, 1.48, 1.58],
             color, n=40)
    f.torus((0, 3.45, 0), 0.775, 0.05, color, axis=(0, 1, 0))
    f.torus((0, 1.5, 0), 0.79, 0.04, color, axis=(0, 1, 0))
    f.turned((0, 0.4, 0), [0.001, 0.44, 0.3, 0.34, 0.001], [0, 0, 0.4, 0.58, 0.58], INK,
             crisp=True, n=24)
    for z, y, r in ((1, 2.75, 0.27), (-1, 2.75, 0.2)):
        f.torus((0, y, z * 0.8), r, 0.055, STEEL, finish="metal")
        f.ball((0, y, z * 0.77), (r, r, 0.07), SKY)
    for i in range(3):
        R = rot(i * 2 * pi / 3 + pi / 3)
        fin = [R @ p for p in ((0, 2.0, 0.7), (0, 1.05, 1.42), (0, 0.0, 1.5), (0, 0.8, 0.74))]
        f.slab(fin, 0.1, color)
        for a, b in zip(fin, fin[1:3]):
            f.capsule(a, b, 0.05, color)
        f.ball(fin[2], (0.09, 0.05, 0.09), INK)
    if thrust > 0:
        n = thrust * (1 + 0.1 * sin(37 * t) + 0.06 * sin(53 * t + 1))
        for r, length, c in ((0.36, 2.3, "#ff8a1f"), (0.24, 1.7, GOLD), (0.12, 1.1, "#fff6d6")):
            f.turned((0, 0.42, 0), [0.001, r, 0.9 * r, 0.45 * r, 0.001],
                     [0, -0.05, -0.35 * length * n, -0.75 * length * n, -length * n], c,
                     finish="glow", n=18)
    return f.anchors(nose=(0, 5.03, 0), window=(0, 2.75, 0.84), nozzle=(0, 0.4, 0),
                     hatch=(0.82, 2.0, 0))


def hot_air_balloon(m, t, o, *, yaw=0, scale=1, color=RED, accent=GOLD, burner=1):
    """Sky · Striped balloon with a wicker basket. Returns the basket floor and rim."""
    f = Frame(m, o, yaw, scale)
    w = np.linspace(0, 1, 43)
    theta = np.clip(w / 0.55, 0, 1) * 0.6 * pi
    low = np.clip((w - 0.55) / 0.45, 0, 1)
    r = (2.5 * np.sin(theta) - (2.5 * sin(0.6 * pi) - 0.5) * low**1.25)[::-1].copy()
    y = (7.7 - 2.5 * (1 - np.cos(theta)) - 1.83 * low)[::-1].copy()
    r[-1] = 0.001
    for i in range(7):
        j = slice(i * 6, i * 6 + 7)
        f.turned((0, 0, 0), r[j], y[j], (color, accent, WHITE)[i % 3], n=40, finish="fabric")
    f.torus((0, 2.6, 0), 0.5, 0.045, INK, axis=(0, 1, 0))
    f.rbox((0, 0.42, 0), (1.1, 0.84, 1.1), "#b9773f", radius=0.12, finish="wood")
    f.torus((0, 0.84, 0), 0.6, 0.06, "#7a4a25", axis=(0, 1, 0), segments=4, start=0.125)
    for i in range(3):
        f.box((0, 0.2 + 0.2 * i, 0), (1.12, 0.02, 1.12), "#7a4a25")
    for a in (-1, 1):
        for b in (-1, 1):
            f.line((a * 0.5, 0.84, b * 0.5), (a * 0.33, 2.6, b * 0.33), 0.018, INK)
    f.drum((0, 1.95, 0), 0.14, 0.3, STEEL, axis=(0, 1, 0), finish="metal")
    if burner > 0:
        n = burner * (1 + 0.15 * sin(23 * t))
        f.turned((0, 2.1, 0), [0.001, 0.13, 0.09, 0.001], [0, 0.05, 0.35 * n, 0.7 * n],
                 "#ffb12b", finish="glow", n=14)
    return f.anchors(basket=(0, 0.1, 0), rim=(0, 0.9, 0.55), top=(0, 7.7, 0))
