from math import cos, pi, sin

from .. import props, vehicles
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    INK,
    RED,
    SKY,
    STEEL,
    WHITE,
    cloud,
)


def _terminal(f, c):
    f.box((0, -0.1, 0), (14, 0.2, 9), STEEL)
    for i in range(-3, 4):
        f.box((2 * i, 3, -4), (1.96, 6, 0.14), c)
        f.box((2 * i + 0.94, 3, -3.9), (0.09, 6, 0.16), INK)
    f.box((0, 5.88, -3.2), (14, 0.3, 2.4), WHITE)


def airport_terminal(m, o, *, yaw=0, scale=1, color=SKY):
    """Aviation · Glazed concourse with check-in desks and luggage."""
    f = Frame(m, o, yaw, scale)
    _terminal(f, color)
    for x in (-4, 0, 4):
        f.place(props.desk, (x, 0, -1.8), color=WHITE)
        f.place(props.monitor, (x, 1.5, -1.8))
        f.place(props.airport_sign, (x, 3.7, -2), gate=int(x + 8))
        f.place(props.suitcase, (x, 0, 0.66), color=BLUE if x else RED)


def airport_gate(m, o, *, yaw=0, scale=1, color=SKY):
    """Aviation · Boarding lounge. Keep the central aisle clear."""
    f = Frame(m, o, yaw, scale)
    _terminal(f, color)
    for d in (-1, 1):
        for i in range(3):
            f.place(props.airplane_seat, (d * (2 + i * 1.5), 0, -1))
    f.place(props.airport_sign, (0, 3, -3.6), 1.43)


def airplane_cabin(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Open cabin with two rows. Center aisle on X zero."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.1, 0), (7, 0.2, 6), INK, finish="fabric")
    for side in (-1, 1):
        f.box((0.58 * side, 0.005, 0), (0.051, 0.01, 5.93), GOLD)
        f.line(
            (2.26 * side, 3.44, -2.93),
            (2.26 * side, 3.44, 2.93),
            0.026,
            "#fff1bb",
            glow=True,
        )
        for j in range(3):
            f.box((3.57 * side, 2.18, (j - 1) * 1.81), (0.031, 3.51, 1.76), "#ccdce3")
    for d in (-1, 1):
        f.box((3.5 * d, 2, 0), (0.12, 4, 6), WHITE)
        for z in (-1.5, 1.5):
            f.place(props.airplane_window, (3.4 * d, 1.7, z), yaw=-d * pi / 2)
            f.place(props.overhead_bin, (2.7 * d, 3.45, z), yaw=-d * pi / 2)
            for x in (1.31, 2.68):
                f.place(props.airplane_seat, (d * x, 0, z), color=color)


def cockpit_interior(m, o, *, yaw=0, scale=1, color=SKY):
    """Aviation · Flight deck set viewed from behind the pilots."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.08, 0), (5.5, 0.16, 5), INK)
    for d in (-1, 1):
        f.box((1.36 * d, 2.6, -2.29), (2.65, 3, 0.12), color)
        f.place(props.airplane_seat, (d * 1.11, 0, 0.85), yaw=pi)
    f.place(vehicles.airplane_cockpit, (0, 0, -1.46))


def runway(m, o, *, yaw=0, scale=1, color=INK):
    """Aviation · Marked landing strip with paired edge lights."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.1, 0), (5, 0.2, 16), color)
    for i in range(-3, 4):
        f.box((0, 0.012, i * 2), (0.093, 0.024, 1), WHITE)
    for z in (-4, 4):
        f.place(props.runway_lights, (0, 0, z))
        for i in range(-3, 4):
            f.box((i * 0.46, 0.01, z * 1.68), (0.24, 0.02, 1.25), WHITE)


def cloud_layer(m, o, *, yaw=0, scale=1, color=WHITE):
    """Aviation · Scattered cloud banks. Place below flight altitude."""
    f = Frame(m, o, yaw, scale)
    for i in range(15):
        cloud(f, (i % 5 - 2) * 2, 0.4 * sin(i), i // 5 * 2 - 2, 1 + 0.3 * cos(i), color)


def high_altitude_sky(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Layered horizon backdrop with distant clouds."""
    f = Frame(m, o, yaw, scale)
    for i in range(10):
        f.box(
            (0, i + 0.5, -4),
            (18, 1, 0.14),
            color
            if i > 5
            else ("#cbeefa", "#a4dff6", "#82cced", "#62b9df", "#48a6d2", "#328dc1")[i],
        )
    for i in range(6):
        cloud(f, i * 3 - 7, 1 + sin(i), -3, 1.2)


def maintenance_hangar(m, o, *, yaw=0, scale=1, color=STEEL):
    """Aviation · Open service bay with parked aircraft and rolling stairs."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.14, 0), (16, 0.28, 15), INK)
    f.box((0, 4, -7), (16, 8, 0.2), color)
    for d in (-1, 1):
        for z in (-6, 0, 6):
            f.box((d * 7.6, 4, z), (0.36, 8, 0.39), color)
            f.line((d * 7.6, 8, z), (0, 9, z), 0.16, color)
    f.place(vehicles.passenger_airplane, (0, 0, 0))
    for i in range(5):
        f.box((-3 + i * 0.39, 0.14 + i * 0.14, 4), (0.39, 0.28 + i * 0.28, 1), GOLD)
