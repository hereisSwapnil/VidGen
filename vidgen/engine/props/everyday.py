"""Everyday story props: things people carry, furnish rooms with and meet outdoors.

Origins sit at the bottom center, +Y up and +Z toward the viewer. Builders that a
character can carry return a world-space ``grip`` anchor. Pass a builder to
``engine.props.hold`` to draw it with that anchor on a hand.
"""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame
from ..core import V, roll, rot, soften, tilt
from ..details import GLASS, GOLD, GREEN, INK, RED, SKY, STEEL, WHITE, WOOD

PAPER = "#fff3d8"
LEAF = "#3f9d57"
DARK_LEAF = "#2c7a48"
BARK = "#8a5a3a"
CREAM = "#ffe9bf"
LAMP = "#fff0b8"


# Things to carry ---------------------------------------------------------------


def mug(m, o, *, yaw=0, scale=1, color="#e9604a", drink="#6b3f2a"):
    """Carry · Ceramic mug with a full drink. Grip is the handle on +X."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.135, 0.155, 0.16, 0.16, 0.14, 0.135, 0.001],
             [0, 0, 0.025, 0.07, 0.36, 0.36, 0.08, 0.07], color, n=28)
    f.torus((0, 0.36, 0), 0.15, 0.012, color, axis=(0, 1, 0))
    if drink:
        f.drum((0, 0.31, 0), 0.138, 0.02, drink, axis=(0, 1, 0), bevel=0.02, n=24)
    f.torus((0.15, 0.2, 0), 0.1, 0.026, color, start=0.77, fraction=0.46, segments=18)
    return f.anchors(grip=(0.25, 0.2, 0), top=(0, 0.37, 0), rim=(0, 0.36, 0.15))


def water_bottle(m, o, *, yaw=0, scale=1, color="#49b6d6"):
    """Carry · Reusable bottle with a screw cap and carry loop."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.12, 0.14, 0.14, 0.13, 0.07, 0.07, 0.001],
             [0, 0, 0.03, 0.46, 0.54, 0.63, 0.66, 0.66], color, n=24)
    f.drum((0, 0.71, 0), 0.085, 0.12, INK, axis=(0, 1, 0), n=20)
    f.torus((0, 0.8, 0), 0.06, 0.016, INK, axis=(1, 0, 0), fraction=0.5, start=0.5)
    f.drum((0, 0.26, 0), 0.143, 0.16, WHITE, axis=(0, 1, 0), bevel=0.02, n=24)
    return f.anchors(grip=(0, 0.3, 0.14), top=(0, 0.77, 0))


def backpack(m, o, *, yaw=0, scale=1, color="#2f7fb8", trim=GOLD):
    """Carry · School backpack. Pocket faces +Z and straps face -Z. Grip is the top loop."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.56, 0), (0.86, 1.1, 0.46), color, radius=0.2, finish="fabric")
    f.rbox((0, 0.36, 0.24), (0.62, 0.5, 0.14), color, radius=0.07, finish="fabric")
    f.rbox((0, 0.9, 0.06), (0.9, 0.42, 0.5), color, radius=0.2, finish="fabric")
    f.tube([(-0.3, 0.6, 0.315), (0, 0.62, 0.32), (0.3, 0.6, 0.315)], 0.012, trim,
           axis=(0, 1, 0))
    f.ball((0.3, 0.57, 0.32), (0.022, 0.05, 0.02), trim)
    f.tube([(-0.36, 0.72, 0.2), (-0.25, 0.76, 0.3), (0.25, 0.76, 0.3), (0.36, 0.72, 0.2)],
           0.012, trim, axis=(0, 1, 0))
    f.rbox((0, 0.86, 0.3), (0.2, 0.1, 0.03), trim, radius=0.015)
    for d in (-1, 1):
        f.rbox((d * 0.46, 0.34, 0.02), (0.08, 0.4, 0.3), INK, radius=0.04, finish="fabric")
        f.tube([(d * 0.2, 1.02, -0.2), (d * 0.3, 0.8, -0.34), (d * 0.3, 0.4, -0.33),
                (d * 0.26, 0.12, -0.2)], 0.045, INK, axis=(1, 0, 0), finish="fabric")
    f.torus((0, 1.1, -0.08), 0.1, 0.028, INK, fraction=0.5, start=0)
    return f.anchors(grip=(0, 1.2, -0.08), back=(0, 0.62, -0.26), top=(0, 1.12, 0))


def ball(m, o, *, yaw=0, scale=1, color=WHITE, patch=INK, radius=0.34):
    """Carry · Football with dark panels. Origin under the ball."""
    f = Frame(m, o, yaw, scale)
    r = radius
    f.ball((0, r, 0), r, color)
    g = (1 + 5**0.5) / 2
    for x, y, z in [(0, 1, g), (0, -1, g), (0, 1, -g), (0, -1, -g), (1, g, 0), (-1, g, 0),
                    (1, -g, 0), (-1, -g, 0), (g, 0, 1), (g, 0, -1), (-g, 0, 1), (-g, 0, -1)]:
        n = V(x, y, z) / np.linalg.norm((x, y, z))
        R = np.column_stack((np.cross(n, [0.3, 0.9, 0.2]), n, [0, 0, 0]))
        R[:, 0] /= np.linalg.norm(R[:, 0])
        R[:, 2] = np.cross(R[:, 0], R[:, 1])
        f.ball(V(0, r, 0) + n * r * 0.93, (0.3 * r, 0.09 * r, 0.3 * r), patch, R)
    return f.anchors(grip=(0, r, 0), top=(0, 2 * r, 0))


def door_key(m, o, *, yaw=0, scale=1, color=GOLD):
    """Carry · House key lying flat along X with a ring. Grip is the bow."""
    f = Frame(m, o, yaw, scale)
    y = 0.025
    f.torus((-0.2, y, 0), 0.1, 0.03, color, axis=(0, 1, 0), finish="metal")
    f.capsule((-0.1, y, 0), (0.3, y, 0), 0.025, color, finish="metal")
    for x, d in ((0.16, 0.09), (0.23, 0.06), (0.29, 0.1)):
        f.rbox((x, y, d / 2), (0.045, 0.04, d), color, radius=0.012, finish="metal")
    f.torus((-0.36, y, 0), 0.09, 0.012, STEEL, axis=(0, 1, 0), finish="metal")
    return f.anchors(grip=(-0.2, y, 0), tip=(0.32, y, 0))


def envelope(m, o, *, yaw=0, scale=1, color=PAPER, seal=RED, upright=True):
    """Carry · Sealed letter. upright=False lays it flat. Grip is the lower edge."""
    f = Frame(m, o, yaw, scale)
    if not upright:
        # Lie on the back face with the flap up, still centered on the origin.
        f.origin = f.point((0, 0.0175, 0.21))
        f.axes = f.axes @ tilt(-pi / 2)
    f.rbox((0, 0.21, 0), (0.64, 0.42, 0.035), color, radius=0.017)
    for d in (-1, 1):
        f.capsule((d * 0.31, 0.41, 0.02), (0, 0.2, 0.022), 0.006, "#c9b48c")
        f.capsule((d * 0.31, 0.01, 0.02), (d * 0.08, 0.17, 0.022), 0.005, "#d8c6a0")
    f.ball((0, 0.2, 0.022), (0.055, 0.055, 0.014), seal)
    for i in range(3):
        f.box((0.02, 0.26 - 0.05 * i, -0.019), (0.3 - 0.06 * i, 0.012, 0.004), "#9aa7b5")
    f.box((0.23, 0.33, -0.019), (0.09, 0.1, 0.004), SKY)
    return f.anchors(grip=(0, 0.03, 0), center=(0, 0.21, 0.02))


def umbrella(m, o, *, yaw=0, scale=1, color=RED, open=True):
    """Carry · Umbrella held upright by its crook handle. open=False furls it."""
    f = Frame(m, o, yaw, scale)
    f.capsule((0, 0.16, 0), (0, 2.5, 0), 0.022, STEEL, finish="metal")
    f.tube([(0, 0.22, 0), (0, 0.06, 0), (0.07, 0.0, 0), (0.15, 0.06, 0), (0.15, 0.13, 0)],
           0.035, WOOD, finish="wood", samples=16)
    if open:
        u = np.linspace(0.02, 1, 9) * 1.2
        r, y = 1.45 * np.sin(u) / sin(1.2), 2.42 - 0.62 * (1 - np.cos(u)) / (1 - cos(1.2))
        a = np.linspace(0, 2 * pi, 49)
        scallop = 1 - 0.05 * (1 - np.abs(np.cos(4 * a))) * (u[:, None] / 1.2) ** 2
        grid = np.stack((r[:, None] * np.sin(a) * scallop, np.broadcast_to(y[:, None], (9, 49)),
                         r[:, None] * np.cos(a) * scallop), 2)
        f.surface(grid, color, finish="fabric", closed=True, flip=True, two_sided=True)
        for i in range(8):
            b = i * pi / 4
            tip = (1.45 * sin(b), 1.8, 1.45 * cos(b))
            f.ball(tip, 0.03, STEEL)
            f.line((0, 1.55, 0), (0.62 * tip[0], 2.2, 0.62 * tip[2]), 0.008, STEEL)
    else:
        f.turned((0, 0.5, 0), [0.05, 0.1, 0.085, 0.03], [0, 0.5, 1.4, 1.95], color, n=12,
                 finish="fabric")
        f.torus((0, 1.0, 0), 0.1, 0.014, INK, axis=(0, 1, 0))
    f.ball((0, 2.52, 0), 0.035, STEEL)
    return f.anchors(grip=(0, 0.3, 0), top=(0, 2.55, 0))


def balloon(m, o, *, yaw=0, scale=1, color=RED, string=1.9, sway=0.0):
    """Carry · Party balloon. Origin and grip are the lower end of the string."""
    f = Frame(m, o, yaw, scale)
    x = 0.25 * sway
    top = (x, string + 0.5, 0)
    f.tube([(0, 0, 0), (0.05 + 0.3 * x, string * 0.35, 0.03), (0.7 * x - 0.04, string * 0.7, 0),
            (x, string, 0)], 0.008, WHITE, samples=16, sides=6)
    f.turned((x, string, 0), [0.03, 0.05, 0.001], [-0.05, 0, 0.02], color, n=10)
    u = np.linspace(0, pi, 17)
    f.turned((x, string, 0), 0.42 * np.sin(u) ** 0.85 * (1 - 0.3 * np.cos(u / 2) ** 3) + 0.001,
             0.53 * (1 - np.cos(u)) , color, n=32)
    f.ball((x - 0.16, string + 0.76, 0.3), (0.06, 0.1, 0.03), WHITE, rot(-0.5) @ tilt(-0.3))
    return f.anchors(grip=(0, 0, 0), center=top, top=(x, string + 1.06, 0))


def photo_camera(m, o, *, yaw=0, scale=1, color=INK, flash=False):
    """Carry · Compact camera with the lens toward +Z. Grip is the right-hand side."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.2, 0), (0.62, 0.4, 0.2), color, radius=0.06)
    f.rbox((0, 0.2, 0.005), (0.63, 0.2, 0.2), STEEL, radius=0.03, finish="metal")
    f.rbox((0.06, 0.43, 0), (0.24, 0.1, 0.16), color, radius=0.04)
    f.drum((-0.02, 0.2, 0.15), 0.15, 0.14, INK, axis=(0, 0, 1), n=24)
    f.torus((-0.02, 0.2, 0.225), 0.13, 0.02, STEEL, finish="metal")
    f.ball((-0.02, 0.2, 0.215), (0.11, 0.11, 0.03), GLASS)
    f.ball((-0.06, 0.24, 0.24), (0.03, 0.03, 0.01), WHITE)
    f.drum((-0.2, 0.42, 0), 0.045, 0.05, RED, axis=(0, 1, 0), n=14)
    f.rbox((0.22, 0.34, 0.1), (0.1, 0.07, 0.02), LAMP, radius=0.01,
           finish="glow" if flash else "paint")
    f.rbox((0.06, 0.24, -0.105), (0.34, 0.22, 0.012), GLASS, radius=0.006)
    return f.anchors(grip=(-0.33, 0.2, 0), lens=(-0.02, 0.2, 0.24), top=(0, 0.48, 0))


