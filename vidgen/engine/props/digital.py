from math import cos, pi, sin

import numpy as np

from .. import props
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    WHITE,
    beacon,
    cloud,
    panel,
)


def server_rack(m, o, *, yaw=0, scale=1, color=INK, units=8):
    """Digital · Rack with configurable server count and status lamps."""
    f = Frame(m, o, yaw, scale)
    f.box((0, units * 0.21, 0), (1.82, 0.42 * units, 1.3), color, finish="metal")
    for d in (-1, 1):
        f.box(
            (0.86 * d, units * 0.21, 0.682),
            (0.082, units * 0.415, 0.119),
            INK,
            finish="metal",
        )
        for j in range(units):
            f.ball((0.86 * d, j * 0.42 + 0.21, 0.744), 0.021, STEEL)
    for i in range(units):
        y = 0.21 + 0.42 * i
        f.box((0, y, 0.67), (1.66, 0.345, 0.09), STEEL, finish="metal")
        for j in range(8):
            f.box((-0.65 + j * 0.114, y, 0.725), (0.065, 0.22, 0.026), INK)
        for j in range(3):
            beacon(f, (0.42 + 0.13 * j, y, 0.73), 0.039, GREEN if j else GOLD)


def data_center_rack(m, o, *, yaw=0, scale=1, color=INK):
    """Digital · Twin rack enclosure with overhead cable tray."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.place(server_rack, (d * 0.96, 0, 0), color=color, units=10)
    f.box((0, 4.32, 0), (4, 0.24, 1.53), STEEL)


def network_cable(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Patch cable with boots and contact strips."""
    f = Frame(m, o, yaw, scale)
    f.path(
        [(-1, 0.31, 0), (-0.86, 0.08, 0), (0.63, 0.08, 0), (1, 0.59, 0)], 0.054, color
    )
    for x, y in ((-1, 0.31), (1, 0.59)):
        f.box((x, y + 0.13, 0), (0.23, 0.32, 0.19), STEEL)
        for i in range(6):
            f.box((x - 0.08 + i * 0.032, y + 0.22, 0.1), (0.016, 0.09, 0.012), GOLD)


def wifi_router(m, o, *, yaw=0, scale=1, color=WHITE):
    """Digital · Wireless base station with two angled antennas."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.15, 0), (1.64, 0.3, 0.88), color)
    for d in (-1, 1):
        f.line((d * 0.68, 0.16, -0.32), (d * 0.93, 1.16, -0.32), 0.051, INK)
    for x in range(5):
        beacon(f, (x * 0.14 - 0.3, 0.14, 0.45), 0.036, GREEN)


def fiber_optic_cable(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Exposed strands at the end of a jacketed cable."""
    f = Frame(m, o, yaw, scale)
    f.line((-1.6, 0.54, 0), (0.29, 0.54, 0), 0.22, color)
    for i in range(7):
        y = 0.54 + (i - 3) * 0.16
        f.line((0.19, 0.54, 0), (1.45, y, 0), 0.032, SKY, glow=True)
        beacon(f, (1.45, y, 0), 0.061, GOLD)


def data_chip(m, o, *, yaw=0, scale=1, color=GREEN):
    """Digital · Circuit package with four rows of contact pins."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.14, 0), (1.5, 0.18, 1.5), color)
    f.box((0, 0.27, 0), (0.82, 0.14, 0.82), INK)
    for i in range(9):
        for d in (-1, 1):
            f.box((d * 0.76, 0.091, (i - 4) * 0.14), (0.27, 0.072, 0.055), GOLD)
            f.box(((i - 4) * 0.14, 0.091, d * 0.76), (0.055, 0.072, 0.27), GOLD)


def usb_drive(m, o, *, yaw=0, scale=1, color=RED):
    """Digital · Flash drive with exposed connector."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.16, 0), (0.59, 0.32, 1.11), color)
    f.box((0, 0.16, 0.72), (0.45, 0.2, 0.46), STEEL)
    for d in (-1, 1):
        f.box((d * 0.1, 0.27, 0.79), (0.075, 0.023, 0.08), INK)


