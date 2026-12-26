"""Story sets built at cast scale, with depth layers and finished on every side.

Interiors have a back wall and two side walls, an open front and no ceiling, so a
camera can work anywhere inside or in front. Exteriors keep a flat stage around the
origin and add relief, planting and background layers around it. Each builder
returns world-space anchors for staging.
"""

from math import cos, pi, sin

import numpy as np

from ..core import rot, tilt
from . import kit
from .kit import Set, blend, shade

CREAM = "#f4efe6"
CHARCOAL = "#2c3440"
OAK = "#b9834f"
WALNUT = "#7a5236"
GRASS = "#62ad4f"


def _shell(s, w, d, h, color, floor_color, *, floor_kind="plank", back=(), left=(), right=(), side=0.72, trim=CREAM):
    """Three walls and a floor. Side walls cover ``side`` of the depth from the back."""
    kit.floor(s, (w + 0.5, d + 0.5), floor_color, kind=floor_kind)
    front = -d / 2 + d * side
    walls = {
        "back": kit.wall(s, (-w / 2, -d / 2), (w / 2, -d / 2), h, color, openings=back, trim=trim),
        "left": kit.wall(s, (-w / 2, front), (-w / 2, -d / 2), h, color, openings=left, trim=trim),
        "right": kit.wall(s, (w / 2, -d / 2), (w / 2, front), h, color, openings=right, trim=trim),
    }
    for x in (-w / 2, w / 2):  # finished end caps where the side walls stop
        s.box((x, h / 2, front + 0.07), (0.38, h + 0.06, 0.14), trim)
    return walls


def _sofa(s, p, w=5.2, color="#4f7f8f", *, yaw=0.0, pillows=("#f2c14e", "#f4efe6")):
    R = rot(yaw)
    o = np.asarray(p, float)

    def at(x, y, z):
        return o + R @ np.array([x, y, z])

    s.box(at(0, 0.45, 0), (w, 0.6, 2.0), shade(color, -0.12), R, finish="fabric")
    s.box(at(0, 1.25, -0.8), (w, 1.9, 0.5), color, R, finish="fabric")
    for d in (-1, 1):
        s.box(at(d * (w / 2 - 0.25), 0.95, 0.02), (0.5, 1.3, 2.0), color, R, finish="fabric")
        s.ball(at(d * (w / 2 - 0.25), 1.6, 0.02), (0.3, 0.14, 1.0), shade(color, 0.08), finish="fabric", rotation=R)
    n = max(2, round((w - 1) / 1.5))
    cw = (w - 1.0) / n
    for i in range(n):
        x = -w / 2 + 0.5 + cw * (i + 0.5)
        s.box(at(x, 0.9, 0.2), (cw - 0.06, 0.34, 1.5), shade(color, 0.1), R, finish="fabric")
        s.box(at(x, 1.55, -0.5), (cw - 0.08, 1.0, 0.32), shade(color, 0.06), R @ tilt(-0.12), finish="fabric")
    for i, c in enumerate(pillows):
        x = (-1 if i % 2 == 0 else 1) * (w / 2 - 0.95)
        s.box(at(x, 1.38, -0.18), (0.72, 0.7, 0.24), c, R @ tilt(-0.3) @ rot(0.25 * (1 if i % 2 else -1)), finish="fabric")
    for dx in (-1, 1):
        for dz in (-1, 1):
            s.drum(at(dx * (w / 2 - 0.3), 0, dz * 0.8), 0.07, 0.16, WALNUT, finish="wood", sides=8)
    return s.point(at(0, 1.07, 0.25))


def _table(s, p, size, color=OAK, *, h=1.5, yaw=0.0, legs=CHARCOAL, round_=False):
    R = rot(yaw)
    o = np.asarray(p, float)
    w, d = size
    if round_:
        s.drum(o + (0, h - 0.1, 0), w / 2, 0.1, color, finish="wood", sides=32)
        s.line(o, o + (0, h - 0.1, 0), 0.08, legs, finish="metal")
        s.drum(o, w * 0.28, 0.06, legs, finish="metal", sides=20)
    else:
        s.box(o + (0, h - 0.06, 0), (w, 0.12, d), color, R, finish="wood")
        s.box(o + (0, h - 0.2, 0), (w - 0.3, 0.16, d - 0.3), shade(color, -0.2), R, finish="wood")
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.box(o + R @ np.array([dx * (w / 2 - 0.16), (h - 0.12) / 2, dz * (d / 2 - 0.16)]), (0.14, h - 0.12, 0.14), legs, R, finish="wood")
    return s.point(o + (0, h, 0))


def _chair(s, p, color=OAK, *, yaw=0.0, seat="#d8c3a5", h=1.0):
    """Dining chair facing local +Z at yaw 0."""
    R = rot(yaw)
    o = np.asarray(p, float)

    def at(x, y, z):
        return o + R @ np.array([x, y, z])

    s.box(at(0, h, 0), (0.95, 0.12, 0.95), seat, R, finish="fabric")
    for dx in (-1, 1):
        s.box(at(dx * 0.4, h / 2, 0.4), (0.09, h, 0.09), color, R, finish="wood")
        s.box(at(dx * 0.4, 1.15, -0.42), (0.09, 2.3, 0.09), color, R, finish="wood")
    for y in (1.55, 1.95):
        s.box(at(0, y, -0.42), (0.86, 0.26, 0.07), color, R, finish="wood")
    return s.point(at(0, h + 0.06, 0.05))


def _stool(s, p, color=CHARCOAL, seat=OAK, h=1.45):
    x, y, z = p
    s.drum((x, y + h - 0.1, z), 0.36, 0.1, seat, finish="wood", sides=18)
    s.line((x, y, z), (x, y + h - 0.1, z), 0.05, color, finish="metal")
    s.drum((x, y, z), 0.32, 0.05, color, finish="metal", sides=18)
    return s.point((x, y + h, z))


