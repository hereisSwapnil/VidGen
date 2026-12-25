"""Open-front explainer sets. The origin is the walking surface."""

from math import sin, cos, pi
from ..asset_geometry import Frame
from .. import props
from . import kit
from .kit import Set, shade

DARK = "#273954"
PALE = "#e5eff3"
TEAL = "#238693"
GOLD = "#f7ad36"


def _room(m, o, yaw, scale, color):
    f = Set(m, o, yaw, scale)
    f.box((0, -0.12, 0), (12, 0.24, 8), "#a0b5bf", finish="gloss")
    f.box((0, -0.16, 0), (12.3, 0.2, 8.3), "#5d7586")
    # Shallow grout and an inset lighting rail keep the stage floor at Y=0.
    for x in range(-5, 6, 2):
        f.box((x, 0.001, -0.02), (0.014, 0.002, 7.86), "#819baa")
    for z in range(-2, 4, 2):
        f.box((0, 0.001, z), (11.89, 0.002, 0.014), "#819baa")
    f.box((0, 5.08, -3.81), (12, 0.21, 0.32), DARK, finish="metal")
    for x in (-3.76, 0, 3.76):
        f.line(
            (x - 1.46, 4.957, -3.71),
            (x + 1.46, 4.957, -3.71),
            0.034,
            "#fff3cd",
            glow=True,
        )
    f.box((0, 2.6, -4), (12, 5.2, 0.16), color)
    # A dado band and rail break up the wall. Short wing walls close both corners
    # so an angled camera still has a background, and the front stays open.
    f.box((0, 0.93, -3.913), (11.3, 1.2, 0.016), shade(color, -0.12))
    f.box((0, 1.56, -3.9), (11.3, 0.07, 0.05), shade(color, 0.35))
    f.box((0, 0.17, -3.88), (12, 0.34, 0.09), DARK)
    for x in (-5.7, 5.7):
        f.box((x, 2.6, -3.79), (0.34, 5.2, 0.3), DARK)
    for d in (-1, 1):
        f.box((d * 5.94, 2.6, -2.72), (0.12, 5.2, 2.4), shade(color, -0.07))
        f.box((d * 5.86, 0.17, -2.72), (0.07, 0.34, 2.4), DARK)
        f.box((d * 5.94, 5.08, -2.72), (0.2, 0.21, 2.44), DARK, finish="metal")
        f.box((d * 5.94, 2.6, -1.48), (0.22, 5.2, 0.14), DARK)
    return f


def modern_office(m, o, *, yaw=0, scale=1, color="#bed9dd"):
    """Workplaces · Two workstations. Walk along the center aisle."""
    f = _room(m, o, yaw, scale, color)
    for x in (-2.8, 2.8):
        f.box((x, 3.1, -3.88), (4.2, 3, 0.08), "#68b7d3")
        for j in range(9):
            height = 0.39 + 0.79 * (0.5 + 0.5 * sin(4 * j + x))
            f.box(
                (x + (j - 4) * 0.44, 1.61 + height / 2, -3.828),
                (0.43, height, 0.022),
                "#498cae",
            )
        f.box((x, 1.59, -3.702), (4.37, 0.092, 0.35), PALE)
        for dx in (-1, 1):
            f.box((x + dx, 3.1, -3.8), (0.07, 3, 0.08), PALE)
        f.place(props.desk, (x, 0, -1.5))
        f.place(props.desktop_computer, (x - 0.25, 1.5, -1.5))
        f.place(props.chair, (x - 0.36, 0, 0.1), yaw=pi)
    f.place(props.wall_clock, (0, 3.2, -3.8))


def classroom(m, o, *, yaw=0, scale=1, color="#f2d6a2"):
    """Teaching · Eight seats face the board. Keep the middle aisle clear."""
    f = _room(m, o, yaw, scale, color)
    f.box((0, 2.8, -3.76), (7, 3.2, 0.18), "#185351")
    f.box((0, 1.2, -3.55), (7, 0.09, 0.3), PALE)
    f.place(props.chart_graph, (-1.3, 1.9, -3.52), 1.66)
    f.place(props.map_board, (1.6, 1.85, -3.59), 1.7)
    for x in (-2.5, 2.5):
        for z in (-1.1, 1.65):
            f.place(props.table, (x, 0, z), 1.15)
            for dx in (-0.85, 0.85):
                f.place(props.chair, (x + dx, 0, z + 1.3), yaw=pi)
                f.place(props.notebook, (x + dx, 1.725, z))


