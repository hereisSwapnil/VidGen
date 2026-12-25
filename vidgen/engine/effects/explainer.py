"""World-space explainer graphics. Animate using elapsed shot time."""

from math import sin, pi, cos
from ..asset_geometry import Frame, paint
from ..core import ease
from ..props.explainer import (
    AQUA,
    INK,
    GOLD,
    PAPER,
    RED,
    digits,
    arrow_pointer,
    timeline,
)


def highlight_glow(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Emphasis · Pulsing halo. Center the target one unit above origin."""
    f = Frame(m, o, yaw, scale)
    r = 0.8 + 0.08 * sin(5 * t)
    for i in range(3):
        f.ring((0, 1, 0), r + 0.055 * i, 0.038 / (i + 1), color, glow=True)


def spotlight(m, t, o, *, yaw=0, scale=1, color="#fff3aa"):
    """Emphasis · Moving stage beam and pool. Decorative, without relighting."""
    f = Frame(m, o, yaw, scale)
    x = 0.48 * sin(3 * t)
    f.ball((x, 0.04, 0), (0.89, 0.04, 0.84), color)
    f.box((0, 2.87, 0), (0.48, 0.25, 0.46), INK)
    for i in range(12):
        a = i * pi / 6
        f.line(
            (0.18 * cos(a), 2.75, 0.18 * sin(a)),
            (x + 0.83 * cos(a), 0.04, 0.83 * sin(a)),
            0.009,
            color,
        )


def outline_reveal(m, t, o, *, yaw=0, scale=1, color=AQUA):
    """Emphasis · Trace a circular outline in one second around a subject."""
    f = Frame(m, o, yaw, scale)
    u = ease(0, 1, t)
    if u:
        f.ring((0, 1, 0), 0.94, 0.034, color, fraction=u)
    f.ball((0.94 * sin(2 * pi * u), 1 + 0.94 * cos(2 * pi * u), 0), 0.06, GOLD)


def _shell(f, center, size, color):
    # Screen-door transparency preserves depth ordering in the opaque renderer.
    f.mesh.ball(
        f.point(center), f.scale * size, 19, paint(color)[1], f.axes, n=36, m=24
    )


def transparent_cutaway(m, t, o, *, yaw=0, scale=1, color=AQUA, core=RED):
    """Inspection · Exploded spherical shell. Set core=None to supply an interior."""
    f = Frame(m, o, yaw, scale)
    if core:
        f.ball((0, 1, 0), 0.49, core)
    _shell(f, (0, 1, 0), 0.94, color)
    f.ring((0, 1, 0.63), 0.7, 0.024, PAPER)
    f.line((0, 1, 0.65), (1.24, 1 + ease(0, 1, t), 0.65), 0.016, GOLD)


def x_ray_view(m, t, o, *, yaw=0, scale=1, color="#49b6ec"):
    """Inspection · Stylized bone scan. A schematic illustration only."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1, -0.47), (1.55, 2, 0.08), INK)
    _shell(f, (0, 1, 0), 0.87, color)
    f.line((-0.32, 0.48, 0), (0.32, 1.52, 0), 0.115, PAPER)
    for d in (-1, 1):
        for k in (-1, 1):
            f.ball((d * 0.32 + k * 0.105, 1 + d * 0.52 - k * 0.067, 0), 0.141, PAPER)
    f.box((0, 0.12 + 1.76 * (t % 1), 0.91), (1.66, 0.035, 0.03), color)


def grid_overlay(m, o, *, yaw=0, scale=1, color=AQUA):
    """Guides · Open grid. Offset slightly forward from the underlying surface."""
    f = Frame(m, o, yaw, scale)
    for i in range(11):
        f.box((i * 0.3 - 1.5, 0.9, 0), (0.011, 1.8, 0.012), color)
    for i in range(7):
        f.box((0, i * 0.3, 0.007), (3, 0.011, 0.012), color)


def blueprint_overlay(m, o, *, yaw=0, scale=1, color=PAPER, backing=True):
    """Guides · Drafting grid and dimensioned wheel. Disable backing to layer."""
    f = Frame(m, o, yaw, scale)
    if backing:
        f.box((0, 0.94, -0.05), (3.2, 1.88, 0.07), "#12448a")
    f.place(grid_overlay, (0, 0.04, 0), color="#387cbc")
    for r in (0.2, 0.59, 0.68):
        f.ring((0, 0.94, 0.03), r, 0.011, color)
    for i in range(6):
        a = i * pi / 3
        f.ring((0.41 * cos(a), 0.94 + 0.41 * sin(a), 0.03), 0.08, 0.009, color, 16)
    for x in (-0.68, 0.68):
        f.box((x, 0.51, 0.04), (0.015, 0.91, 0.012), color)
    f.box((0, 0.13, 0.04), (1.64, 0.015, 0.012), color)


def measurement_lines(m, o, *, yaw=0, scale=1, color=GOLD, width=2):
    """Guides · Dimension line with witness marks. Returns both endpoints."""
    if width <= 0:
        raise ValueError("Expected positive width")
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.42, 0), (width, 0.026, 0.026), color)
    for d in (-1, 1):
        x = d * width / 2
        f.box((x, 0.29, 0), (0.024, 0.58, 0.024), color)
        for k in (-1, 1):
            f.line((x, 0.42, 0), (x - d * 0.15, 0.42 + k * 0.08, 0), 0.019, color)
    return {"ends": [f.point((d * width / 2, 0.42, 0)) for d in (-1, 1)]}