def guitar(m, o, *, yaw=0, scale=1, color="#c98443"):
    """Carry · Acoustic guitar standing on its base. Grips: neck and body."""
    f = Frame(m, o, yaw, scale)
    for y, r in ((0.42, 0.42), (0.7, 0.29), (0.94, 0.32)):
        f.drum((0, y, 0), r, 0.2, color, axis=(0, 0, 1), finish="wood", bevel=0.1, n=40)
    f.drum((0, 0.8, 0.096), 0.12, 0.02, "#3a2416", axis=(0, 0, 1), n=24)
    f.torus((0, 0.8, 0.105), 0.135, 0.012, CREAM)
    f.rbox((0, 0.36, 0.11), (0.3, 0.05, 0.03), "#3a2416", radius=0.012)
    f.rbox((0, 1.62, 0.08), (0.12, 0.9, 0.06), "#5a3a26", radius=0.028, finish="wood")
    f.rbox((0, 2.16, 0.07), (0.17, 0.26, 0.05), "#3a2416", radius=0.025)
    for i in range(6):
        x = (i - 2.5) * 0.017
        f.line((x, 0.36, 0.125), (x, 2.05, 0.115), 0.0035, STEEL)
        f.ball(((-1) ** i * 0.1, 2.1 + 0.05 * (i // 2), 0.07), 0.022, STEEL)
    for i in range(7):
        f.box((0, 1.25 + i * 0.11, 0.112), (0.12, 0.008, 0.006), STEEL)
    return f.anchors(grip=(0, 1.6, 0.08), body=(0, 0.6, 0.1), top=(0, 2.3, 0.07))


def trophy(m, o, *, yaw=0, scale=1, color=GOLD):
    """Carry · Winner's cup with two handles on a plinth. Grip is the stem."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.09, 0), (0.46, 0.18, 0.46), "#3a2416", radius=0.03, finish="wood")
    f.box((0, 0.09, 0.232), (0.26, 0.08, 0.006), color, finish="metal")
    f.turned((0, 0.18, 0), [0.001, 0.17, 0.13, 0.05, 0.045, 0.07, 0.2, 0.27, 0.29, 0.27,
                            0.25, 0.22, 0.001],
             [0, 0, 0.05, 0.1, 0.26, 0.32, 0.42, 0.58, 0.78, 0.78, 0.6, 0.46, 0.44], color,
             n=32, finish="metal")
    for d in (-1, 1):
        f.torus((d * 0.3, 0.78, 0), 0.12, 0.025, color, start=0.25 if d < 0 else 0.75,
                fraction=0.5, finish="metal", segments=18)
    return f.anchors(grip=(0, 0.4, 0), top=(0, 0.97, 0), cup=(0, 0.66, 0))


def coin(m, o, *, yaw=0, scale=1, color=GOLD, upright=True):
    """Money · Large coin with a raised rim and star. upright=False lays it flat."""
    f = Frame(m, o, yaw, scale)
    axis = (0, 0, 1) if upright else (0, 1, 0)
    c = (0, 0.2, 0) if upright else (0, 0.025, 0)
    f.drum(c, 0.2, 0.05, color, axis=axis, finish="metal", bevel=0.08, n=36)
    for s in (-1, 1):
        p = V(*c) + V(*axis) * s * 0.026
        f.torus(p, 0.165, 0.014, color, axis=axis, finish="metal")
        for i in range(5):
            a = i * 2 * pi / 5
            q = V(0.085 * sin(a), 0.085 * cos(a), 0) if upright else V(0.085 * sin(a), 0, 0.085 * cos(a))
            f.capsule(p, p + q, 0.016, color, r2=0.004, finish="metal")
    return f.anchors(grip=c, top=(0, 0.4 if upright else 0.05, 0))


def cash_stack(m, o, *, yaw=0, scale=1, color="#5fae6e", notes=6):
    """Money · Banded stack of banknotes. Grip is the middle of the stack."""
    f = Frame(m, o, yaw, scale)
    h = 0.022 * notes
    for i in range(notes):
        f.box((0.006 * sin(i * 2.1), 0.011 + 0.022 * i, 0.005 * cos(i * 1.3)),
              (0.74, 0.02, 0.34), color if i % 2 else "#6fc07e")
    f.box((0, h + 0.001, 0), (0.6, 0.002, 0.24), "#4a9159")
    f.ball((0, h, 0), (0.085, 0.006, 0.085), CREAM)
    f.box((0.12, h / 2, 0), (0.12, h + 0.012, 0.35), PAPER)
    return f.anchors(grip=(0, h / 2, 0), top=(0, h, 0))


def piggy_bank(m, o, *, yaw=0, scale=1, color="#f29bb0"):
    """Money · Piggy bank facing +Z with a coin slot. Returns the slot anchor."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.5, 0), (0.42, 0.38, 0.54), color)
    f.ball((0, 0.52, 0.5), (0.2, 0.19, 0.16), color)
    f.drum((0, 0.5, 0.64), 0.11, 0.08, "#e57f99", axis=(0, 0, 1), n=20)
    for d in (-1, 1):
        f.ball((d * 0.04, 0.5, 0.682), (0.016, 0.028, 0.008), INK)
        f.ball((d * 0.15, 0.66, 0.56), (0.035, 0.045, 0.02), INK)
        f.ball((d * 0.16, 0.675, 0.576), 0.012, WHITE)
        f.ball((d * 0.2, 0.82, 0.36), (0.09, 0.14, 0.04), color, roll(-d * 0.5) @ tilt(0.3))
        for z in (-0.28, 0.28):
            f.capsule((d * 0.22, 0.26, z), (d * 0.23, 0.06, z), 0.085, color, r2=0.075)
            f.drum((d * 0.23, 0.02, z), 0.075, 0.04, "#e57f99", axis=(0, 1, 0), n=14)
    f.rbox((0, 0.875, -0.05), (0.05, 0.03, 0.24), INK, radius=0.014)
    f.tube([(0, 0.56, -0.53), (0.06, 0.66, -0.6), (-0.04, 0.72, -0.62), (0, 0.78, -0.58)],
           0.02, "#e57f99", samples=14)
    return f.anchors(slot=(0, 0.9, -0.05), grip=(0, 0.5, 0), top=(0, 0.88, 0))


# Tools and break-in kit ---------------------------------------------------------


def wrench(m, o, *, yaw=0, scale=1, color=STEEL):
    """Tools · Open-ended spanner lying flat along X. Grip is the shaft, jaw is at +X."""
    f = Frame(m, o, yaw, scale)
    y = 0.035
    f.rbox((0, y, 0), (0.6, 0.05, 0.1), color, radius=0.024, finish="metal")
    f.torus((0.37, y, 0), 0.09, 0.04, color, axis=(0, 1, 0), fraction=0.72, start=0.39,
            finish="metal", flat=0.75)
    f.torus((-0.36, y, 0), 0.075, 0.036, color, axis=(0, 1, 0), finish="metal", flat=0.75)
    f.rbox((0, y + 0.027, 0), (0.3, 0.006, 0.04), INK, radius=0.003)
    return f.anchors(grip=(0, y, 0), jaw=(0.46, y, 0), top=(0, 2 * y, 0))


def screwdriver(m, o, *, yaw=0, scale=1, color="#f08a24"):
    """Tools · Screwdriver lying flat along X. Grip is the handle, tip is at +X."""
    f = Frame(m, o, yaw, scale)
    y = 0.06
    f.capsule((-0.3, y, 0), (-0.06, y, 0), 0.058, color, r2=0.05, finish="gloss")
    for x in (-0.25, -0.18, -0.11):
        f.torus((x, y, 0), 0.058, 0.006, INK, axis=(1, 0, 0))
    f.drum((-0.01, y, 0), 0.04, 0.06, STEEL, finish="metal", n=16)
    f.capsule((0.02, y, 0), (0.4, y, 0), 0.02, STEEL, finish="metal")
    f.rbox((0.43, y, 0), (0.07, 0.014, 0.05), STEEL, radius=0.006, finish="metal")
    return f.anchors(grip=(-0.18, y, 0), tip=(0.465, y, 0), top=(-0.18, 2 * y, 0))


def hammer(m, o, *, yaw=0, scale=1, color=RED):
    """Tools · Claw hammer lying flat along X. Grip is the sleeve, head strikes toward +Z."""
    f = Frame(m, o, yaw, scale)
    y = 0.075
    f.capsule((-0.48, y, 0), (0.3, y, 0), 0.04, WOOD, finish="wood")
    f.capsule((-0.48, y, 0), (-0.16, y, 0), 0.05, color)
    f.torus((-0.16, y, 0), 0.05, 0.008, INK, axis=(1, 0, 0))
    f.drum((0.33, y, 0.02), 0.07, 0.3, STEEL, axis=(0, 0, 1), finish="metal", n=20)
    f.drum((0.33, y, 0.19), 0.075, 0.06, STEEL, axis=(0, 0, 1), bevel=0.3, finish="metal", n=20)
    f.capsule((0.33, y, -0.12), (0.25, y, -0.32), 0.055, STEEL, r2=0.022, finish="metal")
    return f.anchors(grip=(-0.32, y, 0), head=(0.33, y, 0.22), claw=(0.25, y, -0.33),
                     top=(0.33, 2 * y, 0))


def crowbar(m, o, *, yaw=0, scale=1, color="#d0453a"):
    """Tools · Wrecking bar lying flat along X with the hook curling toward +Z."""
    f = Frame(m, o, yaw, scale)
    y = 0.045
    f.tube([(-0.62, y, 0), (0.1, y, 0), (0.5, y, 0), (0.66, y, 0.06), (0.71, y, 0.2)],
           0.042, color, axis=(0, 1, 0), finish="metal")
    f.capsule((0.71, y, 0.2), (0.64, y, 0.36), 0.042, STEEL, r2=0.016, finish="metal")
    f.capsule((-0.62, y, 0), (-0.76, y, -0.06), 0.042, STEEL, r2=0.016, finish="metal")
    return f.anchors(grip=(-0.15, y, 0), tip=(0.63, y, 0.37), heel=(-0.77, y, -0.065),
                     top=(0, 2 * y, 0))


def lock_pick(m, o, *, yaw=0, scale=1, color="#1fb5a6"):
    """Tools · Lock pick lying along X with a hooked steel tip. Grip is the handle."""
    f = Frame(m, o, yaw, scale)
    y = 0.036
    f.capsule((-0.2, y, 0), (0.04, y, 0), 0.036, color, r2=0.03)
    f.torus((-0.2, y, 0), 0.036, 0.007, INK, axis=(1, 0, 0))
    f.capsule((0.04, y, 0), (0.42, y, 0), 0.012, STEEL, finish="metal")
    f.capsule((0.42, y, 0), (0.455, y + 0.045, 0), 0.011, STEEL, finish="metal")
    return f.anchors(grip=(-0.08, y, 0), tip=(0.455, y + 0.05, 0), top=(-0.08, 2 * y, 0))


def flashlight(m, o, *, yaw=0, scale=1, color="#f2b632", lit=True):
    """Tools · Hand torch lying along X, lens toward +X. lit=False switches the lens off."""
    f = Frame(m, o, yaw, scale)
    y = 0.095
    f.drum((-0.08, y, 0), 0.062, 0.5, color, finish="gloss", n=24)
    for x in (-0.26, -0.2, -0.14):
        f.torus((x, y, 0), 0.063, 0.006, INK, axis=(1, 0, 0))
    f.drum((0.23, y, 0), 0.095, 0.16, INK, bevel=0.3, n=24)
    f.torus((0.31, y, 0), 0.082, 0.014, STEEL, axis=(1, 0, 0), finish="metal")
    f.ball((0.305, y, 0), (0.02, 0.075, 0.075), LAMP if lit else GLASS,
           finish="glow" if lit else "gloss")
    f.rbox((0.0, y + 0.066, 0), (0.1, 0.034, 0.045), RED, radius=0.014)
    f.drum((-0.345, y, 0), 0.05, 0.04, INK, n=20)
    return f.anchors(grip=(-0.1, y, 0), lens=(0.33, y, 0), aim=(1.33, y, 0),
                     top=(0.23, 2 * y, 0))


def toolbox(m, o, *, yaw=0, scale=1, color="#c9372f", open=0.0, tools=True):
    """Tools · Metal toolbox. open swings the lid from 0 to 1 and shows the tray. Grip is the lid handle."""
    if not 0 <= open <= 1:
        raise ValueError("Expected open between 0 and 1")
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.22, 0), (1.1, 0.4, 0.56), color, radius=0.05, finish="metal")
    for x in (-0.44, 0.44):
        for z in (-0.2, 0.2):
            f.rbox((x, 0.015, z), (0.12, 0.03, 0.1), INK, radius=0.012)
    f.rbox((0, 0.2, 0.283), (0.46, 0.16, 0.008), PAPER, radius=0.004)
    for y in (0.23, 0.17):
        f.rbox((0, y, 0.288), (0.34, 0.02, 0.004), INK, radius=0.002)
    L = tilt(-1.9 * open)
    hinge = V(0, 0.42, -0.28)

    def on(x, y, z):
        return hinge + L @ V(x, y, z)

    f.rbox(on(0, 0.07, 0.28), (1.12, 0.14, 0.58), color, L, radius=0.05, finish="metal")
    f.rbox(on(0, 0.142, 0.28), (0.7, 0.012, 0.2), INK, L, radius=0.006)
    for x in (-0.36, 0.36):
        f.rbox(on(x, 0.03, 0.575), (0.1, 0.1, 0.03), GOLD, L, radius=0.012, finish="metal")
        f.rbox((x, 0.36, 0.285), (0.1, 0.06, 0.03), GOLD, radius=0.012, finish="metal")
    f.tube([on(-0.24, 0.14, 0.28), on(-0.24, 0.3, 0.28), on(0.24, 0.3, 0.28),
            on(0.24, 0.14, 0.28)], 0.034, INK, axis=L @ V(0, 0, 1))
    f.drum((0, 0.42, -0.285), 0.022, 0.8, STEEL, finish="metal", n=10)
    out = f.anchors(grip=on(0, 0.3, 0.28), tray=(0, 0.46, 0), front=(0, 0.2, 0.3),
                    top=on(0, 0.33, 0.28))
    if open > 0.15:
        f.rbox((0, 0.415, 0), (1.0, 0.03, 0.46), "#4a5361", radius=0.012, finish="metal")
        if tools:
            f.place(wrench, (-0.18, 0.43, 0.1), 0.72, 0.1)
            f.place(screwdriver, (0.04, 0.43, -0.1), 0.72, -0.06)
    return out


def duffel_bag(m, o, *, yaw=0, scale=1, color="#3d5a80", open=0.0):
    """Carry · Soft holdall lying along X. open unzips the top from 0 to 1. Grip is the handles."""
    if not 0 <= open <= 1:
        raise ValueError("Expected open between 0 and 1")
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.3, 0), (1.35, 0.6, 0.62), color, radius=0.24, finish="fabric")
    for d in (-1, 1):
        f.tube([(d * 0.66, 0.4, -0.11), (d * 0.75, 0.4, 0), (d * 0.66, 0.4, 0.11)], 0.028, INK,
               axis=(0, 1, 0), finish="fabric")
        for z in (-0.312, 0.312):
            f.rbox((d * 0.3, 0.3, z), (0.085, 0.52, 0.02), INK, radius=0.009, finish="fabric")
        f.tube([(d * 0.3, 0.56, -0.2), (d * 0.3, 0.8, -0.07), (d * 0.3, 0.8, 0.07),
                (d * 0.3, 0.56, 0.2)], 0.03, INK, axis=(1, 0, 0), finish="fabric")
    f.rbox((0, 0.81, 0), (0.56, 0.07, 0.2), INK, radius=0.035, finish="fabric")
    gap = 0.05 + 0.22 * open
    if open > 0.05:
        f.rbox((0, 0.6, 0), (1.0, 0.016, gap), "#141c2b", radius=0.007)
    for s in (-1, 1):
        f.rbox((0, 0.603, s * gap / 2), (1.02, 0.012, 0.02), GOLD, radius=0.005)
    f.rbox((0.5 - open, 0.615, 0), (0.07, 0.03, 0.05), GOLD, radius=0.012, finish="metal")
    f.rbox((0, 0.3, 0.314), (0.2, 0.12, 0.008), PAPER, radius=0.004)
    return f.anchors(grip=(0, 0.85, 0), top=(0, 0.86, 0), opening=(0, 0.62, 0),
                     left=(-0.7, 0.3, 0), right=(0.7, 0.3, 0))


