"""Animal companions built from core primitives and posed from absolute time.

Each builder takes ``(m, t, o)`` like the reindeer rig. Move the origin and yaw
from the scene; the gait, tail and head motion come from ``t`` alone, so seeking
and shutter samples agree. ``pose`` selects ``stand``, ``walk``, ``run`` or ``sit``.
"""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame
from ..core import V, roll, rot, tilt
from ..details import GOLD, INK, RED, WHITE

CREAM = "#ffe9c9"
PINK = "#f39aa6"
POSES = ("stand", "walk", "run", "sit")


def _gait(pose, t, cadence, phase):
    if pose not in POSES:
        raise ValueError(f"Expected one of {POSES}")
    speed = {"stand": 0, "walk": 1, "run": 1.9, "sit": 0}[pose]
    return speed, t * cadence * (1.6 if pose == "run" else 1) * 2 * pi / 2 + phase


def _leg(f, m, hip, length, swing, lift, r, color, paw, *, fold=0, id=None, key=None,
         ground=None, grounded=True):
    """Two-segment leg from a local hip. Returns the local paw center."""
    foot = V(hip[0], max(r * 0.9, lift), hip[2] + swing)
    if fold:
        foot = V(hip[0], r * 0.9, hip[2] + fold)
    reach = np.linalg.norm(foot - hip)
    slack = max(0.0, length * length - reach * reach) ** 0.5 * 0.5
    knee = (hip + foot) / 2 + V(0, 0, -slack if not fold else slack * 0.2)
    f.capsule(hip, knee, r * 1.25, color, r2=r)
    f.capsule(knee, foot, r, color, r2=r * 0.9)
    f.ball(foot + V(0, 0, r * 0.5), (r * 1.25, r * 0.9, r * 1.7), paw)
    if grounded and foot[1] <= r * 0.9 + 1e-9:
        heel, toe = f.point(foot + V(0, -r * 0.9, -r)), f.point(foot + V(0, -r * 0.9, r * 2))
        m.soles.append((heel, toe))
        if id is not None:
            m.contacts.append((id, *key, heel, toe))
    return foot


def _eyes(f, h, x, y, z, r, iris=INK, slit=False):
    for d in (-1, 1):
        f.ball(h(d * x, y, z), (r, r * 1.15, r * 0.6), WHITE if iris != INK else INK, f.H)
        if iris != INK:
            f.ball(h(d * x, y, z + r * 0.34), (r * 0.72, r * 0.86, r * 0.4), iris, f.H)
            f.ball(h(d * x, y, z + r * 0.6), (r * (0.16 if slit else 0.4), r * 0.62, r * 0.2),
                   INK, f.H)
        f.ball(h(d * x - r * 0.25, y + r * 0.4, z + r * 0.62), r * 0.24, WHITE, f.H)