def living_room(m, o, *, yaw=0, scale=1, color="#e9d8c3", sofa="#4f7f8f", night=False):
    """Story · Lived-in lounge with sofa, armchair, rug, shelves and a garden window. Open front."""
    s = Set(m, o, yaw, scale)
    w, d, h = 17.0, 12.0, 6.4
    walls = _shell(s, w, d, h, color, "#b98a5e", back=((2.4, 5.0, 1.5, 5.1),), left=((4.4, 1.9, 0, 4.4),), right=((2.6, 2.6, 1.7, 4.9),))
    at, R = walls["back"]
    kit.window(s, at, R, 2.4, 5.0, 1.5, 5.1, curtains="#c8553d", bars=(2, 1), pane="#1f2b4d" if night else "#cdeaff", view=True)
    kit.picture(s, at, R, 9.6, 4.2, 1.5, 1.9, "#3f7cac", seed=1)
    kit.picture(s, at, R, 11.5, 4.5, 1.2, 1.2, "#c8553d", seed=2)
    kit.picture(s, at, R, 11.5, 3.0, 1.2, 1.2, "#5aa469", seed=3)
    kit.shelf(s, at, R, 14.6, 4.4, 3.0, seed=2)
    kit.shelf(s, at, R, 14.6, 3.0, 3.0, seed=5)
    lat, lR = walls["left"]
    kit.door(s, lat, lR, 4.4, 1.9, 4.4, swing=0.0)
    rat, rR = walls["right"]
    kit.window(s, rat, rR, 2.6, 2.6, 1.7, 4.9, pane="#1f2b4d" if night else "#cdeaff", view=True)
    for z in (-2.6, 1.6):
        s.box((0, h + 0.28, z), (w + 0.3, 0.44, 0.36), WALNUT, finish="wood")
    kit.pendant(s, (-2.2, h + 0.08, -2.6), 1.2, shade_color="#d9a441", r=0.6)
    # seating group
    seat = _sofa(s, (-2.2, 0, -4.4), 5.6, sofa)
    kit.rug(s, (-1.8, -1.3), (7.6, 4.8), "#c8553d")
    top = _table(s, (-2.2, 0, -1.5), (2.8, 1.5), OAK, h=0.95)
    for i, c in enumerate(("#d9534f", "#3f7cac", "#f0ad4e")):
        s.box((-2.9 + 0.03 * i, 1.0 + 0.09 * i, -1.4), (0.8 - 0.06 * i, 0.09, 0.56), c, rot(0.2 * i))
    s.drum((-1.5, 0.95, -1.6), 0.13, 0.2, CREAM, finish="gloss", sides=16)
    chair = _sofa(s, (3.6, 0, -1.6), 2.2, "#d9a441", yaw=-1.05, pillows=("#f4efe6",))
    # media console on the right wall
    s.box((7.5, 0.6, 1.0), (1.2, 1.2, 4.6), WALNUT, finish="wood")
    for z in (-0.5, 1.0, 2.5):
        s.box((6.88, 0.6, z), (0.04, 0.9, 1.36), shade(WALNUT, 0.14), finish="wood")
    s.box((7.86, 2.95, 1.0), (0.12, 2.3, 3.9), "#1b2230", finish="gloss")
    s.box((7.79, 2.95, 1.0), (0.04, 2.1, 3.7), "#3d6f93" if night else "#22324a", finish="lit" if night else "gloss")
    kit.plant(s, (7.3, 1.2, -1.0), 1.0, seed=3)
    # corners
    bulb = kit.lamp(s, (-7.3, 0, -5.1), 4.6)
    kit.plant(s, (6.9, 0, -5.0), 3.0, pot="#f4efe6", seed=1)
    s.drum((1.6, 0, -4.9), 0.5, 1.15, WALNUT, finish="wood", sides=20)
    s.turned((1.6, 1.15, -4.9), [0.001, 0.2, 0.26, 0.16, 0.3, 0.001], [0, 0, 0.3, 0.55, 0.9, 0.9], "#f2c14e", finish="lit" if night else "gloss", sides=18)
    return {
        "sofa": seat,
        "armchair": chair,
        "table": top,
        "lamp": bulb,
        "door": s.point(lat(5.35, 0, 1.2)),
        "stage": s.point((0.5, 0, 2.5)),
    }


def kitchen(m, o, *, yaw=0, scale=1, color="#dfe9e4", cabinets="#3f6f7a", night=False):
    """Story · Family kitchen with counters, stove, fridge, sink window and a breakfast island."""
    s = Set(m, o, yaw, scale)
    w, d, h = 16.0, 11.0, 6.4
    walls = _shell(s, w, d, h, color, "#e8e2d6", floor_kind="tile", back=((6.2, 3.6, 2.7, 5.0),), left=((3.6, 1.9, 0, 4.4),))
    at, R = walls["back"]
    kit.window(s, at, R, 6.2, 3.6, 2.7, 5.0, bars=(1, 0), pane="#1f2b4d" if night else "#cdeaff", view=True)
    lat, lR = walls["left"]
    kit.door(s, lat, lR, 3.6, 1.9, 4.4, color="#f4efe6", swing=1.1)
    z = -d / 2 + 0.95
    top = "#f1ece2"
    # base run with doors, handles and toe kick
    s.box((0.9, 0.12, z + 0.1), (12.2, 0.24, 1.4), CHARCOAL)
    s.box((0.9, 0.84, z), (12.2, 1.2, 1.6), cabinets)
    s.box((0.9, 1.5, z + 0.04), (12.4, 0.12, 1.76), top, finish="gloss")
    for i in range(8):
        x = -4.45 + 1.52 * i
        if 2 <= i <= 3:
            continue  # the range sits here
        s.box((x, 0.84, z + 0.81), (1.4, 1.04, 0.05), shade(cabinets, 0.1))
        s.line((x - 0.42, 1.2, z + 0.87), (x + 0.42, 1.2, z + 0.87), 0.028, "#d9dee2", finish="metal")
    # range and hood
    s.box((-0.65, 0.86, z + 0.03), (2.9, 1.26, 1.7), "#d5dade", finish="metal")
    s.box((-0.65, 0.7, z + 0.9), (2.3, 0.8, 0.05), "#1c232e", finish="gloss")
    s.line((-1.7, 1.26, z + 0.95), (0.4, 1.26, z + 0.95), 0.035, "#eef1f3", finish="metal")
    s.box((-0.65, 1.57, z), (2.8, 0.05, 1.5), "#20262f", finish="gloss")
    for dx in (-0.7, 0.7):
        for dz in (-0.34, 0.36):
            s.drum((-0.65 + dx, 1.6, z + dz), 0.3, 0.03, "#3a424d", finish="metal", sides=18)
    s.turned((-1.35, 1.63, z + 0.36), [0.001, 0.36, 0.4, 0.4, 0.001], [0, 0, 0.1, 0.5, 0.5], "#c8553d", finish="gloss", sides=20)
    s.box((-0.65, 4.2, z - 0.2), (2.9, 0.5, 1.2), "#d5dade", finish="metal")
    s.box((-0.65, 5.4, z - 0.42), (1.2, 2.0, 0.76), "#d5dade", finish="metal")
    # sink under the window
    s.box((3.2, 1.55, z + 0.05), (1.9, 0.06, 1.1), "#aeb7bd", finish="metal")
    s.box((3.2, 1.5, z + 0.05), (1.6, 0.1, 0.8), "#6f7a82", finish="metal")
    s.line((3.2, 1.56, z - 0.45), (3.2, 2.3, z - 0.45), 0.045, "#d9dee2", finish="metal")
    s.line((3.2, 2.3, z - 0.45), (3.2, 2.2, z - 0.05), 0.04, "#d9dee2", finish="metal")
    # upper cabinets either side of the window
    for x0, x1 in ((-5.2, -2.2), (0.9, 1.9), (6.0, 7.0)):
        s.box(((x0 + x1) / 2, 4.3, z - 0.35), (x1 - x0, 1.9, 0.9), cabinets)
        n = max(1, round((x1 - x0) / 1.4))
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            s.box((x, 4.3, z + 0.11), ((x1 - x0) / n - 0.1, 1.74, 0.05), shade(cabinets, 0.1))
            s.line((x, 3.6, z + 0.17), (x, 4.0, z + 0.17), 0.025, "#d9dee2", finish="metal")
    # counter dressing
    for i, c in enumerate(("#d9534f", "#f0ad4e", "#5aa469")):
        s.drum((5.0 + 0.45 * i, 1.56, z - 0.2), 0.16, 0.5 + 0.12 * i, c, finish="gloss", sides=14)
        s.drum((5.0 + 0.45 * i, 2.06 + 0.12 * i, z - 0.2), 0.17, 0.07, CREAM, finish="gloss", sides=14)
    kit.plant(s, (2.0, 2.76, -d / 2 + 0.3), 0.7, seed=4)
    # fridge on the right
    s.box((7.05, 2.6, z + 0.1), (1.7, 5.2, 1.7), "#dfe4e7", finish="metal")
    s.box((7.05, 3.7, z + 0.97), (1.56, 2.9, 0.05), "#eef1f3", finish="metal")
    s.box((7.05, 1.2, z + 0.97), (1.56, 2.0, 0.05), "#eef1f3", finish="metal")
    for y0, y1 in ((2.5, 4.6), (1.0, 2.0)):
        s.line((6.42, y0, z + 1.05), (6.42, y1, z + 1.05), 0.035, "#aeb7bd", finish="metal")
    # island with stools and pendants
    s.box((0.4, 0.78, 1.2), (6.2, 1.56, 2.2), shade(cabinets, -0.1))
    s.box((0.4, 1.62, 1.2), (6.7, 0.14, 2.7), OAK, finish="wood")
    s.turned((1.9, 1.69, 1.1), [0.001, 0.3, 0.6, 0.62, 0.001], [0, 0, 0.26, 0.3, 0.3], CREAM, finish="gloss", sides=24)
    for i, c in enumerate(("#e4572e", "#f2c14e", "#e4572e", "#7fb069")):
        s.ball((1.9 + 0.2 * cos(i * 1.7), 1.98 + 0.05 * (i % 2), 1.1 + 0.2 * sin(i * 1.7)), 0.17, c, finish="gloss", n=11, m=8)
    stools = [_stool(s, (x, 0, 3.2)) for x in (-1.6, 0.4, 2.4)]
    s.box((0.4, h + 0.28, 1.2), (w + 0.3, 0.44, 0.36), WALNUT, finish="wood")
    s.box((0.4, h + 0.28, -3.2), (w + 0.3, 0.44, 0.36), WALNUT, finish="wood")
    for x in (-1.4, 0.4, 2.2):
        kit.pendant(s, (x, h + 0.08, 1.2), 1.4, shade_color=cabinets)
    kit.rug(s, (-5.4, 2.2), (2.6, 3.6), "#d9a441")
    return {
        "island": s.point((0.4, 1.69, 1.2)),
        "counter": s.point((4.6, 1.56, z + 0.3)),
        "stove": s.point((-0.65, 1.62, z)),
        "stools": stools,
        "door": s.point(lat(4.55, 0, 1.2)),
        "stage": s.point((0, 0, 4.4)),
    }