def boots(m, o, *, yaw=0, scale=1, color="#f2c318", pair=True):
    """Wear · Rubber boots standing toes toward +Z. pair=False draws one. Grip is a boot top."""
    f = Frame(m, o, yaw, scale)
    tops = []
    for d in ((-1, 1) if pair else (0,)):
        b = Frame(m, f.point((d * 0.15, 0, 0)), yaw - d * 0.14, scale)
        b.rbox((0, 0.016, 0.06), (0.2, 0.032, 0.42), INK, radius=0.015)
        b.rbox((0, 0.1, 0.08), (0.215, 0.16, 0.4), color, radius=0.075, finish="gloss")
        b.turned((0, 0.03, -0.04), *soften([0.001, 0.095, 0.1, 0.105, 0.115, 0.118, 0.001],
                                           [0, 0, 0.19, 0.37, 0.49, 0.53, 0.53]), color,
                 finish="gloss", n=24)
        b.torus((0, 0.555, -0.04), 0.112, 0.016, INK, axis=(0, 1, 0))
        b.torus((0, 0.3, -0.04), 0.104, 0.007, INK, axis=(0, 1, 0))
        tops.append(b.point((0, 0.56, -0.04)))
    out = f.anchors(top=(0, 0.57, 0))
    out.update(grip=tops[-1], left=tops[0], right=tops[-1])
    return out


