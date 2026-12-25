from math import cos, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
from ..core import V
from ..details import (
    GOLD,
    GREEN,
    RED,
    SKY,
    beacon,
    face,
)


def body_mascot(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Friendly body guide with animated tilt of attention."""
    f = Frame(m, o, yaw, scale)
    f.place(props.human_body_mannequin, (0, 0, 0), color=color)
    face(f, 0.035 * sin(t * 3), 3.22, 0.327, 0.81)


def brain_mascot(m, t, o, *, yaw=0, scale=1, color="#e78497"):
    """Medical · Floating brain character."""
    f = Frame(m, o, yaw, scale)
    y = 0.1 + 0.09 * sin(t * 4)
    f.place(props.brain_model, (0, y, 0), color=color)
    face(f, 0, 0.95 + y, 0.86, 1.55)


def heart_mascot(m, t, o, *, yaw=0, scale=1, color=RED):
    """Medical · Heartbeat squash and expansion."""
    f = Frame(m, o, yaw, scale)
    s = 1 + 0.05 * sin(8 * t)
    f.place(props.heart_model, (0, 0, 0), s, color=color)
    face(f, 0, 0.84 * s, 0.48 * s)


def cell_mascot(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Bobbing cell with membrane outline."""
    f = Frame(m, o, yaw, scale)
    y = 0.84 + 0.08 * sin(t * 4)
    f.ball((0, y, 0), 0.71, color)
    f.ring((0, y, 0), 0.73, 0.029, SKY)
    face(f, 0, y, 0.69, 1.32)


def blood_cell(m, t, o, *, yaw=0, scale=1, color=RED):
    """Medical · Red disc with a shallow central depression."""
    f = Frame(m, o, yaw, scale)
    a = 0.28 * sin(t * 3)
    f.ball((0, 0.64 + a, 0), (0.54, 0.54, 0.12), color)
    f.ring((0, 0.64 + a, 0), 0.4, 0.15, color)


def neuron(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Nerve cell with a travelling signal."""
    f = Frame(m, o, yaw, scale)
    f.place(props.nerve_cell, (0, 0, 0), color=color)
    beacon(f, (-1 + 2.82 * (t % 1), 0.9, 0.22), 0.106, SKY)


def bacteria(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Rod-shaped bacterium with waving flagella."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.61, 0), (0.96, 0.51, 0.46), color)
    for i in range(3):
        f.path(
            [
                (0.76 + x, 0.62 + 0.16 * (i - 1) + 0.1 * sin(8 * x + t * 5 + i), 0)
                for x in np.linspace(0, 1.2, 17)
            ],
            0.021,
            color,
        )
    for i in range(6):
        f.ball((0.58 * cos(i), 0.61 + 0.26 * sin(i), 0.38), 0.062, GOLD)


def virus(m, t, o, *, yaw=0, scale=1, color=RED):
    """Medical · Rotating spiked particle."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.94, 0), 0.59, color)
    for i in range(32):
        y = 2 * (i + 0.5) / 32 - 1
        a = i * 2.4 + t
        d = V(cos(a) * np.sqrt(1 - y * y), y, sin(a) * np.sqrt(1 - y * y))
        p = V(0, 0.94, 0) + d * 0.82
        f.line(V(0, 0.94, 0) + d * 0.5, p, 0.037, color)
        f.ball(p, 0.084, GOLD)


def hormone_particle(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Rotating messenger with paired binding sites."""
    f = Frame(m, o, yaw, scale)
    f.place(props.hormone_molecule, (0, 0.04, 0), yaw=t, color=color)