def cafe(m, o, *, yaw=0, scale=1, color="#d9c3a3", accent="#2f6f62", night=False):
    """Story · Corner cafe with a service counter, menu board, window seats and round tables."""
    s = Set(m, o, yaw, scale)
    w, d, h = 18.0, 12.0, 6.4
    walls = _shell(s, w, d, h, color, "#8f6a4a", back=((0.9, 4.6, 1.3, 5.3),), left=((1.6, 2.0, 0, 4.5),))
    at, R = walls["back"]
    kit.window(s, at, R, 0.9, 4.6, 1.3, 5.3, frame=CHARCOAL, bars=(2, 0), pane="#1f2b4d" if night else "#cdeaff", view=True)
    lat, lR = walls["left"]
    kit.door(s, lat, lR, 1.6, 2.0, 4.5, color=accent, swing=0.0)
    # wainscot
    s.box((3.4, 0.9, -d / 2 + 0.17), (w - 7.1, 1.5, 0.08), accent, finish="wood")
    # counter
    cx, cz = 3.2, -3.4
    s.box((cx, 0.85, cz), (8.4, 1.7, 1.5), accent, finish="wood")
    s.box((cx, 1.76, cz + 0.05), (8.8, 0.14, 1.8), OAK, finish="wood")
    for i in range(6):
        s.box((cx - 3.5 + 1.4 * i, 0.85, cz + 0.77), (1.2, 1.3, 0.04), shade(accent, 0.12), finish="wood")
    # espresso machine, pastry case, register
    s.box((cx + 2.6, 2.33, cz - 0.1), (1.9, 1.0, 1.0), "#c9ced3", finish="metal")
    s.box((cx + 2.6, 2.9, cz - 0.1), (2.0, 0.14, 1.1), CHARCOAL, finish="metal")
    for dx in (-0.5, 0.5):
        s.line((cx + 2.6 + dx, 2.3, cz + 0.42), (cx + 2.6 + dx, 2.05, cz + 0.56), 0.05, CHARCOAL, finish="metal")
        s.drum((cx + 2.6 + dx, 1.84, cz + 0.56), 0.12, 0.17, CREAM, finish="gloss", sides=14)
    s.box((cx - 1.6, 2.28, cz), (2.6, 0.9, 1.1), "#cfeaf5", finish="glass")
    s.box((cx - 1.6, 1.88, cz), (2.7, 0.1, 1.2), CHARCOAL)
    for i, c in enumerate(("#d9a441", "#b5651d", "#e8c39e", "#c8553d", "#d9a441")):
        s.ball((cx - 2.5 + 0.45 * i, 2.05, cz), (0.17, 0.11, 0.17), c, n=11, m=7)
    s.box((cx + 0.55, 2.05, cz), (0.6, 0.5, 0.6), CHARCOAL, finish="gloss")
    s.box((cx + 0.55, 2.45, cz + 0.1), (0.56, 0.36, 0.05), "#9fd8cb", tilt(-0.4), finish="lit")
    # back wall: menu board, shelves with cups, pendant row
    s.box(at(12.9, 4.4, 0.16), (5.6, 2.1, 0.1), "#232a33", R, finish="wood")
    for j in range(4):
        for i in range(3):
            s.box(at(11.0 + 1.9 * i, 5.0 - 0.42 * j, 0.22), (1.3 - 0.25 * ((i + j) % 3), 0.09, 0.02), CREAM if j else "#f2c14e", R, finish="lit")
    for v in (3.4, 4.5):
        s.box(at(7.9, v, 0.34), (3.4, 0.08, 0.5), OAK, R, finish="wood")
        for i in range(7):
            s.drum(at(6.55 + 0.45 * i, v + 0.04, 0.34), 0.13, 0.26, (CREAM, "#c8553d", accent)[(i + int(v)) % 3], finish="gloss", sides=12)
    for z in (cz + 0.3, 2.2):
        s.box((0, h + 0.28, z), (w + 0.3, 0.44, 0.36), WALNUT, finish="wood")
    for x in (0.2, 3.2, 6.2):
        kit.pendant(s, (x, h + 0.08, cz + 0.3), 1.7, shade_color="#d9a441", r=0.42)
    kit.pendant(s, (-1.4, h + 0.08, 2.2), 1.5, shade_color="#d9a441", r=0.5)
    # seating: window booth plus round tables
    seats, tops = [], []
    for x0, z0 in ((-5.8, -3.6), (-5.8, 1.0)):
        tops.append(_table(s, (x0, 0, z0), (1.8, 1.8), OAK, round_=True))
        seats.append(_chair(s, (x0 - 1.5, 0, z0), WALNUT, yaw=pi / 2, seat=accent))
        seats.append(_chair(s, (x0 + 1.5, 0, z0), WALNUT, yaw=-pi / 2, seat=accent))
        s.drum((x0 + 0.3, 1.5, z0 + 0.1), 0.13, 0.26, CREAM, finish="gloss", sides=12)
    tops.append(_table(s, (-1.4, 0, 2.2), (2.0, 2.0), OAK, round_=True))
    seats.append(_chair(s, (-3.0, 0, 2.2), WALNUT, yaw=pi / 2, seat=accent))
    seats.append(_chair(s, (0.2, 0, 2.2), WALNUT, yaw=-pi / 2, seat=accent))
    s.drum((-1.2, 1.5, 2.0), 0.13, 0.26, CREAM, finish="gloss", sides=12)
    kit.plant(s, (-8.1, 0, -5.2), 3.2, pot=CHARCOAL, seed=2)
    kit.plant(s, (8.2, 0, -5.2), 2.6, pot=CREAM, seed=6)
    kit.rug(s, (-1.4, 2.2), (4.6, 4.6), "#b5523b", round_=True)
    return {
        "counter": s.point((cx, 1.83, cz)),
        "barista": s.point((cx + 1.2, 0, cz - 1.4)),
        "tables": tops,
        "seats": seats,
        "door": s.point(lat(2.6, 0, 1.2)),
        "stage": s.point((2.6, 0, 1.4)),
    }


