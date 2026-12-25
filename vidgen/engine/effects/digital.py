from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
from ..core import ease, roll
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    beacon,
    trail,
)


def data_packets_travelling(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Packet train travelling between endpoints."""
    f = Frame(m, o, yaw, scale)
    f.line((-2, 0.45, 0), (2, 0.45, 0), 0.028, INK)
    for i in range(3):
        f.box((((t * 0.65 + i / 3) % 1) * 4 - 2, 0.45, 0), (0.47, 0.34, 0.26), color)


def wifi_waves(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Expanding wavefronts from a transmitter."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.14, 0), 0.131, color)
    for i in range(3):
        r = 0.24 + 1.74 * ((t * 0.63 + i / 3) % 1)
        f.path(
            [(r * sin(a), 0.14 + r * cos(a), 0) for a in np.linspace(-0.83, 0.83, 25)],
            0.06,
            color,
        )


def fiber_light_pulse(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Bright marker moving along a fiber."""
    f = Frame(m, o, yaw, scale)
    trail(
        f,
        [(-2, 0.45, 0), (-0.6, 0.45, 0), (0.6, 0.84, 0), (2, 0.84, 0)],
        t,
        color,
        0.043,
    )


def network_connections(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Digital · Connected hub and animated spokes."""
    f = Frame(m, o, yaw, scale)
    for i in range(6):
        p = (1.43 * sin(i * pi / 3), 1.62 + 1.43 * cos(i * pi / 3), 0)
        trail(f, [(0, 1.62, 0), p], t + i / 6, color)
        f.ball(p, 0.15, BLUE)


def server_processing_glow(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Status lights cascade between bays."""
    f = Frame(m, o, yaw, scale)
    f.place(props.server_rack, (0, 0, 0))
    for i in range(8):
        beacon(f, (-0.6 + 0.62 * sin(t * 5 + i), i * 0.42 + 0.19, 0.79), 0.074, color)


def encryption_transformation(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Conceptual tile shuffle into a lock symbol."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 1.4, t)
    for i in range(12):
        a = i * 2.4
        f.box(
            (
                ((i % 4) - 1.5) * 0.42 * (1 - u) + u * cos(a),
                0.95 + ((i // 4) - 1) * 0.4 * (1 - u) + 0.87 * u * sin(a),
                0,
            ),
            (0.22, 0.21, 0.13),
            color,
            roll(a * u),
        )
    f.place(props.padlock, (0, 0.39, 0.26), 0.25 + 0.46 * u)


def password_lock_animation(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Digital · Shackle closes over one second."""
    f = Frame(m, o, yaw, scale)
    f.place(props.padlock, (0, 0, 0), color=color, opening=1 - ease(0, 1, t))


def signal_loss(m, t, o, *, yaw=0, scale=1, color=RED):
    """Digital · Four bars disappear in sequence."""
    f = Frame(m, o, yaw, scale)
    for i in range(4):
        f.box(
            ((i - 1.5) * 0.46, 0.21 * (i + 1), 0),
            (0.33, 0.42 * (i + 1), 0.17),
            color if i < 4 - 4 * (t % 1) else STEEL,
        )
    f.box((0, 0.91, 0.17), (0.12, 2.47, 0.1), RED, roll(0.86))


def connection_restore(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Digital · Broken link reconnects and a marker resumes travel."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 1, t)
    for d in (-1, 1):
        f.ball((d * 1.46, 0.39, 0), 0.28, color)
        f.line((d * 1.46, 0.39, 0), (d * 0.69 * (1 - u), 0.39, 0), 0.053, color)
    beacon(f, (-1.46 + 2.92 * ease(1, 2, t), 0.39, 0), 0.13, GOLD)


def screen_glitch(m, t, o, *, yaw=0, scale=1, color=RED):
    """Digital · Brief horizontal scan artifacts across a display."""
    f = Frame(m, o, yaw, scale)
    f.place(props.website_window, (0, 0, 0))
    for i in range(8):
        f.box(
            (0.42 * sin(i * 7 + t * 35), 0.19 + 0.21 * i, 0.28),
            (1.26 + 0.69 * sin(t * 19 + i), 0.066, 0.025),
            color if i % 2 else SKY,
        )


def digital_particles(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Looping field of luminous squares."""
    f = Frame(m, o, yaw, scale)
    for i in range(51):
        f.box(
            (1.7 * sin(i * 5), 3 * ((i * 0.618 + t * 0.38) % 1), cos(i)),
            (0.081, 0.081, 0.081),
            color,
            roll(i + t),
        )


def firewall_block(m, t, o, *, yaw=0, scale=1, color=RED):
    """Digital · Packets reverse at a brick barrier."""
    f = Frame(m, o, yaw, scale)
    f.place(props.firewall_wall, (1.4, 0, 0), 0.86, yaw=-pi / 2, color=color)
    for i in range(3):
        f.box(
            (0.91 - 3 * abs(sin(t * 3 + i)), 0.34 + i * 0.52, 0),
            (0.35, 0.24, 0.24),
            SKY,
        )


def upload_download(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Digital · Opposing transfer arrows with moving indicators."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        x = 0.51 * d
        f.line((x, 0.24, 0), (x, 1.84, 0), 0.074, color)
        f.path(
            [
                (x - 0.33, 1.04 + 0.42 * d, 0),
                (x, 1.04 + 0.8 * d, 0),
                (x + 0.33, 1.04 + 0.42 * d, 0),
            ],
            0.061,
            color,
        )
        f.ball((x, 1.04 + d * ((t % 1) - 0.5) * 1.32, 0.09), 0.113, GOLD)
