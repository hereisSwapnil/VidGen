from math import cos, pi, sin

from ..asset_geometry import Frame, paint
from ..core import V, roll
from ..details import (
    BLUE,
    GOLD,
    INK,
    RED,
    SKY,
    STEEL,
    WOOD,
    face,
    eye,
    WHITE,
)


def _insect(f, t, c, wings=False, long=False):
    f.ball((0, 0.61, -0.55), (0.29, 0.27, 0.66 if long else 0.48), c)
    f.ball((0, 0.61, 0.02), 0.25, c)
    f.ball((0, 0.62, 0.44), 0.29, c)
    for d in (-1, 1):
        eye(f, (d * 0.186, 0.69, 0.64), 0.087)
        f.ball((d * 0.42, 1.12, 0.81), 0.043, INK)
        f.path(
            [(d * 0.13, 0.79, 0.54), (d * 0.23, 1, 0.65), (d * 0.42, 1.12, 0.81)],
            0.019,
            INK,
        )
        for j in range(3):
            z = (j - 1) * 0.32
            u = t * 12 + pi * j + d * pi / 2
            f.path(
                [
                    (0, 0.56, z),
                    (0.58 * d, 0.54, z * 1.4),
                    (0.79 * d, 0.028 + 0.14 * max(0, sin(u)), z * 2 + 0.12 * cos(u)),
                ],
                0.027,
                INK,
            )
        if wings:
            a = 0.32 + 0.68 * sin(t * 41)
            for j in (-1, 0, 1):
                f.line(
                    (d * 0.12 * cos(a), 0.81 + 0.12 * sin(a), -0.12),
                    (d * 1.14 * cos(a), 0.81 + 1.14 * sin(a), -0.12 + j * 0.123),
                    0.012,
                    WHITE,
                )
            f.mesh.ball(
                f.point((d * 0.6 * cos(a), 0.81 + 0.6 * sin(a), -0.12)),
                V(0.67, 0.049, 0.24) * f.scale,
                *paint(SKY),
                f.axes @ roll(d * a),
            )


def tardigrade(m, t, o, *, yaw=0, scale=1, color="#d49e66", curl=0):
    """Micro · Eight-legged water bear. Curl from zero to one for a compact resting pose."""
    f = Frame(m, o, yaw, scale)
    u = min(1, max(0, curl))
    for i in range(5):
        z = (i - 2) * 0.46 * (1 - 0.63 * u)
        y = 0.62 + 0.034 * sin(t * 6 - i) + 0.17 * u
        r = (0.45, 0.54, 0.57, 0.51, 0.42)[i]
        f.ball((0, y, z), (r, r * 0.91, 0.49), color)
        if i < 4:
            for j in range(5):
                a = (j - 2) * 0.51
                f.ball(
                    (r * 0.984 * sin(a), y + r * 0.899 * cos(a), z),
                    (0.044, 0.039, 0.061),
                    "#f7c384",
                )
        if i < 4:
            for d in (-1, 1):
                phase = t * 6 + i * pi * 0.64 + pi * (d > 0)
                foot = V(
                    d * (0.62 - 0.29 * u),
                    0.125 + 0.14 * max(0, sin(phase)) + 0.44 * u,
                    z + 0.11 * cos(phase),
                )
                f.line((d * 0.29, y - 0.14, z), foot, 0.151, color)
                f.ball(foot, (0.154, 0.123, 0.16), color)
                for j in (-1, 1):
                    a = foot + V(d * 0.074, -0.031, 0.071 * j)
                    f.path(
                        [a, a + V(d * 0.074, -0.057, 0.045), a + V(d * 0.11, -0.1, 0)],
                        0.019,
                        INK,
                    )
    for d in (-1, 1):
        eye(f, (d * 0.201, y + 0.074, z + 0.403), 0.061)
    f.ring((0, y - 0.066, z + 0.48), 0.121, 0.048, "#96643f")
    f.ball((0, y - 0.066, z + 0.48), 0.097, INK)
    return {"mouth": f.point((0, y - 0.066, z + 0.48))}