def _layers(s, color, far=-34.0, width=120.0, seed=0, heights=(5, 8, 12)):
    """Three receding hill silhouettes. Aerial perspective is baked into the colors."""
    for i, hgt in enumerate(heights):
        tone = blend(color, "#a9c4dc", 0.1 + 0.13 * i)
        kit.ridge(s, far - 13 * i, width * (1 + 0.25 * i), hgt, tone, seed=seed + 2.3 * i, depth=9 + 3 * i, peaks=4 + i)


def park(m, o, *, yaw=0, scale=1, color=GRASS, pond=True):
    """Story · City park with a winding path, benches, lamps, flower beds, a pond and tree lines."""
    s = Set(m, o, yaw, scale)
    hill = kit.rolling(1.6, flat=11, falloff=10, seed=1.0)
    kit.ground(s, (72, 60), color, height=hill, center=(0, -6), step=1.0)
    kit.path(s, [(-34, 5.5), (-16, 3.4), (-5, 4.6), (4, 3.8), (14, 5.2), (34, 2.6)], 3.0, "#d8c7a6", samples=90, height=hill)
    kit.path(s, [(4, 3.8), (6.5, -3), (5, -10), (9, -19)], 2.0, "#d8c7a6", samples=50, height=hill)
    anchors = {"stage": s.point((0, 0, 1.2))}
    anchors["bench"] = kit.bench(s, (-4.2, 0, -1.6), 3.6)["seat"]
    anchors["bench_far"] = kit.bench(s, (11.5, 0, -1.2), 3.2, yaw=-0.5)["seat"]
    anchors["lamp"] = kit.street_lamp(s, (-7.6, 0, -1.9), 6.4, arm=0.9)
    kit.street_lamp(s, (9.0, 0, 1.4), 6.4, arm=0.9, yaw=pi)
    # bin
    s.drum((-1.6, 0, -2.0), 0.36, 1.1, "#3d6b4f", finish="metal", sides=14)
    s.drum((-1.6, 1.1, -2.0), 0.4, 0.1, CHARCOAL, finish="metal", sides=14)
    trees = [(-11, -6, 9.5, 0), (-3.2, -9.5, 11, 1), (7.5, -8.5, 9, 2), (15.5, -5, 10.5, 3), (-17, 0.5, 8.5, 4), (19, 4, 9, 5),
             (-22, -12, 12, 6), (0, -19, 12.5, 7), (15, -17, 11, 8), (25, -9, 12, 9), (-28, -3, 11, 10), (-9, -17, 10, 11),
             (-14, 9.5, 8, 12), (13, 10.5, 8.5, 13), (28, 12, 10, 14), (-30, 13, 10, 15)]
    for x, z, hh, sd in trees:
        y = float(hill(np.array(x), np.array(z)))
        kit.tree(s, (x, y - 0.1, z), hh, shade("#4f9a45", 0.1 * sin(sd * 1.7)), seed=sd, kind="round" if sd % 4 else "pine")
    for i, (x, z) in enumerate(((-6.5, -3.4), (-2.2, -3.6), (7.4, -3.2), (13.6, -3.0), (-12.5, 1.2), (3.2, -5.6))):
        kit.bush(s, (x, 0, z), 0.9 + 0.2 * (i % 2), seed=i, flowers=("#ff6b8b", "#ffd166", "#ffffff", "#c77dff")[i % 4])
    kit.grass(s, (-20, 20, -12, 9), 320, color, seed=2, keep=lambda x, z: abs(z - 4.4) > 2.4 and not (abs(x) < 3.5 and abs(z - 1) < 2.2), flowers=("#ff6b8b", "#ffd166", "#ffffff", "#c77dff"))
    for i, (x, z, r) in enumerate(((-9.5, 1.6, 0.5), (16.5, 0.6, 0.7), (2.0, -7.0, 0.45))):
        kit.rock(s, (x, 0, z), r, seed=i)
    if pond:
        px, pz = 13.0, -10.5
        s.disc((px, 0.015, pz), 5.4, "#c9b58c", squash=0.62)
        s.disc((px, 0.03, pz), 4.9, "#3f9fc4", finish="water", squash=0.6)
        for i in range(7):
            a = i * 0.9 + 0.3
            kit.rock(s, (px + 5.1 * cos(a), 0, pz + 3.1 * sin(a)), 0.36 + 0.12 * (i % 3), seed=20 + i)
        for i in range(3):
            s.disc((px - 1.5 + 1.4 * i, 0.05, pz + 0.6 * sin(i * 2.0)), 0.42, "#4d9d4f", finish="leaf", sides=14)
        anchors["pond"] = s.point((px, 0.03, pz))
    kit.fence(s, (-34, -24.5), (34, -24.5), h=1.3)
    _layers(s, "#5f9d58", far=-36, width=130, seed=3, heights=(4.5, 7, 10))
    return anchors


def meadow(m, o, *, yaw=0, scale=1, color="#74b957"):
    """Story · Open wildflower meadow with one great tree, rolling hills and far ridges."""
    s = Set(m, o, yaw, scale)
    hill = kit.rolling(3.4, flat=8, falloff=14, seed=2.2, lift=1.2)
    kit.ground(s, (90, 74), color, height=hill, center=(0, -10), step=1.0)
    kit.tree(s, (6.5, 0, -5.5), 15, "#4f9a45", seed=5)
    kit.path(s, [(-3, 14), (-1, 6), (1.5, 0.5), (6, -4)], 1.6, "#b9a36f", samples=50, height=hill)
    kit.grass(s, (-18, 18, -13, 9), 520, color, seed=7, height=0.42, keep=lambda x, z: (x * x + (z - 1.2) ** 2) > 2.2, flowers=("#ff6b8b", "#ffd166", "#ffffff", "#c77dff", "#ff9f1c"))
    for i, (x, z, r) in enumerate(((-7.5, -2.5, 0.9), (-6.2, -3.1, 0.5), (11.5, 1.5, 0.6))):
        kit.rock(s, (x, 0, z), r, seed=i + 3)
    for i, (x, z, hh) in enumerate(((-24, -22, 9), (-19, -26, 11), (22, -24, 10), (30, -16, 9), (-33, -10, 10))):
        y = float(hill(np.array(x), np.array(z)))
        kit.tree(s, (x, y - 0.2, z), hh, "#3f8c4a", seed=30 + i, kind="pine" if i % 2 else "round")
    for i, (x, y, z, r) in enumerate(((-16, 21, -44, 4.2), (10, 25, -50, 5.0), (30, 19, -40, 3.4))):
        kit.cloud(s, (x, y, z), r, seed=i)
    _layers(s, "#6aa860", far=-46, width=160, seed=1, heights=(7, 11, 16))
    return {"stage": s.point((0, 0, 1.2)), "tree": s.point((6.5, 0, -5.5)), "shade": s.point((4.6, 0, -3.2))}


