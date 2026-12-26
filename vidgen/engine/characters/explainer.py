"""Role accessories follow the animated head and torso frames."""

from ..asset_geometry import paint
from ..core import roll
from math import pi, sin, cos


def glasses(m, h, H, frame):
    for d in (-1, 1):
        for y in (-0.126, 0.105):
            m.box(h(d * 0.15, y, 0.474), (0.274, 0.023, 0.022), *frame, H)
        for x in (0.02, 0.28):
            m.box(h(d * x, -0.01, 0.474), (0.018, 0.24, 0.022), *frame, H)
        m.rod(h(d * 0.28, 0.05, 0.47), h(d * 0.502, 0.05, 0), 0.012, *frame)
    m.box(h(0, 0.026, 0.474), (0.06, 0.02, 0.023), *frame, H)


def accessories(m, spec, h, H, body, B):
    role = spec.accessory
    navy = paint("#172944")
    gold = paint("#ffbe42")
    if role == "parent":
        for d in (-1, 1):
            m.ball(h(d * 0.475, -0.145, 0.076), 0.045, *gold, H)
        for y, z in ((0.24, 0.32), (0.48, 0.31), (0.72, 0.295)):
            m.ball(body(0, y, z), 0.029, *gold, B)
    elif role == "headset":
        mint = paint(spec.clothes)
        last = h(0.57, 0, 0)
        for i in range(1, 26):
            a = i * pi / 25
            point = h(0.57 * cos(a), 0.657 * sin(a), 0)
            m.rod(last, point, 0.039, *navy)
            m.ball(point, 0.039, *navy)
            last = point
        for d in (-1, 1):
            m.ball(h(0.547 * d, 0, 0), (0.103, 0.189, 0.164), *navy, H)
            m.ball(h(0.628 * d, 0, 0), (0.039, 0.124, 0.111), *mint, H)
            m.ball(h(0.65 * d, 0, 0), (0.031, 0.082, 0.078), *navy, H)
        m.rod(h(-0.59, -0.09, 0.075), h(-0.43, -0.209, 0.421), 0.021, *navy)
        m.rod(h(-0.43, -0.209, 0.421), h(-0.2, -0.209, 0.488), 0.021, *navy)
        m.ball(h(-0.2, -0.209, 0.488), (0.079, 0.047, 0.043), *navy, H)
        m.ball(h(-0.2, -0.209, 0.529), 0.018, *mint, H)
    elif role == "pilot":
        m.ball(h(0, 0.414, 0), (0.565, 0.226, 0.57), *navy, H)
        m.ball(h(0, 0.245, 0.38), (0.45, 0.038, 0.31), *navy, H)
        m.box(h(0, 0.41, 0.567), (0.28, 0.036, 0.032), *gold, H)
        m.ball(h(0, 0.41, 0.573), 0.06, *gold, H)
        for d in (-1, 1):
            m.box(body(d * 0.29, 0.91, 0.15), (0.16, 0.055, 0.12), *gold, B)
    elif role == "doctor":
        for d in (-1, 1):
            a, b = body(d * 0.18, 0.99, 0.21), body(d * 0.14, 0.6, 0.31)
            m.rod(a, b, 0.019, *navy)
            m.rod(b, body(0, 0.49, 0.34), 0.019, *navy)
        m.ball(body(0, 0.49, 0.35), (0.081, 0.081, 0.032), *paint("#248992"), B)
    elif role == "scientist":
        glasses(m, h, H, navy)
    elif role == "badge":
        m.box(body(0.135, 0.73, 0.29), (0.21, 0.14, 0.03), *paint("#fff5d6"), B)
        m.box(body(0.135, 0.75, 0.31), (0.16, 0.025, 0.016), *navy, B)
    elif role == "engineer":
        m.ball(h(0, 0.28, 0), (0.544, 0.29, 0.54), *gold, H)
        m.ball(h(0, 0.21, 0.15), (0.59, 0.046, 0.57), *gold, H)
        m.box(h(0, 0.49, 0), (0.084, 0.19, 0.48), *gold, H)
    elif role in ("student", "child"):
        m.box(body(0, 0.57, -0.39), (0.71, 0.89, 0.32), *navy, B)
        m.box(body(0, 0.44, -0.57), (0.58, 0.39, 0.09), *gold, B)
        for d in (-1, 1):
            m.box(
                body(d * 0.24, 0.62, 0.225),
                (0.074, 0.78, 0.062),
                *navy,
                B @ roll(-d * 0.08),
            )
