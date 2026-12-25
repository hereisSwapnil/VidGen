from math import cos, pi, sin

from .. import props
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    SKY,
    STEEL,
    WOOD,
)
from .explainer import _room


def computer_desk(m, o, *, yaw=0, scale=1, color=WOOD):
    """Digital · Workstation with rolling clearance at the front."""
    f = Frame(m, o, yaw, scale)
    f.place(props.desk, (0, 0, 0), color=color)
    f.place(props.desktop_computer, (-0.21, 1.5, 0))
    f.place(props.chair, (-0.44, 0, 1.47), yaw=pi)


def server_room(m, o, *, yaw=0, scale=1, color=INK):
    """Digital · Rack wall with front access."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, STEEL)
    for i in range(5):
        f.place(props.server_rack, ((i - 2) * 2.03, 0, -2.5), color=color)


def data_center(m, o, *, yaw=0, scale=1, color=INK):
    """Digital · Tall rack rows facing a service aisle."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.08, 0), (9, 0.16, 8), STEEL)
    for d in (-1, 1):
        for z in (-2, 2):
            f.place(
                props.data_center_rack, (d * 2.64, 0, z), yaw=-d * pi / 2, color=color
            )


def network_operations_room(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Console bank under a network map."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, INK)
    f.place(props.digital_map, (0, 1.5, -3.72), 1.84, color=color)
    for x in (-3.52, 0, 3.52):
        f.place(computer_desk, (x, 0, -0.88), color=STEEL)


def digital_network_world(m, o, *, yaw=0, scale=1, color=BLUE):
    """Digital · Spatial mesh of linked sites."""
    f = Frame(m, o, yaw, scale)
    pts = [(3 * sin(i * 2.4), 1.8 + 1.35 * sin(i), 2 * cos(i * 2.4)) for i in range(12)]
    f.path(pts, 0.044, color, glow=True)
    for p in pts:
        f.ball(p, 0.21, GOLD)


def data_tunnel(m, o, *, yaw=0, scale=1, color=SKY):
    """Digital · Concentric frames along the Z axis."""
    f = Frame(m, o, yaw, scale)
    for z in range(-5, 6):
        f.ring((0, 2.1, z), 2, 0.052, color)
    for x in (-1.39, 1.39):
        for y in (0.69, 3.51):
            f.line((x, y, -5), (x, y, 5), 0.042, INK)


def cybersecurity_control_room(m, o, *, yaw=0, scale=1, color=GREEN):
    """Digital · Security console flanked by server towers."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, INK)
    f.place(props.login_screen, (0, 1.8, -3.73), 1.46, color=color)
    for x in (-4, 4):
        f.place(props.server_rack, (x, 0, -2.65))
    f.place(computer_desk, (0, 0, -0.61))