def dog(m, t, o, *, yaw=0, scale=1, color="#c98a4b", pose="stand", cadence=3.0, phase=0,
        look=0, happy=True, collar=RED, id=None):
    """Animals · Friendly dog that stands, walks, runs or sits and wags on time."""
    speed, ph = _gait(pose, t, cadence, phase)
    f = Frame(m, o, yaw, scale)
    sit = pose == "sit"
    bob = 0.035 * speed * abs(sin(ph)) + 0.008 * sin(2.2 * t + phase)
    B = tilt(-0.62) if sit else tilt(0.03 * speed * sin(ph * 2))
    pivot = V(0, 0.5 if sit else 0.86 + bob, -0.5)

    def b(x, y, z):
        return pivot + B @ V(x, y, z + 0.5)

    f.ball(b(0, 0, 0), (0.36, 0.37, 0.72), color, B)
    f.ball(b(0, -0.1, 0.12), (0.3, 0.29, 0.56), CREAM, B)
    f.ball(b(0, 0.1, 0.5), (0.35, 0.39, 0.36), color, B)
    f.ball(b(0, -0.02, 0.62), (0.26, 0.3, 0.26), CREAM, B)
    neck = b(0, 0.34, 0.62)
    head = neck + V(0, 0.32, 0.2) + V(0, 0.02 * sin(1.9 * t + phase), 0)
    f.capsule(b(0, 0.16, 0.56), head - V(0, 0.1, 0.08), 0.24, color, r2=0.2)
    H = rot(look + 0.1 * sin(0.9 * t + phase)) @ tilt(0.06 * sin(1.3 * t) - (0.1 if sit else 0))
    f.H = H

    def h(x, y, z):
        return head + H @ V(x, y, z)

    f.ball(head, (0.36, 0.34, 0.36), color, H)
    f.ball(h(0, -0.1, 0.3), (0.22, 0.17, 0.25), CREAM, H)
    f.ball(h(0, -0.03, 0.54), (0.085, 0.065, 0.06), INK, H)
    f.ball(h(-0.025, -0.005, 0.585), 0.016, WHITE, H)
    _eyes(f, h, 0.15, 0.09, 0.29, 0.058)
    for d in (-1, 1):
        f.capsule(h(d * 0.1, 0.2, 0.3), h(d * 0.2, 0.19, 0.27), 0.016, "#7a4a25")
        flop = 0.25 + 0.12 * speed * sin(ph * 2 + d)
        f.ball(h(d * 0.34, 0.02, -0.02), (0.1, 0.25, 0.14), "#8a5a30", H @ roll(d * flop))
    if happy:
        f.ball(h(0, -0.2, 0.36), (0.13, 0.05, 0.14), "#5a2a2a", H)
        f.ball(h(0, -0.24, 0.42), (0.07, 0.025, 0.12), PINK, H @ tilt(0.35))
    else:
        f.capsule(h(-0.08, -0.17, 0.5), h(0.08, -0.17, 0.5), 0.012, INK)
    f.torus(neck + V(0, 0.06, 0.02), 0.25, 0.045, collar, axis=B @ V(0, 0.9, 0.42))
    f.ball(neck + V(0, -0.12, 0.27), (0.06, 0.06, 0.025), GOLD, finish="metal")
    wag = 0.7 * sin(9 * t + phase) if happy else 0.15 * sin(2 * t)
    root = b(0, 0.18, -0.68)
    T = B @ rot(wag) @ tilt(-0.75 if not sit else -1.2)
    f.capsule(root, root + T @ V(0, 0.28, 0), 0.075, color, r2=0.06)
    f.capsule(root + T @ V(0, 0.28, 0), root + T @ rot(wag * 0.6) @ V(0, 0.56, 0.08), 0.06,
              color, r2=0.035)
    f.ball(root + T @ rot(wag * 0.6) @ V(0, 0.58, 0.085), 0.045, CREAM)
    stride = 0.3 * speed
    for d in (-1, 1):
        for end in (-1, 1):
            a = ph + (0 if d * end > 0 else pi)
            swing = stride * sin(a)
            lift = 0.16 * speed * max(0.0, cos(a))
            if sit and end < 0:
                hip = V(d * 0.3, 0.3, -0.42)
                f.ball(hip, (0.17, 0.26, 0.3), color)
                _leg(f, m, V(d * 0.32, 0.2, -0.3), 0.3, 0, 0, 0.085, color, CREAM, fold=0.34,
                     id=id, key=(d, end))
                continue
            hip = b(d * 0.22, -0.12, 0.5 * end + (0.08 if end > 0 else 0))
            if not sit:
                f.ball(hip + V(0, 0.02, 0), (0.15, 0.24, 0.2), color)
            _leg(f, m, hip, hip[1] * 1.04, swing, lift, 0.085, color, CREAM, id=id if speed == 0 else None,
                 key=(d, end))
    return {
        "head": f.point(head),
        "mouth": f.point(h(0, -0.2, 0.5)),
        "back": f.point(b(0, 0.38, 0)),
        "collar": f.point(neck + V(0, -0.12, 0.3)),
        "tail": f.point(root),
        "axes": f.axes @ H,
    }