def ant(m, t, o, *, yaw=0, scale=1, color="#8e4129"):
    """Micro · Six articulated legs and antennae. Animate the origin for travel."""
    f = Frame(m, o, yaw, scale)
    _insect(f, t, color)


def bee(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Fluttering wings and striped abdomen."""
    f = Frame(m, o, yaw, scale)
    _insect(f, t, color, True)
    for z in (-0.38, -0.62, -0.84):
        f.ball(
            (0, 0.61, z),
            (0.307 if z > -0.8 else 0.24, 0.28 if z > -0.8 else 0.23, 0.086),
            INK,
        )


def mosquito(m, t, o, *, yaw=0, scale=1, color=STEEL):
    """Micro · Flying insect with a long proboscis."""
    f = Frame(m, o, yaw, scale)
    _insect(f, t, color, True, True)
    f.line((0, 0.59, 0.67), (0, 0.39, 1.52), 0.019, INK)


def small_fish(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Micro · Tail oscillation and side fins. Nose faces +Z."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.69, 0), (0.38, 0.58, 1.06), color)
    for d in (-1, 1):
        eye(f, (d * 0.24, 0.84, 0.73), 0.101)
        for i in range(3):
            f.ball(
                (d * (0.361 - 0.008 * i), 0.72 + 0.064 * (i % 2), 0.21 - 0.24 * i),
                (0.027, 0.087, 0.068),
                WHITE,
            )
        f.ball((d * 0.067, 0.59, 1.025), (0.087, 0.038, 0.044), RED)
        f.ball((d * 0.37, 0.54, 0), (0.17, 0.08, 0.29), RED)
        f.line(
            (0, 0.67, -0.86), (0.27 * sin(t * 9), 0.67 + d * 0.42, -1.42), 0.144, color
        )


def bird(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Micro · Flapping wings with a projecting beak."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.94, 0), (0.43, 0.46, 0.71), color)
    f.ball((0, 0.878, 0.431), (0.343, 0.364, 0.293), WHITE)
    f.ball((0, 1.28, 0.48), 0.36, color)
    f.ball((0, 1.22, 0.87), (0.16, 0.09, 0.24), GOLD)
    for d in (-1, 1):
        eye(f, (d * 0.21, 1.37, 0.74), 0.068)
        f.ball((d * 0.104, 1.04, -0.657), (0.108, 0.082, 0.42), color)
        a = 0.78 * sin(t * 9)
        f.mesh.ball(
            f.point((d * (0.27 + 0.58 * cos(a)), 1 + 0.58 * sin(a), 0)),
            V(0.76, 0.084, 0.34) * scale,
            *paint(color),
            f.axes @ roll(d * a),
        )


def insect_swarm(m, t, o, *, yaw=0, scale=1, color=GOLD, count=7):
    """Micro · Small bees circling a shared center."""
    f = Frame(m, o, yaw, scale)
    for i in range(count):
        a = i * 2.4 + t
        f.moving(
            bee,
            t + i,
            (1.57 * cos(a), 1.16 + 0.84 * sin(3 * a + i), sin(a)),
            0.29,
            yaw=-a,
            color=color,
        )


def animal_base(m, t, o, *, yaw=0, scale=1, color=WOOD):
    """Micro · Generic quadruped with diagonal gait."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.86, 0), (0.48, 0.53, 0.91), color)
    f.ball((0, 1.26, 0.78), 0.49, color)
    for d in (-1, 1):
        f.ball((d * 0.34, 1.62, 0.78), 0.16, color)
        for k in (-1, 1):
            a = t * 7 + pi * (k * d > 0)
            f.line(
                (0.29 * d, 0.77, 0.51 * k),
                (0.29 * d, 0.05 + 0.11 * max(0, sin(a)), 0.51 * k + 0.17 * cos(a)),
                0.116,
                color,
            )
    face(f, 0, 1.28, 1.24)
    f.line((0, 0.88, -0.81), (0.29 * sin(t * 5), 1.24, -1.36), 0.054, color)
