from math import cos, pi, sin

from .. import props
from ..asset_geometry import Frame
from ..core import V, ease, roll
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    RED,
    STEEL,
    WHITE,
    cloud,
    trail,
)


def thought_bubbles(m, t, o, *, yaw=0, scale=1, color=WHITE):
    """Habits · Thought cloud rising from the lower left."""
    f = Frame(m, o, yaw, scale)
    u = 0.09 * sin(4 * t)
    cloud(f, 0, 1.21 + u, 0, 1.04, color)
    for i in range(3):
        f.ball(
            (-0.94 + 0.11 * i, 0.083 + i * 0.23 + u * 0.4, 0), 0.069 + 0.042 * i, color
        )


def attention_beam(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Habits · Scanning fan with moving target point."""
    f = Frame(m, o, yaw, scale)
    x = sin(3 * t)
    for i in range(6):
        f.line((0, 2, 0), (x + 0.11 * i, 0.12, 0), 0.018, color, glow=True)
    f.ball((x + 0.27, 0.09, 0), (0.36, 0.09, 0.28), RED)


def distraction_particles(m, t, o, *, yaw=0, scale=1, color=RED):
    """Habits · Orbiting notification badges."""
    f = Frame(m, o, yaw, scale)
    f.place(props.smartphone, (0, 0.4, 0), 1.8)
    for i in range(9):
        f.ball(
            (0.97 * sin(t * 2 + i * 0.7), 1 + 0.93 * cos(t * 2 + i * 0.7), 0.11),
            0.079 + 0.03 * sin(i + t),
            color,
        )


def time_lapse_clock(m, t, o, *, yaw=0, scale=1, color=BLUE, rate=90):
    """Habits · Accelerated analog clock. Rate is minutes per second."""
    f = Frame(m, o, yaw, scale)
    f.place(props.wall_clock, (0, 0, 0), color=color, hours=0, minutes=t * rate)


def habit_loop_arrows(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Habits · Rotating arrowheads trace the habit cycle."""
    f = Frame(m, o, yaw, scale)
    f.ring((0, 1.26, 0), 1.07, 0.045, color)
    for i in range(3):
        a = t + 2 * pi * i / 3
        p = V(1.07 * sin(a), 1.26 + 1.07 * cos(a), 0)
        for d in (-1, 1):
            f.line(p, p + roll(-a) @ V(-0.27, 0.22 * d, 0), 0.047, GOLD)


def stress_pulse(m, t, o, *, yaw=0, scale=1, color=RED):
    """Habits · Expanding concentric pressure rings."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        f.ring((0, 1.42, 0), 0.37 + ((t + i / 3) % 1), 0.038, color)


def motivation_glow(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Habits · Pulsing prize with luminous surround."""
    f = Frame(m, o, yaw, scale)
    f.place(props.reward_badge, (0, 0.33, 0), color=color)
    f.ring((0, 1.21, 0), 1 + 0.15 * sin(5 * t), 0.041, color, glow=True)


def memory_flashback(m, t, o, *, yaw=0, scale=1, color=STEEL):
    """Habits · Layered moving picture frames."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        u = (t * 0.38 + i / 3) % 1
        f.box((u - 0.5, 0.94 + 0.54 * u, -u), (1.99, 1.54, 0.059), WHITE)
        f.box((u - 0.5, 1.07 + 0.54 * u, 0.05 - u), (1.81, 1.04, 0.04), color)
        f.ball((u - 0.84, 1.26 + 0.54 * u, 0.09 - u), 0.17, GOLD)


def choice_split(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Habits · Two paths from a single decision point."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        trail(
            f,
            [(0, 0.12, 0), (0, 0.75, 0), (d * 0.9, 1.45, 0), (d * 0.9, 2.04, 0)],
            t * 0.64,
            color if d > 0 else RED,
        )


def progress_animation(m, t, o, *, yaw=0, scale=1, color=GREEN, duration=2):
    """Habits · Animated progress bar. Returns the current edge."""
    f = Frame(m, o, yaw, scale)
    return f.place(
        props.progress_bar, (0, 0, 0), color=color, value=ease(0, duration, t)
    )
