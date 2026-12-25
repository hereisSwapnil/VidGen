"""Sun presets and the optional look that grades each one.

SUNS keeps the original ``(direction, dawn, storm)`` tuples. A light may also
have a Look that restyles the sky, fog, key and shade colors and the final grade.
The five original lights have no Look, so they render as they always did.
"""

from dataclasses import dataclass

import numpy as np

from ..core import unit, up

SUNS = {
    "dawn": ((-0.942, 0.255, 0.206), 1.0, 0.0),
    "noon": ((-0.697, 0.68, 0.221), 0.0, 0.0),
    "dusk": ((0.856, 0.24, -0.35), 0.86, 0.24),
    "night": ((0.45, 0.62, -0.64), 0.0, 0.94),
    "alpine": ((-0.824, 0.557, -0.105), 0.0, 0.0),
    # Story looks. Interior keys come from the open camera side (+Z) so the
    # three standing walls of a set never shade its floor.
    "golden_hour": ((-0.78, 0.3, 0.42), 0.4, 0.0),
    "sunset": ((0.62, 0.17, -0.58), 0.9, 0.12),
    "overcast": ((-0.3, 0.86, 0.35), 0.0, 0.0),
    "stormy": ((-0.35, 0.74, 0.42), 0.0, 0.5),
    "moonlit": ((0.5, 0.56, 0.52), 0.0, 0.72),
    "neon": ((-0.5, 0.52, 0.6), 0.0, 0.78),
    "interior_warm": ((-0.42, 0.7, 0.58), 0.3, 0.0),
    "interior_cool": ((0.38, 0.74, 0.56), 0.0, 0.0),
    "candlelight": ((-0.3, 0.55, 0.7), 0.3, 0.5),
    "space": ((-0.62, 0.38, 0.6), 0.0, 0.62),
}


@dataclass(frozen=True)
class Look:
    """Grade applied on top of a SUNS entry. The defaults change nothing."""

    zenith: tuple = (0.0, 0.0, 0.0)  # custom sky gradient, blended in by ``sky``
    horizon: tuple = (0.0, 0.0, 0.0)
    sky: float = 0.0
    clouds: float = 1.0  # cloud cover multiplier
    stars: float = 0.0
    moon: float = 0.0  # cool disc and halo at the light direction
    glow: float = 1.0  # sun disc, halo and lens glare
    key: tuple = (1.0, 1.0, 1.0)  # multiplies lit surfaces
    shade: tuple = (1.0, 1.0, 1.0)  # multiplies surfaces facing away
    haze: tuple = (0.0, 0.0, 0.0)  # fog color, blended in by ``haze_mix``
    haze_mix: float = 0.0
    fog: float = 1.0  # fog density multiplier
    rim: tuple = (0.0, 0.0, 0.0)  # scenery edge-light color, blended by ``rim_mix``
    rim_mix: float = 0.0
    gain: tuple = (1.0, 1.0, 1.0)  # final grade
    lift: tuple = (0.0, 0.0, 0.0)
    saturation: float = 1.0
    vignette: float = 1.0
    bloom: float = 1.0

    def uniforms(self):
        return dict(
            lookZenith=(*self.zenith, self.sky),
            lookHorizon=(*self.horizon, self.sky),
            lookSky=(self.clouds, self.stars, self.moon, self.glow),
            lookKey=tuple(self.key),
            lookShade=tuple(self.shade),
            lookHaze=(*self.haze, self.haze_mix),
            lookFog=float(self.fog),
            lookRim=(*self.rim, self.rim_mix),
            gradeGain=tuple(self.gain),
            gradeLift=tuple(self.lift),
            gradeFx=(self.saturation, self.vignette, self.bloom),
        )


NEUTRAL = Look()