def animated_arrows(m, t, o, *, yaw=0, scale=1, color=RED):
    """Motion · Three traveling chevrons loop along local X."""
    f = Frame(m, o, yaw, scale)
    for i in range(3):
        f.place(
            arrow_pointer,
            ((i + t) % 3 - 1.38, 0, 0),
            length=0.4,
            pointer=True,
            color=color,
        )


def _counter(f, t, end, duration, color, percent):
    if duration <= 0 or end < 0:
        raise ValueError("Expected positive duration and nonnegative target")
    value = round(end * ease(0, duration, t))
    w = 0.72 * len(str(round(end))) + 0.4 + int(percent)
    f.box((0, 0.68, 0), (w, 1.36, 0.13), INK)
    if percent:
        x = w / 2 - 0.64
        f.line((x - 0.25, 0.24, 0.1), (x + 0.25, 1.12, 0.1), 0.04, color)
        for d in (-1, 1):
            f.ring((x - 0.19 * d, 0.68 + 0.31 * d, 0.1), 0.104, 0.032, color, 16)
    display = Frame(f.mesh, f.point((-0.5, 0, 0)), f.yaw, f.scale) if percent else f
    digits(display, str(value), 0.68, 1, color, 0.1)
    return value


def number_counter(m, t, o, *, yaw=0, scale=1, color=AQUA, end=250, duration=1):
    """Data · Count up to an integer and hold. Returns the displayed value."""
    return _counter(Frame(m, o, yaw, scale), t, end, duration, color, False)


def percentage_counter(m, t, o, *, yaw=0, scale=1, color=GOLD, end=100, duration=1):
    """Data · Count up in percentage points and hold at duration."""
    return _counter(Frame(m, o, yaw, scale), t, end, duration, color, True)


def timeline_animation(m, t, o, *, yaw=0, scale=1, color=GOLD, count=5):
    """Data · Travel between milestones in one second."""
    f = Frame(m, o, yaw, scale)
    f.place(timeline, (0, 0, 0), count=count)
    x = 2.4 * ease(0, 1, t) - 1.2
    f.ball((x, 0.3, 0.13), 0.116, color)
    return {"cursor": f.point((x, 0.3, 0.13))}


def before_after_transition(m, t, o, *, yaw=0, scale=1, color=AQUA, before=RED):
    """Comparison · Wipe between two colored fields in one second."""
    f = Frame(m, o, yaw, scale)
    w = 3 * ease(0, 1, t)
    f.box((0, 0.86, 0), (3, 1.72, 0.05), before)
    if w:
        f.box(((w - 3) / 2, 0.86, 0.05), (w, 1.72, 0.04), color)
    f.box((w - 1.5, 0.86, 0.1), (0.048, 1.81, 0.05), PAPER)
    return {"divider": f.point((w - 1.5, 0.86, 0.1))}


def split_screen_comparison(m, o, *, yaw=0, scale=1, color=AQUA, left=INK):
    """Comparison · Two panels with anchors for separate models or labels."""
    f = Frame(m, o, yaw, scale)
    for x, c in [(-0.91, left), (0.91, color)]:
        f.box((x, 0.99, 0), (1.8, 1.98, 0.05), c)
    f.box((0, 0.99, 0.03), (0.035, 1.98, 0.03), PAPER)
    return {"left": f.point((-0.91, 0.99, 0.06)), "right": f.point((0.91, 0.99, 0.06))}
