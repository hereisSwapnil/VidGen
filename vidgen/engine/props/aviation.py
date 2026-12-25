from .explainer import arrow_pointer
from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame, paint
from ..core import roll, tilt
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
    wheel,
)
from ..props.explainer import digits


def _rim(f, z, r, color):
    pts = [
        (
            0.51 * np.sign(sin(a)) * abs(sin(a)) ** 0.67,
            0.82 + 0.71 * np.sign(cos(a)) * abs(cos(a)) ** 0.67,
            z,
        )
        for a in np.linspace(0, 2 * pi, 41)
    ]
    f.path(pts, r, color)


def airplane_seat(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Reclining backrest and arms. Seat anchor at cushion height."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.48, 0), (0.83, 0.96, 0.74), INK)
    f.box((0, 1, 0), (1.26, 0.22, 1.19), color, finish="fabric")
    f.box((0, 1.79, -0.56), (1.28, 1.89, 0.27), color, tilt(-0.09), finish="fabric")
    for d in (-1, 1):
        f.ball((d * 0.522, 1.88, -0.416), (0.103, 0.666, 0.107), color)
        f.line((d * 0.415, 1.19, -0.364), (d * 0.415, 2.31, -0.461), 0.012, SKY)
    f.box((0, 1.68, -0.722), (0.89, 0.62, 0.125), INK, tilt(-0.09))
    f.box((0, 1.71, -0.792), (0.801, 0.48, 0.047), STEEL, tilt(-0.09))
    f.box((0, 2.47, -0.46), (0.9, 0.44, 0.16), WHITE)
    for d in (-1, 1):
        f.box((0.65 * d, 1.21, 0), (0.1, 0.54, 0.13), STEEL)
        f.box((0.65 * d, 1.5, 0), (0.15, 0.1, 1.1), INK)
    return {"seat": f.point((0, 1.11, 0))}


def rounded_window_frame(m, o, *, yaw=0, scale=1, color=WHITE):
    """Aviation · Open rounded liner. Place scenery behind the opening."""
    f = Frame(m, o, yaw, scale)
    _rim(f, 0, 0.109, color)
    _rim(f, 0.07, 0.038, STEEL)
    return {"center": f.point((0, 0.82, 0))}


def airplane_window(m, o, *, yaw=0, scale=1, color=SKY, shade=0.28):
    """Aviation · Cabin window with a sliding shade. Set shade from zero to one."""
    f = Frame(m, o, yaw, scale)
    f.place(rounded_window_frame, (0, 0, 0))
    f.ball((0, 0.82, -0.05), (0.54, 0.74, 0.045), color)
    if not 0 <= shade <= 1:
        raise ValueError("Shade outside 0..1")
    shade *= 1.37
    if shade:
        f.box((0, 1.51 - shade / 2, 0.02), (0.84, shade, 0.08), WHITE)
        f.box((0, 1.56 - shade, 0.07), (0.26, 0.038, 0.022), STEEL)


def window_pressure_layers(m, o, *, yaw=0, scale=1, color=SKY, gap=0.33):
    """Aviation · Exploded window panes. Animate gap to separate them."""
    f = Frame(m, o, yaw, scale)
    anchors = []
    for i, c in enumerate((STEEL, color, WHITE)):
        z = (i - 1) * gap
        _rim(f, z, 0.044, c)
        m.ball(
            f.point((0, 0.82, z)),
            np.array([0.51, 0.71, 0.018]) * scale,
            19,
            paint(c)[1],
            f.axes,
        )
        anchors.append(f.point((0, 0.82, z)))
    f.ring((0, 0.31, 0), 0.044, 0.015, INK)
    return {"panes": anchors}


def seatbelt(m, o, *, yaw=0, scale=1, color=INK):
    """Aviation · Lap belt with two straps and a sliding latch."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.box((0.53 * d, 0.15, 0), (0.92, 0.17, 0.04), color, roll(0.13 * d))
    f.box((0, 0.11, 0), (0.39, 0.22, 0.09), STEEL)
    f.box((0, 0.11, 0.053), (0.23, 0.14, 0.025), RED)


def tray_table(m, o, *, yaw=0, scale=1, color=STEEL):
    """Aviation · Fold-down tray with cup recess and hinges."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.1, 0), (1.15, 0.065, 0.76), color, radius=0.03)
    f.rbox((0, 0.137, 0), (1.05, 0.012, 0.66), "#a9c2cf", radius=0.006)
    f.torus((0.35, 0.142, 0), 0.14, 0.014, color, axis=(0, 1, 0))
    f.ball((0.35, 0.14, 0), (0.13, 0.008, 0.13), INK)
    f.rbox((0, 0.1, 0.385), (0.2, 0.05, 0.03), INK, radius=0.014)
    for d in (-1, 1):
        f.capsule((d * 0.53, 0.1, -0.3), (d * 0.53, 0.58, -0.5), 0.03, INK)
        f.drum((d * 0.53, 0.1, -0.3), 0.05, 0.07, INK, n=14)
        f.drum((d * 0.53, 0.58, -0.5), 0.05, 0.07, INK, n=14)
    return {"top": f.point((0, 0.145, 0)), "cup": f.point((0.35, 0.145, 0))}


def oxygen_mask(m, o, *, yaw=0, scale=1, color=GOLD):
    """Aviation · Drop mask with hose and elastic loop."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), [0.3, 0.35, 0.34, 0.26, 0.15, 0.11, 0.001],
             [0.03, 0, 0.1, 0.27, 0.38, 0.43, 0.44], color, n=28)
    f.torus((0, 0.02, 0), 0.33, 0.03, color, axis=(0, 1, 0), flat=0.8)
    f.drum((0, 0.46, 0), 0.07, 0.07, WHITE, axis=(0, 1, 0), n=14)
    f.drum((0.27, 0.2, 0), 0.06, 0.04, WHITE, axis=(1, 0.5, 0), n=14)
    f.tube([(0, 0.46, 0), (0.1, 0.75, 0), (0.24, 1.2, 0), (0.1, 1.62, 0)], 0.036, STEEL,
           samples=20)
    f.tube(
        [(-0.31, 0.1, 0), (-0.48, 0.29, -0.5), (0, 0.42, -0.74), (0.48, 0.29, -0.5),
         (0.31, 0.1, 0)],
        0.018,
        INK,
        axis=(0, 1, 0),
        samples=24,
    )
    return {"grip": f.point((0, 0.2, 0)), "hose": f.point((0.1, 1.62, 0))}


def overhead_bin(m, o, *, yaw=0, scale=1, color=WHITE):
    """Aviation · Luggage housing with inset latch."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.46, 0), (3, 0.92, 1), color)
    f.box((0, 0.43, 0.52), (2.9, 0.73, 0.09), STEEL, tilt(-0.11))
    f.box((0, 0.32, 0.59), (0.46, 0.1, 0.05), INK)


def suitcase(m, o, *, yaw=0, scale=1, color=RED):
    """Aviation · Rolling case. Grip anchor at the telescoping handle."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.75, 0), (0.95, 1.26, 0.55), color)
    for x in (-0.32, -0.16, 0, 0.16, 0.32):
        f.box((x, 0.77, 0.28), (0.043, 1, 0.033), WHITE)
    for d in (-1, 1):
        wheel(f, 0.36 * d, 0.1, 0, 0.11)
        f.line((0.2 * d, 1.37, 0), (0.2 * d, 1.93, 0), 0.026, STEEL)
    f.box((0, 1.95, 0), (0.51, 0.078, 0.085), INK)
    f.box((0, 0.75, 0), (0.969, 1.27, 0.051), INK)
    for d in (-1, 1):
        for y in (0.206, 1.31):
            f.box((d * 0.411, y, 0), (0.164, 0.156, 0.565), INK)
    f.box((-0.308, 1.067, 0.323), (0.19, 0.265, 0.036), GOLD, roll(0.21))
    f.line((-0.26, 1.36, 0.18), (-0.3, 1.18, 0.322), 0.014, INK)
    return {"grip": f.point((0, 1.95, 0))}


def passport(m, o, *, yaw=0, scale=1, color=INK):
    """Aviation · Unbranded travel booklet with globe embossing."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.34, 0), (0.48, 0.68, 0.065), color)
    f.ring((0, 0.32, 0.04), 0.124, 0.011, GOLD)
    for y in (0.32, 0.55):
        f.box((0, y, 0.04), (0.29, 0.021, 0.012), GOLD)
    f.box((0, 0.32, 0.04), (0.019, 0.26, 0.012), GOLD)


def boarding_pass(m, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Ticket with tear line and decorative gate bars."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.28, 0), (1.4, 0.56, 0.03), WHITE)
    f.box((0, 0.49, 0.02), (1.4, 0.14, 0.018), color)
    for i in range(14):
        f.box(
            (0.32 + i * 0.024, 0.23, 0.022), (0.01 + 0.006 * (i % 2), 0.27, 0.01), INK
        )
    for i in range(3):
        f.box((-0.28, 0.32 - i * 0.09, 0.02), (0.66 - 0.08 * i, 0.036, 0.012), color)


def airport_sign(m, o, *, yaw=0, scale=1, color=INK, gate=12):
    """Aviation · Gate number panel with directional arrow."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.43, 0), (2.4, 0.86, 0.1), color)
    digits(f, str(gate), 0.43, 0.47, GOLD, 0.07)
    f.place(arrow_pointer, (0.53, 0.276, 0.08), 0.47, color=WHITE)


def runway_lights(m, o, *, yaw=0, scale=1, color=GOLD):
    """Aviation · Two glowing banks of approach lights."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        for j in range(8):
            f.cylinder((d * 2, 0, j - 3.5), 0.09, 0.17, INK)
            beacon(f, (d * 2, 0.18, j - 3.5), 0.092, color)


def safety_card(m, o, *, yaw=0, scale=1, color=GOLD):
    """Aviation · Illustrated cabin card with belt and mask icons."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.69, 0), (1, 1.38, 0.05), WHITE)
    f.box((0, 1.27, 0.04), (1, 0.2, 0.04), color)
    f.place(seatbelt, (0, 0.15, 0.07), 0.43)
    f.place(oxygen_mask, (0, 0.5, 0.28), 0.39)


def cabin_pressure_gauge(m, o, *, yaw=0, scale=1, color=GREEN, level=0.64):
    """Aviation · Normalized dial for schematic pressure readings."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.6, 0), (0.6, 0.6, 0.08), WHITE)
    f.ring((0, 0.6, 0), 0.56, 0.04, INK)
    for a in np.linspace(-2, 2, 13):
        f.line(
            (0.39 * sin(a), 0.6 + 0.39 * cos(a), 0.08),
            (0.49 * sin(a), 0.6 + 0.49 * cos(a), 0.08),
            0.022,
            color if abs(a) < 1.4 else RED,
        )
    a = 4 * level - 2
    f.line((0, 0.6, 0.1), (0.38 * sin(a), 0.6 + 0.38 * cos(a), 0.1), 0.023, INK)
    f.ball((0, 0.6, 0.1), 0.064, RED)
