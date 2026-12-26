from math import cos, pi, sin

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
)
from ..props.explainer import digits


def alarm_clock(m, o, *, yaw=0, scale=1, color=RED):
    """Habits · Twin bells with adjustable dial time."""
    f = Frame(m, o, yaw, scale)
    f.place(props.wall_clock, (0, 0.12, 0), color=color, hours=7, minutes=0)
    for d in (-1, 1):
        f.ball((d * 0.36, 1.07, 0), (0.214, 0.139, 0.14), color)
        f.line((d * 0.23, 0.24, 0), (d * 0.37, 0, 0), 0.047, INK)


def smartphone_notification(m, o, *, yaw=0, scale=1, color=RED):
    """Habits · Phone with raised message count."""
    f = Frame(m, o, yaw, scale)
    f.place(props.smartphone, (0, 0, 0))
    f.ball((0.13, 0.61, 0.06), (0.109, 0.109, 0.055), color)
    digits(f, "1", 0.61, 0.113, WHITE, 0.121)


def todo_list(m, o, *, yaw=0, scale=1, color=GREEN, completed=2):
    """Habits · Task rows. Pass completed to update check marks."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.91, 0), (1.42, 1.82, 0.06), WHITE)
    for i in range(5):
        y = 1.55 - 0.31 * i
        f.box((0.14, y, 0.045), (0.86, 0.052, 0.016), STEEL)
        f.box((-0.49, y, 0.05), (0.22, 0.22, 0.014), color if i < completed else INK)
        if i < completed:
            f.path(
                [(-0.57, y, 0.07), (-0.51, y - 0.06, 0.07), (-0.4, y + 0.09, 0.07)],
                0.017,
                WHITE,
            )


def calendar(m, o, *, yaw=0, scale=1, color=RED, day=12):
    """Habits · Month grid. Day selects the highlighted cell."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.82, 0), (2.16, 1.64, 0.07), WHITE)
    f.box((0, 1.51, 0.05), (2.16, 0.26, 0.05), color)
    for i in range(31):
        x, y = (i % 7 - 3) * 0.29, 1.2 - i // 7 * 0.25
        if i + 1 == day:
            f.ball((x, y, 0.043), (0.134, 0.119, 0.021), color)
        digits(Frame(m, f.point((x, 0, 0.072)), yaw, scale), str(i + 1), y, 0.114, INK)


