from math import sin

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
    beacon,
    face,
)


def data_packet(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Moving envelope avatar. Place on a route."""
    f = Frame(m, o, yaw, scale)
    y = 0.59 + 0.09 * sin(5 * t)
    f.box((0, y, 0), (1.36, 0.89, 0.52), color)
    f.path(
        [(-0.66, y + 0.42, 0.27), (0, y + 0.07, 0.27), (0.66, y + 0.42, 0.27)],
        0.027,
        WHITE,
    )
    face(f, 0, y - 0.065, 0.282)


def password_character(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Animated lock with concealed input."""
    f = Frame(m, o, yaw, scale)
    y = 0.09 + 0.08 * sin(4 * t)
    f.place(props.password_lock, (0, y, 0), color=color)
    face(f, 0, y + 0.93, 0.385)


def robot_assistant(m, t, o, *, yaw=0, scale=1, color=WHITE):
    """Digital · Display head with blinking status beacon."""
    f = Frame(m, o, yaw, scale)
    y = 0.96 + 0.07 * sin(4 * t)
    f.ball((0, 0.52, 0), (0.51, 0.49, 0.39), color)
    f.ball((0, 0.56, 0.368), (0.186, 0.112, 0.036), INK)
    for x in (-0.08, 0, 0.08):
        beacon(f, (x, 0.566, 0.403), 0.024, SKY)
    for d in (-1, 1):
        f.ball((d * 0.682, y + 0.56, 0), (0.137, 0.26, 0.253), STEEL)
        f.ball((d * 0.79, y + 0.56, 0), (0.044, 0.159, 0.166), INK)
    f.box((0, y + 0.56, 0), (1.36, 0.91, 0.91), color)
    f.box((0, y + 0.57, 0.46), (1.12, 0.65, 0.05), SKY)
    face(f, 0, y + 0.61, 0.5, 1.34)
    f.line((0, y + 1, 0), (0, y + 1.31, 0), 0.03, INK)
    beacon(f, (0, y + 1.31, 0), 0.094, GOLD if sin(t * 6) > 0 else GREEN)
    for d in (-1, 1):
        f.ball((d * 0.59, 0.58 + 0.16 * sin(4 * t + d), 0), 0.19, STEEL)
