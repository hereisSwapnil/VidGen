from math import cos, pi, sin

import numpy as np

from ..characters import pose, rig
from ..core import V, ease, lerp, rot, up


def steps(phase, at, heading=None, contact=1.0):
    # A foot stays on a single tread until the other foot has landed.
    feet = []
    for d in (-1, 1):
        offset = (d + 1) // 2
        n = 2 * int(np.floor((phase - offset) / 2)) + offset
        w = ease(contact, 2, phase - n)
        a, b = at(n, d), at(n + 2, d)
        pitch = () if heading is None else (rot(lerp(heading(n), heading(n + 2), w)),)
        feet.append(
            (
                lerp(a, b, w) + up * ((0.28 if contact == 1 else 0.54) * sin(w * pi)),
                n if phase - n <= contact else None,
                *pitch,
            )
        )
    return feet


def turn(t, start, end, yaw0, yaw1):
    return lerp(yaw0, yaw1, ease(start, end, t))


def gesture(t, start, end):
    return sin(pi * ease(start, end, t))


def walk(m, t, spec, origin, yaw=0, stride=0.85, cadence=2.3, running=False, wave=0, **pose_args):
    scale = pose_args.get("scale", 1) * spec.height
    phase = t * cadence
    A = rot(yaw)

    def at(j, d):
        return A @ V(0.17 * d, 0, (j + 0.5) * stride)

    feet = steps(phase, at, contact=0.69 if running else 1.0)
    feet = [(origin + scale * p, *rest) for p, *rest in feet]
    o = origin + A[:, 2] * phase * stride * scale
    swing = cos(phase * pi)
    R = rig(spec)
    # Arms swing from where they hang for this character, bent more at a run.
    low = R.legs + R.rest[1] + 0.12 + (0.34 if running else 0)
    hands = [
        o + scale * A @ V(R.rest[0] * d, low + 0.1 * swing**2, 0.12 + d * swing * (0.5 if running else 0.42))
        for d in (-1, 1)
    ]
    high = V(R.shoulder + 0.42 + 0.16 * sin(t * 16), R.legs + R.shoulder_y + 0.82 * R.reach, 0.24)
    hands[1] = lerp(hands[1], o + scale * A @ high, wave)
    # Explicit world hands, for a carried prop, replace the swing on that side.
    held = pose_args.pop("hands", None)
    if held is not None:
        hands = [h if x is None else x for h, x in zip(hands, held)]
    return pose(
        m,
        t,
        spec,
        o,
        yaw,
        feet=feet,
        hands=hands,
        bob=(0.14 if running else 0.07) * sin(phase * pi) ** 2,
        lean=0.16 if running else 0.043,
        bank=0.054 * swing,
        **pose_args,
    )


from .acting import (  # noqa: E402
    Body as Body,
    Performance as Performance,
    Talk as Talk,
    angry as angry,
    attach as attach,
    blink_amount as blink_amount,
    carry as carry,
    cheer as cheer,
    clap as clap,
    dance as dance,
    emote as emote,
    emote_blend as emote_blend,
    expression as expression,
    expressions as expressions,
    facepalm as facepalm,
    fall as fall,
    grab_time as grab_time,
    hand_over as hand_over,
    hands_on_hips as hands_on_hips,
    head_height as head_height,
    hold as hold,
    idle as idle,
    lean_in as lean_in,
    look_at as look_at,
    nod_yes as nod_yes,
    perform as perform,
    performance as performance,
    pick_up as pick_up,
    point as point,
    push as push,
    recoil as recoil,
    shake_no as shake_no,
    shrug as shrug,
    sit as sit,
    skid as skid,
    slump as slump,
    sneak as sneak,
    stand as stand,
    supports as supports,
    talk_envelope as talk_envelope,
    talk_gesture as talk_gesture,
    think as think,
    travel_distance as travel_distance,
    turn_around as turn_around,
    wave as wave,
)