def couch(m, o, *, yaw=0, scale=1, color=BLUE):
    """Habits · Three cushions. Returns seat centers."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.53, 0), (4.4, 1, 1.58), color)
    f.box((0, 1.36, -0.64), (4.37, 1.66, 0.41), color)
    for d in (-1, 1):
        f.box((2.02 * d, 1, 0), (0.44, 1.36, 1.62), color)
    for i in (-1, 0, 1):
        f.box((1.18 * i, 1.07, 0.16), (1.14, 0.21, 1.24), SKY, finish="fabric")
        f.box((1.18 * i, 1.62, -0.391), (1.138, 0.94, 0.28), color, finish="fabric")
        f.ball((1.18 * i, 1.62, -0.246), 0.049, SKY)
    return {"seats": [f.point((1.18 * i, 1.175, 0.16)) for i in (-1, 0, 1)]}


def remote_control(m, o, *, yaw=0, scale=1, color=INK):
    """Habits · Remote with directional pad and numeric buttons."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.057, 0), (0.42, 0.114, 1.31), color)
    f.ball((0, 0.121, -0.26), (0.151, 0.041, 0.151), STEEL)
    for i in range(12):
        f.ball(
            ((i % 3 - 1) * 0.124, 0.123, 0.076 + i // 3 * 0.13),
            (0.047, 0.025, 0.047),
            WHITE,
        )
    f.ball((-0.11, 0.124, -0.51), 0.047, RED)


def snack_packet(m, o, *, yaw=0, scale=1, color=RED):
    """Habits · Crimped snack pouch with graphic label."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.61, 0), (0.9, 1.0, 0.34), color, radius=0.17)
    f.ball((0, 0.61, 0), (0.44, 0.52, 0.24), color)
    for y in (0.07, 1.15):
        f.rbox((0, y, 0), (0.92, 0.14, 0.035), GOLD, radius=0.017)
        for i in range(9):
            f.box(((i - 4) * 0.1, y, 0), (0.012, 0.13, 0.04), "#d99a1e")
    f.ball((0, 0.66, 0.225), (0.3, 0.2, 0.03), GOLD)
    f.ball((0, 0.66, 0.24), (0.2, 0.11, 0.025), WHITE)
    for i in range(3):
        f.ball(((i - 1) * 0.16, 0.33, 0.215), (0.06, 0.045, 0.02), "#ffd98a")
    f.rbox((0, 0.92, 0.2), (0.5, 0.05, 0.02), WHITE, radius=0.01)
    return {"grip": f.point((0, 0.6, 0)), "top": f.point((0, 1.22, 0))}


def game_controller(m, o, *, yaw=0, scale=1, color=INK):
    """Habits · Twin grips, cross pad and four buttons."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.57, 0), (1.42, 0.58, 0.37), color)
    for d in (-1, 1):
        f.ball((d * 0.59, 0.41, 0), (0.31, 0.43, 0.24), color)
    for a in (0, pi / 2):
        f.box((-0.49, 0.58, 0.246), (0.39, 0.11, 0.05), STEEL, roll(a))
    for i, c in enumerate((GOLD, GREEN, BLUE, RED)):
        f.ball(
            (0.49 + 0.141 * sin(i * pi / 2), 0.58 + 0.141 * cos(i * pi / 2), 0.238),
            0.06,
            c,
        )


def stopwatch(m, o, *, yaw=0, scale=1, color=STEEL, seconds=14):
    """Habits · Stopwatch dial driven by elapsed seconds."""
    f = Frame(m, o, yaw, scale)
    f.place(props.wall_clock, (0, 0, 0), color=color, hours=0, minutes=seconds)
    f.box((0, 1.08, 0), (0.16, 0.19, 0.12), INK)
    f.box((0, 1.17, 0), (0.24, 0.07, 0.13), RED)


def progress_bar(m, o, *, yaw=0, scale=1, color=GREEN, value=0.64):
    """Habits · Static fraction from zero to one. Returns leading edge."""
    f = Frame(m, o, yaw, scale)
    v = min(1, max(0, value))
    f.box((0, 0.26, 0), (3.2, 0.52, 0.11), INK)
    if v:
        f.box((1.5 * (v - 1), 0.26, 0.075), (3 * v, 0.34, 0.051), color)
    return {"edge": f.point((-1.5 + 3 * v, 0.26, 0.1))}


def decision_buttons(m, o, *, yaw=0, scale=1, color=GREEN):
    """Habits · Raised accept and decline buttons."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.ball((0.67 * d, 0.59, 0), (0.54, 0.54, 0.12), color if d > 0 else RED)
    for a in (-0.76, 0.76):
        f.box((-0.67, 0.59, 0.13), (0.092, 0.61, 0.046), WHITE, roll(a))
    f.path([(0.36, 0.56, 0.14), (0.59, 0.34, 0.14), (0.95, 0.83, 0.14)], 0.056, WHITE)


def reward_badge(m, o, *, yaw=0, scale=1, color=GOLD):
    """Habits · Star medal with twin ribbons."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.box((d * 0.2, 0.46, 0), (0.27, 0.81, 0.063), RED, roll(d * 0.33))
    f.ball((0, 1, 0.05), (0.57, 0.57, 0.16), color)
    f.path(
        [
            (0.39 * sin(i * 4 * pi / 5), 1 + 0.39 * cos(i * 4 * pi / 5), 0.22)
            for i in range(6)
        ],
        0.034,
        WHITE,
    )