def banknotes(m, o, *, yaw=0, scale=1, color="#5fae6e", count=3, fan=0.3):
    """Money · Fan of banknotes held upright by the lower edge, faces toward +Z."""
    if count < 1:
        raise ValueError("Expected at least one note")
    f = Frame(m, o, yaw, scale)
    for i in range(int(count)):
        u = i - (count - 1) / 2
        R = roll(-fan * u)
        z = 0.012 * i
        c = V(0.03 * u, 0.04, z) + R @ V(0, 0.15, 0)
        f.rbox(c, (0.54, 0.28, 0.01), color if i % 2 else "#6fc07e", R, radius=0.004)
        f.rbox(c + V(0, 0, 0.006), (0.44, 0.2, 0.003), "#4a9159", R, radius=0.0015)
        f.ball(c + V(0, 0, 0.008), (0.075, 0.075, 0.003), CREAM, R)
    return f.anchors(grip=(0, 0.05, 0), top=(0, 0.34, 0), center=(0, 0.19, 0.012 * count))


def dropped_phone(m, o, *, yaw=0, scale=1, color=INK, lit=True, face_down=False):
    """Devices · Phone lying flat, top toward -Z. lit shows a message. face_down hides the screen."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.026, 0), (0.36, 0.052, 0.72), color, radius=0.024, finish="gloss")
    for x, z, w in ((0.183, -0.1, 0.1), (-0.183, -0.14, 0.06)):
        f.rbox((x, 0.026, z), (0.008, 0.02, w), STEEL, radius=0.004)
    if face_down:
        f.rbox((-0.09, 0.056, -0.24), (0.11, 0.016, 0.14), color, radius=0.008, finish="gloss")
        for z in (-0.27, -0.21):
            f.ball((-0.09, 0.064, z), (0.028, 0.008, 0.028), STEEL)
            f.ball((-0.09, 0.069, z), (0.015, 0.005, 0.015), "#0d1626")
    else:
        f.rbox((0, 0.053, 0), (0.31, 0.004, 0.66), "#6fa8dc" if lit else "#0d1626",
               radius=0.002, finish="glow" if lit else "gloss")
        if lit:
            f.rbox((0, 0.056, -0.28), (0.1, 0.002, 0.03), INK, radius=0.001, finish="glow")
            f.rbox((0, 0.056, -0.06), (0.26, 0.002, 0.2), WHITE, radius=0.001, finish="glow")
            f.rbox((-0.085, 0.058, -0.12), (0.05, 0.002, 0.05), GREEN, radius=0.001,
                   finish="glow")
            for z, w in ((-0.125, 0.11), (-0.06, 0.2), (-0.01, 0.15)):
                f.rbox((0.13 - w / 2 if z < -0.1 else -0.1 + w / 2, 0.058, z),
                       (w, 0.002, 0.022), INK, radius=0.001, finish="glow")
    return f.anchors(grip=(0, 0.026, 0), screen=(0, 0.056, 0), top=(0, 0.056, -0.36))


# Home --------------------------------------------------------------------------


def table_lamp(m, o, *, yaw=0, scale=1, color="#3f8fb5", lit=True):
    """Home · Bedside lamp with a fabric shade. lit=False switches the glow off."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.26, 0.26, 0.1, 0.06, 0.05, 0.05], [0, 0, 0.05, 0.12, 0.3, 0.5, 0.92],
             color, n=28)
    f.ball((0, 0.36, 0), (0.13, 0.16, 0.13), color)
    f.ball((0, 1.0, 0), (0.1, 0.13, 0.1), LAMP, finish="glow" if lit else "paint")
    shade = "#ffe2a0" if lit else CREAM
    f.turned((0, 0.86, 0), [0.4, 0.26], [0, 0.46], shade, n=32,
             finish="glow" if lit else "fabric")
    f.turned((0, 0.86, 0), [0.39, 0.25], [0, 0.46], CREAM, n=32, finish="fabric")
    for y, r in ((0.86, 0.4), (1.32, 0.26)):
        f.torus((0, y, 0), r, 0.012, CREAM, axis=(0, 1, 0))
    return f.anchors(bulb=(0, 1.0, 0), top=(0, 1.33, 0), switch=(0.2, 0.3, 0))