def forest_path(m, o, *, yaw=0, scale=1, color="#3f8c4a", density=1.0):
    """Story · Trail through tall mixed woods with ferns, boulders, a fallen log and mushrooms."""
    s = Set(m, o, yaw, scale)
    floor_color = "#6a5a3c"
    hill = kit.rolling(1.3, flat=5, falloff=9, seed=4.0)
    kit.ground(s, (64, 70), floor_color, height=hill, center=(0, -8), step=1.0)
    trail = [(-2.5, 26), (1.5, 15), (-1.0, 7), (0.6, 0.5), (-1.6, -7), (2.4, -16), (-0.5, -27), (3, -40)]
    kit.path(s, trail, 3.2, "#a58b5e", samples=110, height=hill)
    g = kit.rng(11)
    tx = np.array([p[0] for p in trail])
    tz = np.array([p[1] for p in trail])
    placed = 0
    for i in range(int(110 * density)):
        x, z = g.uniform(-30, 30), g.uniform(-42, 24)
        clear = abs(x - np.interp(z, tz[::-1], tx[::-1])) - 3.4
        if clear < 0 or np.hypot(x, z - 2) < 9.5 or (abs(x) < 7 and z > 0):
            continue  # keep the stage and the camera corridor in front of it open
        hh = g.uniform(11, 19) * (0.8 if clear < 2 else 1.0)
        y = float(hill(np.array(x), np.array(z)))
        kit.tree(s, (x, y - 0.15, z), hh, shade(color, g.uniform(-0.18, 0.16)), seed=i, kind="pine" if g.random() < 0.6 else "round", trunk="#5f4632")
        placed += 1
    for i in range(26):
        x, z = g.uniform(-13, 13), g.uniform(-22, 10)
        if abs(x - np.interp(z, tz[::-1], tx[::-1])) < 2.6:
            continue
        kit.bush(s, (x, 0, z), g.uniform(0.6, 1.1), shade("#3d8a4b", g.uniform(-0.1, 0.15)), seed=i)
    kit.grass(s, (-12, 12, -18, 10), 300, "#4c9a4a", seed=5, height=0.5, keep=lambda x, z: abs(x - np.interp(z, tz[::-1], tx[::-1])) > 2.0)
    for i, (x, z, r) in enumerate(((-4.6, -1.5, 1.2), (-5.9, -0.6, 0.7), (4.4, 2.6, 0.9), (5.2, -6.5, 1.5), (-3.9, -9.5, 0.8))):
        kit.rock(s, (x, 0, z), r, "#7d8088", seed=i + 9)
        s.blob((x, 0.72 * r, z), (0.72 * r, 0.12 * r, 0.56 * r), "#5a9a48", seed=i, n=11, m=7)
    # fallen log
    s.line((3.6, 0.42, -2.6), (7.8, 0.5, -0.9), 0.46, "#6b4c33", finish="wood", sides=12, top=0.4)
    s.drum((3.6, 0.42, -2.6), 0.44, 0.02, "#c9a87a", rotation=tilt(pi / 2) @ rot(0), sides=12)
    for i, (x, z) in enumerate(((2.9, -1.6), (3.3, -1.3), (-3.2, 1.9), (6.4, 0.6))):
        s.line((x, 0, z), (x, 0.26, z), 0.05, CREAM)
        s.ball((x, 0.3, z), (0.17, 0.1, 0.17), "#d9534f" if i % 2 == 0 else "#e9a23b", finish="gloss", n=11, m=7)
    _layers(s, "#3f7a4c", far=-48, width=130, seed=6, heights=(9, 13, 18))
    return {"stage": s.point((0.4, 0, 1.0)), "log": s.point((5.7, 0.9, -1.75)), "trail": [s.point((x, 0, z)) for x, z in trail]}


def main_street(m, o, *, yaw=0, scale=1, color="#4a5160", night=False):
    """Story · Downtown block at cast scale: shopfronts, sidewalk, crossing, lamps and far towers."""
    s = Set(m, o, yaw, scale)
    lit = 0.75 if night else 0.18
    kit.ground(s, (84, 26), color, center=(0, 9), step=4)
    # sidewalks: the near one is the stage
    for z, dz in ((-1.2, 7.6), (20.5, 5.0)):
        s.box((0, 0.11, z), (84, 0.22, dz), "#c9cdd2")
        for x in np.arange(-40, 41, 2.5):
            s.box((x, 0.222, z), (0.03, 0.004, dz - 0.3), "#a9afb6")
    s.box((0, 0.1, 2.72), (84, 0.26, 0.26), "#9aa1a9")
    for x in np.arange(-39, 40, 6):
        s.box((x, 0.008, 10.4), (3.0, 0.016, 0.2), "#f1e9c9")
    for i in range(7):  # crossing
        s.box((-13.5, 0.008, 4.2 + 2.1 * i), (4.2, 0.016, 1.1), "#eef0f2")
    spec = [
        (-30, 11, 17, "#c97b63", None), (-18.6, 10.5, 12, "#e0b56e", "#c8553d"), (-8.2, 9, 20, "#6f8fae", "#2f6f62"),
        (1.6, 9.5, 13, "#d98e73", "#3f7cac"), (11.8, 10, 23, "#8d7fb0", None), (22.6, 10.5, 15, "#7fae9a", "#d9a441"),
        (33.5, 10, 19, "#c9a27c", None),
    ]
    doors = []
    for i, (x, w, h, c, shop) in enumerate(spec):
        kit.building(s, (x, 0.22, -10.0), (w, h, 9.4), c, seed=i, lit=lit, shop=shop)
        doors.append(s.point((x + (w * 0.3 if shop else 0), 0.22, -4.9)))
    for i, (x, w, h, c) in enumerate(((-24, 16, 12, "#b9a48d"), (-4, 20, 16, "#93a7ba"), (19, 18, 11, "#c7b091"), (38, 14, 18, "#a99bbd"))):
        kit.building(s, (x, 0.22, 28.5), (w, h, 9), c, seed=20 + i, lit=lit)
    # far towers for depth
    g = kit.rng(4)
    for i in range(16):
        x = -52 + 7 * i + g.uniform(-1.5, 1.5)
        hgt = g.uniform(22, 44)
        tone = blend(("#7f93ad", "#9a8fb5", "#8fa9a8")[i % 3], "#bcd3ea", 0.45)
        s.box((x, hgt / 2, -30 - g.uniform(0, 14)), (g.uniform(5, 8), hgt, 6), tone)
    lamps = [kit.street_lamp(s, (x, 0.22, 1.9), 7.0, arm=1.3, yaw=-pi / 2) for x in (-21, -5, 11, 27)]
    for i, x in enumerate((-15.5, 17.5, 33)):
        s.box((x, 0.5, 1.2), (1.9, 0.56, 1.9), "#8a8f96")
        kit.tree(s, (x, 0.7, 1.2), 8.5, "#57a14c", seed=i + 2)
    # hydrant, bin, bench, planter
    s.turned((7.2, 0.22, 1.7), [0.001, 0.24, 0.2, 0.2, 0.26, 0.14, 0.001], [0, 0, 0.1, 0.7, 0.8, 1.02, 1.05], "#d9453b", finish="gloss", sides=12)
    s.drum((-9.0, 0.22, -4.3), 0.42, 1.3, "#3d6b4f", finish="metal", sides=14)
    bench = kit.bench(s, (-2.4, 0.22, -4.2), 3.4)["seat"]
    for x in (5.6, 14.6):
        s.box((x, 0.6, -4.5), (2.2, 0.76, 0.9), "#7a5236", finish="wood")
        kit.bush(s, (x, 0.9, -4.5), 0.75, seed=int(x), flowers="#ff6b8b")
    return {"stage": s.point((0, 0.22, -0.6)), "road": s.point((0, 0, 8.0)), "bench": bench, "doors": doors, "lamps": lamps}