def cat(m, t, o, *, yaw=0, scale=1, color="#f08a3c", pose="stand", cadence=3.2, phase=0,
        look=0, eyes="#6fc36b", stripes=True, id=None):
    """Animals · Cat with a swaying tail that stands, walks, runs or sits on time."""
    speed, ph = _gait(pose, t, cadence, phase)
    f = Frame(m, o, yaw, scale)
    sit = pose == "sit"
    bob = 0.025 * speed * abs(sin(ph)) + 0.006 * sin(2 * t + phase)
    B = tilt(-0.95) if sit else tilt(0.02 * speed * sin(ph * 2))
    pivot = V(0, 0.36 if sit else 0.64 + bob, -0.42)
    dark = "#b8601f" if color == "#f08a3c" else INK

    def b(x, y, z):
        return pivot + B @ V(x, y, z + 0.42)

    f.ball(b(0, 0, 0), (0.25, 0.27, 0.6), color, B)
    f.ball(b(0, -0.08, 0.1), (0.2, 0.2, 0.46), CREAM, B)
    f.ball(b(0, 0.04, 0.42), (0.25, 0.27, 0.27), color, B)
    if stripes:
        for z in (-0.3, -0.1, 0.1):
            f.torus(b(0, 0.02, z), 0.245, 0.03, dark, axis=B @ V(0, 0, 1), start=0.11,
                    fraction=0.28, flat=1.6, segments=10)
    head = b(0, 0.34, 0.6) + V(0, 0.1 if sit else 0.0, 0.05)
    H = rot(look + 0.12 * sin(0.8 * t + phase)) @ tilt(0.05 * sin(1.1 * t))
    f.H = H

    def h(x, y, z):
        return head + H @ V(x, y, z)

    f.capsule(b(0, 0.12, 0.46), head - V(0, 0.08, 0.05), 0.17, color, r2=0.15)
    f.ball(head, (0.31, 0.27, 0.27), color, H)
    f.ball(h(0, -0.09, 0.2), (0.15, 0.1, 0.12), CREAM, H)
    f.ball(h(0, -0.05, 0.315), (0.04, 0.028, 0.025), PINK, H)
    _eyes(f, h, 0.13, 0.05, 0.2, 0.07, eyes, slit=True)
    for d in (-1, 1):
        ear = H @ roll(-d * 0.35) @ tilt(-0.1)
        f.turned(h(d * 0.19, 0.17, -0.02), [0.12, 0.07, 0.001], [0, 0.13, 0.25], color, ear,
                 n=10, depth=0.6)
        f.turned(h(d * 0.19, 0.18, 0.02), [0.075, 0.04, 0.001], [0, 0.1, 0.19], PINK, ear,
                 n=8, depth=0.4)
        for k in (-1, 0, 1):
            f.line(h(d * 0.1, -0.08, 0.27), h(d * 0.36, -0.08 + 0.05 * k, 0.24), 0.005, WHITE)
        f.capsule(h(d * 0.015, -0.085, 0.31), h(d * 0.07, -0.12, 0.29), 0.008, INK)
    root = b(0, 0.12, -0.56)
    sway = 0.5 * sin(1.7 * t + phase)
    if sit:
        pts = [root, root + V(0.25 + 0.1 * sway, -0.2, -0.1), V(0.5, 0.07, 0.1) + V(0.1 * sway, 0, 0),
               V(0.42, 0.07, 0.5)]
    else:
        pts = [root, root + V(0.06 * sway, 0.22, -0.26), root + V(0.2 * sway, 0.62, -0.3),
               root + V(0.34 * sway, 0.92, -0.12 + 0.1 * cos(1.7 * t + phase))]
    f.tube(pts, [0.065, 0.06, 0.052, 0.045], color, axis=(1, 0, 0), samples=18)
    f.ball(pts[-1], 0.05, dark if stripes else color)
    stride = 0.24 * speed
    for d in (-1, 1):
        for end in (-1, 1):
            a = ph + (0 if d * end > 0 else pi)
            if sit and end < 0:
                f.ball(V(d * 0.22, 0.24, -0.38), (0.14, 0.22, 0.26), color)
                _leg(f, m, V(d * 0.24, 0.16, -0.26), 0.24, 0, 0, 0.062, color, CREAM, fold=0.3,
                     id=id, key=(d, end))
                continue
            hip = b(d * 0.15, -0.1, 0.42 * end + (0.06 if end > 0 else 0))
            if sit:
                hip = V(d * 0.13, 0.62, 0.08)
            _leg(f, m, hip, hip[1] * 1.03, stride * sin(a), 0.12 * speed * max(0.0, cos(a)),
                 0.062, color, CREAM, id=id if speed == 0 else None, key=(d, end))
    return {
        "head": f.point(head),
        "mouth": f.point(h(0, -0.12, 0.3)),
        "back": f.point(b(0, 0.28, 0)),
        "tail": f.point(pts[-1]),
        "axes": f.axes @ H,
    }


