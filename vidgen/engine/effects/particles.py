"""Place the original Air simulations in an actor or scene coordinate frame."""

import numpy as np

from ..core import V, rot


def _place(m, air, o, axes, scale, opacity):
    if not np.isfinite(scale) or scale <= 0 or not 0 <= opacity <= 1:
        raise ValueError("Use positive finite scale and opacity between zero and one")
    for row in air.rows:
        row[:, :3] = o + scale * (row[:, :3] @ axes.T)
        row[:, 3] *= scale
        row[:, 4] *= opacity
        if row.shape[1] > 9:  # streak and beam axes turn and scale with the frame
            row[:, 7:10] = scale * (row[:, 7:10] @ axes.T)
        m.air.rows.append(row)


def snow(
    m, t, o, *, yaw=0, scale=1, opacity=1, count=620, span=16, follow_camera=False
):
    """Weather · Falling snow around o. Enable follow_camera for a continuous field around the lens."""
    from . import Air

    if span <= 0 or not np.isfinite(span) or count < 0:
        raise ValueError("Expected a positive span and nonnegative flake count")
    air = Air()
    axes = rot(yaw)
    center = axes.T @ (m.eye - o) / scale if follow_camera and scale > 0 else V(0, 0, 0)
    air.snow(center, t, count=count, span=span)
    _place(m, air, o, axes, scale, opacity)


def powder(m, t, o, *, yaw=0, scale=1, opacity=1, duration=1):
    """Impact · Pass seconds since contact. The plume clears after duration seconds."""
    from . import Air

    if not np.isfinite(duration) or duration <= 0:
        raise ValueError("Expected positive burst duration")
    air = Air()
    air.powder(V(0, 0, 0), t / duration)
    _place(m, air, o, rot(yaw), scale, opacity)


def smoke(m, t, o, *, yaw=0, scale=1, opacity=1):
    """Atmosphere · Place at a chimney or vent. Yaw turns the rising plume's drift."""
    from . import Air

    air = Air()
    air.smoke(V(0, 0, 0), t)
    _place(m, air, o, rot(yaw), scale, opacity)


def breath(m, t, o, *, yaw=0, scale=1, opacity=1, head_axes=None):
    """Atmosphere · Pass head position and head_axes from pose. Match the actor scale."""
    from . import Air

    air = Air()
    axes = rot(yaw)
    if head_axes is not None:
        axes = head_axes @ axes
    # Stagger small eddies along the exhalation. Later puffs inherit the
    # strength of the breath at emission, then spread and fade as they rise.
    u = (np.arange(48) / 48 + t * 1.25) % 1
    phase = 2 * np.pi * (t - 0.8 * u)
    strength = (0.5 + 0.5 * np.cos(phase)) ** 2
    drift = u * np.sin(phase * 3 + u * 7)
    p = np.stack(
        (
            0.065 * drift,
            -0.228 + 0.16 * u + 0.18 * u**2 + 0.057 * drift,
            0.57 + 0.88 * u,
        ),
        axis=1,
    )
    air.emit(p, 0.039 + 0.205 * u, (0.035 + 0.21 * strength) * (1 - u), 2, u)
    _place(m, air, o, axes, scale, opacity)