def rooftop(m, o, *, yaw=0, scale=1, color="#6d7684", lights=True):
    """Story · Rooftop terrace above the city: parapet, stair hut, water tank, string lights, skyline."""
    s = Set(m, o, yaw, scale)
    w, d = 22.0, 18.0
    s.box((0, -0.5, 0), (w, 1.0, d), color, finish="ground")
    s.box((0, -9, 0), (w - 0.6, 16, d - 0.6), shade(color, -0.25))
    for x in np.arange(-w / 2 + 2.2, w / 2, 2.2):
        s.box((x, 0.002, 0), (0.03, 0.004, d - 1.0), shade(color, -0.2))
    # parapet with coping, lower at the front so a camera can look in
    for cx, cz, sx, sz in ((0, -d / 2 + 0.2, w, 0.4), (-w / 2 + 0.2, 0, 0.4, d), (w / 2 - 0.2, 0, 0.4, d), (0, d / 2 - 0.2, w, 0.4)):
        hgt = 0.5 if cz > 0 else 1.5
        s.box((cx, hgt / 2, cz), (sx, hgt, sz), shade(color, 0.12))
        s.box((cx, hgt + 0.06, cz), (sx + 0.16, 0.12, sz + 0.16), CREAM)
    # stair hut with door and lamp
    s.box((-7.2, 2.3, -5.6), (4.6, 4.6, 4.2), "#b7654a")
    s.box((-7.2, 4.72, -5.6), (5.0, 0.24, 4.6), CHARCOAL)
    s.box((-7.2, 2.15, -3.47), (1.9, 4.3, 0.1), CREAM)
    s.box((-7.2, 2.1, -3.43), (1.6, 4.1, 0.1), "#2f6f62", finish="wood")
    s.ball((-6.6, 2.1, -3.34), 0.08, "#e0b152", finish="metal", n=9, m=6)
    s.box((-7.2, 4.5, -3.3), (0.5, 0.16, 0.3), CHARCOAL, finish="metal")
    s.box((-7.2, 4.4, -3.3), (0.36, 0.08, 0.22), "#ffe2a8", finish="lit")
    # water tank on legs
    for dx in (-1, 1):
        for dz in (-1, 1):
            s.line((6.6 + dx * 1.2, 0, -5.4 + dz * 1.2), (6.6 + dx * 1.0, 3.0, -5.4 + dz * 1.0), 0.09, CHARCOAL, finish="metal")
    s.drum((6.6, 3.0, -5.4), 1.9, 3.0, "#9a6a45", finish="wood", sides=22)
    for y in (3.4, 4.5, 5.6):
        s.drum((6.6, y, -5.4), 1.93, 0.12, CHARCOAL, finish="metal", sides=22)
    s.drum((6.6, 6.0, -5.4), 2.05, 1.1, "#56606e", top=0.08, finish="metal", sides=22)
    # vents, AC unit, planters, crates, deck chairs
    s.box((1.2, 0.7, -6.9), (2.6, 1.4, 1.6), "#aab3bb", finish="metal")
    for i in range(6):
        s.box((1.2, 0.3 + 0.2 * i, -6.08), (2.3, 0.07, 0.05), "#6d7781", finish="metal")
    s.drum((3.9, 0, -7.1), 0.34, 1.9, "#aab3bb", finish="metal", sides=12)
    s.drum((3.9, 1.9, -7.1), 0.5, 0.3, "#8a939b", top=0.2, finish="metal", sides=12)
    for i, x in enumerate((-9.6, 9.6)):
        s.box((x, 0.5, 2.2), (1.3, 1.0, 3.4), "#8a5a3c", finish="wood")
        for j in range(3):
            kit.bush(s, (x, 0.95, 1.2 + j), 0.55, seed=i * 3 + j, flowers="#ffd166" if j == 1 else None)
    s.box((-3.6, 0.45, -1.2), (1.3, 0.9, 1.3), "#b9834f", finish="wood")
    s.box((-2.2, 0.3, -1.6), (1.0, 0.6, 1.0), "#9a6a45", finish="wood")
    kit.rug(s, (2.4, 0.4), (5.0, 3.4), "#c8553d")
    seat = _sofa(s, (2.4, 0, -1.2), 3.6, "#e9d8c3", pillows=("#c8553d", "#3f7cac"))
    # string lights between poles
    bulbs = []
    if lights:
        poles = [(-10.2, -8.2), (10.2, -8.2), (10.2, 8.0), (-10.2, 8.0)]
        for x, z in poles:
            s.line((x, 0, z), (x, 6.9, z), 0.07, CHARCOAL, finish="metal")
        runs = [(poles[0], poles[2]), (poles[1], poles[3]), (poles[0], poles[1])]
        for a, b in runs:
            last = None
            for i in range(23):
                u = i / 22
                p = (a[0] + (b[0] - a[0]) * u, 6.9 - 1.3 * sin(pi * u), a[1] + (b[1] - a[1]) * u)
                if last is not None:
                    s.line(last, p, 0.014, "#1c2028", sides=5)
                if 0 < i < 22:
                    c = ("#ffd98a", "#ffb4a2", "#fff1c1")[i % 3]
                    s.mesh.ball(s.point((p[0], p[1] - 0.14, p[2])), 0.1 * s.scale, 90, kit.paint(c)[1], s.axes, n=9, m=6)
                    bulbs.append(s.point(p))
                last = p
    # surrounding city: nearer blocks below the deck, taller towers behind
    g = kit.rng(8)
    for i in range(30):
        a = i / 30 * 2 * pi + g.uniform(-0.08, 0.08)
        dist = g.uniform(26, 48)
        if sin(a) > -0.15:
            hgt = -g.uniform(3, 12)  # camera side: roofs below the deck, seen over the parapet
        else:
            hgt = g.uniform(6, 30) if dist > 32 else g.uniform(2, 12)
        bw, bd = g.uniform(7, 11), g.uniform(7, 11)
        tone = blend(("#7f93ad", "#9a8fb5", "#8fa9a8", "#b59a8a")[i % 4], "#31405a", 0.25)
        x, z = dist * cos(a), dist * sin(a)
        s.box((x, hgt / 2 - 16, z), (bw, hgt + 32, bd), tone)
        s.box((x, hgt + 0.15, z), (bw + 0.3, 0.3, bd + 0.3), shade(tone, 0.2))
        rows = max(0, int((hgt + 12) / 2.2))
        # windows on the two faces that look back at the terrace
        for axis, span, off in ((0, bd, bw), (2, bw, bd)):
            face = -np.sign(x if axis == 0 else z) * (off / 2 + 0.03)
            cols = int(span / 1.6)
            for r_ in range(rows):
                for c_ in range(cols):
                    if g.random() < 0.5:
                        continue
                    u = (c_ + 0.5) / cols * span - span / 2
                    on = g.random() < 0.55
                    if axis == 0:
                        p, size = (x + face, hgt - 1.6 - 2.2 * r_, z + u), (0.06, 1.1, 0.9)
                    else:
                        p, size = (x + u, hgt - 1.6 - 2.2 * r_, z + face), (0.9, 1.1, 0.06)
                    s.box(p, size, "#ffd98a" if on else "#5f7896", finish="lit" if on else "gloss")
    return {"stage": s.point((0, 0, 3.0)), "sofa": seat, "door": s.point((-7.2, 0, -2.6)), "edge": s.point((0, 0.56, d / 2 - 0.2)), "bulbs": bulbs}


