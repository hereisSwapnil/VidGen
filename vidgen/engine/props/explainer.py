"""Core explainer props. Coordinates are in rig units."""

from math import sin, cos, pi
from ..asset_geometry import Frame
from ..core import roll, soften, tilt

INK = "#203249"
PAPER = "#fff3d8"
GOLD = "#ffb632"
AQUA = "#39c5c5"
RED = "#e65342"
STEEL = "#90aaba"


def table(m, o, *, yaw=0, scale=1, color="#bf7644"):
    """Furniture · Worktop with steel legs. Place objects at top."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 1.43, 0), (3, 0.14, 1.45), color, radius=0.05, finish="wood")
    f.rbox((0, 1.31, 0), (2.7, 0.12, 1.18), INK, radius=0.03)
    for x in (-1.32, 1.32):
        for z in (-0.56, 0.56):
            f.rbox((x, 0.68, z), (0.12, 1.36, 0.12), INK, radius=0.04, finish="metal")
            f.rbox((x, 0.05, z), (0.15, 0.1, 0.15), STEEL, radius=0.04, finish="metal")
    for z in (-0.56, 0.56):
        f.rbox((0, 0.3, z), (2.6, 0.06, 0.06), INK, radius=0.025, finish="metal")
    return {"top": f.point((0, 1.5, 0))}


def desk(m, o, *, yaw=0, scale=1, color="#e0a161"):
    """Furniture · Three drawers and an open knee space left of center."""
    f = Frame(m, o, yaw, scale)
    result = f.place(table, (0, 0, 0), color=color)
    f.rbox((0.97, 0.68, 0), (0.88, 1.36, 1.3), INK, radius=0.05)
    for y in (0.27, 0.69, 1.11):
        f.rbox((0.97, y, 0.655), (0.8, 0.38, 0.05), color, radius=0.025, finish="wood")
        f.rbox((0.97, y + 0.08, 0.7), (0.32, 0.045, 0.06), INK, radius=0.02)
    return result


def chair(m, o, *, yaw=0, scale=1, color="#218698"):
    """Furniture · Padded seat faces +Z. Seat anchor at cushion top."""
    f = Frame(m, o, yaw, scale)
    lean = tilt(-0.1)
    for x in (-0.42, 0.42):
        f.rbox((x, 0.41, 0.38), (0.09, 0.82, 0.09), INK, radius=0.035)
        f.rbox((x, 1.0, -0.47), (0.09, 2.05, 0.09), INK, tilt(-0.05), radius=0.035)
        f.rbox((x, 0.3, -0.03), (0.05, 0.05, 0.8), INK, radius=0.02)
    f.rbox((0, 0.82, 0), (0.96, 0.08, 0.94), INK, radius=0.035)
    f.rbox((0, 0.92, 0.01), (1.05, 0.16, 1.0), color, radius=0.075, finish="fabric")
    f.rbox((0, 1.62, -0.45), (1.05, 0.74, 0.16), color, lean, radius=0.075, finish="fabric")
    f.rbox((0, 1.62, -0.535), (0.9, 0.6, 0.03), INK, lean, radius=0.015)
    for d in (-1, 1):
        f.ball((0.3 * d, 1.62, -0.36), (0.03, 0.03, 0.015), STEEL)
    return {"seat": f.point((0, 1, 0)), "back": f.point((0, 1.62, -0.36))}


def book(m, o, *, yaw=0, scale=1, color="#a93648"):
    """Stationery · Hardback with bound spine and gold title bands."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0.015, 0.09, 0), (0.44, 0.14, 0.6), PAPER, radius=0.012)
    for i in range(5):
        f.box((0.24, 0.035 + 0.027 * i, 0), (0.004, 0.003, 0.58), "#d9c9a8")
    for y in (0.01, 0.17):
        f.rbox((0, y, 0), (0.5, 0.022, 0.65), color, radius=0.011)
    f.rbox((-0.235, 0.09, 0), (0.05, 0.18, 0.65), color, radius=0.025)
    for z in (-0.2, 0.2):
        f.box((-0.262, 0.09, z), (0.004, 0.15, 0.02), GOLD)
    f.rbox((0.03, 0.182, -0.05), (0.26, 0.004, 0.2), GOLD, radius=0.002)
    for z in (0.14, 0.19):
        f.box((0.03, 0.182, z), (0.22, 0.003, 0.022), GOLD)
    f.box((0.12, 0.165, 0.34), (0.03, 0.004, 0.1), RED)
    return {"top": f.point((0, 0.183, 0)), "grip": f.point((-0.23, 0.09, 0))}