def _flasks(f, x, z):
    for i, c in enumerate((TEAL, GOLD, "#ca6478")):
        a = x + (i - 1) * 0.54
        f.ball((a, 1.72, z), 0.22, c)
        f.line((a, 1.83, z), (a, 2.23, z), 0.088, c)
        f.line((a, 2.19, z), (a, 2.26, z), 0.115, PALE)


def laboratory(m, o, *, yaw=0, scale=1, color="#cfebed"):
    """Science · Sample benches and overhead storage. Stage actors in front."""
    f = _room(m, o, yaw, scale, color)
    for x in (-3.4, 0, 3.4):
        f.box((x, 3.86, -3.46), (3, 1.36, 0.92), TEAL)
        for d in (-1, 1):
            f.box((x + 0.74 * d, 3.86, -2.97), (1.43, 1.26, 0.08), PALE)
            f.box((x + 0.2 * d, 3.66, -2.9), (0.07, 0.37, 0.07), DARK)
        f.place(props.table, (x, 0, -1.8), color=PALE)
        _flasks(f, x, -1.8)
    f.place(props.table, (0, 0, 1.4), color=TEAL)
    f.place(props.laptop, (0, 1.5, 1.4))


def hospital_room(m, o, *, yaw=0, scale=1, color="#b5dbe1"):
    """Care · Bed, vital signs display and IV pole. Mattress anchor at center."""
    f = _room(m, o, yaw, scale, color)
    f.box((0, 1.1, -0.8), (2.8, 0.44, 4.9), PALE)
    f.box((0, 1.35, -0.1), (2.84, 0.14, 3.55), TEAL)
    f.ball((0, 1.42, -2.54), (1.13, 0.23, 0.5), PALE)
    for x in (-1.2, 1.2):
        for z in (-2.92, 1.31):
            f.box((x, 0.54, z), (0.13, 0.88, 0.13), DARK)
            f.ball((x, 0.15, z), 0.15, DARK)
    f.place(props.desk, (-3.7, 0, -2), color=PALE)
    f.place(props.monitor, (-3.7, 1.5, -2))
    f.place(props.wall_clock, (0, 3.2, -3.8))
    f.box((2.4, 0.05, -1), (1, 0.1, 0.65), DARK)
    f.line((2.4, 0, -1), (2.4, 3.9, -1), 0.048, DARK)
    f.box((2.1, 3.88, -1), (0.74, 0.06, 0.06), DARK)
    f.box((1.85, 3.45, -1), (0.36, 0.78, 0.22), PALE)
    f.line((1.85, 3.09, -1), (1.39, 1.41, -1), 0.02, TEAL)
    return {"bed": f.point((0, 1.42, -0.1))}


def research_facility(m, o, *, yaw=0, scale=1, color="#4a6177"):
    """Science · Containment chambers behind an instrument console."""
    f = _room(m, o, yaw, scale, color)
    for x in (-3.6, 0, 3.6):
        f.box((x, 2.5, -3.6), (2.9, 4.5, 0.45), DARK)
        f.ball((x, 2.44, -2.55), (1.06, 1.94, 0.78), "#41ced3")
        for y in (0.39, 4.47):
            f.box((x, y, -2.52), (2.55, 0.78, 1.89), DARK)
            f.box((x, y, -1.55), (1.7, 0.09, 0.05), GOLD)
    f.place(props.desk, (0, 0, 0.55), color=PALE)
    f.place(props.desktop_computer, (0, 1.5, 0.55))


def warehouse(m, o, *, yaw=0, scale=1, color="#8d9eaa"):
    """Storage · Braced pallet racks with a clear central loading lane."""
    f = _room(m, o, yaw, scale, color)
    for x in (-3.55, 3.55):
        for dx in (-1.94, 1.94):
            for z in (-3.4, -1.65):
                f.box((x + dx, 2.4, z), (0.15, 4.8, 0.15), DARK)
        for y in (0.2, 1.78, 3.36):
            f.box((x, y, -2.5), (4, 0.16, 2), GOLD)
            for i in (-1, 0, 1):
                a = x + i * 1.24
                f.box((a, y + 0.68, -2.5), (1.16, 1.2, 1.47), "#c08a52")
                f.box((a, y + 0.68, -2.5), (0.19, 1.21, 1.48), "#f3d08f")
    f.place(props.warning_sign, (4.6, 0, 0.62))