def outer_space(m, o, *, yaw=0, scale=1, color="#9aa3b5", planet="#e07a4f", surface=True):
    """Story · Cratered moon surface under a ringed planet. Pair with light="space" for stars."""
    s = Set(m, o, yaw, scale)
    anchors = {"stage": s.point((0, 0, 1.0))}
    if surface:
        craters = [(-9, -6, 3.4), (8, -11, 4.6), (13, 3, 2.2), (-15, 6, 2.8), (2, -22, 6), (-22, -16, 5), (22, -20, 4), (-6, 9, 1.6)]

        def height(x, z):
            r = np.hypot(x, z + 6)
            y = -0.016 * np.clip(r - 12, 0, None) ** 2 + 0.25 * np.sin(0.4 * x + 1) * np.cos(0.33 * z)
            y = y * np.clip((np.hypot(x, z) - 5) / 6, 0, 1)
            for cx, cz, cr in craters:
                q = np.hypot(x - cx, z - cz) / cr
                y = y - 0.34 * cr * np.exp(-((q / 0.62) ** 2) * 2.2) + 0.13 * cr * np.exp(-((q - 1) ** 2) * 14)
            return y

        kit.ground(s, (76, 70), color, height=height, center=(0, -8), step=0.9)
        g = kit.rng(21)
        for i in range(26):
            x, z = g.uniform(-22, 22), g.uniform(-24, 10)
            if np.hypot(x, z - 1) < 3.5:
                continue
            kit.rock(s, (x, float(height(np.array(x), np.array(z))) - 0.05, z), g.uniform(0.3, 1.3), shade(color, g.uniform(-0.25, 0.05)), seed=i)
        # lander flag for scale
        s.line((5.2, 0, -2.2), (5.2, 3.6, -2.2), 0.04, "#d9dee2", finish="metal")
        s.box((5.95, 3.15, -2.2), (1.5, 0.9, 0.03), "#e4572e", finish="fabric")
        anchors["flag"] = s.point((5.2, 0, -2.2))
    # ringed planet, a small moon and a far sun-lit world
    px, py, pz, pr = -17.0, 21.0, -46.0, 11.0
    s.ball((px, py, pz), pr, planet, n=48, m=30)
    for i, (lat, wdt, tone) in enumerate(((0.5, 0.16, 0.25), (0.2, 0.1, -0.2), (-0.15, 0.2, 0.15), (-0.55, 0.12, -0.25))):
        r0 = pr * cos(lat) * 1.003
        s.turned((px, py + pr * sin(lat) - wdt * pr / 2, pz), [r0 * 0.985, r0 * 1.004, r0 * 0.985], [0, wdt * pr / 2, wdt * pr], shade(planet, tone), sides=48)
    ring = rot(0.3) @ tilt(0.42)
    for r0, r1, tone in ((1.35, 1.62, 0.5), (1.68, 1.95, 0.25), (2.0, 2.12, 0.6)):
        s.turned((px, py, pz), [pr * r0, pr * r1, pr * r0], [0, 0.02, 0.04], shade(planet, tone), sides=64, rotation=ring)
    s.ball((19.0, 29.0, -52.0), 2.6, "#d9dee8", n=24, m=16)
    s.ball((30.0, 12.0, -60.0), 4.4, "#5f8fc9", n=28, m=18)
    s.ball((30.4, 12.6, -58.9), 3.6, "#7fb5e6", n=24, m=16)
    anchors["planet"] = s.point((px, py, pz))
    return anchors