def bed(m, o, *, yaw=0, scale=1, color="#4f86c6", made=True):
    """Home · Single bed with the pillow at -Z. Returns pillow, top and side anchors."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.5, 0), (2.5, 0.42, 4.3), WOOD, radius=0.08, finish="wood")
    for x in (-1.1, 1.1):
        for z in (-2.0, 2.0):
            f.rbox((x, 0.15, z), (0.2, 0.3, 0.2), "#7a4a2b", radius=0.05, finish="wood")
    f.rbox((0, 1.45, -2.2), (2.6, 2.3, 0.2), WOOD, radius=0.1, finish="wood")
    f.rbox((0, 1.5, -2.09), (2.0, 1.5, 0.03), "#c98a57", radius=0.015, finish="wood")
    f.rbox((0, 0.75, 2.2), (2.6, 0.9, 0.16), WOOD, radius=0.08, finish="wood")
    f.rbox((0, 0.9, 0), (2.3, 0.44, 4.1), WHITE, radius=0.16, finish="fabric")
    f.rbox((0, 1.2, -1.5), (1.5, 0.26, 0.8), WHITE, radius=0.13, finish="fabric")
    if made:
        f.rbox((0, 0.95, 0.55), (2.4, 0.46, 3.0), color, radius=0.18, finish="fabric")
        f.rbox((0, 1.16, -0.86), (2.42, 0.1, 0.5), WHITE, radius=0.05, finish="fabric")
    else:
        f.rbox((0.3, 1.0, 1.1), (1.9, 0.5, 1.7), color, tilt(0.05) @ rot(0.25), radius=0.22,
               finish="fabric")
    return f.anchors(pillow=(0, 1.33, -1.5), top=(0, 1.18, 0), side=(1.6, 0, 0),
                     foot=(0, 0, 2.7))


# Seven-segment strokes (x, y, width, height) and the strokes each digit lights, top first.
_SEGMENTS = ((0, 0.2, 0.16, 0.045), (0.09, 0.1, 0.045, 0.18), (0.09, -0.1, 0.045, 0.18),
             (0, -0.2, 0.16, 0.045), (-0.09, -0.1, 0.045, 0.18), (-0.09, 0.1, 0.045, 0.18),
             (0, 0, 0.16, 0.045))
_DIGITS = (0b0111111, 0b0000110, 0b1011011, 0b1001111, 0b1100110, 0b1101101, 0b1111101,
           0b0000111, 0b1111111, 0b1101111)


def door(m, o, *, yaw=0, scale=1, color="#b8683c", open=0.0, frame=WHITE, number="", key=None):
    """Home · Hinged door in a frame. open swings it toward +Z. number adds a plaque, key a key in the lock."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.rbox((d * 1.16, 2.2, 0), (0.22, 4.4, 0.34), frame, radius=0.04)
    f.rbox((0, 4.5, 0), (2.54, 0.24, 0.34), frame, radius=0.04)
    f.rbox((0, 0.03, 0), (2.1, 0.06, 0.34), "#8f8f95", radius=0.02)
    hinge, R = V(-1.03, 0, 0), rot(-open)

    def at(x, y, z):
        return hinge + R @ V(x, y, z)

    f.rbox(at(1.03, 2.22, 0), (2.04, 4.28, 0.12), color, R, radius=0.03, finish="wood")
    for s in (-1, 1):
        for y, h in ((3.2, 1.7), (1.2, 1.6)):
            f.rbox(at(1.03, y, s * 0.062), (1.5, h, 0.02), "#a05a33", R, radius=0.01,
                   finish="wood")
            f.rbox(at(1.03, y, s * 0.07), (1.3, h - 0.2, 0.012), color, R, radius=0.006,
                   finish="wood")
        f.ball(at(1.82, 2.1, s * 0.13), 0.075, GOLD, finish="metal")
        f.drum(at(1.82, 2.1, s * 0.075), 0.05, 0.04, GOLD, axis=R @ V(0, 0, 1), finish="metal",
               n=14)
        f.ball(at(1.82, 1.86, s * 0.065), (0.02, 0.035, 0.01), INK)
    for y in (0.6, 3.8):
        f.drum((-1.04, y, 0.07), 0.03, 0.3, STEEL, axis=(0, 1, 0), finish="metal", n=10)
    digits = str(number)
    if digits:
        if not digits.isdigit():
            raise ValueError("Door number must be digits")
        step = 0.3
        f.rbox(at(1.03, 3.72, 0.078), (0.3 + step * len(digits), 0.62, 0.03), INK, R,
               radius=0.014)
        for i, d in enumerate(digits):
            x = 1.03 + step * (i - (len(digits) - 1) / 2)
            for j, (u, v, w, h) in enumerate(_SEGMENTS):
                if _DIGITS[int(d)] >> j & 1:
                    f.rbox(at(x + u, 3.72 + v, 0.096), (w, h, 0.012), GOLD, R, radius=0.005,
                           finish="metal")
    if key is not None:
        hole = (1.82, 1.86, 0.065)
        f.capsule(at(*hole), at(1.82, 1.86, 0.25), 0.024, GOLD, finish="metal")
        f.torus(at(1.82, 1.86, 0.34), 0.085, 0.03, GOLD, axis=R @ V(cos(key), sin(key), 0),
                finish="metal")
    return f.anchors(handle=at(1.82, 2.1, 0.2), back_handle=at(1.82, 2.1, -0.2),
                     threshold=(0, 0, 0), front=(0, 0, 1.4), back=(0, 0, -1.4),
                     top=(0, 4.62, 0), lock=at(1.82, 1.86, 0.34), number=at(1.03, 3.72, 0.1))