def notebook(m, o, *, yaw=0, scale=1, color=AQUA):
    """Stationery · Spiral pad with ruled paper."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.02, 0), (0.52, 0.04, 0.68), color)
    f.box((0, 0.05, 0), (0.48, 0.02, 0.64), PAPER)
    for i in range(8):
        z = -0.24 + i * 0.07
        f.box((0.02, 0.061, z), (0.39, 0.002, 0.006), STEEL)
        f.box((-0.24, 0.048, z), (0.085, 0.055, 0.018), INK)


def pen(m, o, *, yaw=0, scale=1, color="#1960a1"):
    """Stationery · Capped pen resting along X with a raised pocket clip."""
    f = Frame(m, o, yaw, scale)
    f.line((-0.18, 0.024, 0), (0.17, 0.024, 0), 0.02, color)
    f.line((-0.2, 0.024, 0), (-0.06, 0.024, 0), 0.024, INK)
    f.box((-0.12, 0.05, 0), (0.14, 0.009, 0.015), GOLD)
    f.ball((0.17, 0.024, 0), (0.03, 0.018, 0.018), STEEL)
    return {"grip": f.point((0.07, 0.024, 0))}


def _screen(f, w, h, y, color, lean=0, pivot=0, z=0, thick=0.066):
    """Rounded display leaning back about its lower edge, finished on both faces."""
    R = tilt(-lean)

    def at(x, v, d):
        return (0, pivot, z) + R @ (x, v - pivot, d)

    f.rbox(at(0, y, 0), (w, h, thick), color, R, radius=min(0.045, thick * 0.48))
    front = thick / 2 + 0.003
    f.rbox(at(0, y, front), (w * 0.92, h * 0.88, 0.008), "#23527b", R, radius=0.004)
    f.box(at(0, y + h * 0.36, front + 0.005), (w * 0.92, h * 0.11, 0.003), "#1b3f61", R)
    for i, a in enumerate((0.63, 0.39, 0.53)):
        f.box(
            at((a - 0.76) * w / 2, y + h * (0.2 - 0.17 * i), front + 0.006),
            (w * a, 0.065 * h, 0.006),
            (AQUA, PAPER, GOLD)[i],
            R,
        )
    f.ball(at(0, y, -thick / 2), (0.06 * min(w, h), 0.06 * min(w, h), 0.006), STEEL, R)
    return {"screen": f.point(at(0, y, front + 0.01)), "back": f.point(at(0, y, -thick / 2))}


def smartphone(m, o, *, yaw=0, scale=1, color=INK):
    """Devices · Upright phone. Support the back or hold at screen center."""
    f = Frame(m, o, yaw, scale)
    out = _screen(f, 0.33, 0.65, 0.325, color, thick=0.05)
    f.rbox((0, 0.035, 0.03), (0.07, 0.012, 0.004), STEEL, radius=0.002)
    f.rbox((-0.09, 0.56, -0.03), (0.1, 0.13, 0.016), color, radius=0.008)
    for y in (0.585, 0.535):
        f.ball((-0.09, y, -0.04), (0.027, 0.027, 0.008), STEEL)
        f.ball((-0.09, y, -0.045), (0.015, 0.015, 0.005), "#0d1626")
    f.rbox((0.168, 0.44, 0), (0.008, 0.09, 0.02), STEEL, radius=0.004)
    f.rbox((-0.168, 0.47, 0), (0.008, 0.05, 0.02), STEEL, radius=0.004)
    out["grip"] = f.point((0, 0.2, -0.025))
    return out


def tablet(m, o, *, yaw=0, scale=1, color=INK):
    """Devices · Landscape touchscreen. Screen faces +Z."""
    f = Frame(m, o, yaw, scale)
    out = _screen(f, 0.86, 0.59, 0.295, color, thick=0.05)
    f.ball((-0.36, 0.52, -0.027), (0.022, 0.022, 0.006), STEEL)
    out["grip"] = f.point((0.4, 0.295, 0))
    return out


def keyboard(m, o, *, yaw=0, scale=1, color=INK):
    """Devices · Four raised key rows and space bar."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.023, 0), (0.88, 0.046, 0.32), color)
    for i in range(12):
        for j in range(4):
            if j == 3 and 3 <= i <= 8:
                continue
            f.box(
                ((i - 5.5) * 0.07, 0.055, (j - 1.5) * 0.072),
                (0.058, 0.02, 0.059),
                STEEL,
            )
    f.box((0, 0.055, 0.108), (0.41, 0.02, 0.059), PAPER)


