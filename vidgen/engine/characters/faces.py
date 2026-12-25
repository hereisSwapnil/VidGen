"""Facial acting: named expressions become one blendable parameter vector per face.

The face shader draws brows, lids, pupils and the mouth from these numbers, so
two expressions cross-fade smoothly and gaze, speech and blinks layer on top.
"""

from functools import lru_cache

import numpy as np

# Order is the palette layout read by beanFace() in costume.glsl. Keep in step.
PARAMS = (
    "brow_y", "brow_tilt", "brow_asym",
    "eye_open", "eye_scale", "lid_top",
    "lid_bottom", "closed_curve", "cross",
    "pupil", "gaze_x", "gaze_y",
    "wink", "mouth_w", "mouth_curve",
    "mouth_open", "mouth_round", "teeth",
    "mouth_asym", "mouth_wave", "mouth_x",
    "tear", "blush", "heart",
    "sweat", "tongue", "flags",
)  # fmt: skip
ROWS = 9 + len(PARAMS) // 3

_REST = dict(
    brow_y=0.0, brow_tilt=-0.045, brow_asym=0.0,
    eye_open=1.0, eye_scale=1.0, lid_top=0.0,
    lid_bottom=0.0, closed_curve=-0.35, cross=0.0,
    pupil=1.0, gaze_x=0.0, gaze_y=0.0,
    wink=0.0, mouth_w=0.087, mouth_curve=0.0,
    mouth_open=0.0, mouth_round=0.0, teeth=0.0,
    mouth_asym=0.0, mouth_wave=0.0, mouth_x=0.0,
    tear=0.0, blush=0.0, heart=0.0,
    sweat=0.0, tongue=0.0, flags=0.0,
)  # fmt: skip

_GRIN = dict(mouth_w=0.14, mouth_open=0.085, teeth=1.0, mouth_asym=0.065, mouth_curve=0.012)
_OH = dict(mouth_w=0.061, mouth_open=0.145, mouth_round=1.0)

# Every entry lists only what differs from the resting face.
FACES = {
    "neutral": {},
    "smile": _GRIN,
    "surprised": dict(_OH, brow_tilt=-0.38, brow_y=0.015),
    "squint": dict(_OH, cross=1.0),
    "determined": dict(brow_tilt=0.43, lid_top=0.4),
    "blink": dict(_GRIN, eye_open=0.0, closed_curve=0.55),
    "sad": dict(brow_tilt=-0.38, mouth_curve=-0.03, gaze_y=-0.25, lid_top=0.12),
    "happy": dict(
        _GRIN, mouth_w=0.152, mouth_open=0.105, mouth_curve=0.03, mouth_asym=0.0,
        brow_y=0.028, lid_bottom=0.36, blush=0.55,
    ),
    "laugh": dict(
        mouth_w=0.155, mouth_open=0.17, mouth_curve=0.03, teeth=0.3, tongue=1.0,
        eye_open=0.0, closed_curve=1.0, brow_y=0.04, blush=0.45,
    ),
    "angry": dict(
        brow_tilt=0.62, brow_y=-0.04, lid_top=0.3, pupil=0.82,
        mouth_w=0.105, mouth_open=0.062, mouth_curve=-0.034, teeth=1.0,
    ),
    "scared": dict(
        brow_tilt=-0.5, brow_y=0.04, eye_scale=1.2, pupil=0.5,
        mouth_w=0.1, mouth_open=0.06, mouth_curve=-0.02, mouth_wave=1.0, teeth=1.0,
        sweat=1.0,
    ),
    "worried": dict(
        brow_tilt=-0.46, brow_y=0.012, gaze_x=-0.35, gaze_y=-0.2,
        mouth_w=0.07, mouth_curve=-0.022, mouth_wave=0.7, sweat=0.7,
    ),
    "shocked": dict(
        brow_tilt=-0.14, brow_y=0.065, eye_scale=1.32, pupil=0.36,
        mouth_w=0.078, mouth_open=0.2, mouth_round=0.85,
    ),
    "thinking": dict(
        brow_asym=0.055, lid_top=0.14, gaze_x=0.75, gaze_y=0.7,
        mouth_w=0.048, mouth_x=0.055, mouth_asym=0.12,
    ),
    "smirk": dict(
        brow_asym=0.045, brow_tilt=0.1, lid_top=0.34, gaze_x=0.4,
        mouth_w=0.1, mouth_asym=0.3, mouth_x=0.03, mouth_curve=0.012,
    ),
    "wink": dict(_GRIN, wink=1.0, brow_asym=-0.03, blush=0.3),
    "cry": dict(
        eye_open=0.0, closed_curve=-1.0, brow_tilt=-0.56, brow_y=0.01, tear=1.0,
        mouth_w=0.1, mouth_open=0.105, mouth_curve=-0.045, mouth_round=0.25,
        mouth_wave=0.5, tongue=0.6, blush=0.35,
    ),
    "sleepy": dict(
        lid_top=0.62, brow_tilt=-0.14, brow_y=-0.02, pupil=0.92, gaze_y=-0.45,
        mouth_w=0.04, mouth_open=0.06, mouth_round=1.0,
    ),
    "confused": dict(
        brow_asym=0.075, brow_tilt=-0.1, gaze_x=-0.5, gaze_y=0.25, lid_top=0.1,
        mouth_w=0.075, mouth_wave=1.0, mouth_x=-0.03, mouth_asym=-0.1,
    ),
    "disgusted": dict(
        brow_tilt=0.34, brow_asym=0.03, brow_y=-0.02, lid_top=0.3, lid_bottom=0.45,
        gaze_x=-0.3, mouth_w=0.09, mouth_open=0.07, mouth_curve=-0.04,
        mouth_wave=0.8, tongue=1.0,
    ),
    "love": dict(_GRIN, mouth_asym=0.0, mouth_curve=0.025, heart=1.0, blush=1.0, brow_y=0.03),
    "talk": dict(mouth_w=0.075, mouth_open=0.095, mouth_round=0.5, teeth=0.32),
}  # fmt: skip