def house_window(m, o, *, yaw=0, scale=1, color=WHITE, curtains="#e9604a", night=False):
    """Home · Wall window with four panes, a sill and tied curtains. Origin at the sill."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 1.3, -0.03), (2.2, 2.4, 0.04), "#1d2b4a" if night else SKY, radius=0.02)
    if night:
        for x, y in ((-0.6, 1.9), (0.4, 2.1), (0.7, 1.2), (-0.3, 0.9)):
            f.ball((x, y, 0), 0.025, LAMP, finish="glow")
        f.ball((0.55, 1.75, 0), (0.16, 0.16, 0.02), LAMP, finish="glow")
    else:
        for x, y, r in ((-0.5, 1.8, 0.26), (-0.22, 1.86, 0.2), (0.55, 1.1, 0.22)):
            f.ball((x, y, -0.01), (r, r * 0.55, 0.02), WHITE)
    for d in (-1, 1):
        f.rbox((d * 1.14, 1.3, 0.02), (0.16, 2.6, 0.2), color, radius=0.04)
        f.rbox((0, 1.3 + d * 1.24, 0.02), (2.44, 0.16, 0.2), color, radius=0.04)
    f.rbox((0, 1.3, 0.02), (0.08, 2.4, 0.1), color, radius=0.03)
    f.rbox((0, 1.3, 0.02), (2.2, 0.08, 0.1), color, radius=0.03)
    f.rbox((0, 0.0, 0.14), (2.7, 0.1, 0.44), color, radius=0.04)
    if curtains:
        f.capsule((-1.5, 2.78, 0.2), (1.5, 2.78, 0.2), 0.03, WOOD, finish="wood")
        for d in (-1, 1):
            f.ball((d * 1.52, 2.78, 0.2), 0.06, WOOD)
            u = np.linspace(0, 1, 13)[:, None]
            a = np.linspace(0, 1, 15)[None, :]
            width = 0.75 - 0.5 * np.sin(pi * np.clip(u * 1.15, 0, 1)) ** 2 * 0.9
            x = d * (1.42 - width * a)
            grid = np.stack((x, 2.76 - 2.6 * u + 0 * a, 0.2 + 0.05 * np.sin(a * 5 * pi) * (1 - 0.6 * np.sin(pi * u) ** 2)), 2)
            f.surface(grid, curtains, finish="fabric", two_sided=True, flip=d > 0)
            f.torus((d * 1.3, 1.45, 0.2), 0.1, 0.025, GOLD, axis=(0, 1, 0))
    return f.anchors(center=(0, 1.3, 0), sill=(0, 0.06, 0.2), top=(0, 2.7, 0))


def bookshelf(m, o, *, yaw=0, scale=1, color=WOOD, shelves=4):
    """Home · Open bookcase filled with a fixed, varied row of books per shelf."""
    f = Frame(m, o, yaw, scale)
    h = 0.92 * shelves + 0.2
    for d in (-1, 1):
        f.rbox((d * 1.04, h / 2, 0), (0.12, h, 0.62), color, radius=0.03, finish="wood")
    f.rbox((0, h / 2, -0.28), (2.0, h - 0.05, 0.05), "#8a5330", radius=0.02, finish="wood")
    f.rbox((0, h - 0.04, 0), (2.3, 0.1, 0.7), color, radius=0.04, finish="wood")
    rng = np.random.default_rng(11)
    tones = (RED, "#2f7fb8", GOLD, GREEN, "#7c5aa6", "#e98b3a", CREAM, INK)
    levels = []
    for i in range(shelves):
        y = 0.1 + 0.92 * i
        f.rbox((0, y, 0), (1.98, 0.09, 0.6), color, radius=0.03, finish="wood")
        levels.append(f.point((0, y + 0.045, 0.05)))
        x = -0.94
        while x < 0.72:
            w, t = rng.uniform(0.09, 0.2), rng.uniform(0.5, 0.74)
            c = tones[rng.integers(len(tones))]
            if rng.random() < 0.12 and x < 0.4:
                f.rbox((x + t / 2, y + 0.045 + w / 2, 0.02), (t, w, 0.44), c, radius=0.02)
                x += t + 0.03
                continue
            f.rbox((x + w / 2, y + 0.045 + t / 2, 0.02), (w, t, 0.44), c, radius=0.02)
            f.box((x + w / 2, y + 0.045 + t * 0.78, 0.243), (w * 0.7, 0.03, 0.004), CREAM)
            x += w + 0.008
    return {"levels": levels, "top": f.point((0, h + 0.01, 0))}


def potted_plant(m, o, *, yaw=0, scale=1, color=LEAF, pot="#c9683f"):
    """Home · Leafy house plant in a terracotta pot."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.2, 0.3, 0.33, 0.33, 0.28, 0.001],
             [0, 0, 0.42, 0.42, 0.52, 0.52, 0.5], pot, n=28, crisp=True)
    f.drum((0, 0.49, 0), 0.28, 0.04, "#4a3020", axis=(0, 1, 0), bevel=0.02, n=24)
    for i in range(9):
        a = i * 2.4
        lean = 0.35 + 0.5 * (i % 3) / 2
        length = 0.75 + 0.22 * ((i * 5) % 4) / 3
        R = rot(a) @ tilt(lean)
        tip = R @ V(0, length, 0)
        f.capsule((0, 0.5, 0), V(0, 0.5, 0) + tip * 0.6, 0.014, DARK_LEAF)
        f.ball(V(0, 0.5, 0) + tip * 0.78, (0.15, length * 0.36, 0.03),
               color if i % 2 else DARK_LEAF, R)
    return f.anchors(top=(0, 1.5, 0), grip=(0, 0.3, 0.3))


def picture_frame(m, o, *, yaw=0, scale=1, color=GOLD, landscape=True):
    """Home · Framed landscape picture. Hang it or stand it on its lower edge."""
    f = Frame(m, o, yaw, scale)
    w, h = (1.3, 0.95) if landscape else (0.95, 1.3)
    f.rbox((0, h / 2, 0), (w, h, 0.07), color, radius=0.03, finish="wood")
    f.box((0, h / 2, 0.036), (w - 0.2, h - 0.2, 0.006), SKY)
    f.ball((0, 0.1 + 0.16 * h, 0.04), (0.4 * w, 0.14 * h, 0.008), LEAF)
    f.ball((-0.2 * w, 0.1 + 0.2 * h, 0.041), (0.22 * w, 0.2 * h, 0.008), DARK_LEAF)
    f.ball((0.22 * w, 0.7 * h, 0.04), (0.08, 0.08, 0.008), GOLD)
    f.box((0, h / 2, -0.036), (w - 0.1, h - 0.1, 0.004), "#6a4a34")
    return f.anchors(center=(0, h / 2, 0.04), grip=(0, 0.05, 0), top=(0, h, 0))


# Outdoors ----------------------------------------------------------------------


def tree(m, o, *, yaw=0, scale=1, color=LEAF, height=6.0, fruit=None):
    """Outdoors · Round-crowned leafy tree. fruit takes a color for apples or blossom."""
    f = Frame(m, o, yaw, scale)
    s = height / 6
    f.turned((0, 0, 0), [0.001, 0.52 * s, 0.34 * s, 0.26 * s, 0.22 * s, 0.001],
             [0, 0, 0.5 * s, 1.6 * s, 3.3 * s, 3.4 * s], BARK, n=18, finish="wood")
    for a, tilt_, r in ((0.4, 0.75, 0.13), (2.5, 0.7, 0.12), (4.4, 0.8, 0.11)):
        tip = rot(a) @ tilt(tilt_) @ V(0, 1.5 * s, 0)
        f.capsule((0, 2.5 * s, 0), V(0, 2.5 * s, 0) + tip, r * s, BARK, r2=0.06 * s,
                  finish="wood")
    blobs = [(0, 4.4, 0, 1.75), (-1.15, 3.9, 0.3, 1.2), (1.2, 3.85, -0.2, 1.25),
             (0.2, 3.75, 1.1, 1.15), (-0.3, 3.8, -1.15, 1.15), (0.5, 5.3, 0.2, 1.1),
             (-0.7, 5.0, -0.3, 1.0)]
    for i, (x, y, z, r) in enumerate(blobs):
        f.ball((x * s, y * s, z * s), (r * s, r * 0.9 * s, r * s),
               color if i % 2 == 0 else DARK_LEAF if color == LEAF else color)
    if fruit:
        for i in range(12):
            a, b = i * 2.39996, 0.25 + 0.5 * ((i * 7) % 5) / 4
            p = V(sin(a) * cos(b), sin(b) * 0.9, cos(a) * cos(b)) * 1.8 * s
            f.ball(V(0, 4.3 * s, 0) + p * 1.02, 0.14 * s, fruit)
    return f.anchors(top=(0, 6.2 * s, 0), shade=(1.4 * s, 0, 1.0 * s), trunk=(0, 1.4 * s, 0.3 * s))


def bush(m, o, *, yaw=0, scale=1, color=LEAF, flowers=None):
    """Outdoors · Low rounded shrub. flowers takes a blossom color."""
    f = Frame(m, o, yaw, scale)
    for i, (x, y, z, r) in enumerate(((0, 0.5, 0, 0.68), (-0.62, 0.38, 0.1, 0.5),
                                      (0.62, 0.4, -0.05, 0.52), (0.1, 0.36, 0.5, 0.45),
                                      (-0.1, 0.4, -0.5, 0.48))):
        f.ball((x, y, z), (r, r * 0.86, r), color if i % 2 == 0 else DARK_LEAF if color == LEAF else color)
    if flowers:
        for i in range(10):
            a, b = i * 2.39996, 0.3 + 0.55 * ((i * 3) % 5) / 4
            f.ball((0.78 * sin(a) * cos(b), 0.42 + 0.62 * sin(b), 0.66 * cos(a) * cos(b)),
                   0.07, flowers)
    return f.anchors(top=(0, 1.1, 0))


