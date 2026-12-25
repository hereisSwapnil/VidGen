"""Deterministic stereo sources shared by previews and production."""

from types import SimpleNamespace

import numpy as np
from scipy.signal import butter, sosfilt

from . import instrumental
from .packs import CUES, SPACES, SCORES, ambience, score

RATE = 48000
EFFECTS = {
    "step": ("Footstep", "Foot contact on a hard surface", 1),
    "click": ("Button click", "Switches and small mechanisms", 1),
    "pass": ("Flyby", "Center a moving object at the cue time", 1),
    "thump": ("Heavy landing", "Impact or dropped cargo", 2),
    "chime": ("Bright chime", "Reveal or magical sparkle", 1),
    "wind": ("Wind gust", "Brief outdoor swell", 6),
    "ski": ("Snow slide", "Skis or sleigh runners", 3),
    "crack": ("Ice crack", "Fracture or breaking surface", 2),
    "rumble": ("Snow rumble", "Avalanche or approaching danger", 4),
}
BEDS = {
    "rain_window": (
        "Window rain",
        "ambience",
        "Soft steady rain for a sheltered scene",
    ),
    "pine_air": ("Pine air", "ambience", "Low rolling breeze for open winter hills"),
    "winter_waltz": (
        "Winter waltz",
        "score",
        "Original plucked waltz · playful travel · default",
    ),
    "lantern_glow": (
        "Lantern glow",
        "score",
        "Original slow mallet and pad music · quiet discovery",
    ),
}


for cue, (kind, _, _, duration, _) in CUES.items():
    EFFECTS[cue] = (
        cue.replace("_", " ").title(),
        f"Foley · Synthesized {kind}",
        int(np.ceil(duration + 0.3)),
    )
for key in SPACES:
    BEDS[key] = (
        key.replace("_", " ").title(),
        "ambience",
        "Location · Continuous stereo background",
    )
for key in SCORES:
    BEDS[key] = (
        key.replace("_", " ").title(),
        "score",
        "Underscore · Original instrumental bed",
    )


def bed(key, seconds):
    n = round(seconds * RATE)
    if key in SPACES:
        return ambience(key, n)
    if key in SCORES:
        return score(key, n)
    if key == "winter_waltz":
        scene = SimpleNamespace(
            length=np.ceil(seconds * 30) / 30, fps=30, music=1, cues=[]
        )
        return instrumental(scene)[0][:n]
    if key == "lantern_glow":
        out = np.zeros((n, 2))
        for i, root in enumerate([48, 53, 45, 50] * ((n // (12 * RATE)) + 1)):
            start = i * 3 * RATE
            if start >= n:
                break
            for offset, interval in [
                (0, 0),
                (0, 7),
                (0.45, 14),
                (1.75, 19),
                (2.35, 26),
            ]:
                at = start + int(offset * RATE)
                t = np.arange(max(0, min(n - at, RATE * 5))) / RATE
                freq = 440 * 2 ** ((root + interval - 69) / 12)
                pad = interval < 12
                env = (1 - np.exp(-t * (4 if pad else 80))) * np.exp(
                    -t * (0.86 if pad else 3)
                )
                wave = 0.036 * env * np.sin(2 * np.pi * freq * t)
                out[at : at + len(t)] += wave[:, None] * [1, 0.8 if pad else 1.2]
        return out
    if key not in ("rain_window", "pine_air"):
        raise ValueError(f"Unknown audio asset {key}")
    rain = key == "rain_window"
    rng = np.random.default_rng(873)
    out = rng.normal(size=(n, 2))
    band = [500, 8400] if rain else [75, 490]
    out = sosfilt(butter(2, band, fs=RATE, btype="bandpass", output="sos"), out, axis=0)
    t = np.arange(n) / RATE
    if rain:
        drops = rng.random(n) < 0.0015
        out *= 1 + 2 * sosfilt([[1, 0, 0, 1, -0.996, 0]], drops.astype(float))[:, None]
    else:
        out *= (1 + 0.42 * np.sin(t * 1.9) + 0.23 * np.sin(t * 3.1))[:, None]
    return out * (0.012 / max(out.std(), 1e-9))


def preview(key):
    if key in BEDS:
        return bed(key, 8)
    cue = key.removeprefix("sfx_")
    scene = SimpleNamespace(
        length=EFFECTS[cue][2],
        fps=30,
        music=0,
        cues=[(0.45 if cue == "pass" else 0.04, cue)],
    )
    return instrumental(scene)[1]