def songbird(m, t, o, *, yaw=0, scale=1, color="#3d8fd1", flying=False, cadence=4.0,
             phase=0, belly="#ffd9a0", look=0):
    """Animals · Small bird that hops and chirps, or flaps when flying=True."""
    f = Frame(m, o, yaw, scale)
    beat = t * cadence * 2 * pi + phase
    if flying:
        lift, B = 0.06 * sin(beat), tilt(0.25)
        flap = 0.95 * sin(beat)
    else:
        hop = max(0.0, sin(t * cadence * 0.5 * pi + phase)) ** 6
        lift, B = 0.16 * hop, tilt(-0.3 - 0.1 * hop)
        flap = 0.35 * hop
    c = V(0, 0.36 + lift, 0)

    def b(x, y, z):
        return c + B @ V(x, y, z)

    f.ball(c, (0.2, 0.2, 0.28), color, B)
    f.ball(b(0, -0.04, 0.06), (0.165, 0.16, 0.21), belly, B)
    head = b(0, 0.17, 0.2)
    H = rot(look + 0.25 * sin(1.3 * t + phase)) @ tilt(0.12 * sin(2.1 * t + phase))
    f.H = H

    def h(x, y, z):
        return head + H @ V(x, y, z)

    f.ball(head, (0.15, 0.145, 0.15), color, H)
    chirp = 0.5 + 0.5 * sin(7 * t + phase)
    f.turned(h(0, 0.005, 0.13), [0.05, 0.001], [0, 0.13], GOLD, H @ tilt(pi / 2 - 0.12 * chirp),
             n=10, depth=0.8)
    f.turned(h(0, -0.01, 0.13), [0.04, 0.001], [0, 0.1], "#e89a1c",
             H @ tilt(pi / 2 + 0.3 * chirp), n=10, depth=0.6)
    _eyes(f, h, 0.085, 0.035, 0.105, 0.03)
    f.ball(h(0, 0.15, -0.03), (0.03, 0.06, 0.07), color, H @ tilt(-0.5))
    for d in (-1, 1):
        wing = "#2d6fa8" if color == "#3d8fd1" else color
        if flying:
            W = B @ roll(d * (0.2 + flap))
            f.ball(b(d * 0.15, 0.05, -0.02) + W @ V(d * 0.3, 0, -0.03), (0.36, 0.028, 0.16),
                   wing, W)
        else:
            W = B @ roll(-d * (0.12 + flap)) @ tilt(0.25)
            f.ball(b(d * 0.185, 0.0, -0.05), (0.04, 0.12, 0.2), wing, W)
    f.slab([b(-0.05, 0.03, -0.22), b(0.05, 0.03, -0.22), b(0.085, 0.07, -0.44),
            b(-0.085, 0.07, -0.44)], 0.025, wing)
    for d in (-1, 1):
        if flying:
            f.capsule(b(d * 0.07, -0.16, -0.02), b(d * 0.07, -0.2, -0.16), 0.014, GOLD)
            continue
        foot = V(d * 0.08, lift * 0.9 + 0.015, 0.03)
        f.capsule(b(d * 0.07, -0.14, 0), foot, 0.014, GOLD)
        for z, x in ((0.09, 0), (0.07, d * 0.05), (-0.05, 0)):
            f.capsule(foot, foot + V(x, -0.005, z), 0.011, GOLD)
        if lift < 0.01:
            m.soles.append((f.point(foot + V(0, -0.015, -0.05)), f.point(foot + V(0, -0.015, 0.09))))
    return {"head": f.point(head), "beak": f.point(h(0, 0, 0.26)), "back": f.point(b(0, 0.2, -0.05)),
            "axes": f.axes @ H}
