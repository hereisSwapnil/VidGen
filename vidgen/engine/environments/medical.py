from math import cos, sin

from .. import props
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    WHITE,
)
from .explainer import _room


def human_bloodstream(m, o, *, yaw=0, scale=1, color=RED):
    """Medical · Open tunnel with suspended discs."""
    f = Frame(m, o, yaw, scale)
    for z in range(-5, 6):
        f.ring((0, 2.6, z), 2.45, 0.15, color, 24)
        f.ball(
            (1.46 * sin(z * 3), 2.6 + 1.53 * cos(z), z), (0.48, 0.32, 0.14), "#b82e43"
        )


def brain_interior(m, o, *, yaw=0, scale=1, color="#b45683"):
    """Medical · Branching neurons under an arch of lobes."""
    f = Frame(m, o, yaw, scale)
    for i in range(7):
        f.ball((4 * cos(i * 0.52), 0.8 + 3.9 * sin(i * 0.52), -2), 1.13, color)
        f.place(
            props.nerve_cell,
            ((i % 3 - 1) * 2.45, 0.36 + i // 3 * 1.31, -1 + 0.3 * i),
            0.56,
        )


def heart_interior(m, o, *, yaw=0, scale=1, color=RED):
    """Medical · Paired chambers with open central passage."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.ball((d * 2.1, 2.3, -1), (2, 2.3, 1), color)
        f.ball((d * 2.1, 2.34, -0.31), (1.44, 1.73, 0.52), "#852437")
        f.line((d * 2.1, 4, -1), (d * 2.6, 5.6, -1), 0.51, BLUE if d < 0 else RED)


def nerve_pathway(m, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Neuron relay with staggered synapses."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        f.place(props.nerve_cell, ((i - 1) * 4.32, 0.35 * (i % 2), 0), color=color)


def cell_interior(m, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Open membrane with nucleus and organelles."""
    f = Frame(m, o, yaw, scale)
    f.ring((0, 3, 0), 2.82, 0.14, color)
    f.place(props.cell_nucleus, (0, 1.64, -0.2), 2)
    for i in range(9):
        f.ball(
            (2.1 * cos(i * 0.7), 3 + 2.1 * sin(i * 0.7), 0),
            (0.41, 0.26, 0.25),
            GREEN if i % 2 else GOLD,
        )


def laboratory_bench(m, o, *, yaw=0, scale=1, color=WHITE):
    """Medical · Work surface with microscope and glassware."""
    f = Frame(m, o, yaw, scale)
    f.place(props.table, (0, 0, 0), 1.47, color=color)
    f.place(props.microscope, (-1, 2.205, 0))
    f.place(props.beaker, (0.48, 2.205, 0))
    for i in range(2):
        f.place(props.test_tube, (1.24 + i * 0.43, 2.205, 0))


def doctors_office(m, o, *, yaw=0, scale=1, color=BLUE):
    """Medical · Consultation desk with wall scans."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, WHITE)
    f.place(props.desk, (-1, 0, -0.4), color=color)
    f.place(props.stethoscope, (-1, 1.5, 0), 0.66)
    f.place(props.chair, (1.5, 0, 0.78), yaw=-1.4)
    f.place(props.x_ray_screen, (-3, 1.8, -3.77))
    f.place(props.mri_screen, (2, 1.8, -3.77))


def operating_room(m, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Treatment table with surgical lamps and monitor."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, SKY)
    f.place(props.table, (0, 0, 0), 1.34, color=color)
    f.place(props.desk, (-3.67, 0, -2))
    f.place(props.medical_monitor, (-3.67, 1.5, -2))
    for x in (-1, 1):
        f.line((x, 5, -3.83), (x, 4.2, 0), 0.069, INK)
        f.ball((x, 4.2, 0), (0.72, 0.18, 0.72), WHITE)