LOOKS = {
    "golden_hour": Look(
        zenith=(0.2, 0.44, 0.84),
        horizon=(1.12, 0.74, 0.42),
        sky=0.7,
        clouds=0.8,
        key=(1.07, 0.97, 0.84),
        shade=(0.9, 0.9, 1.06),
        haze=(1.0, 0.8, 0.6),
        haze_mix=0.7,
        fog=1.3,
        gain=(1.03, 1.0, 0.95),
        lift=(0.01, 0.004, -0.004),
        saturation=1.0,
        bloom=1.25,
    ),
    "sunset": Look(
        zenith=(0.2, 0.2, 0.52),
        horizon=(1.2, 0.48, 0.26),
        sky=0.85,
        clouds=1.1,
        key=(1.16, 0.84, 0.66),
        shade=(0.82, 0.78, 1.12),
        haze=(0.95, 0.5, 0.42),
        haze_mix=0.75,
        fog=1.6,
        gain=(1.05, 0.98, 0.95),
        saturation=1.1,
        bloom=1.3,
    ),
    "overcast": Look(
        zenith=(0.56, 0.61, 0.68),
        horizon=(0.84, 0.86, 0.88),
        sky=1.0,
        clouds=0.0,
        glow=0.0,
        key=(0.86, 0.88, 0.92),
        shade=(1.3, 1.27, 1.12),
        haze=(0.8, 0.83, 0.87),
        haze_mix=1.0,
        fog=2.4,
        gain=(0.98, 1.0, 1.02),
        saturation=0.86,
        bloom=0.6,
    ),
    "stormy": Look(
        zenith=(0.1, 0.13, 0.19),
        horizon=(0.33, 0.37, 0.43),
        sky=1.0,
        clouds=0.0,
        glow=0.0,
        key=(1.1, 1.12, 1.1),
        shade=(1.25, 1.2, 1.05),
        haze=(0.3, 0.35, 0.42),
        haze_mix=1.0,
        fog=1.5,
        gain=(0.95, 1.0, 1.06),
        saturation=0.8,
        vignette=1.35,
        bloom=0.8,
    ),
    "moonlit": Look(
        zenith=(0.012, 0.03, 0.1),
        horizon=(0.07, 0.15, 0.3),
        sky=1.0,
        clouds=0.35,
        stars=1.0,
        moon=1.0,
        glow=0.0,
        key=(1.3, 1.4, 1.58),
        shade=(0.92, 0.98, 1.14),
        haze=(0.07, 0.13, 0.27),
        haze_mix=1.0,
        fog=0.6,
        rim=(0.55, 0.8, 1.5),
        rim_mix=0.6,
        gain=(0.96, 1.0, 1.08),
        vignette=1.25,
        bloom=1.3,
    ),
    "neon": Look(
        zenith=(0.03, 0.012, 0.09),
        horizon=(0.42, 0.08, 0.36),
        sky=1.0,
        clouds=0.0,
        stars=0.35,
        glow=0.0,
        key=(1.55, 1.0, 1.5),
        shade=(0.7, 1.1, 1.6),
        haze=(0.26, 0.08, 0.32),
        haze_mix=1.0,
        fog=0.7,
        rim=(0.2, 1.3, 1.6),
        rim_mix=1.0,
        gain=(1.06, 0.98, 1.08),
        saturation=1.2,
        vignette=1.3,
        bloom=1.9,
    ),
    "interior_warm": Look(
        zenith=(0.1, 0.07, 0.07),
        horizon=(0.3, 0.2, 0.15),
        sky=1.0,
        clouds=0.0,
        glow=0.0,
        key=(1.08, 0.98, 0.86),
        shade=(1.18, 1.02, 0.84),
        haze=(0.32, 0.22, 0.16),
        haze_mix=1.0,
        fog=0.35,
        gain=(1.03, 1.0, 0.95),
        lift=(0.012, 0.005, 0.0),
        vignette=1.2,
        bloom=1.2,
    ),
    "interior_cool": Look(
        zenith=(0.07, 0.09, 0.13),
        horizon=(0.2, 0.25, 0.32),
        sky=1.0,
        clouds=0.0,
        glow=0.0,
        key=(0.98, 1.02, 1.08),
        shade=(1.02, 1.08, 1.14),
        haze=(0.2, 0.25, 0.32),
        haze_mix=1.0,
        fog=0.35,
        gain=(0.98, 1.0, 1.04),
        vignette=1.15,
    ),
    "candlelight": Look(
        zenith=(0.02, 0.012, 0.02),
        horizon=(0.1, 0.05, 0.035),
        sky=1.0,
        clouds=0.0,
        glow=0.0,
        key=(1.42, 1.02, 0.66),
        shade=(0.86, 0.62, 0.5),
        haze=(0.1, 0.05, 0.035),
        haze_mix=1.0,
        fog=0.5,
        gain=(1.03, 0.99, 0.93),
        saturation=0.92,
        vignette=1.5,
        bloom=1.5,
    ),
    "space": Look(
        zenith=(0.004, 0.006, 0.02),
        horizon=(0.02, 0.016, 0.05),
        sky=1.0,
        clouds=0.0,
        stars=2.2,
        glow=0.0,
        key=(1.5, 1.4, 1.26),
        shade=(0.5, 0.56, 0.84),
        haze=(0.01, 0.012, 0.035),
        haze_mix=1.0,
        fog=0.12,
        rim=(0.5, 0.75, 1.5),
        rim_mix=0.7,
        saturation=1.05,
        vignette=1.25,
        bloom=1.5,
    ),
}


def look(name):
    """Return the grade for a light name. Lights without one use the neutral grade."""
    return LOOKS.get(name, NEUTRAL)


def sunlight(o, scale, z, snap=0):
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    matrix = np.eye(4)
    matrix[:3, :3] = np.vstack([x, y, -z]) / scale
    matrix[:3, 3] = -matrix[:3, :3] @ o
    if snap:
        matrix[:2, 3] = np.round(matrix[:2, 3] * snap / 2) * 2 / snap
    return matrix
