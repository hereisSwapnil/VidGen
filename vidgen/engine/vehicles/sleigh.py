"""A scroll-runner sleigh, with an optional driver, cargo and team."""

from math import cos, pi, sin

import numpy as np
from scipy.interpolate import PchipInterpolator

from ..asset_geometry import paint, tube
from ..characters import pose, reindeer
from ..characters.presets import santa
from ..core import V, rot, tilt
from ..props import gift, gift_sack


def sleigh(
    m,
    o,
    *,
    yaw=0,
    color="#b50930",
    trim="#ffc143",
    loaded=False,
    wrapping=("#139781", "#f03d51", "#5962cc"),
):
    """Draw a sleigh and return world-space seat, cargo and rein guides."""
    R = rot(yaw)
    enamel, brass = paint(color), paint(trim)
    velvet = paint("#502037")

    def p(x, y, z):
        return o + R @ V(x, y, z)

    m.box(p(0, 0.53, -0.08), (1.92, 0.18, 3.48), *enamel, R)
    m.box(p(0, 0.51, -0.08), (1.945, 0.052, 3.51), *brass, R)
    m.box(p(0, 1.086, -1.748), (1.86, 0.95, 0.14), *enamel, R)
    m.box(p(0, 1.57, -1.748), (1.96, 0.081, 0.164), *brass, R)
    m.box(p(0, 1.027, 1.565), (1.84, 0.89, 0.135), *enamel, R @ tilt(0.121))
    m.box(p(0, 1.489, 1.62), (1.938, 0.085, 0.176), *brass, R)
    # Padded bench, backrest and raised parcel shelf.
    m.box(p(0, 0.919, 0.29), (1.64, 0.595, 0.82), *velvet, R)
    m.ball(p(0, 1.198, 0.292), (0.895, 0.155, 0.484), *velvet, R)
    m.box(p(0, 1.443, -0.196), (1.696, 0.966, 0.193), *velvet, R @ tilt(-0.106))
    m.box(p(0, 0.932, -1.02), (1.74, 0.624, 1.29), *enamel, R)
    z = np.linspace(-1.82, 1.65, 36)
    y = PchipInterpolator([-1.82, -1.39, -0.26, 0.47, 1.18, 1.65], [1.61, 1.38, 1.56, 1.046, 1.18, 1.53])(
        z
    )
    for d in (-1, 1):
        # Close both faces of the scalloped side panel and its top edge.
        for x in (0.867, 0.965):
            panel = np.array([[p(d * x, 0.56, a), p(d * x, b, a)] for a, b in zip(z, y)])
            m.add(panel, *enamel, n=np.broadcast_to(d * R[:, 0], panel.shape))
        rail = [p(0.915 * d, b, a) for a, b in zip(z, y)]
        tube(m, rail, 0.071, brass, R[:, 0], samples=41)
        runner = [
            p(0.779 * d, b, a)
            for a, b in [
                (-2.03, 0.278),
                (-1.88, 0.118),
                (-1.48, 0.076),
                (-0.56, 0.076),
                (0.51, 0.076),
                (1.47, 0.076),
                (1.96, 0.21),
                (2.137, 0.55),
                (1.987, 0.79),
                (1.803, 0.662),
            ]
        ]
        tube(m, runner, 0.072, brass, R[:, 0], samples=54, sides=13)
        for tip in (runner[0], runner[-1]):
            m.ball(tip, 0.092, *brass)
        for s in (-1, 1):
            m.rod(p(0.779 * d, 0.089, 1.31 * s), p(0.779 * d, 0.493, 0.9 * s), 0.069, *brass)
        # Eight-ray medallion on each panel.
        center = p(0.977 * d, 1.003, -0.681)
        for j in range(8):
            a = j * pi / 4
            length = 0.296 if j % 2 == 0 else 0.183
            tip = center + R @ V(0, cos(a), sin(a)) * length
            tube(m, [center, tip], [0.041, 0.006], brass, R[:, 0], samples=2)
        m.ball(center, 0.073, *brass)
    cargo = p(0, 1.244, -1.014)
    if loaded:
        green, red, blue = wrapping
        gift_sack(m, p(-0.403, 1.244, -1.032), yaw=yaw)
        gift(m, p(0.4, 1.244, -1.315), size=(0.724, 0.81, 0.571), yaw=yaw, color=green, ribbon=trim)
        gift(m, p(0.273, 1.244, -0.69), size=(0.448, 0.548, 0.519), yaw=yaw, color=red, ribbon="#fff2ce")
        gift(m, p(0.67, 1.244, -0.69), size=(0.292, 0.707, 0.433), yaw=yaw, color=blue, ribbon=trim)
    guides = tuple(p(0.801 * d, 1.592, 1.621) for d in (-1, 1))
    for guide in guides:
        m.ball(guide, 0.093, *brass)
    return {"seat": p(0, 1.353, 0.292), "cargo": cargo, "guides": guides}


def santa_sleigh(
    m,
    t,
    o,
    *,
    yaw=0,
    count=2,
    flying=False,
    driver=santa,
    color="#b50930",
    trim="#ffc143",
    loaded=True,
    wrapping=("#139781", "#f03d51", "#5962cc"),
    coat="#af6037",
    nose="#302032",
    turn=0,
    expression=None,
    id="sleigh",
):
    """Seat Santa, attach the reins and add paired rows, with a solo lead if odd."""
    if type(count) is not int or not 1 <= count <= 9:
        raise ValueError("Use 1 to 9 reindeer")
    R = rot(yaw)
    anchors = sleigh(m, o, yaw=yaw, color=color, trim=trim, loaded=loaded, wrapping=wrapping)
    seat = anchors["seat"]
    hands = [seat + R @ V(0.471 * d, 0.509, 0.688) for d in (-1, 1)]
    feet = [(seat + R @ V(0.25 * d, -0.733, 0.756), None if flying else 0) for d in (-1, 1)]
    pose(
        m,
        t,
        driver,
        seat - V(0, 1.36, 0),
        yaw=yaw,
        hands=hands,
        feet=feet,
        turn=turn,
        expression=expression,
        id=id,
    )
    leather = paint("#562436")
    for hand, guide in zip(hands, anchors["guides"]):
        m.rod(hand, guide, 0.026, *leather)
    previous = anchors["guides"]
    for row in range((count + 1) // 2):
        sides = (0,) if 2 * row + 1 == count else (-1, 1)
        ends = []
        for d in sides:
            origin = o + R @ V(0.807 * d, 0, 3.608 + row * 2.966)
            links = reindeer(
                m,
                t,
                origin,
                yaw=yaw,
                flying=flying,
                phase=1.7 * row + 0.65 * d,
                coat=coat,
                nose=nose,
                collar=color,
                id=f"{id}-{row}-{d}",
            )
            ends.extend(links if d == 0 else [links[0 if d < 0 else 1]])
        for a, b in zip(previous, ends):
            tube(m, [a, (a + b) / 2 - V(0, 0.123, 0), b], 0.021, leather, R[:, 0], samples=9)
        previous = ends
    return anchors