def flower(m, o, *, yaw=0, scale=1, color="#f2668b", center=GOLD):
    """Outdoors · Single stemmed flower to plant or hand over. Grip is the stem."""
    f = Frame(m, o, yaw, scale)
    f.tube([(0, 0, 0), (0.03, 0.3, 0), (-0.02, 0.6, 0.02), (0, 0.86, 0.05)], 0.018, DARK_LEAF,
           samples=14)
    for d in (-1, 1):
        f.ball((d * 0.11, 0.3 + 0.08 * d, 0), (0.12, 0.035, 0.05), LEAF, roll(d * 0.5))
    head = V(0, 0.9, 0.08)
    R = tilt(1.1)
    for i in range(7):
        a = i * 2 * pi / 7
        p = head + R @ V(0.13 * sin(a), 0, 0.13 * cos(a))
        f.ball(p, (0.075, 0.025, 0.11), color, R @ rot(a))
    f.ball(head + R @ V(0, 0.02, 0), (0.075, 0.04, 0.075), center, R)
    return f.anchors(grip=(0.01, 0.25, 0), top=head)


def park_bench(m, o, *, yaw=0, scale=1, color=WOOD):
    """Outdoors · Slatted park bench facing +Z. Returns seat, left and right places."""
    f = Frame(m, o, yaw, scale)
    for i in range(4):
        f.rbox((0, 0.98, -0.26 + 0.2 * i), (3.2, 0.07, 0.17), color, radius=0.03, finish="wood")
    for i in range(3):
        f.rbox((0, 1.36 + 0.24 * i, -0.46 - 0.05 * i), (3.2, 0.19, 0.07), color, tilt(-0.2),
               radius=0.03, finish="wood")
    for d in (-1, 1):
        x = d * 1.42
        f.tube([(x, 0, 0.42), (x, 0.9, 0.4), (x, 0.93, -0.3), (x, 1.95, -0.56)], 0.05, INK,
               axis=(1, 0, 0), samples=20)
        f.capsule((x, 0.92, -0.32), (x, 0, -0.5), 0.05, INK)
        f.tube([(x, 0.95, 0.4), (x, 1.36, 0.42), (x, 1.4, -0.38)], 0.04, INK, axis=(1, 0, 0),
               samples=14)
        f.rbox((x, 0.03, 0.42), (0.16, 0.06, 0.2), INK, radius=0.025)
        f.rbox((x, 0.03, -0.5), (0.16, 0.06, 0.2), INK, radius=0.025)
    return f.anchors(seat=(0, 1.02, 0.02), left=(-0.85, 1.02, 0.02), right=(0.85, 1.02, 0.02),
                     back=(0, 1.9, -0.55))


def street_light(m, o, *, yaw=0, scale=1, color=INK, lit=True):
    """Outdoors · Curved street lamp reaching toward +Z. lit=False for daytime."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.3, 0.3, 0.16, 0.12], [0, 0, 0.12, 0.3, 0.9], color, n=20)
    f.capsule((0, 0.8, 0), (0, 6.2, 0), 0.1, color, r2=0.07)
    f.torus((0, 0.95, 0), 0.125, 0.03, STEEL, axis=(0, 1, 0), finish="metal")
    f.tube([(0, 6.1, 0), (0, 6.75, 0.12), (0, 7.0, 0.7), (0, 6.95, 1.45)], 0.06, color,
           axis=(1, 0, 0), samples=20)
    f.rbox((0, 6.9, 1.7), (0.42, 0.16, 0.9), color, radius=0.07)
    f.rbox((0, 6.81, 1.72), (0.3, 0.06, 0.66), LAMP, radius=0.03,
           finish="glow" if lit else "paint")
    return f.anchors(lamp=(0, 6.78, 1.72), pool=(0, 0, 1.72), top=(0, 7.05, 0.7))


def sign_post(m, o, *, yaw=0, scale=1, color="#2f7fb8", boards=2):
    """Outdoors · Wooden post with direction boards. Returns each board center."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 1.8, 0), (0.18, 3.6, 0.18), WOOD, radius=0.05, finish="wood")
    f.turned((0, 3.6, 0), [0.11, 0.001], [0, 0.14], WOOD, n=5, finish="wood")
    f.ball((0, 0.03, 0), (0.3, 0.06, 0.3), "#6f8f4f")
    out = []
    for i in range(boards):
        d = 1 if i % 2 == 0 else -1
        y = 3.05 - 0.62 * i
        f.rbox((d * 0.4, y, 0.11), (1.3, 0.42, 0.06), color if i % 2 == 0 else GOLD, radius=0.028)
        f.rbox((d * 1.05, y, 0.11), (0.3, 0.3, 0.06), color if i % 2 == 0 else GOLD,
               roll(pi / 4), radius=0.028)
        for j in range(2):
            f.box((d * 0.38, y + 0.07 - 0.14 * j, 0.143), (0.8 - 0.25 * j, 0.045, 0.006), WHITE)
        f.ball((d * 0.02, y, 0.145), 0.025, STEEL)
        out.append(f.point((d * 0.4, y, 0.15)))
    return {"boards": out, "top": f.point((0, 3.74, 0))}


def traffic_light(m, o, *, yaw=0, scale=1, color=INK, state="green"):
    """Outdoors · Signal on a pole facing +Z. state is red, amber, green or off."""
    if state not in ("red", "amber", "green", "off"):
        raise ValueError("Expected red, amber, green or off")
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.28, 0.28, 0.12], [0, 0, 0.12, 0.34], color, n=20)
    f.capsule((0, 0.3, 0), (0, 3.6, 0), 0.085, STEEL, finish="metal")
    f.rbox((0, 4.3, 0), (0.62, 1.6, 0.42), color, radius=0.12)
    lamps = {}
    for i, (name, on, dim) in enumerate((("red", "#ff4133", "#5c2420"),
                                         ("amber", "#ffb22e", "#5c4520"),
                                         ("green", "#3fe07a", "#1f4a34"))):
        y = 4.78 - 0.48 * i
        f.ball((0, y, 0.2), (0.17, 0.17, 0.06), on if state == name else dim,
               finish="glow" if state == name else "paint")
        f.torus((0, y, 0.22), 0.19, 0.035, color, start=0, fraction=0.5, flat=3.2,
                segments=16)
        lamps[name] = f.point((0, y, 0.27))
    lamps["top"] = f.point((0, 5.1, 0))
    return lamps


def picket_fence(m, o, *, yaw=0, scale=1, color=WHITE, length=4.0):
    """Outdoors · Picket fence centered on the origin along X."""
    if length <= 0:
        raise ValueError("Expected positive length")
    f = Frame(m, o, yaw, scale)
    n = max(2, round(length / 0.36))
    for y in (0.45, 1.05):
        f.rbox((0, y, -0.05), (length, 0.11, 0.06), color, radius=0.025, finish="wood")
    for i in range(n):
        x = (i / (n - 1) - 0.5) * (length - 0.2)
        f.rbox((x, 0.68, 0), (0.2, 1.36, 0.05), color, radius=0.022, finish="wood")
        f.rbox((x, 1.36, 0), (0.142, 0.142, 0.05), color, roll(pi / 4), radius=0.02,
               finish="wood")
    return f.anchors(left=(-length / 2, 0, 0), right=(length / 2, 0, 0), top=(0, 1.46, 0))


