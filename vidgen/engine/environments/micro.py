from math import cos, sin

from .. import props
from ..asset_geometry import Frame
from ..core import roll
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    WHITE,
    WOOD,
    beacon,
)


def microscope_slide(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Specimen plate and cover slip."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.056, 0), (4, 0.112, 1.54), color)
    f.box((-1.45, 0.131, 0), (0.91, 0.04, 1.53), WHITE)
    f.box((0.48, 0.13, 0), (1.34, 0.045, 1.27), BLUE)
    for i in range(6):
        f.ball((0.48 + 0.43 * sin(i), 0.16, 0.43 * cos(i)), (0.11, 0.04, 0.093), GREEN)


def pond_water(m, o, *, yaw=0, scale=1, color=GREEN):
    """Micro · Surface pads and suspended air bubbles."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.13, 0), (8, 0.26, 6), BLUE)
    for i in range(9):
        f.cylinder((3 * sin(i * 2.4), 0, 2 * cos(i * 2.4)), 0.63, 0.079, color)
        f.ball((2.4 * cos(i), 0.26 + 0.55 * (i % 3), sin(i)), 0.103, SKY)


def soil_cross_section(m, o, *, yaw=0, scale=1, color=WOOD):
    """Micro · Layered soil with branching roots."""
    f = Frame(m, o, yaw, scale)
    f.place(props.rock_layer_slice, (0, 0, 0), 2.1, color=color)
    for i in range(-2, 3):
        f.path(
            [(i, 3.58, 1.36), (i + 0.24, 2.5, 1.36), (i - 0.11, 1.54, 1.36)],
            0.054,
            WHITE,
        )
        f.line((i + 0.24, 2.5, 1.36), (i + 0.53, 2.23, 1.36), 0.036, WHITE)


def moss_surface(m, o, *, yaw=0, scale=1, color=GREEN):
    """Micro · Moss cushions around a clear central patch."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.08, 0), (6, 0.16, 4), WOOD)
    for i in range(44):
        a = i * 2.4
        f.ball(
            (2.37 * sin(a), 0, 1.61 * cos(a)),
            (0.41, 0.36 + 0.16 * sin(i), 0.44),
            color if i % 3 else "#88ae39",
        )


def forest_floor(m, o, *, yaw=0, scale=1, color=WOOD):
    """Micro · Leaf litter, moss and fallen log."""
    f = Frame(m, o, yaw, scale)
    f.place(moss_surface, (0, 0, 0))
    f.line((-2, 0.38, -0.88), (1.71, 0.38, -1.17), 0.39, color)
    for i in range(12):
        f.ball(
            (2 * sin(i), 0.063, cos(i * 2)),
            (0.26, 0.057, 0.141),
            GOLD if i % 2 else GREEN,
        )


def desert_surface(m, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Grains and cracks at ground level."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.1, 0), (6, 0.2, 4), color)
    for i in range(40):
        f.ball((2.71 * cos(i * 5), 0.041, 1.62 * sin(i)), (0.109, 0.065, 0.087), WOOD)
    f.path(
        [(-2, 0.01, -1), (-0.5, 0.01, 0.32), (0.74, 0.01, -0.3), (2, 0.01, 1)],
        0.033,
        INK,
    )


def deep_ocean(m, o, *, yaw=0, scale=1, color=INK):
    """Micro · Deep-water rock bed and luminous organisms."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 2, -2.56), (8, 4, 0.2), color)
    f.box((0, -0.16, 0), (8, 0.32, 5), color)
    for i in range(15):
        x, z = 3.36 * sin(i * 2.4), 1.8 * cos(i * 2.4)
        f.place(props.rock_sample, (x, 0, z), 0.56)
        beacon(f, (x, 1.36 + 0.88 * sin(i), z), 0.055, SKY)


def arctic_ice(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Crystalline spires on an ice sheet."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.21, 0), (7, 0.42, 5), WHITE)
    for i in range(8):
        f.cylinder(
            (2.54 * cos(i), 0, 1.56 * sin(i)),
            0.53,
            1.45 + 0.79 * cos(i),
            color,
            top=0.051,
        )


def radiation_chamber(m, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Illustrative striped test bay with source panel."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.1, 0), (6, 0.2, 4), STEEL)
    f.box((0, 2, -2), (6, 4, 0.23), INK)
    for i in range(10):
        f.box((i * 0.59 - 2.65, 3.57, -1.81), (0.29, 0.82, 0.05), color, roll(-0.38))
    f.place(props.warning_sign, (0, 0.44, -1.66), 1.21)


def boiling_water(m, o, *, yaw=0, scale=1, color=SKY):
    """Micro · Bubbling heated surface with an orange base."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0, 0), 2.1, 0.33, RED)
    f.cylinder((0, 0.33, 0), 2, 0.84, color)
    for i in range(20):
        f.ball(
            (1.4 * cos(i), 1.17 + 0.44 * (i % 4), 1.21 * sin(i * 4)),
            0.09 + 0.036 * (i % 3),
            WHITE,
        )
