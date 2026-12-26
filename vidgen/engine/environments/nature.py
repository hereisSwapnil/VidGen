from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
from . import kit
from .kit import Set, blend, shade
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    SKY,
    STEEL,
    WHITE,
    WOOD,
    tree,
)


def ocean(m, o, *, yaw=0, scale=1, color=BLUE):
    """Nature · Sea surface at Y zero with scattered foam."""
    f = Set(m, o, yaw, scale)
    f.box((0, -0.27, 0), (14, 0.5, 10), shade(color, -0.25))
    # Rippling, reflective surface over the solid body, then foam streaks riding on it.
    kit.ground(f, (14, 10), color, finish="water", step=1.0)
    for i in range(35):
        f.ball((6 * sin(i * 3), 0.01, 4.5 * cos(i * 7)), (0.43, 0.035, 0.11), "#f2fbff", finish="lit", n=11, m=7)

def island(m, o, *, yaw=0, scale=1, color=GREEN):
    """Nature · Small island with raised soil and evergreens. Anchor at shoreline."""
    f = Set(m, o, yaw, scale)
    f.blob((0, 0, 0), (3.6, 0.74, 2.6), "#edc979", finish="ground", seed=1, lumps=0.07, n=33, m=15)
    f.blob((0, 0.31, 0), (3, 0.71, 2), color, seed=2, lumps=0.06, n=33, m=15)
    for i in range(5):
        kit.tree(f, (1.59 * cos(i * 1.28), 0.86, 0.84 * sin(i * 1.28)), 1.7 + i * 0.22, shade(color, -0.12), seed=i, kind="pine")
    for i in range(6):
        kit.rock(f, (3.1 * cos(i * 1.1 + 0.4), 0.02, 2.2 * sin(i * 1.1 + 0.4)), 0.2 + 0.06 * (i % 3), seed=i)
    for i in range(4):
        kit.bush(f, (2.1 * cos(i * 1.7 + 2), 0.78, 1.3 * sin(i * 1.7 + 2)), 0.3, shade(color, 0.1), seed=i)
    return {"summit": f.point((0, 1.02, 0))}

