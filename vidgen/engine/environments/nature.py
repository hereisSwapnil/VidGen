from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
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
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.25, 0), (14, 0.5, 10), color)
    for i in range(35):
        f.ball((6 * sin(i * 3), 0, 4.5 * cos(i * 7)), (0.43, 0.049, 0.11), SKY)


def island(m, o, *, yaw=0, scale=1, color=GREEN):
    """Nature · Small island with raised soil and evergreens. Anchor at shoreline."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0, 0), (3.6, 0.74, 2.6), "#edc979")
    f.ball((0, 0.31, 0), (3, 0.71, 2), color)
    for i in range(5):
        tree(f, 1.59 * cos(i * 1.28), 0.81, 0.84 * sin(i * 1.28), 0.54 + i * 0.072)
    return {"summit": f.point((0, 1.02, 0))}


def beach(m, o, *, yaw=0, scale=1, color=GOLD):
    """Nature · Sloped sand bank beside shallow water."""
    f = Frame(m, o, yaw, scale)
    f.place(ocean, (0, 0, 0))
    f.ball((0, -0.19, -2.61), (8, 1.11, 4.31), color)
    for i in range(4):
        f.place(props.rock_sample, (i - 0.5, 0.57, -1.33), 0.51)


def volcano(m, o, *, yaw=0, scale=1, color=WOOD):
    """Nature · Crater mountain rising from a rocky plain."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.2, 0), (12, 0.4, 9), STEEL)
    f.place(props.volcano_model, (0, 0, 0), 2.7, color=color)
    for i in range(8):
        f.place(props.rock_sample, (4.8 * cos(i), 0, 3.71 * sin(i)), 0.81)


def mountain(m, o, *, yaw=0, scale=1, color=STEEL):
    """Nature · Three snow-capped summit cones."""
    f = Frame(m, o, yaw, scale)
    for x, h in ((-3, 3.6), (2.8, 4.3), (0, 5.7)):
        f.cylinder((x, 0, 0), h * 0.69, h, color, top=0.01)
        f.cylinder((x, h * 0.69, 0), h * 0.219, h * 0.32, WHITE, top=0.014)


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
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.1, 0), (12, 0.2, 9), color)
    for i in range(6):
        f.ball(
            (3.61 * cos(i), 0, 3 * sin(i)), (3.21, 0.65 + 0.25 * cos(i), 1.72), color
        )
    for i in range(3):
        f.place(props.rock_sample, (-1 + i, 0, 0), 0.72, color=WOOD)


def forest(m, o, *, yaw=0, scale=1, color=GREEN):
    """Nature · Pine stands surrounding a clearing."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.12, 0), (12, 0.24, 9), WOOD)
    for i in range(18):
        tree(
            f, 4.72 * cos(i * 2.4), 0, 3.53 * sin(i * 2.4), 0.91 + 0.31 * sin(i), color
        )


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
