"""A four-legged reindeer with a grounded idle and an airborne bound."""

from math import cos, sin

from ..asset_geometry import paint, tube
from ..core import V, align, roll, rot, tilt


def reindeer(
    m,
    t,
    o,
    *,
    yaw=0,
    scale=1,
    coat="#af6037",
    nose="#302032",
    collar="#ae1531",
    antlers="#673529",
    flying=False,
    phase=0,
    harness=True,
    id="reindeer",
):
    """Return the two world-space rein attachments, in -X then +X order."""
    if scale <= 0:
        raise ValueError("Reindeer scale must be positive")
    R = rot(yaw)
    stride = 8 * t + phase
    lift = 0.087 * sin(stride) if flying else 0
    fur, cream, dark = paint(coat), paint("#ffe4b7"), paint("#261728")

    def p(x, y, z):
        return o + R @ V(x, y + lift, z) * scale

    def oval(center, size, material, axes=R):
        m.ball(center, V(*size) * scale, *material, axes, 14, 10)

    oval(p(0, 1.15, 0), (0.386, 0.445, 0.83), fur)
    oval(p(0, 1.01, 0.09), (0.327, 0.344, 0.68), cream)
    oval(p(0, 1.33, -0.794), (0.116, 0.134, 0.24), cream, R @ tilt(0.49))
    neck = R @ tilt(0.46)
    oval(p(0, 1.55, 0.572), (0.32, 0.64, 0.32), fur, neck)
    oval(p(0, 1.43, 0.769), (0.235, 0.472, 0.195), cream, neck)
    head = p(0, 2.024, 0.845)
    H = R @ tilt(0.052 * sin(3 * t + phase)) @ rot(0.075 * sin(2 * t + phase))

    def h(x, y, z):
        return head + H @ V(x, y, z) * scale

    oval(head, (0.381, 0.407, 0.409), fur, H)
    oval(h(0, -0.133, 0.339), (0.311, 0.219, 0.276), cream, H)
    oval(h(0, -0.068, 0.575), (0.145, 0.11, 0.098), paint(nose), H)
    oval(h(-0.041, -0.029, 0.661), (0.025, 0.016, 0.012), paint("white"), H)
    for d in (-1, 1):
        ear = H @ roll(-d * 1.04)
        oval(h(0.411 * d, 0.199, -0.047), (0.109, 0.237, 0.084), fur, ear)
        oval(h(0.438 * d, 0.219, 0.014), (0.055, 0.16, 0.033), paint("#f39978"), ear)
        oval(h(0.219 * d, 0.057, 0.316), (0.069, 0.099, 0.054), dark, H)
        oval(h(0.218 * d - 0.014, 0.094, 0.365), (0.018, 0.022, 0.014), paint("white"), H)
        # Tapered antler beams, each with two forward tines.
        beam = [
            h(0.18 * d, 0.31, -0.075),
            h(0.25 * d, 0.54, -0.14),
            h(0.44 * d, 0.7, -0.2),
            h(0.5 * d, 0.92, -0.13),
        ]
        horn = paint(antlers)
        tube(m, beam, V(0.065, 0.055, 0.043, 0.012) * scale, horn, H[:, 2], samples=14)
        for j in (1, 2):
            tip = beam[j] + H @ V(-0.027 * d, 0.21, 0.12) * scale
            tube(
                m,
                [beam[j], (beam[j] + tip) / 2 + H[:, 2] * 0.027 * scale, tip],
                V(0.049, 0.033, 0.009) * scale,
                horn,
                H[:, 0],
                samples=7,
            )
        for j in range(3):
            oval(p(0.319 * d, 1.335 - 0.045 * (j % 2), -0.33 + 0.19 * j), (0.039, 0.04, 0.046), cream)
        for end in (-1, 1):
            hip = p(0.209 * d, 1.122, 0.474 * end)
            swing = cos(stride) * d * end if flying else 0
            knee = p(0.21 * d, 0.647 + 0.104 * abs(swing), 0.38 * end + 0.23 * swing)
            hoof = p(
                0.21 * d, 0.104 + (0.23 + 0.126 * swing if flying else 0), 0.536 * end + 0.41 * swing
            )
            oval((hip + knee) / 2, (0.133, 0.345, 0.151), fur, align(hip - knee))
            m.rod(knee, hoof, 0.073 * scale, *fur, n=9)
            oval(knee, (0.089, 0.087, 0.089), fur)
            oval(hoof, (0.102, 0.104, 0.137), dark)
            if not flying:
                base = hoof - R[:, 1] * 0.104 * scale
                heel, toe = base - R[:, 2] * 0.079 * scale, base + R[:, 2] * 0.094 * scale
                m.soles.append((heel, toe))
                m.contacts.append((id, d, end, heel, toe))
    links = tuple(p(d * 0.335, 1.632, 0.628) for d in (-1, 1))
    if harness:
        oval(p(0, 1.632, 0.628), (0.361, 0.117, 0.369), paint(collar), neck)
        for link in links:
            m.ball(link, 0.071 * scale, 48)
        m.ball(p(0, 1.437, 0.97), 0.095 * scale, 48)
    return links