def beach(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Sloped sand bank beside shallow water."""
    f = Set(m, o, yaw, scale)
    f.place(ocean, (0, 0, 0))
    f.blob((0, -0.19, -2.61), (8, 1.11, 4.31), color, finish="ground", seed=3, lumps=0.035, n=41, m=17)
    f.blob((0, -0.16, -1.2), (6.6, 0.42, 3.4), blend(color, "#7a5a2a", 0.3), finish="ground", seed=5, lumps=0.03, n=41, m=13)
    for i in range(4):
        f.place(props.rock_sample, (i - 0.5, 0.57, -1.33), 0.51)
    # parasol, towel, bucket and a leaning palm
    f.line((-3.0, 0.5, -2.6), (-2.8, 3.0, -2.6), 0.035, "#f4efe6", finish="metal")
    for i in range(8):
        f.ball((-2.8 + 0.72 * cos(i * pi / 4), 2.86, -2.6 + 0.72 * sin(i * pi / 4)), (0.42, 0.11, 0.42), "#e4572e" if i % 2 else "#f4efe6", finish="fabric", n=11, m=7)
    f.ball((-2.8, 3.0, -2.6), (0.9, 0.2, 0.9), "#e4572e", finish="fabric")
    f.box((-2.3, 0.86, -1.9), (0.8, 0.03, 1.5), "#3ec1d3", kit._yaw(0.3), finish="fabric")
    f.drum((-1.3, 0.83, -2.2), 0.14, 0.22, "#ffd23f", top=0.18, finish="gloss", sides=14)
    trunk = [(3.4 + 0.5 * sin(v * 1.2), 0.6 + 3.0 * v, -3.0 - 0.3 * v) for v in (0, 0.25, 0.5, 0.75, 1.0)]
    for a, b in zip(trunk, trunk[1:]):
        f.line(a, b, 0.13, "#8a6a45", finish="wood", sides=8, top=0.11)
    top = trunk[-1]
    for i in range(7):
        a = i * 2 * pi / 7
        mid = (top[0] + 0.7 * cos(a), top[1] + 0.2, top[2] + 0.7 * sin(a))
        tip = (top[0] + 1.5 * cos(a), top[1] - 0.45, top[2] + 1.5 * sin(a))
        f.line(top, mid, 0.05, "#4f9a45", finish="leaf", sides=5)
        f.ball(tuple(0.5 * (c + d) for c, d in zip(mid, tip)), (0.62, 0.05, 0.2), "#4f9a45" if i % 2 else "#63ad4f", finish="leaf", rotation=kit._yaw(-a) @ kit._roll(-0.6), n=9, m=7)
    for i in range(3):
        f.ball((top[0] + 0.14 * cos(i * 2.1), top[1] - 0.12, top[2] + 0.14 * sin(i * 2.1)), 0.12, "#6b4c33", n=9, m=7)

def volcano(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Crater mountain rising from a rocky plain."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.2, 0), (12, 0.4, 9), STEEL)
    f.place(props.volcano_model, (0, 0, 0), 2.7, color=color)
    for i in range(8):
        f.place(props.rock_sample, (4.8 * cos(i), 0, 3.71 * sin(i)), 0.81)


def mountain(m, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Three snow-capped summit cones."""
    f = Set(m, o, yaw, scale)
    peaks = ((-3, 3.6, 0.0), (2.8, 4.3, 0.2), (0, 5.7, -0.4))

    def relief(x, z):
        y = 0 * x
        for px, h, pz in peaks:
            r = np.hypot(x - px, (z - pz) * 1.15)
            ridges = 1 + 0.1 * np.sin(5 * np.arctan2(z - pz, x - px) + px) + 0.05 * np.sin(11 * np.arctan2(z - pz, x - px))
            y = np.maximum(y, h * np.clip(1 - r / (0.69 * h * ridges), 0, None) ** 1.25)
        return y

    kit.ground(f, (13.2, 9.2), color, height=relief, step=0.16)
    # Snow lies only above the line, with an uneven lower edge. Lower cells sink out of sight.
    def snow(x, z):
        y = relief(x, z)
        line = 2.75 + 0.3 * np.sin(2.3 * x) * np.cos(1.9 * z)
        return np.where(y > line, y + 0.035, -0.5)

    kit.ground(f, (13.2, 9.2), WHITE, height=snow, step=0.16, finish="paint")
    f.box((0, -0.3, 0), (13.2, 0.56, 9.2), shade(color, -0.3))

def cave(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Rock arch with stalactites and open entrance."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.08, 0), (10, 0.16, 7), INK)
    for i in range(11):
        a = i * pi / 10
        f.ball((4 * cos(a), 4 * sin(a), 0), (1.12, 1.21, 2.74), color)
    for x in range(-2, 3):
        f.cylinder((x, 2.09 + 0.47 * cos(x * 3), 0.57), 0.011, 1.33, STEEL, top=0.31)


def desert(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Dune landscape with dry rock outcrops."""
    f = Set(m, o, yaw, scale)
    f.box((0, -0.3, 0), (12, 0.56, 9), shade(color, -0.3))

    def dunes(x, z):
        y = 0 * x
        for i in range(6):
            cx, cz = 3.61 * cos(i), 3 * sin(i)
            y = np.maximum(y, (0.65 + 0.25 * cos(i)) * np.clip(1 - ((x - cx) / 3.21) ** 2 - ((z - cz) / 1.72) ** 2, 0, None) ** 0.75)
        ripples = 0.02 * np.sin(9 * x + 2 * np.sin(1.3 * z))
        edge = np.clip(np.minimum(6 - np.abs(x), 4.5 - np.abs(z)) / 0.6, 0, 1)
        return (y + ripples) * edge

    kit.ground(f, (12, 9), color, height=dunes, step=0.2)
    for i in range(3):
        f.place(props.rock_sample, (-1 + i, 0, 0), 0.72, color=WOOD)
    for i, (x, z, h) in enumerate(((-4.4, 2.6, 1.7), (4.6, 1.9, 1.3), (1.6, 3.4, 1.0))):
        y = float(dunes(np.array(x), np.array(z)))
        f.drum((x, y - 0.05, z), 0.17 * h, h, "#4f9a5a", top=0.13 * h, finish="leaf", sides=12)
        f.ball((x, y + h - 0.05, z), 0.13 * h, "#4f9a5a", finish="leaf", n=11, m=7)
        for d in (-1, 1):
            f.line((x, y + 0.45 * h, z), (x + d * 0.32 * h, y + 0.5 * h, z), 0.075 * h, "#4f9a5a", finish="leaf", sides=8)
            f.line((x + d * 0.32 * h, y + 0.5 * h, z), (x + d * 0.32 * h, y + (0.82 - 0.1 * d) * h, z), 0.075 * h, "#4f9a5a", finish="leaf", sides=8)
            f.ball((x + d * 0.32 * h, y + (0.82 - 0.1 * d) * h, z), 0.075 * h, "#4f9a5a", finish="leaf", n=9, m=6)

def forest(m, o, *, yaw=0, scale=1, color=GREEN):
    """Nature · Pine stands surrounding a clearing."""
    f = Set(m, o, yaw, scale)
    f.box((0, -0.3, 0), (12, 0.56, 9), shade(WOOD, -0.3))

    def floor(x, z):
        edge = np.clip(np.minimum(6 - np.abs(x), 4.5 - np.abs(z)) / 0.8, 0, 1)
        return (0.1 * np.sin(1.3 * x + 0.6) * np.cos(1.1 * z) + 0.1) * np.clip(np.hypot(x, z) / 2.5 - 0.6, 0, 1) * edge

    kit.ground(f, (12, 9), blend(WOOD, color, 0.45), height=floor, step=0.3)
    f.disc((0, 0.012, 0.2), 2.3, blend(WOOD, "#d8c7a6", 0.4), squash=0.7)
    for i in range(18):
        x, z = 4.72 * cos(i * 2.4), 3.53 * sin(i * 2.4)
        h = 2.6 * (0.91 + 0.31 * sin(i))
        kit.tree(f, (x, float(floor(np.array(x), np.array(z))) - 0.05, z), h, shade(color, 0.12 * sin(i * 1.7)), seed=i, kind="pine" if i % 3 else "round")
    for i in range(9):
        x, z = 3.3 * cos(i * 1.9 + 0.7), 2.4 * sin(i * 1.9 + 0.7)
        kit.bush(f, (x, 0.02, z), 0.3 + 0.05 * (i % 3), shade(color, 0.14), seed=i, flowers="#ffd166" if i % 4 == 0 else None)
    for i in range(5):
        kit.rock(f, (2.6 * cos(i * 2.7), 0.02, 2.0 * sin(i * 2.7)), 0.2 + 0.07 * (i % 2), seed=i)
    kit.grass(f, (-5.4, 5.4, -4.0, 4.0), 150, shade(color, 0.2), seed=3, height=0.2, keep=lambda x, z: np.hypot(x, (z - 0.2) / 0.7) > 2.3)

def arctic_landscape(m, o, *, yaw=0, scale=1, color=WHITE):
    """Nature · Ice floes and iceberg peaks."""
    f = Frame(m, o, yaw, scale)
    f.place(ocean, (0, 0, 0), color=BLUE)
    for i in range(8):
        f.cylinder(
            (5 * cos(i), 0, 3.32 * sin(i)), 1.51, 0.28 + 0.08 * i, color, top=1.34
        )
    f.place(mountain, (0, 0, -2), 0.74, color=SKY)


def seafloor(m, o, *, yaw=0, scale=1, color=GREEN):
    """Nature · Rocky bed with rising kelp fronds."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.13, 0), (10, 0.26, 8), WOOD)
    for i in range(14):
        x, z = 4 * cos(i * 2.4), 3 * sin(i * 2.4)
        f.place(props.rock_sample, (x, 0, z), 0.64)
        f.path(
            [(x + 0.14 * sin(y * 6), y, z) for y in np.linspace(0, 2 + cos(i), 12)],
            0.069,
            color,
        )


def underground_layers(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Ground section with trees on the surface."""
    f = Frame(m, o, yaw, scale)
    f.place(props.rock_layer_slice, (0, 0, 0), 3, color=color)
    for x in (-2, 0, 2):
        tree(f, x, 5.04, 0, 0.66)