def campsite(m, o, *, yaw=0, scale=1, color="#e4572e", lit=True):
    """Story · Forest clearing with a tent, log seats and a stone-ringed campfire by a lake."""
    s = Set(m, o, yaw, scale)
    hill = kit.rolling(1.5, flat=9, falloff=9, seed=5.5)
    kit.ground(s, (70, 62), "#587d45", height=hill, center=(0, -8), step=1.0)
    s.disc((0, 0.012, 0.6), 4.6, "#7b6a4a", squash=0.8)
    # campfire: stones, crossed logs, embers
    fire = (0.0, 0.0, 0.6)
    for i in range(9):
        a = i * 2 * pi / 9
        kit.rock(s, (fire[0] + 0.95 * cos(a), 0, fire[2] + 0.95 * sin(a)), 0.3 + 0.05 * (i % 3), "#8a8c92", seed=i)
    for i in range(5):
        a = i * 2 * pi / 5 + 0.3
        s.line((fire[0] + 0.7 * cos(a), 0.12, fire[2] + 0.7 * sin(a)), (fire[0] - 0.12 * cos(a), 0.9, fire[2] - 0.12 * sin(a)), 0.11, "#5b3d28", finish="wood", sides=8)
    if lit:
        s.mesh.ball(s.point((fire[0], 0.22, fire[2])), np.array([0.5, 0.14, 0.5]) * s.scale, 90, kit.paint("#ff8a2b")[1], s.axes, n=13, m=7)
        for i in range(3):
            a = i * 2.1
            s.turned((fire[0] + 0.12 * cos(a), 0.2, fire[2] + 0.12 * sin(a)), [0.001, 0.2 - 0.03 * i, 0.16, 0.06, 0.001], [0, 0.08, 0.3, 0.55 + 0.1 * i, 0.72 + 0.12 * i], ("#ffb02e", "#ff7a1a", "#ffd76a")[i], finish="lit", sides=10)
    # tent: ridge pole, two fabric slopes, door flaps
    tx, tz, tw, tl, th = -6.4, -3.8, 5.0, 6.0, 3.9
    R = rot(0.5)
    slope = np.arctan2(th, tw / 2)
    span = np.hypot(th, tw / 2)
    for d in (-1, 1):
        c = np.array([tx, th / 2, tz]) + R @ np.array([d * tw / 4, 0, 0])
        s.box(c, (span, 0.08, tl), color, R @ kit._roll(-d * slope), finish="fabric")
        flap = np.array([tx, th * 0.36, tz]) + R @ np.array([d * tw * 0.3, 0, tl / 2 - 0.03])
        s.box(flap, (tw * 0.36, th * 0.72, 0.05), shade(color, -0.18), R @ kit._roll(-d * 0.5), finish="fabric")
    s.box(np.array([tx, th / 2, tz]) + R @ np.array([0, -0.25, -tl / 2]), (tw * 0.5, th * 0.5, 0.05), shade(color, -0.25), R, finish="fabric")
    s.box(np.array([tx, 0.03, tz]) + R @ np.array([0, 0, 0]), (tw, 0.06, tl), "#3b4a5a", R, finish="fabric")
    if lit:
        s.ball(np.array([tx, 1.2, tz]) + R @ np.array([0, 0, 0.6]), 0.3, "#ffd98a", finish="lit")
    for d in (-1, 1):
        peg = np.array([tx, 0, tz]) + R @ np.array([d * (tw / 2 + 0.9), 0, tl / 2 + 0.5])
        s.line(np.array([tx, th, tz]) + R @ np.array([0, 0, tl / 2]), peg, 0.015, CREAM, sides=5)
    # log seats
    seats = []
    for a, r_ in ((0.15, 3.1), (2.95, 3.2)):
        c = (fire[0] + r_ * cos(a), 0.42, fire[2] + r_ * sin(a))
        t = (-sin(a), 0, cos(a))
        s.line((c[0] - 1.3 * t[0], 0.42, c[2] - 1.3 * t[2]), (c[0] + 1.3 * t[0], 0.42, c[2] + 1.3 * t[2]), 0.44, "#6b4c33", finish="wood", sides=12, top=0.4)
        seats.append(s.point((c[0], 0.86, c[2])))
    # cooler, lantern, backpack
    s.box((4.4, 0.45, -2.2), (1.5, 0.9, 1.0), "#3f7cac", finish="gloss")
    s.box((4.4, 0.95, -2.2), (1.56, 0.14, 1.06), CREAM, finish="gloss")
    s.drum((-2.6, 0, 2.7), 0.2, 0.5, CHARCOAL, finish="metal", sides=12)
    s.drum((-2.6, 0.5, 2.7), 0.17, 0.34, "#ffe2a8", finish="lit" if lit else "gloss", sides=12)
    # lake behind
    s.disc((10, 0.04, -22), 17, "#3f8fb5", finish="water", squash=0.5)
    g = kit.rng(31)
    for i in range(70):
        a = g.uniform(0, 2 * pi)
        r_ = g.uniform(10.5, 30)
        x, z = r_ * cos(a) * 1.15, r_ * sin(a) - 3
        if (z > 3 and abs(x) < 15) or (np.hypot((x - 10) / 17.5, (z + 22) / 9.2) < 1.05):
            continue
        y = float(hill(np.array(x), np.array(z)))
        kit.tree(s, (x, y - 0.15, z), g.uniform(10, 17), shade("#356f45", g.uniform(-0.15, 0.15)), seed=i, kind="pine" if g.random() < 0.75 else "round", trunk="#5f4632")
    kit.grass(s, (-11, 11, -9, 8), 220, "#5c9349", seed=9, keep=lambda x, z: np.hypot(x, (z - 0.6) / 0.8) > 4.8)
    for i, (x, z, r_) in enumerate(((6.2, 2.6, 0.8), (-8.6, 2.2, 1.0), (7.3, -5.8, 1.3))):
        kit.rock(s, (x, 0, z), r_, seed=40 + i)
    _layers(s, "#3f7a4c", far=-44, width=140, seed=9, heights=(8, 13, 19))
    return {"fire": s.point((fire[0], 0.5, fire[2])), "seats": seats, "tent": s.point(np.array([tx, 0, tz]) + R @ np.array([0, 0, tl / 2 + 0.8])), "stage": s.point((0.0, 0, 3.6)), "lake": s.point((10, 0.04, -22))}


# Depth layers that sit behind or under any other set ----------------------------------------


def ground_plane(m, o, *, yaw=0, scale=1, color=GRASS, size=90.0, relief=0.0, kind="ground"):
    """Story · Wide ground under a smaller set. kind: ground, leaf (grass), water, paint, gloss."""
    s = Set(m, o, yaw, scale)
    kit.ground(s, (size, size), color, height=kit.rolling(relief, flat=size * 0.16, falloff=size * 0.18, seed=1.7) if relief else None, finish=kind, step=max(1.0, size / 60))
    return {"center": s.point((0, 0, 0))}


def hills_backdrop(m, o, *, yaw=0, scale=1, color="#6aa860", width=150.0, height=14.0, layers=3):
    """Story · Receding hill silhouettes for the far background. Origin is the front edge."""
    s = Set(m, o, yaw, scale)
    for i in range(layers):
        kit.ridge(s, -11.0 * i, width * (1 + 0.22 * i), height * (0.55 + 0.45 * i / max(1, layers - 1)), blend(color, "#a9c4dc", 0.1 + 0.13 * i), seed=1.9 * i + 0.4, depth=9 + 3 * i, peaks=4 + i)
    return {"center": s.point((0, 0, 0))}


def skyline_backdrop(m, o, *, yaw=0, scale=1, color="#7f93ad", width=150.0, height=36.0, lit=0.3, seed=0):
    """Story · Distant city towers with window grids. Origin is the front edge, towers run along X."""
    s = Set(m, o, yaw, scale)
    g = kit.rng(60 + seed)
    x = -width / 2
    while x < width / 2:
        bw = g.uniform(5, 10)
        for row, z in enumerate((-2.0, -11.0)):
            hgt = height * g.uniform(0.3, 1.0) * (0.75 + 0.35 * row)
            tone = blend(shade(color, g.uniform(-0.12, 0.12)), "#bcd3ea", 0.18 + 0.3 * row)
            cx = x + bw / 2 + row * 3.1
            s.box((cx, hgt / 2, z), (bw, hgt, 5.0), tone)
            s.box((cx, hgt + 0.2, z), (bw * 0.6, 0.4 + g.uniform(0, 3), 2.5), shade(tone, -0.1))
            if row == 0:
                cols, rows = int(bw / 1.5), int(hgt / 2.4)
                for r_ in range(rows):
                    for c_ in range(cols):
                        if g.random() < 0.35:
                            continue
                        on = g.random() < lit
                        s.box((cx - bw / 2 + (c_ + 0.5) * bw / cols, 1.6 + 2.4 * r_, z + 2.53), (bw / cols * 0.6, 1.2, 0.05), "#ffd98a" if on else shade(tone, -0.28), finish="lit" if on else "gloss")
        x += bw + g.uniform(0.2, 1.6)
    return {"center": s.point((0, 0, 0))}


def treeline_backdrop(m, o, *, yaw=0, scale=1, color="#3f8c4a", width=110.0, height=13.0, seed=0):
    """Story · Dense band of mixed trees to close the back of an outdoor stage."""
    s = Set(m, o, yaw, scale)
    g = kit.rng(80 + seed)
    for row, z in enumerate((0.0, -5.5, -11.0)):
        x = -width / 2 + row * 1.7
        while x < width / 2:
            hgt = height * g.uniform(0.7, 1.15) * (1 + 0.14 * row)
            kit.tree(s, (x, 0, z + g.uniform(-1, 1)), hgt, blend(shade(color, g.uniform(-0.15, 0.15)), "#b9d3ea", 0.14 * row), seed=int(x * 3) + row, kind="pine" if g.random() < 0.55 else "round")
            x += hgt * g.uniform(0.36, 0.5)
    return {"center": s.point((0, 0, 0))}
