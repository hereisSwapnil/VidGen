from math import cos, pi, sin

import numpy as np

from .. import props, vehicles
from ..asset_geometry import Frame
from ..core import ease
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    WHITE,
    cloud,
    trail,
)
from ..props.explainer import digits


def air_pressure_arrows(m, t, o, *, yaw=0, scale=1, color=BLUE):
    """Aviation · Inward pressure markers. Center the pane between them."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        for y in (0, 0.62, 1.24):
            f.place(
                props.arrow_pointer,
                (d * (1.72 - 0.36 * sin(t * 4)), y, 0),
                0.78,
                yaw=pi if d > 0 else 0,
                color=color,
            )


def airflow_lines(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Aviation · Streamlines bending around a wing section."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 1, 0), (1, 0.14, 0.21), STEEL)
    for d in (-1, 1):
        for j in range(3):
            trail(
                f,
                [
                    (x, 1 + d * (0.17 + j * 0.18 + 0.21 * np.exp(-x * x)), 0)
                    for x in np.linspace(-2, 2, 21)
                ],
                t * 0.6 + j * 0.09,
                color,
                0.018,
            )


def cabin_pressure(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Aviation · Pulsing particles within a circular cabin outline."""
    f = Frame(m, o, yaw, scale)
    f.ring((0, 1.5, 0), 1.44, 0.05, STEEL)
    for i in range(24):
        a = i * 2.4 + t * 0.46
        r = (0.24 + 0.93 * (i % 7) / 6) * (1 + 0.1 * sin(4 * t + i))
        f.ball((r * sin(a), 1.5 + r * cos(a), 0), 0.061, color)


def turbulence(m, t, o, *, yaw=0, scale=1, color=BLUE, amplitude=0.16):
    """Aviation · Airframe displacement. Returns the offset origin for attached objects."""
    f = Frame(m, o, yaw, scale)
    p = (amplitude * sin(11 * t), amplitude * sin(19 * t), 0)
    f.place(vehicles.passenger_airplane, p, 0.55, color=color)
    return {"origin": f.point(p)}


def jet_exhaust(m, t, o, *, yaw=0, scale=1, color=GOLD):
    """Aviation · Expanding hot wake along negative Z. Place behind engine."""
    f = Frame(m, o, yaw, scale)
    for i in range(18):
        u = (i / 18 + t) % 1
        f.ball(
            (0.11 * u * sin(i), 0.55 + 0.1 * u * cos(i), -3 * u),
            (0.22 * (1 - u) + 0.04, 0.2 * (1 - u) + 0.04, 0.28),
            color if i % 2 else RED,
        )


def cloud_movement(m, t, o, *, yaw=0, scale=1, color=WHITE):
    """Aviation · Cloud bank drifting across the shot."""
    f = Frame(m, o, yaw, scale)
    for i in range(5):
        cloud(f, (i * 2 + t) % 10 - 5, 0.9 + 0.48 * sin(i), i * 0.36, 1, color)


def window_vibration(m, t, o, *, yaw=0, scale=1, color=SKY):
    """Aviation · Short local vibration centered on a cabin window."""
    f = Frame(m, o, yaw, scale)
    f.place(
        props.airplane_window,
        (0.029 * sin(41 * t), 0.024 * cos(32 * t), 0),
        color=color,
    )


def altitude_scale(m, t, o, *, yaw=0, scale=1, color=BLUE, altitude=35000):
    """Aviation · Gauge with climbing marker. Altitude in feet from zero to 50000."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1.5, 0), (1.36, 3, 0.085), INK)
    for i in range(11):
        f.box(
            (-0.44, 0.17 + i * 0.26, 0.052),
            (0.34 if i % 2 == 0 else 0.18, 0.024, 0.02),
            WHITE,
        )
    h = min(50000, max(0, altitude)) * ease(0, 2, t)
    f.box((0, 0.17 + 2.6 * h / 50000, 0.09), (1.2, 0.06, 0.04), color)
    digits(f, str(round(h)), 1.5, 0.24, GOLD, 0.14)