def mouse(m, o, *, yaw=0, scale=1, color=STEEL):
    """Devices · Optical mouse with a contrasting scroll wheel."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), *soften([0.001, 0.086, 0.098, 0.1, 0.09, 0.062, 0.001],
                                [0, 0, 0.012, 0.03, 0.062, 0.088, 0.1]),
             color, n=40, depth=1.6, finish="gloss")
    f.tube([(0, 0.101, 0.0), (0, 0.094, 0.07), (0, 0.068, 0.125), (0, 0.03, 0.158)], 0.005,
           INK, axis=(1, 0, 0), samples=10, sides=6)
    f.drum((0, 0.092, 0.075), 0.022, 0.016, INK, n=12)
    return {"grip": f.point((0, 0.1, -0.04))}


def laptop(m, o, *, yaw=0, scale=1, color=STEEL):
    """Devices · Open laptop. Allow clearance behind the hinge."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.035, 0), (1.08, 0.07, 0.72), color, radius=0.03, finish="metal")
    f.place(keyboard, (0, 0.062, -0.09), 1, color="#3c4a5e")
    f.rbox((0, 0.072, 0.21), (0.34, 0.006, 0.2), "#7d93a3", radius=0.003)
    f.capsule((-0.42, 0.075, -0.35), (0.42, 0.075, -0.35), 0.022, INK)
    out = _screen(f, 1.08, 0.72, 0.435, color, lean=0.28, pivot=0.075, z=-0.35, thick=0.04)
    out["grip"] = f.point((0, 0.035, 0.36))
    return out


def monitor(m, o, *, yaw=0, scale=1, color=INK):
    """Devices · Freestanding widescreen with a weighted base."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.03, 0), (0.65, 0.06, 0.42), color, radius=0.028)
    f.rbox((0, 0.26, -0.05), (0.13, 0.46, 0.07), color, radius=0.03)
    f.rbox((0, 0.72, -0.07), (0.5, 0.36, 0.08), color, radius=0.035)
    for i in range(4):
        f.box((0, 0.64 + 0.05 * i, -0.112), (0.34, 0.018, 0.004), STEEL)
    return _screen(f, 1.54, 0.9, 0.8, color)


def desktop_computer(m, o, *, yaw=0, scale=1, color=INK):
    """Devices · Workstation with tower, keyboard and mouse."""
    f = Frame(m, o, yaw, scale)
    f.place(keyboard, (0, 0, 0.32))
    f.place(mouse, (0.64, 0, 0.32))
    f.box((1.05, 0.5, -0.16), (0.38, 1, 0.75), color)
    for i in range(4):
        f.box((1.05, 0.84 - 0.065 * i, 0.22), (0.31, 0.028, 0.02), STEEL)
    f.ball((1.05, 0.43, 0.22), 0.043, AQUA)
    return f.place(monitor, (0, 0, -0.23), color=color)


def wall_clock(m, o, *, yaw=0, scale=1, color=INK, hours=10, minutes=10):
    """Time · Mount rear face against wall. Drive minutes from scene time."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.5, 0), (0.49, 0.49, 0.055), PAPER)
    f.ring((0, 0.5, 0), 0.47, 0.03, color)
    for i in range(12):
        a = i * pi / 6
        f.box(
            (0.39 * sin(a), 0.5 + 0.39 * cos(a), 0.049),
            (0.024, 0.074, 0.02),
            color,
            roll(-a),
        )
    for a, r, c in (
        (hours * pi / 6 + minutes * pi / 360, 0.23, color),
        (minutes * pi / 30, 0.34, RED),
    ):
        f.line((0, 0.5, 0.068), (r * sin(a), 0.5 + r * cos(a), 0.068), 0.019, c)
    f.ball((0, 0.5, 0.07), 0.036, RED)