def padlock(m, o, *, yaw=0, scale=1, color=GOLD, opening=0):
    """Digital · U-shaped shackle. Animate opening from zero to one."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.47, 0), (1.23, 0.94, 0.5), color)
    f.ball((0, 0.56, 0.26), 0.11, INK)
    f.box((0, 0.39, 0.26), (0.09, 0.25, 0.043), INK)
    f.path(
        [(-0.37, 0.78, 0)]
        + [
            (0.37 * cos(a), 1.21 + 0.37 * sin(a) + 0.34 * opening, 0)
            for a in np.linspace(pi, 0, 17)
        ]
        + [(0.37, 0.86 + 0.49 * opening, 0)],
        0.084,
        STEEL,
    )


def password_lock(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Lock plaque with masked input dots."""
    f = Frame(m, o, yaw, scale)
    f.place(padlock, (0, 0.33, 0), color=color)
    f.box((0, 0.23, 0.26), (1.99, 0.46, 0.17), INK)
    for x in range(6):
        f.ball(((x - 2.5) * 0.27, 0.23, 0.36), 0.069, WHITE)


def firewall_wall(m, o, *, yaw=0, scale=1, color=RED):
    """Digital · Staggered brick barrier with safety shield."""
    f = Frame(m, o, yaw, scale)
    for j in range(5):
        for i in range(4):
            f.box(
                ((i - 1.5) * 0.78 + 0.32 * (j % 2), j * 0.41 + 0.2, 0),
                (0.75, 0.38, 0.34),
                color,
            )
    f.place(padlock, (0.14, 0.48, 0.32), 0.76)


def cloud_storage(m, o, *, yaw=0, scale=1, color=WHITE):
    """Digital · Cloud emblem with storage bays."""
    f = Frame(m, o, yaw, scale)
    cloud(f, 0, 0.81, 0, 1.22, color)
    for i in range(3):
        f.box((0, 0.38 + 0.18 * i, 0.69), (1.15, 0.14, 0.12), BLUE)


def database_cylinder(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Stacked database disks."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        f.cylinder((0, 0.45 * i, 0), 0.75, 0.42, color)
        f.cylinder((0, 0.45 * i + 0.38, 0), 0.76, 0.06, STEEL)
        beacon(f, (0.13, 0.45 * i + 0.18, 0.75), 0.038, GOLD)


def website_window(m, o, *, yaw=0, scale=1, color=WHITE):
    """Digital · Mock browser with navigation and content blocks."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.96, 0), (3, 1.92, 0.07), color)
    f.box((0, 1.77, 0.04), (3, 0.29, 0.047), INK)
    for i, c in enumerate((RED, GOLD, GREEN)):
        f.ball((-1.28 + i * 0.19, 1.77, 0.081), 0.052, c)
    panel(f, -0.58, 0.79, 0.06, 1.51, 1.26, BLUE)
    for y in (0.34, 0.8, 1.26):
        f.box((0.83, y, 0.05), (0.92, 0.29, 0.04), STEEL)


def login_screen(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Fictional sign-in panel with masked dots."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1, 0), (2.9, 2, 0.11), color)
    for y in (0.8, 1.23):
        f.box((0, y, 0.074), (2.22, 0.3, 0.05), WHITE)
    for i in range(6):
        f.ball((-0.92 + 0.19 * i, 0.8, 0.11), 0.055, INK)
    f.box((0, 0.33, 0.063), (1.08, 0.26, 0.06), GOLD)
    f.place(padlock, (0, 1.47, 0.09), 0.28)


def encryption_key(m, o, *, yaw=0, scale=1, color=GOLD):
    """Digital · Conceptual key icon with two teeth."""
    f = Frame(m, o, yaw, scale)
    f.ring((-0.72, 0.48, 0), 0.37, 0.089, color)
    f.box((0.36, 0.48, 0), (1.47, 0.13, 0.15), color)
    for x in (0.71, 1):
        f.box((x, 0.31, 0), (0.13, 0.31, 0.15), color)


def digital_map(m, o, *, yaw=0, scale=1, color=INK):
    """Digital · Map with linked network nodes."""
    f = Frame(m, o, yaw, scale)
    f.place(props.map_board, (0, 0, 0), 1.7, color=color)
    for a, b in [
        ((-0.8, 1.1, 0.18), (0.6, 0.49, 0.18)),
        ((0.6, 0.49, 0.18), (0.9, 1.51, 0.18)),
    ]:
        f.line(a, b, 0.027, SKY, glow=True)
        for p in (a, b):
            f.ball(p, 0.08, GOLD)