EXPRESSIONS = tuple(FACES)

# Older costumes paint their faces from these seven moods only.
_LEGACY = ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")
_FALLBACK = dict(
    happy="smile", laugh="blink", angry="determined", scared="surprised",
    worried="sad", shocked="surprised", thinking="neutral", smirk="smile",
    wink="smile", cry="sad", sleepy="blink", confused="neutral",
    disgusted="squint", love="smile", talk="surprised",
)  # fmt: skip

WHITES, LASHES, LIPS, ELDER, MOUSTACHE, BEARD, GRIT, NOSE, BARE = (1 << i for i in range(9))
_CLASSIC = ("curl", "knit", "swept", "plain")


def legacy(expression, acting=None):
    """Nearest of the seven original moods, for the hand-painted winter cast."""
    if acting:
        other, weight, _, _, _, blink = acting
        if blink > 0.6:
            return 5
        if other and weight > 0.5:
            expression = other
    return _LEGACY.index(_FALLBACK.get(expression, expression))


def acting(gaze=None, talk=0.0, blink=0.0, blend=None):
    """Normalise the optional pose() face arguments. None means a plain expression."""
    other, weight = blend if blend else (None, 0.0)
    if other is not None and other not in FACES:
        raise ValueError(f"Unknown expression {other!r}")
    gx, gy = (0.0, 0.0) if gaze is None else gaze
    values = [float(v) for v in (weight, gx, gy, talk, blink)]
    if not np.isfinite(values).all():
        raise ValueError("Expected finite gaze, talk, blink and blend values")
    weight, gx, gy, talk, blink = values
    weight, talk, blink = (min(1.0, max(0.0, v)) for v in (weight, talk, blink))
    gx, gy = (min(1.0, max(-1.0, v)) for v in (gx, gy))
    if not (weight and other) and not (gx or gy or talk or blink):
        return None
    return (other if weight else None, round(weight, 3), round(gx, 3), round(gy, 3),
            round(talk, 3), round(blink, 3))  # fmt: skip


@lru_cache(maxsize=4096)
def _look(spec, expression):
    """One named expression on one character, before gaze, speech or blinks."""
    face = dict(_REST, **FACES[expression])
    own = FACES[expression]
    classic = not spec.wardrobe and not spec.build and spec.style in _CLASSIC
    worried = face["brow_tilt"] < -0.2 or face["eye_scale"] > 1.05
    flags = 0
    if classic and not worried:
        # The first cast keeps its half-lidded, slightly smug resting look.
        if "brow_tilt" not in own:
            face["brow_tilt"] = 0.19
        if spec.style != "plain" and face["eye_open"] > 0.5:
            face["lid_top"] = max(face["lid_top"], 0.4)
    if not classic or worried or spec.style in ("knit", "swept") or face["heart"] or face["lid_bottom"] > 0.2:
        flags |= WHITES
    if expression in ("angry", "scared"):
        flags |= GRIT
    return face, flags


def _spec_flags(spec):
    return (
        LASHES * bool(spec.lashes)
        | LIPS * bool(spec.lips)
        | ELDER * (spec.age == "elder")
        | MOUSTACHE * (spec.beard in ("moustache", "beard"))
        | BEARD * (spec.beard == "beard")
        | NOSE * bool(spec.build)
        | BARE * (spec.hairstyle == "balding")
    )


def face_rows(spec, expression, act=None):
    """Pack the final face into palette rows 9 and up for one material."""
    face, flags = _look(spec, expression)
    if act:
        other, weight, gx, gy, talk, blink = act
        face = dict(face)
        if other:
            target, target_flags = _look(spec, other)
            face = {k: face[k] + (target[k] - face[k]) * weight for k in face}
            if weight > 0.5:
                flags = target_flags
        face["gaze_x"] = min(1.0, max(-1.0, face["gaze_x"] + gx))
        face["gaze_y"] = min(1.0, max(-1.0, face["gaze_y"] + gy))
        face["eye_open"] *= 1 - blink
        if talk:
            # Speech opens whatever mouth the mood already has and rounds it a little.
            face["mouth_open"] += talk * (0.115 - 0.3 * face["mouth_open"])
            face["mouth_round"] = min(1.0, face["mouth_round"] + 0.4 * talk)
            face["mouth_w"] += talk * (0.08 - face["mouth_w"]) * 0.45
            face["teeth"] += talk * (0.34 - face["teeth"]) * 0.8
            face["tongue"] = max(face["tongue"], 0.5 * talk)
    face["flags"] = flags | _spec_flags(spec)
    return np.array([face[k] for k in PARAMS], "f4").reshape(-1, 3)