def digits(f, text, y, size, color, z=0):
    """Draw centered seven-segment numerals."""
    for i, ch in enumerate(text):
        x = (i - (len(text) - 1) / 2) * size * 0.72
        if ch == ":":
            for d in (-1, 1):
                f.ball((x, y + d * 0.17 * size, z), size * 0.055, color)
            continue
        for k in (
            "abcdef",
            "bc",
            "abged",
            "abgcd",
            "fgbc",
            "afgcd",
            "afgecd",
            "abc",
            "abcdefg",
            "abcdfg",
        )[int(ch)]:
            a, b = {
                "a": (0, 0.48),
                "b": (0.25, 0.24),
                "c": (0.25, -0.24),
                "d": (0, -0.48),
                "e": (-0.25, -0.24),
                "f": (-0.25, 0.24),
                "g": (0, 0),
            }[k]
            w, h = (0.44, 0.09) if a == 0 else (0.09, 0.4)
            f.box(
                (x + a * size, y + b * size, z),
                (w * size, h * size, 0.055 * size),
                color,
            )


def digital_timer(m, o, *, yaw=0, scale=1, color=AQUA, seconds=125):
    """Time · Minutes and seconds. Pass remaining whole seconds for a countdown."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.24, 0), (1.28, 0.48, 0.25), INK)
    f.box((0.34, 0.505, 0), (0.26, 0.05, 0.13), RED)
    minutes, s = divmod(max(0, min(5999, int(seconds))), 60)
    digits(f, f"{minutes:02}:{s:02}", 0.24, 0.31, color, 0.13)


def map_board(m, o, *, yaw=0, scale=1, color="#96d6df"):
    """Navigation · Stylized route map with two pins. Mount behind the route."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.55, 0), (1.6, 1.1, 0.045), color)
    for x, y, w, h in [
        (-0.44, 0.72, 0.32, 0.23),
        (-0.28, 0.36, 0.17, 0.28),
        (0.33, 0.73, 0.4, 0.19),
        (0.21, 0.44, 0.16, 0.22),
        (0.61, 0.22, 0.12, 0.08),
    ]:
        f.ball((x, y, 0.024), (w, h, 0.018), "#5c995a")
    route = [(-0.53, 0.74, 0.06), (-0.1, 0.88, 0.06), (0.32, 0.6, 0.06)]
    for a, b in zip(route, route[1:]):
        f.line(a, b, 0.014, PAPER)
    for p in route[::2]:
        f.ball(p, 0.052, RED)


def globe(m, o, *, yaw=0, scale=1, color="#268fbd"):
    """Navigation · Stylized globe with islands and meridian stand."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.04, 0), (0.6, 0.08, 0.49), INK)
    f.line((0, 0.07, 0), (0, 0.36, 0), 0.044, INK)
    f.ring((0, 0.82, 0), 0.56, 0.02, GOLD)
    f.ball((0, 0.82, 0), 0.49, color)
    for a, b in [
        (-0.6, 0.5),
        (-0.35, 0.25),
        (-0.27, -0.12),
        (-0.34, -0.42),
        (0.67, 0.44),
        (0.4, 0.26),
        (0.51, -0.09),
        (1, 0.48),
        (1.4, 0.31),
        (2.5, 0.3),
        (2.7, 0.02),
        (2.8, -0.31),
        (-2, -0.4),
    ]:
        f.ball(
            (0.409 * sin(a) * cos(b), 0.82 + 0.409 * sin(b), 0.409 * cos(a) * cos(b)),
            0.124,
            "#75b75b",
        )


def clipboard(m, o, *, yaw=0, scale=1, color="#b37849"):
    """Stationery · Upright checklist with top clamp. Hold by its edge."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.52, 0), (0.75, 1.04, 0.045), color)
    f.box((0, 0.51, 0.026), (0.66, 0.89, 0.01), PAPER)
    f.box((0, 0.96, 0.045), (0.34, 0.14, 0.042), INK)
    for i in range(5):
        y = 0.76 - 0.13 * i
        f.box((0.061, y, 0.034), (0.4, 0.022, 0.006), STEEL)
        f.box((-0.23, y, 0.034), (0.069, 0.069, 0.006), AQUA if i < 3 else INK)