def city_street(m, o, *, yaw=0, scale=1, color="#484e60"):
    """Outdoors · Road at ground level. Sidewalk rises 0.18 units."""
    f = Set(m, o, yaw, scale)
    f.box((0, -0.1, 0), (16, 0.2, 10), color, finish="ground")
    f.box((0, 0.09, -2.8), (16, 0.18, 4.4), PALE)
    f.box((0, 0.1, -0.56), (16, 0.2, 0.12), "#b9c6cc")
    for x in range(-7, 8):
        f.box((x, 0.181, -1.7), (0.016, 0.004, 2.2), "#c3d2d8")
    for x in range(-7, 8, 2):
        f.box((x, 0.008, 2.2), (1.18, 0.016, 0.11), PALE)
    for i in range(5):  # crossing
        f.box((-3.9, 0.008, 0.2 + 0.86 * i), (1.7, 0.016, 0.44), PALE)
    # Row of fronts at 0.42 of cast-scale blocks: windows on every face, cornices, shops.
    block = Set(m, f.point((0, 0.18, -3.82)), yaw, scale * 0.42)
    for i, (x, h, c, shop) in enumerate(
        zip((-6, -2, 2, 6), (6, 8, 5, 7), ("#cc7056", TEAL, "#d5a05b", "#617fa1"), ("#2f6f62", None, "#c8553d", GOLD))
    ):
        kit.building(block, (x / 0.42, 0, 0), (3.92 / 0.42, h / 0.42, 2.35 / 0.42), c, seed=i, shop=shop, lit=0.3, roof=DARK)
    for i, x in enumerate((-5, 5)):
        kit.street_lamp(f, (x, 0.18, -0.9), 3.6, color=DARK, light="#ffe9b0", arm=0.6, yaw=-pi / 2)
    for i, x in enumerate((-1.2, 2.9)):
        f.box((x, 0.3, -0.95), (0.7, 0.24, 0.7), "#8a8f96")
        kit.tree(f, (x, 0.36, -0.95), 3.4, "#57a14c", seed=i + 4)
    f.turned((0.9, 0.18, -0.8), [0.001, 0.11, 0.09, 0.09, 0.12, 0.06, 0.001], [0, 0, 0.05, 0.32, 0.37, 0.47, 0.49], "#d9453b", finish="gloss", sides=12)


def indoor_studio(m, o, *, yaw=0, scale=1, color="#476483"):
    """Stage · Raised presentation platform and two softbox stands."""
    f = _room(m, o, yaw, scale, color)
    f.box((0, 0.12, 0), (6, 0.24, 4), PALE)
    for x in (-4.6, 4.6):
        f.box((x, 0.06, 0), (1.1, 0.12, 1), DARK)
        f.line((x, 0.12, 0), (x, 3, 0), 0.055, DARK)
        f.box((x, 3.4, 0), (1.54, 1.84, 0.39), DARK)
        f.box((x, 3.4, 0.2), (1.4, 1.7, 0.05), "#ffefc8")
    return {"stage": f.point((0, 0.24, 0))}


def diagram_space(m, o, *, yaw=0, scale=1, color="#183651"):
    """Stage · Coordinate grid with open foreground for diagrams."""
    f = _room(m, o, yaw, scale, color)
    for x in range(-5, 6):
        f.box((x, 2.6, -3.9), (0.015, 5.2, 0.02), TEAL)
    for y in range(1, 6):
        f.box((0, y, -3.9), (11.4, 0.015, 0.02), TEAL)
    for x in range(-5, 6):
        f.box((x, 0.005, 0), (0.018, 0.01, 8), PALE)
    for z in range(-3, 4):
        f.box((0, 0.005, z), (12, 0.01, 0.018), PALE)


def microscopic_space(m, o, *, yaw=0, scale=1, color="#113652"):
    """Science · Suspended cell motifs. Center is open for a foreground subject."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 3, -4), (12, 6, 0.2), color)
    for i in range(22):
        a = i * 2.4
        x, y, z = 4.8 * cos(a), 3 + 2.29 * sin(a), -3 + i % 5 * 0.83
        r = 0.24 + 0.088 * (i % 6)
        f.ball((x, y, z), (r, r * 0.83, r), TEAL if i % 3 else "#b66592")
        f.ball((x + 0.17 * r, y, z + 0.8 * r), 0.38 * r, "#95e0cf")