def campfire(m, t, o, *, yaw=0, scale=1, color="#ff8a1f", lit=True):
    """Outdoors · Ring of stones and crossed logs with flames that flicker on time."""
    f = Frame(m, o, yaw, scale)
    for i in range(9):
        a = i * 2 * pi / 9
        r = 0.09 + 0.03 * ((i * 5) % 3)
        f.ball((0.62 * sin(a), r * 0.7, 0.62 * cos(a)), (r * 1.3, r, r * 1.1), "#8b93a1", rot(a))
    for i in range(4):
        a = i * pi / 2 + 0.4
        f.capsule((0.5 * sin(a), 0.07, 0.5 * cos(a)), (-0.12 * sin(a), 0.36, -0.12 * cos(a)),
                  0.075, BARK, finish="wood")
    f.ball((0, 0.05, 0), (0.36, 0.05, 0.36), "#3a2a22")
    if lit:
        for i, (x, z, h, r, c) in enumerate(((0, 0, 1.0, 0.24, color), (0.14, 0.08, 0.7, 0.16, GOLD),
                                             (-0.13, -0.06, 0.62, 0.15, GOLD),
                                             (0.02, 0.03, 0.5, 0.1, "#fff3c2"))):
            k = 1 + 0.16 * sin(9 * t + 2.1 * i) + 0.08 * sin(17 * t + i)
            lean = 0.06 * sin(5 * t + i)
            f.turned((x, 0.22, z), [0.001, r, r * 0.86, r * 0.42, 0.001],
                     [0, 0.1, 0.34 * h * k, 0.72 * h * k, h * k], c,
                     tilt(lean) @ roll(lean * 0.7), finish="glow", n=14)
    return f.anchors(flame=(0, 0.7, 0), seat=(0, 0, 1.6), top=(0, 1.3, 0))


# Food --------------------------------------------------------------------------


def apple(m, o, *, yaw=0, scale=1, color="#d8362f"):
    """Food · Apple with a stem and leaf. Grip is its center."""
    f = Frame(m, o, yaw, scale)
    u = np.linspace(0, pi, 19)
    f.turned((0, 0.2, 0), 0.225 * np.sin(u) ** 0.8 * (1 + 0.08 * np.cos(u)) + 0.001,
             -0.2 * np.cos(u) * (1 - 0.16 * np.cos(u) ** 6), color, n=32)
    f.capsule((0, 0.34, 0), (0.02, 0.46, 0), 0.012, BARK)
    f.ball((0.08, 0.44, 0), (0.08, 0.02, 0.04), LEAF, roll(0.4))
    return f.anchors(grip=(0, 0.2, 0), top=(0, 0.39, 0))


def burger(m, o, *, yaw=0, scale=1, color="#e0a050"):
    """Food · Cheeseburger with lettuce, tomato and a seeded bun."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.3, 0.36, 0.36, 0.001], [0, 0, 0.05, 0.12, 0.12], color, n=28)
    a = np.linspace(0, 2 * pi, 49)
    for r0, y0 in ((0.4, 0.14), (0.3, 0.145)):
        ring = np.stack(([(r0 + 0.03 * np.sin(9 * a)) * np.sin(a), y0 + 0.02 * np.sin(13 * a),
                          (r0 + 0.03 * np.sin(9 * a)) * np.cos(a)]), 1)
        f.surface(np.stack((ring, ring * [0.3, 1, 0.3] + [0, 0.012, 0]), 0), LEAF,
                  two_sided=True)
    f.drum((0, 0.2, 0), 0.37, 0.1, "#6b3a22", axis=(0, 1, 0), bevel=0.2, n=28)
    f.rbox((0, 0.26, 0), (0.6, 0.02, 0.6), GOLD, rot(0.5), radius=0.01)
    f.drum((0, 0.29, 0), 0.33, 0.04, "#e2463a", axis=(0, 1, 0), bevel=0.1, n=28)
    f.turned((0, 0.31, 0), [0.001, 0.36, 0.37, 0.3, 0.16, 0.001], [0, 0, 0.06, 0.18, 0.25, 0.265],
             color, n=28)
    for i in range(12):
        b, r = i * 2.39996, 0.06 + 0.2 * ((i * 4) % 5) / 4
        y = 0.31 + 0.262 - 1.9 * r * r
        f.ball((r * sin(b), y, r * cos(b)), (0.018, 0.008, 0.012), CREAM, rot(b))
    return f.anchors(grip=(0, 0.28, 0), top=(0, 0.58, 0))


def pizza_slice(m, o, *, yaw=0, scale=1, color=GOLD):
    """Food · Pizza slice lying flat with the tip toward +Z."""
    f = Frame(m, o, yaw, scale)
    f.slab([(-0.3, 0.025, -0.3), (0.3, 0.025, -0.3), (0.02, 0.025, 0.4), (-0.02, 0.025, 0.4)],
           0.05, "#e9b05c")
    f.slab([(-0.26, 0.055, -0.24), (0.26, 0.055, -0.24), (0.015, 0.055, 0.36),
            (-0.015, 0.055, 0.36)], 0.012, color)
    f.capsule((-0.3, 0.05, -0.32), (0.3, 0.05, -0.32), 0.055, "#d9903d")
    for x, z in ((-0.1, -0.1), (0.1, -0.14), (0.0, 0.1)):
        f.drum((x, 0.066, z), 0.06, 0.016, "#c4372c", axis=(0, 1, 0), n=14)
    for x, z in ((0.03, -0.02), (-0.14, -0.2), (0.16, -0.04), (-0.03, 0.22)):
        f.ball((x, 0.066, z), (0.02, 0.008, 0.03), LEAF)
    return f.anchors(grip=(0, 0.05, -0.3), tip=(0, 0.05, 0.4), top=(0, 0.1, 0))


def birthday_cake(m, t, o, *, yaw=0, scale=1, color="#f6a6c1", candles=5, lit=True):
    """Food · Two-tier cake on a plate. Candle flames flicker on absolute time."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.001, 0.4, 0.62, 0.64, 0.001], [0, 0, 0.04, 0.06, 0.05], WHITE, n=32)
    f.drum((0, 0.26, 0), 0.5, 0.4, "#f3d9a4", axis=(0, 1, 0), bevel=0.06, n=36)
    f.drum((0, 0.62, 0), 0.34, 0.32, "#f3d9a4", axis=(0, 1, 0), bevel=0.08, n=32)
    for y, r in ((0.46, 0.5), (0.78, 0.34)):
        f.drum((0, y, 0), r + 0.012, 0.05, color, axis=(0, 1, 0), bevel=0.1, n=36)
        for i in range(int(r * 28)):
            a = i * 2 * pi / int(r * 28)
            d = 0.07 + 0.05 * ((i * 3) % 4) / 3
            f.capsule(((r + 0.012) * sin(a), y, (r + 0.012) * cos(a)),
                      ((r + 0.012) * sin(a), y - d, (r + 0.012) * cos(a)), 0.03, color)
    for i in range(10):
        a = i * pi / 5
        f.ball((0.47 * sin(a), 0.1, 0.47 * cos(a)), 0.045, WHITE if i % 2 else RED)
    flames = []
    for i in range(candles):
        a = i * 2 * pi / max(candles, 1)
        x, z = 0.2 * sin(a), 0.2 * cos(a)
        f.capsule((x, 0.8, z), (x, 1.0, z), 0.02, (SKY, GOLD, WHITE)[i % 3])
        if lit:
            k = 1 + 0.2 * sin(11 * t + 1.7 * i)
            f.turned((x, 1.02, z), [0.001, 0.024, 0.016, 0.001], [0, 0.02, 0.06 * k, 0.11 * k],
                     "#ffc23d", finish="glow", n=10)
        flames.append(f.point((x, 1.07, z)))
    return {"flames": flames, "top": f.point((0, 0.81, 0)), "grip": f.point((0, 0.03, 0.62))}


def ice_cream(m, o, *, yaw=0, scale=1, color="#f6a6c1", scoops=2):
    """Food · Waffle cone with scoops. Hold it by the cone."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.012, 0.13, 0.14], [0, 0.5, 0.52], "#d99a4e", n=20, finish="wood")
    for i in range(4):
        f.torus((0, 0.1 + 0.11 * i, 0), 0.027 + 0.0285 * i, 0.007, "#b87a36", axis=(0, 1, 0),
                segments=16)
    tones = (color, CREAM, "#8a5a3a")
    for i in range(scoops):
        y = 0.6 + 0.2 * i
        f.ball((0.015 * (-1) ** i, y, 0), (0.17 - 0.012 * i, 0.15, 0.17 - 0.012 * i), tones[i % 3])
        f.torus((0, y - 0.08, 0), 0.15 - 0.012 * i, 0.03, tones[i % 3], axis=(0, 1, 0), flat=0.6,
                segments=20)
    top = 0.6 + 0.2 * (scoops - 1) + 0.15
    f.ball((0, top + 0.03, 0), 0.05, "#c2182e")
    f.capsule((0, top + 0.07, 0), (0.03, top + 0.16, 0), 0.006, BARK)
    return f.anchors(grip=(0, 0.22, 0), top=(0, top + 0.08, 0))