def warning_sign(m, o, *, yaw=0, scale=1, color=GOLD):
    """Signage · Freestanding hazard diamond."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.04, 0), (0.75, 0.08, 0.46), INK)
    f.box((0, 0.7, 0), (0.09, 1.4, 0.09), STEEL)
    for z, w, c in ((0.08, 0.97, INK), (0.12, 0.86, color)):
        f.box((0, 1.38, z), (w, w, 0.05), c, roll(pi / 4))
    f.box((0, 1.49, 0.16), (0.101, 0.43, 0.031), INK)
    f.ball((0, 1.12, 0.16), 0.067, INK)


def question_mark_sign(m, o, *, yaw=0, scale=1, color="#29519c"):
    """Signage · Round question plaque for wall placement."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.55, 0), (0.55, 0.55, 0.08), color)
    points = [
        (-0.2, 0.713, 0.09),
        (-0.13, 0.83, 0.09),
        (0.09, 0.83, 0.09),
        (0.19, 0.73, 0.09),
        (0.17, 0.61, 0.09),
        (0, 0.49, 0.09),
        (0, 0.4, 0.09),
    ]
    for a, b in zip(points, points[1:]):
        f.line(a, b, 0.047, PAPER)
        f.ball(a, 0.047, PAPER)
    f.ball((0, 0.24, 0.09), 0.061, GOLD)


def arrow_pointer(m, o, *, yaw=0, scale=1, color=RED, length=1.4, pointer=False):
    """Signage · Right arrow or compact pointer. Tip is the target anchor."""
    f = Frame(m, o, yaw, scale)
    if length <= 0:
        raise ValueError("Expected positive length")
    if not pointer:
        f.box((length * 0.48, 0.33, 0), (0.96 * length, 0.13, 0.08), color)
    for d in (-1, 1):
        f.box(
            (length - 0.18, 0.33 + d * 0.14, 0),
            (0.48, 0.13, 0.08),
            color,
            roll(-d * 0.72),
        )
    return {"tip": f.point((length, 0.33, 0))}


def chart_graph(
    m, o, *, yaw=0, scale=1, color=AQUA, values=(0.3, 0.64, 0.47, 0.92), line=True
):
    """Data · Positive bar heights with optional line connecting the tops."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.035, 0), (len(values) * 0.42 + 0.15, 0.07, 0.28), INK)
    prev = None
    for i, h in enumerate(values):
        if h <= 0:
            raise ValueError("Expected positive heights")
        x = (i - (len(values) - 1) / 2) * 0.42
        f.box((x, 0.07 + h / 2, 0), (0.28, h, 0.16), color)
        pt = (x, h + 0.07, 0.11)
        if line:
            if prev:
                f.line(prev, pt, 0.018, GOLD)
            f.ball(pt, 0.042, RED)
        prev = pt


def timeline(m, o, *, yaw=0, scale=1, color=AQUA, count=5):
    """Data · Equally spaced milestones. Returns event anchors for labels."""
    if count < 2:
        raise ValueError("Need two or more events")
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.3, 0), (2.4, 0.045, 0.045), INK)
    nodes = []
    for i in range(count):
        x = 2.4 * (i / (count - 1) - 0.5)
        f.box((x, 0.3, 0.01), (0.022, 0.5, 0.03), STEEL)
        f.ball((x, 0.3, 0.04), 0.087, color)
        nodes.append(f.point((x, 0.3, 0.04)))
    return {"events": nodes}


def measurement_ruler(m, o, *, yaw=0, scale=1, color=GOLD):
    """Data · Twenty divisions across two local units. Lay flat on a surface."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.025, 0), (2.1, 0.05, 0.29), color)
    for i in range(21):
        h = 0.18 if i % 5 == 0 else 0.09
        f.box((i * 0.1 - 1, 0.052, h / 2 - 0.14), (0.013, 0.005, h), INK)


def magnifying_glass(m, o, *, yaw=0, scale=1, color=INK):
    """Optics · Open sight ring. Align the subject behind the center."""
    f = Frame(m, o, yaw, scale)
    f.ring((-0.14, 0.89, 0), 0.39, 0.043, color)
    f.line((0.14, 0.61, 0), (0.29, 0.46, 0), 0.05, GOLD)
    f.line((0.25, 0.5, 0), (0.69, 0.06, 0), 0.085, color)
    return {"center": f.point((-0.14, 0.89, 0)), "grip": f.point((0.47, 0.28, 0))}
