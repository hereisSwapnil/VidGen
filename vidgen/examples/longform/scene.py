"""Wrong Address. One apartment landing, three people, 35 shots.

The beat plan is story.json. Every time here comes from the recorded take through
``clock.start`` and ``clock.word``, so the picture follows the voice. Blocking is
written per shot: each shot name maps to one function that draws the cast for it,
which keeps planted feet honest across cuts.
"""

from dataclasses import replace
from math import atan2, cos, pi, sin

import numpy as np

from engine.animation.acting import (
    Body, Talk, head_height, idle, lean_in, look_at, nod_yes, perform, pick_up, recoil,
    shrug, turn_around,
)
from engine.asset_geometry import Frame
from engine.camera import Shot
from engine.camera.shots import (
    Subject, handheld, high_angle, over_shoulder, whip_pan,
)
from engine.characters import rig
from engine.characters.presets import father, girl, young_woman
from engine.core import V, ease, lerp, rot, sat, tilt, unit, up
from engine.effects.story import dust_motes, impact_burst, light_rays, sparkles
from engine.environments import kit
from engine.environments.kit import Set
from engine.lighting import LOOKS, SUNS
from engine.props.everyday import potted_plant
from engine.scene import Scene

# One film-specific light: the landing lamp. The key sits square to the open side of
# the set so two people facing each other across the door are lit alike.
SUNS.setdefault("landing_lamp", ((0.05, 0.6, 0.8), 0.3, 0.36))
LOOKS.setdefault(
    "landing_lamp",
    replace(LOOKS["candlelight"], key=(1.26, 1.04, 0.8), shade=(1.0, 0.8, 0.68), vignette=1.35, bloom=1.3),
)

# Cast -------------------------------------------------------------------------------------

sana = replace(
    young_woman, name="Sana", wardrobe="jacket", body="#dba42c", clothes="#f3ead8",
    hairstyle="ponytail", hair="#2a1a20", legs="#2f3a52", earrings="#ffd166",
)
stranger = replace(
    father, name="Stranger", wardrobe="coat", body="#737b86", clothes="#2b2f38",
    beard="", hair="#1f1a1c", skin="#d9a273", legs="#23262e", height=1.06,
)
mira = replace(
    girl, name="Mira", wardrobe="", body="#b9a6e8", clothes="#fff0c2", height=0.62,
)

# Set --------------------------------------------------------------------------------------

WALL, TRIM, TILE = "#41595c", "#d9cfbc", "#737a76"
DOOR, BRASS, HALL = "#8a4f33", "#e0b152", "#f0bf7c"
KEY = "#ffd24a"
RAIL_X, STRIP_Z, SHAFT_Z, SHAFT_X = 4.6, -1.6, 5.2, 8.6
HINGE = V(1.05, 0, -4.0)
KEYHOLE = V(-0.83, 1.72, -3.84)
LAMP = V(0.3, 5.0, -1.5)
OPEN = 1.75

W = V(-1.75, 0, -3.0)  # Sana's work mark at the lock
YW = 1.2  # she works side-on to the door, cheated toward the landing
DW = V(0.1, 0, -3.6)  # Sana standing in her doorway
TB = V(-1.0, 0, -3.62)  # toolbox
PH = V(-1.2, 0.03, -2.3)  # phone
BOOTS = (V(1.4, 0, -3.5), V(1.68, 0, -3.54))
FERN = V(2.95, 0, -3.35)
BAG = V(2.65, 0, -1.75)
KNEEL = 0.6
# Share of a smoothstep spent before its first quarter, as a fraction of the middle half: see ``keyed``.
GLIDE = 0.15625 / 0.6875
CARRY = (0.33, -0.12, 0.05)  # toolbox hand, hanging at the side
POCKET = (0.36, 0.06, 0.16)


def world(m):
    s = Set(m, V(0, 0, 0), 0, 1)
    kit.floor(s, (11.1, 16.5), TILE, kind="tile", center=(-0.95, 4.25))
    s.box((6.6, -0.1, -2.8), (4.0, 0.2, 2.4), TILE, finish="gloss")
    kit.wall(s, (-6.5, -4), (SHAFT_X, -4), 6.4, WALL, openings=((5.45, 2.1, 0, 4.4),), trim=TRIM)
    for x in (-1.12, 1.12):
        s.box((x, 2.2, -4.0), (0.14, 4.4, 0.34), TRIM)
    s.box((0, 4.47, -4.0), (2.38, 0.14, 0.34), TRIM)
    s.box((0, 0.02, -4.0), (2.1, 0.04, 0.3), "#5b4a3c", finish="wood")
    lat, lR = kit.wall(s, (-6.5, 12.5), (-6.5, -4), 6.4, WALL, openings=((9.0, 2.1, 0, 4.4),), trim=TRIM)
    kit.door(s, lat, lR, 9.0, 2.1, 4.4, color="#5d6f6a", frame=TRIM)
    kit.picture(s, lat, lR, 14.2, 3.6, 1.3, 1.6, "#6f8f9a", seed=2)
    fat, fR = kit.wall(s, (RAIL_X, 12.5), (-6.5, 12.5), 6.4, WALL, openings=((4.0, 3.0, 1.7, 4.9),), trim=TRIM)
    kit.window(s, fat, fR, 4.0, 3.0, 1.7, 4.9, pane="#27406e", lit=True, bars=(1, 1))
    s.box((RAIL_X, 3.2, 8.85), (0.24, 6.4, 7.3), WALL)
    # Stairwell: a strip of landing, two flights and the walls of the shaft.
    s.box((SHAFT_X, -2.3, 0.6), (0.24, 17.4, 9.4), WALL)
    s.box((6.6, -2.3, SHAFT_Z), (4.0, 17.4, 0.24), WALL)
    s.box((6.6, -5.6, -4.0), (4.0, 11.0, 0.24), WALL)
    s.box((RAIL_X, -5.6, 1.8), (0.2, 10.8, 6.9), kit.shade(WALL, -0.25))
    rise, run = 5.0 / 12, 0.45
    for i in range(12):
        s.box((7.55, -(i + 1) * rise - 0.3, STRIP_Z + (i + 0.5) * run), (2.1, 0.6, run), TILE, finish="gloss")
        s.box((5.55, -5 - (i + 1) * rise - 0.3, 3.8 - (i + 0.5) * run), (1.9, 0.6, run), TILE, finish="gloss")
    s.box((6.6, -5.1, 4.5), (4.0, 0.2, 1.4), TILE, finish="gloss")
    s.box((6.6, -10.1, -2.8), (4.0, 0.2, 2.4), TILE, finish="gloss")
    post, wood = "#2b3138", "#6b4630"
    for z in np.arange(STRIP_Z, SHAFT_Z + 0.01, 0.4):
        s.line((RAIL_X, 0, z), (RAIL_X, 1.78, z), 0.03, post, finish="metal", sides=6)
    for x in np.arange(RAIL_X + 0.4, 6.5, 0.4):
        s.line((x, 0, STRIP_Z), (x, 1.78, STRIP_Z), 0.03, post, finish="metal", sides=6)
    s.box((RAIL_X, 1.82, 1.8), (0.16, 0.1, 6.9), wood, finish="wood")
    s.box((5.55, 1.82, STRIP_Z), (2.0, 0.1, 0.16), wood, finish="wood")
    for p in ((RAIL_X, STRIP_Z), (RAIL_X, SHAFT_Z - 0.1), (6.5, STRIP_Z)):
        s.box((p[0], 1.0, p[1]), (0.2, 2.0, 0.2), wood, finish="wood")
    s.line((6.5, 1.82, STRIP_Z), (6.5, -3.2, 3.8), 0.06, wood, finish="wood")
    # Ceiling, beam and the one warm lamp.
    s.box((1.0, 6.78, 4.25), (15.4, 0.2, 16.7), "#2b3639")
    s.box((1.0, 6.5, LAMP[2]), (15.2, 0.34, 0.42), "#2f3d40", finish="wood")
    kit.pendant(s, (LAMP[0], 6.34, LAMP[2]), 0.92, shade_color="#3a474c", r=0.55)
    kit.rug(s, (0, -3.05), (1.9, 1.0), "#7b5c3d", border="#3d3027")
    potted_plant(m, FERN, scale=1.45, color="#3fae62", pot="#b9623c")
    # The flat behind door nine: a short hall that glows whenever the door is open.
    s.box((0, -0.1, -7.1), (4.8, 0.2, 5.9), "#9a6a45", finish="wood")
    for x in (-2.4, 2.4):
        s.box((x, 3.2, -7.1), (0.2, 6.4, 6.0), HALL, finish="lit")
    s.box((0, 3.2, -10.1), (5.0, 6.4, 0.2), HALL, finish="lit")
    s.box((0, 6.5, -7.1), (5.0, 0.2, 6.2), HALL, finish="lit")
    s.box((0, 3.5, -9.97), (1.5, 1.9, 0.08), "#6f4a32", finish="wood")
    s.box((0, 3.5, -9.93), (1.26, 1.66, 0.04), "#7fb6c9", finish="lit")
    s.box((0.2, 3.1, -9.9), (0.5, 0.5, 0.04), "#ffd166", finish="lit")
    s.box((1.9, 1.0, -8.6), (0.7, 2.0, 1.4), "#7a5236", finish="wood")
    s.turned((1.9, 2.0, -8.6), [0.001, 0.34, 0.22, 0.001], [0, 0, 0.62, 0.62], "#fff0c2", finish="lit", sides=18)
    kit.rug(s, (0, -6.6), (2.6, 3.6), "#b5523f", border="#f1dfc0")
    for i, c in enumerate(("#d94f70", "#3f7cac")):
        s.box((-2.24, 3.3 - 0.1 * i, -5.6 - 0.7 * i), (0.14, 1.5, 0.5), c, finish="fabric")


# Props ------------------------------------------------------------------------------------


def stick(m, a, b, r, color, finish="metal", r2=None):
    Frame(m, V(0, 0, 0), 0, 1).capsule(a, b, r, color, r2=r2, finish=finish)


def door_leaf(m, swing, key=None):
    """Door nine. ``swing`` opens it into the flat. Local X runs from the hinge, -Z faces the landing."""
    f = Frame(m, HINGE, pi - swing, 1)
    f.box((1.05, 2.2, 0), (2.06, 4.36, 0.12), DOOR, finish="wood")
    for y, h in ((3.25, 1.6), (1.2, 1.5)):
        for z in (-0.065, 0.065):
            f.box((1.05, y, z), (1.5, h, 0.03), kit.shade(DOOR, -0.16), finish="wood")
    f.box((1.88, 1.86, -0.07), (0.2, 0.62, 0.03), "#30353c", finish="metal")
    for z in (-0.14, 0.14):
        f.ball((1.88, 2.02, z), 0.08, BRASS, finish="metal")
    f.ball((1.88, 1.72, -0.09), (0.03, 0.05, 0.012), "#20150f")
    # The flat number, built from brass so it reads at any distance.
    f.box((1.05, 3.72, -0.07), (0.7, 0.8, 0.02), "#1d2740", finish="paint")
    g = Set(m, HINGE, pi - swing, 1)
    for u, v, du, dv in ((0, 0.22, 0.32, 0.06), (0, 0, 0.32, 0.06), (0, -0.22, 0.32, 0.06),
                         (-0.13, 0.11, 0.06, 0.28), (0.13, 0, 0.06, 0.5)):
        g.box((1.05 - u, 3.72 + v, -0.09), (du, dv, 0.03), "#f6e7c1", finish="lit")
    if key is not None:  # the key standing in the lock, bow turned by ``key`` radians
        hole = V(1.88, 1.72, -0.09)
        f.capsule(hole, hole + V(0, 0, -0.2), 0.024, KEY, finish="metal")
        f.torus(hole + V(0, 0, -0.31), 0.09, 0.03, KEY, axis=(sin(key), cos(key), 0), finish="metal")


def house_key(m, grip, yaw=0.0):
    """The key held upright by its bow, flat toward ``yaw``."""
    f = Frame(m, np.asarray(grip, float), yaw, 1)
    f.torus((0, 0.02, 0), 0.1, 0.034, KEY, finish="metal")
    f.capsule((0, 0.12, 0), (0, 0.5, 0), 0.03, KEY, finish="metal")
    for y, d in ((0.3, 0.1), (0.38, 0.07), (0.46, 0.11)):
        f.box((d / 2, y, 0), (d, 0.05, 0.04), KEY, finish="metal")


def notes(m, p, yaw=0.0, fan=0.25):
    """Two banknotes held by the lower edge, faces toward ``yaw``."""
    f = Frame(m, np.asarray(p, float), yaw, 1)
    for i, c in enumerate(("#a5d9ae", "#84c592")):
        x = 0.08 * (i - 0.5) + 0.16 * sin(fan * (i - 0.5))
        f.box((x, 0.17, 0.012 * i), (0.52, 0.27, 0.01), c)
        f.box((x, 0.17, 0.012 * i + 0.007), (0.18, 0.15, 0.004), "#edf7ea")


def toolbox(m, o, yaw=0.0, lid=0.0, wrench=True, driver=True, picks=False):
    """Red toolbox. The lid handle is 0.74 above the base. ``lid`` opens it."""
    f = Frame(m, np.asarray(o, float), yaw, 1)
    f.rbox((0, 0.21, 0), (1.1, 0.42, 0.56), "#c9372f", radius=0.05, finish="metal")
    # Material 51 carries the third sign text on its X-Y faces: the painted label.
    m.box(f.point((0, 0.21, 0.285)), (0.86, 0.2, 0.012), 51, 0, f.axes)
    for x in (-0.36, 0.36):
        f.box((x, 0.34, 0.29), (0.1, 0.12, 0.03), BRASS, finish="metal")
    L = tilt(-lid)
    hinge = V(0, 0.42, -0.28)

    def on(x, y, z):
        return hinge + L @ V(x, y, z)

    f.rbox(on(0, 0.07, 0.28), (1.12, 0.14, 0.58), "#b22f29", L, radius=0.05, finish="metal")
    for x in (-0.26, 0.26):
        f.capsule(on(x, 0.16, 0.28), on(x, 0.3, 0.28), 0.03, "#2a2d33")
    f.capsule(on(-0.26, 0.32, 0.28), on(0.26, 0.32, 0.28), 0.04, "#2a2d33")
    if lid > 0.3:
        f.box((0, 0.43, 0), (1.0, 0.02, 0.46), "#4a4f57", finish="metal")
        if wrench:
            tool(m, "wrench", f.point((-0.22, 0.47, 0.06)), f.axes @ V(1, 0, 0.1))
        if driver:
            tool(m, "driver", f.point((0.02, 0.47, -0.1)), f.axes @ V(1, 0, -0.06))
        if picks:
            tool(m, "pick", f.point((0.1, 0.47, 0.15)), f.axes @ V(1, 0, 0.2))


def tool(m, kind, grip, axis):
    """Hand tools drawn from the grip along ``axis``."""
    a = unit(np.asarray(axis, float))
    g = np.asarray(grip, float)
    if kind == "pick":
        stick(m, g - a * 0.1, g + a * 0.12, 0.034, "#1fb5a6", "paint")
        stick(m, g + a * 0.12, g + a * 0.52, 0.013, "#e6edf5")
    elif kind == "wrench":
        stick(m, g - a * 0.22, g + a * 0.3, 0.045, "#9aa7b4")
        side = unit(np.cross(a, up) + 1e-6)
        for d in (-1, 1):
            stick(m, g + a * 0.3 + side * 0.07 * d, g + a * 0.46 + side * 0.09 * d, 0.04, "#9aa7b4")
    elif kind == "driver":
        stick(m, g - a * 0.16, g + a * 0.1, 0.055, "#f08a24", "paint")
        stick(m, g + a * 0.1, g + a * 0.52, 0.018, "#e6edf5")
    elif kind == "crowbar":
        steel = "#8fa5bd"
        stick(m, g - a * 0.28, g + a * 1.2, 0.042, steel)
        hook = unit(a * 0.25 + up * 0.97) if abs(a[1]) < 0.9 else unit(a * 0.25 + V(1, 0, 0))
        stick(m, g + a * 1.2, g + a * 1.26 + hook * 0.22, 0.042, steel, r2=0.02)
        stick(m, g - a * 0.28, g - a * 0.4 - hook * 0.08, 0.04, steel, r2=0.02)


def phone(m, lit, down=False, yaw=0.57):
    """Phone on the floor. ``lit`` shows the message, ``down`` leaves it on its face."""
    f = Set(m, PH, yaw, 1)
    f.rbox((0, 0.02, 0), (0.42, 0.045, 0.78), "#15181d", radius=0.02, finish="metal")
    if down:
        f.box((0, 0.046, 0.22), (0.12, 0.004, 0.12), "#2a2f36")
        return
    f.box((0, 0.045, 0), (0.37, 0.004, 0.72), "#dfeeff" if lit else "#0b0d10", finish="lit" if lit else "paint")
    if lit:
        # Material 50 carries the second sign text. Its X-Y face is turned to lie face up.
        m.box(f.point((0, 0.05, -0.05)), (0.35, 0.16, 0.006), 50, 0, f.axes @ tilt(-pi / 2))
        f.box((0, 0.05, -0.29), (0.3, 0.003, 0.05), "#8fa3b8", finish="lit")


def duffel(m, opened):
    f = Frame(m, BAG, 0.2, 1)
    f.rbox((0, 0.3, 0), (1.35, 0.6, 0.62), "#16181d", radius=0.2, finish="fabric")
    for x in (-0.28, 0.28):
        f.tube([(x, 0.5, -0.2), (x, 0.78, 0), (x, 0.5, 0.2)], 0.03, "#2d3038", axis=(1, 0, 0), finish="fabric")
    f.box((0, 0.605, 0), (1.05, 0.012, 0.05 + 0.18 * opened), "#05060a" if opened > 0.3 else "#b08a3a")


def boots(m, places):
    for i, p in enumerate(places):
        f = Frame(m, np.asarray(p, float), 0.25 - 0.4 * i, 1)
        f.rbox((0, 0.07, 0.06), (0.2, 0.14, 0.38), "#f6c417", radius=0.06, finish="metal")
        f.turned((0, 0.1, -0.03), [0.001, 0.095, 0.105, 0.115, 0.1, 0.001], [0, 0, 0.3, 0.42, 0.44, 0.44],
                 "#f6c417", finish="metal", n=16)
        f.box((0, 0.012, 0.06), (0.21, 0.024, 0.39), "#3a3020")


def frond(m, t, flick):
    """The fern leaf he touches. It springs back like plastic. Returns the tip."""
    u = t - flick
    bend = 0.0
    if u > 0:
        bend = 0.5 * np.exp(-9 * u) * cos(38 * u) if u > 0.18 else -0.55 * sin(pi * u / 0.36)
    R = rot(-0.8) @ tilt(0.95 + bend)
    root = FERN + V(-0.1, 0.78, 0.1)
    tip = root + R @ V(0, 1.25, 0)
    f = Frame(m, V(0, 0, 0), 0, 1)
    f.capsule(root, tip, 0.022, "#2c8a4c")
    f.ball(lerp(root, tip, 0.7), (0.19, 0.46, 0.035), "#52cf79", R, finish="metal")
    return lerp(root, tip, 0.85)


def blue_light(m, t, level):
    """Cold light climbing the stairwell: emissive cards on the shaft walls and rising shafts."""
    if level <= 0.01:
        return
    s = Set(m, V(0, 0, 0), 0, 1)
    pulse = 0.8 + 0.2 * sin(2 * pi * 1.15 * t)
    for j in range(7):
        y = -9.4 + 2.2 * j
        k = sat(level * pulse * (1.15 - 0.11 * j) * (0.75 + 0.25 * sin(2 * pi * 1.15 * t - 0.9 * j)))
        c = kit.blend("#16264a", "#74b4ff", k)
        s.box((SHAFT_X - 0.14, y, 0.6), (0.04, 2.2, 9.1), c, finish="lit")
        s.box((6.6, y, SHAFT_Z - 0.14), (3.8, 2.2, 0.04), c, finish="lit")
        if y < -0.5:
            s.box((6.6, y, -3.86), (3.8, 2.2, 0.04), c, finish="lit")
            s.box((RAIL_X + 0.12, y, 1.8), (0.04, 2.2, 6.8), c, finish="lit")
    # The light washes the lower flight and both half-landings as it climbs.
    rise, run = 5.0 / 12, 0.45
    wash = kit.blend("#16264a", "#5a9bf0", sat(level * pulse))
    for i in range(12):
        s.box((5.55, -5 - (i + 1) * rise + 0.012, 3.8 - (i + 0.5) * run), (1.86, 0.02, run * 0.92), wash, finish="lit")
    s.box((6.6, -4.985, 4.5), (3.9, 0.02, 1.3), wash, finish="lit")
    s.box((6.6, -9.985, -2.8), (3.9, 0.02, 2.3), wash, finish="lit")
    s.ball((6.3, -9.2, 1.0), 0.5, "#9cc8ff", finish="glow")
    light_rays(m, t, V(6.4, -3.0, 1.6), count=9, length=11, spread=3.4, direction=(-0.12, 1, -0.1),
               color="#5aa2ff", opacity=0.75 * level * pulse)


# Movement helpers -------------------------------------------------------------------------


def kneel(w):
    return Body(shift=V(0, -KNEEL * w, 0.02 * w), lean=0.12 * w, nod=-0.04 * w)


def reach(point, w=1.0, side=1):
    """One hand toward a world point, as far as the arm goes."""
    layers = [(), ()]
    if w > 1e-4:
        layers[(side + 1) // 2] = ((np.asarray(point, float), float(w)),)
    return Body(reach=tuple(layers))


def grip(at, w=1.0, side=1):
    """One hand, or both with side 0, at a torso point (side, up from the hip, forward)."""
    layers = [(), ()]
    for i, d in enumerate((-1, 1)):
        if side in (0, d) and w > 1e-4:
            layers[i] = ((V(*at) * V(d, 1, 1), float(w)),)
    return Body(hands=tuple(layers))


def win(t, a, b, fade=0.3):
    return ease(a, a + fade, t) * (1 - ease(b - fade, b, t))


def shuffle(t, start, dx, dz, duration=0.8, lead=1, lift=0.15):
    """Both feet step to a stance offset by (dx, dz) in the actor's frame."""
    off, half = V(dx, 0, dz), duration / 2

    def foot(t0):
        u = (t - t0) / half
        if u <= 0:
            return (np.zeros(3), 0, 0.0)
        if u >= 1:
            return (off, 1, 0.0)
        w = u * u * (3 - 2 * u)
        return (off * w + up * lift * sin(pi * u), None, 0.0)

    first, second = foot(start), foot(start + half)
    feet = (second, first) if lead > 0 else (first, second)
    u = sat((t - start) / duration)
    return Body(shift=off * ease(start, start + duration, t) + V(0, -0.035 * sin(pi * u), 0), feet=feet)


def stroll(spec, start, steps, stride, cadence=2.2, heading=0.0):
    """Walk ``steps`` steps from a stance to a stance, ``heading`` radians off the actor's yaw.

    Returns the action and the distance covered at a time. Pair a non-zero heading with
    ``turn_around`` by the same angle, which turns the body over the walking feet.
    """
    period = 1 / cadence
    total = (steps - 1.5) * stride
    R, H = rig(spec), rot(heading)
    moves = {-1: [], 1: []}
    for k in range(steps):
        d = 1 if k % 2 == 0 else -1
        moves[d].append((start + k * period, start + (k + 0.86) * period, (min(k, steps - 2) + 0.5) * stride))

    def foot(t, rows):
        z, plant = 0.0, 0
        for k, (t0, t1, target) in enumerate(rows):
            if t >= t1:
                z, plant = target, k + 1
            elif t > t0:
                u = (t - t0) / (t1 - t0)
                w = u * u * (3 - 2 * u)
                return (H @ V(0, 0.2 * sin(pi * u), lerp(z, target, w)), None, 0.0)
            else:
                break
        return (H @ V(0, 0, z), plant, 0.0)

    def progress(t):
        u = sat((t - start) / (steps * period))
        return total * lerp(u, u * u * (3 - 2 * u), 0.6)

    def action(t):
        u = sat((t - start) / (steps * period))
        phase = (t - start) * cadence if 0 < u < 1 else 0.0
        swing = sin(pi * phase) * (1 if 0 < u < 1 else 0)
        hands = tuple(
            ((V(d * R.rest[0], R.rest[1] + 0.05 * abs(swing), R.rest[2] + 0.3 * d * swing), abs(swing)),)
            for d in (-1, 1)
        )
        return Body(
            shift=H @ V(0, 0, progress(t)) + V(0, 0.045 * sin(pi * phase) ** 2, 0), lean=0.05 * (0 < u < 1),
            bank=0.035 * swing, hands=hands, feet=(foot(t, moves[-1]), foot(t, moves[1])),
        )

    return action, progress


def ahead(o, yaw, distance):
    return np.asarray(o, float) + rot(yaw) @ V(0, 0, distance)


def facing(a, b):
    return atan2(b[0] - a[0], b[2] - a[2])


def wrap(a):
    return (a + pi) % (2 * pi) - pi


def sub(spec, at, yaw, drop=0.0):
    """Camera subject for a cast member, lowered by ``drop`` rig units when kneeling or bent."""
    h = head_height(spec) / spec.height - drop
    return Subject(at, yaw, h, spec.height, spec.name)


SHADER = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
 // Sign textures: a green message bubble on the phone and a painted label on the toolbox.
 if(k==50){float s=smoothstep(.25,.6,col.g);col=mix(vec3(.16,.95,.5),vec3(2.2),s);}
 if(k==51){float s=smoothstep(.3,.7,col.g);col=mix(vec3(.62,.1,.09),vec3(1.1,1.02,.86),s);}
}
"""


def build(clock):
    b, w = clock.start, clock.word
    end = clock.length
    T = {k: b(k) for k in (
        "hook", "lie", "landing", "claim", "lock", "slow", "fern", "plastic", "alone", "two", "crowbar",
        "threat", "drop", "phone", "text", "who", "closer", "key", "six", "near", "wait", "call", "four",
        "voice", "last",
    )}

    def said(beat, first, last, i=0, j=0):
        """Lip flap for one quoted phrase inside a narrated beat."""
        a, z = w(beat, first, i), w(beat, last, j)
        return Talk([x for x in clock.words if x["beat"] == beat and a <= x["s"] <= z and x["w"][0].isalnum()])

    # Anchors on spoken words ------------------------------------------------------------
    pay = w("hook", "paid")
    kneel_at = w("lock", "knelt") - 0.25
    wrong = w("slow", "wrong")
    twice = w("slow", "Twice")
    flick = w("plastic", "plastic") - 0.15
    bag_at = w("crowbar", "crowbar") - 0.75
    draw = bag_at + 0.45 * 1.2
    taps = (w("threat", "open") + 0.1, w("threat", "way") + 0.05)
    drop_at = w("drop", "dropped") + 0.1
    glow = w("phone", "lit")
    flip = w("who", "customer") + 0.2
    closer = w("closer", "stepped")
    picks_down = w("key", "put")
    pocket = w("key", "took")
    key_out = w("key", "key")
    turn_key = w("key", "opened") + 0.25
    swing0 = w("key", "door") + 0.1
    slip = w("four", "minutes") + 0.75
    clang = slip + 0.42
    mum = w("voice", "Mum")
    tuck = w("last", "folded")
    cut_last = w("last", "Wrong") - 0.35
    grab_boots = cut_last + 0.2
    shut0 = end - 2.3

    # Cuts, in order ---------------------------------------------------------------------
    C = {
        "hook": 0.0, "lie": T["lie"], "landing": T["landing"], "claim-ots": T["claim"],
        "claim-sana": w("claim", "Six") - 0.12, "lock-kneel": T["lock"], "lock-face": w("lock", "Thirty") - 0.1,
        "slow-top": T["slow"], "fern-two": T["fern"], "plastic-rack": T["plastic"], "alone-rack": T["alone"],
        "alone-sana": w("alone", "alone", 1) + 0.45, "two-high": T["two"], "crowbar-low": T["crowbar"],
        "crowbar-sana": w("crowbar", "out") + 0.05, "threat-ots": T["threat"], "drop-close": T["drop"],
        "drop-track": w("drop", "dropped") - 0.05, "phone-top": T["phone"], "text-pov": T["text"],
        "who-two": T["who"], "closer-close": T["closer"], "key-ecu": T["key"], "key-lock": w("key", "and") - 0.02,
        "key-open": swing0 + 0.3, "six-stranger": T["six"], "six-sana": w("six", "They") - 0.1,
        "near-pull": T["near"], "wait-ots": T["wait"], "call-low": T["call"], "call-pov": w("call", "Sana") - 0.1,
        "four-orbit": T["four"], "voice-rack": T["voice"], "last-two": T["last"], "last-pull": cut_last,
    }
    order = list(C)
    blue0 = C["call-pov"] - 1.0

    def cut(name):
        i = order.index(name)
        return C[name], (C[order[i + 1]] if i + 1 < len(order) else end)

    def swing(t):
        return OPEN * (ease(swing0, swing0 + 1.0, t) - ease(shut0, shut0 + 0.9, t))

    def blue(t):
        return ease(blue0, blue0 + 0.9, t)

    # Faces ----------------------------------------------------------------------------
    FACE = {
        sana: [
            (0, "smile"), (T["landing"], "neutral"), (w("claim", "Six"), "thinking"), (T["lock"], "determined"),
            (wrong - 0.2, "squint"), (T["fern"], "smile"), (T["plastic"], "smirk"), (T["alone"], "smile"),
            (C["alone-sana"] + 0.25, "worried"), (T["two"] - 0.4, "determined"), (draw + 0.2, "surprised"),
            (T["threat"], "scared"), (T["drop"], "worried"), (glow + 0.1, "shocked"), (T["who"], "worried"),
            (w("who", "My") - 0.15, "smile"), (T["closer"], "scared"), (closer + 0.75, "determined"),
            (T["six"], "smirk"), (T["near"], "determined"), (mum + 0.1, "surprised"), (T["last"] - 0.3, "smile"),
        ],
        stranger: [
            (0, "smile"), (T["lie"], "smirk"), (T["landing"], "neutral"), (T["claim"], "smile"),
            (T["lock"], "neutral"), (twice - 0.2, "confused"), (T["fern"], "smile"), (flick + 0.2, "neutral"),
            (w("alone", "smiled") - 0.1, "smile"), (T["two"] - 0.3, "worried"), (w("crowbar", "went") - 0.2, "angry"),
            (glow + 0.25, "squint"), (T["who"], "angry"), (closer - 0.2, "determined"), (turn_key + 0.2, "shocked"),
            (T["six"], "confused"), (T["near"], "shocked"), (T["wait"], "worried"), (T["call"], "scared"),
        ],
        mira: [(0, "sleepy")],
    }
    TALK = {
        "claim": said("claim", "Lost", "nine"), "fern_s": said("fern", "Lovely", "it"),
        "fern_m": said("fern", "Every", "morning"), "alone_s": said("alone", "Live", "alone"),
        "alone_m": said("alone", "All", "alone", 0, 1), "threat": said("threat", "Faster", "way"),
        "who_m": said("who", "Who's", "there"), "who_s": said("who", "My", "customer"),
        "mum": said("voice", "Mum", "it"), "last": said("last", "Nobody", "address"),
    }

    def mouth(key):
        return lambda t: TALK[key](t)

    def act(m, t, spec, o, yaw, *bodies, look=None, talk=None, seed=0.0, calm=1.0):
        return perform(m, t, spec, V(*o), yaw, idle(t, seed, calm), *bodies, face=FACE[spec], look=look, talk=talk)

    # Marks and walks --------------------------------------------------------------------
    # The audience side of this set is +Z. People who talk across the door stand cheated
    # toward it and look at a point between their partner and the lens (``out``), because
    # a head in full profile shows no face.
    S0, M0 = V(0.9, 0, 0.2), V(2.75, 0, 0.2)
    yaw_s0, yaw_m0 = pi / 2 - 0.6, -pi / 2 + 0.6
    HAND = V(1.85, 1.95, 0.8)
    SA = V(-0.9, 0, 0.9)
    yaw_in = facing(SA, W)
    walk_in, walk_in_at = stroll(sana, T["landing"] - 0.5, 7, np.linalg.norm(W - SA) / 5.5, 2.5)
    arrive = T["landing"] - 0.5 + 7 / 2.5
    put, put_len = arrive + 0.7, 1.2
    release = put + 0.55 * put_len
    MD, yaw_md = V(0.35, 0, -2.1), -1.1
    MF = V(1.6, 0, -1.9)
    MA = V(2.35, 0, -2.85)
    MP, yaw_mp = V(2.2, 0, -0.4), 1.05
    pace, pace_at = stroll(stranger, T["two"] - 0.25, 4, 0.81 / stranger.height, 2.2)
    RAILP = ahead(MP, yaw_mp, 2.5 * 0.81)
    yaw_rail = 1.25
    CB, yaw_cb = V(1.75, 0, -1.8), 1.1
    TH, yaw_th = V(0.05, 0, -3.2), -pi / 2 + 0.35
    NEAR = 0.3
    M6 = V(0.4, 0, -1.85)
    MN = V(3.0, 0, -0.4)
    JAMB = V(-1.12, 3.35, -3.8)
    PICK0, PICK1 = V(-1.05, 0.03, -3.1), V(-0.8, 0.03, -2.45)
    stand_at = turn_key + 0.05
    to_dw = wrap(facing(W, DW) - YW)
    walk_at = stand_at + 0.85
    to_door, to_door_at = stroll(sana, walk_at, 4, np.linalg.norm(DW - W) / 2.5, 3.0, heading=to_dw)
    yaw_dw = 0.5 * facing(DW, MN)
    lift_at = stand_at + 0.3
    BM = V(0.75, 0, -3.0)
    SIN = V(-0.2, 0, -6.2)
    turn_home = wrap(facing(BM, SIN) - pi)
    home = stroll(sana, grab_boots + 0.9, 6, np.linalg.norm(SIN - BM) / 4.5, 2.8, heading=turn_home)[0]
    MI0, MI1, MI2 = V(-1.0, 0, -6.4), V(-0.8, 0, -3.8), V(-1.3, 0, -7.2)
    yaw_mi = facing(MI0, MI1)
    tot = stroll(mira, T["voice"] - 0.2, 7, np.linalg.norm(MI1 - MI0) / 5.5 / mira.height, 2.6)[0]
    turn_mira = wrap(facing(MI1, MI2) - yaw_mi)
    back_in = stroll(mira, cut_last + 0.15, 8, np.linalg.norm(MI2 - MI1) / 6.5 / mira.height, 3.0, heading=turn_mira)[0]
    eyes_s, eyes_m = V(0, 2.1, 0), V(0, 2.95, 0)  # kneeling Sana, standing stranger

    LOOK_MD = V(-1.7, 2.2, 0.4)  # from his mark by the door: toward her, cheated to the landing

    def out(p, dz=1.6):
        return np.asarray(p, float) + V(0, 0, dz)

    def pick_at(t):
        u = ease(drop_at, drop_at + 0.28, t)
        v = sat((t - drop_at - 0.28) / 1.0)
        p = lerp(PICK0 + V(0, 1.6, -0.35), PICK0, u * u)
        return lerp(p, PICK1, 1 - (1 - v) ** 2) + V(0, 0.07 * abs(sin(9 * v)) * (1 - v), 0)

    # Blocking: one function per group of shots ------------------------------------------

    def carried(m, a):
        toolbox(m, a.hand(1) - V(0, 0.74, 0), a.yaw + pi / 2)

    def sana_work(m, t, *bodies, look=None, talk=None, left=True, lean=0.0):
        """Sana kneeling at the lock with the pick in her wall-side hand."""
        k = ease(kneel_at, kneel_at + 0.8, t)
        held = float(left and k > 0.9)
        jig = V(0, 0.012 * sin(13 * t), 0.008 * sin(17 * t))
        p = act(m, t, sana, W, YW, kneel(k), Body(lean=lean), reach(KEYHOLE + V(-0.32, 0.0, 0.14) + jig, held, 1),
                *bodies, look=look, talk=talk, seed=1)
        if held:
            tool(m, "pick", p.hand(1), KEYHOLE - p.hand(1))
        return p

    def crowbar_in(m, p, toward=None):
        h = p.hand(-1)
        axis = unit(V(0.25, -0.9, 0.3)) if toward is None else unit(np.asarray(toward, float) - h)
        tool(m, "crowbar", h, axis)

    def hook(m, t):
        give = reach(HAND, win(t, -1.0, pay + 0.75, 0.5), 1)
        take = reach(HAND + V(-0.08, -0.05, 0.02), win(t, pay - 0.7, pay + 0.95, 0.45), -1)
        stow = grip(POCKET, win(t, pay + 0.9, T["lie"] - 0.15, 0.45), -1)
        a = act(m, t, sana, S0, yaw_s0, take, stow, grip(CARRY, 1, 1), look_at(t, 0.2, HAND, pay + 1.0),
                look=out(M0 + V(0, 2.85, 0), 2.2), seed=1)
        c = act(m, t, stranger, M0, yaw_m0, give, look_at(t, 0.1, HAND, pay + 0.5), look=out(S0 + V(0, 2.7, 0), 2.2), seed=2)
        carried(m, a)
        if t < pay:
            notes(m, c.hand(1) + V(-0.12, -0.06, 0.03), 0.0)
        elif t < pay + 1.75:
            notes(m, a.hand(-1) + V(0.1, -0.05, 0.03), 0.0, 0.25 * (1 - ease(pay + 0.9, pay + 1.5, t)))

    def lie(m, t):
        glance = look_at(t, T["lie"] + 0.3, V(3.6, 2.2, 4.2), T["lie"] + 1.5, lead=0.35)
        act(m, t, stranger, M0, yaw_m0, glance, grip((0.3, 0.16, 0.2), 1, 0), look=V(0.6, 2.6, 4.0), seed=2)
        a = act(m, t, sana, S0, yaw_s0, grip(CARRY, 1, 1), look=V(0, 2.4, -4), seed=1)
        carried(m, a)

    def landing(m, t):
        # A pick-up played backwards sets the toolbox down.
        down = (pick_up(2 * put + put_len - t, put, TB + V(0, 0.74, 0), put_len, side=1, carry=CARRY)
                if t > put else grip(CARRY, 1, 1))
        a = act(m, t, sana, SA, yaw_in, walk_in(t), turn_around(t, arrive - 0.1, wrap(YW - yaw_in), 0.8), down,
                seed=1, look=V(-0.83, 2.0, -3.9) if t < put else None)
        if t < release:
            carried(m, a)
        show = reach(V(-0.6, 2.2, -3.8), win(t, T["landing"] + 0.4, T["landing"] + 2.6, 0.45), -1)
        act(m, t, stranger, MD, yaw_md, show, look=LOOK_MD, seed=2)

    def claim(m, t):
        pat = win(t, w("claim", "Lost") - 0.25, w("claim", "keys") + 0.5, 0.3)
        thumb = win(t, w("claim", "Six") - 0.1, T["lock"] - 0.2, 0.35)
        act(m, t, stranger, MD, yaw_md, grip((0.32, 0.2 + 0.05 * sin(11 * t), 0.2), pat, 0),
            reach(V(0.3, 2.7, -3.8), thumb, -1), shrug(t, w("claim", "Lost") - 0.2, 1.2),
            look=out(W + V(0, 2.7, 0)), talk=mouth("claim"), seed=2)
        ponder = ease(C["claim-sana"] - 0.2, C["claim-sana"] + 0.5, t)
        act(m, t, sana, W, YW, grip((0.12, 1.02, 0.5), ponder, -1), grip((0.1, 0.45, 0.4), ponder, 1),
            look_at(t, w("claim", "nine") - 0.1, V(0, 3.7, -4), weight=0.3), look=out(MD + eyes_m), seed=1)

    def lock(m, t):
        lift = ease(C["lock-face"] - 0.2, C["lock-face"] + 0.2, t)
        open_ = win(t, kneel_at + 0.55, kneel_at + 1.25, 0.3)
        sana_work(m, t, reach(TB + V(-0.2, 0.5, 0.25), open_, -1), look=KEYHOLE if lift > 0.5 else TB + V(0.5, 0.4, 1.3),
                  left=lift > 0.5)
        act(m, t, stranger, MD, yaw_md, grip((0.3, 0.16, 0.2), 1, 0), look=out(W + eyes_s, 0.8), seed=2)

    def slow(m, t):
        a1, a2 = wrong - 0.75, twice - 0.55
        tray = TB + V(0, 0.5, 0.05)
        over = max(win(t, a1, a1 + 1.5, 0.35), win(t, a2, a2 + 1.3, 0.35))
        hold_w = win(t, a1 + 0.45, a1 + 1.2, 0.2)
        lifted = ease(a2 + 0.5, a2 + 1.0, t)
        show = grip((0.3, 0.75, 0.5), max(hold_w, lifted), -1)
        p = sana_work(m, t, reach(tray, over * (1 - max(hold_w, lifted)), -1), show,
                      look=tray if t < a2 + 0.9 else None, lean=0.2 * over)
        if hold_w > 0.2:
            tool(m, "wrench", p.hand(-1), V(0.2, 1, 0.1))
        if lifted > 0.2:
            tool(m, "driver", p.hand(-1), V(0.2, 1, 0.1))
        act(m, t, stranger, MD, yaw_md, grip((0.3, 0.16, 0.2), 1, 0), lean_in(t, twice - 0.3, T["fern"], 0.16),
            look=tray, seed=2)
        return hold_w < 0.2, lifted < 0.2

    def fern(m, t):
        aim = win(t, w("fern", "Lovely") - 0.2, w("fern", "said") + 0.4, 0.4)
        p = sana_work(m, t, reach(FERN + V(0, 1.6, 0), aim, -1), grip((0.3, 0.75, 0.5), 1 - aim, -1),
                      look=out(MD + eyes_m), talk=mouth("fern_s"))
        tool(m, "driver", p.hand(-1), FERN + V(0, 1.6, 0) - p.hand(-1) if aim > 0.5 else V(0.2, 1, 0.1))
        can = win(t, w("fern", "Every") - 0.25, T["plastic"] - 0.1, 0.35)
        act(m, t, stranger, MD, yaw_md, nod_yes(t, w("fern", "water") + 0.5, 2, 0.9),
            grip((0.34, 0.95 + 0.06 * sin(6 * t), 0.5), can, -1), Body(bank=-0.06 * can),
            grip((0.3, 0.16, 0.2), 1 - can, 0), look=LOOK_MD, talk=mouth("fern_m"), seed=2)

    def plastic(m, t):
        leaf = frond(m, t, flick)
        touch = win(t, flick - 0.6, flick + 0.3, 0.3)
        act(m, t, stranger, MF, facing(MF, leaf), reach(leaf + V(0, 0.1, 0.06), touch, -1), look=leaf, seed=2)
        p = sana_work(m, t, grip((0.3, 0.75, 0.5), 1, -1), look=MF + eyes_m)
        tool(m, "driver", p.hand(-1), V(0.2, 1, 0.1))

    def alone(m, t):
        away = C["alone-sana"]
        act(m, t, stranger, MA, yaw_md, grip((0.3, 0.16, 0.2), 1, 0), shrug(t, w("alone", "All") - 0.15, 1.2),
            look=W + eyes_s, talk=mouth("alone_m"), seed=2)
        peek = look_at(t, away + 0.15, lerp(BOOTS[0], BOOTS[1], 0.5), away + 1.05, lead=0.3)
        sana_work(m, t, peek, look=MA + eyes_m, talk=mouth("alone_s"))

    def two(m, t):
        watch = win(t, T["two"] - 0.1, T["two"] + 1.0, 0.3)
        on_rail = ease(T["two"] + 1.75, T["two"] + 2.2, t)
        rail = V(RAIL_X - 0.02, 1.9, RAILP[2] + 0.55)
        act(m, t, stranger, MP, yaw_mp, pace(t), grip((0.1, 0.92, 0.42), watch, 1),
            reach(rail + V(0, 0, -0.5), on_rail, -1), reach(rail + V(0, 0, 0.45), on_rail, 1),
            lean_in(t, T["two"] + 1.8, T["crowbar"] + 0.5, 0.3),
            look=lerp(ahead(MP, yaw_mp, 3) + V(0, 1.6, 0), V(6.2, -5.5, 2.4), on_rail), seed=2)
        sana_work(m, t, look=KEYHOLE)

    def crowbar(m, t):
        grab = pick_up(t, bag_at, BAG + V(-0.25, 0.62, 0), 1.2, side=-1, low=0.55, carry=(0.36, 0.2, 0.36))
        p = act(m, t, stranger, CB, yaw_cb, grab, look=BAG + V(0.4, 0.9, 0.9) if t < draw + 0.3 else None, seed=2)
        if t >= draw:
            crowbar_in(m, p, p.hand(-1) + V(0.55, 0.75, 0.25))
        sana_work(m, t, look_at(t, draw + 0.1, CB + V(0, 2.0, 0), lead=0.25), look=KEYHOLE)

    def tap(t):
        return max(sin(pi * sat((t - a + 0.16) / 0.3)) for a in taps)

    def threat(m, t):
        k = tap(t)
        aim = JAMB - V(0, 0.25 * (1 - k), -0.1)
        raised = ease(T["threat"] - 0.3, T["threat"] + 0.4, t) * (1 - ease(T["drop"] + 0.4, T["drop"] + 1.0, t))
        p = act(m, t, stranger, TH, yaw_th, reach(aim + unit(V(0.45, -0.75, 0.35)) * 1.2, raised, -1),
                lean_in(t, T["threat"], T["drop"] + 0.6, 0.14), look=out(W + eyes_s), talk=mouth("threat"), seed=2)
        crowbar_in(m, p, aim if raised > 0.5 else None)
        for a in taps:
            impact_burst(m, t - a, JAMB + V(0.05, -0.1, 0.12), scale=0.35)
        return sum((recoil(t, a, 0.7) for a in taps), Body())

    def threat_shot(m, t):
        react = threat(m, t)
        sana_work(m, t, Body(lean=react.lean * 0.5, shift=react.shift * 0.5, nod=react.nod), look=out(TH + eyes_m))

    def drop(m, t):
        threat(m, t)
        fallen = t >= drop_at
        after = ease(drop_at + 0.55, drop_at + 1.5, t)
        sana_work(m, t, nod_yes(t, w("drop", "nodded") - 0.05, 2, 0.8), reach(pick_at(t) + V(0, 0.06, 0), after, -1),
                  Body(lean=0.6 * after, shift=V(0, -0.04 * after, 0.12 * after)),
                  look=out(TH + eyes_m) if t < drop_at - 0.1 else pick_at(t), left=not fallen)
        if fallen:
            tool(m, "pick", pick_at(t), V(1, 0, 0.35))

    def face_off(m, t, *bodies, look=None, talk=None):
        """The stranger over Sana with the crowbar, from the phone to the key."""
        show = win(t, w("who", "Who's") - 0.3, w("who", "asked") + 0.5, 0.35)
        p = act(m, t, stranger, TH, yaw_th, shuffle(t, closer, 0.0, NEAR, 0.7), lean_in(t, glow + 0.3, T["key"] + 9, 0.2),
                reach(PH + V(0.5, 1.3, -0.1), show, -1), *bodies, look=PH if look is None else look, talk=talk, seed=2)
        crowbar_in(m, p, PH if show > 0.5 else None)

    def sana_pick(m, t, *bodies, look=None, talk=None):
        """After the drop: the pick is back in her free hand and she keeps stalling."""
        p = sana_work(m, t, grip((0.3, 0.5, 0.5), 1, -1), *bodies, look=look, talk=talk, left=False)
        tool(m, "pick", p.hand(-1), V(0.5, 0.8, -0.2))
        return p

    def phone_shot(m, t):
        face_off(m, t, look=PH if t > glow + 0.2 else out(W + eyes_s))
        sana_pick(m, t, recoil(t, glow + 0.12, 0.8), look=PH if t > glow + 0.1 else out(TH + eyes_m))

    def who(m, t):
        face_off(m, t, look=out(W + eyes_s) if t > w("who", "asked") else PH, talk=mouth("who_m"))
        turn_it = win(t, flip - 0.45, flip + 0.35, 0.3)
        sana_pick(m, t, shrug(t, w("who", "My") - 0.1, 1.2), reach(PH + V(0, 0.1, 0), turn_it, 1),
                  Body(lean=0.45 * turn_it), look=out(TH + eyes_m, 2.0) if t < flip - 0.5 else PH, talk=mouth("who_s"))

    def closer_shot(m, t):
        face_off(m, t, look=out(W + eyes_s))
        tell = W + rot(YW) @ V(-0.4, 0.5, 0.45)  # her own pocket
        sana_pick(m, t, look=out(TH + eyes_m, 2.0) if t < closer + 0.75 else tell)

    def key_shot(m, t):
        face_off(m, t, recoil(t, turn_key + 0.15, 0.9), look=W + V(0.3, 1.6, 0.6))
        lay = win(t, picks_down - 0.1, pocket - 0.1, 0.3)
        in_pocket = win(t, pocket - 0.05, key_out + 0.3, 0.25)
        to_lock = ease(key_out + 0.5, turn_key - 0.35, t)
        shown = ease(key_out, key_out + 0.3, t) * (1 - in_pocket) * (1 - to_lock)
        p = sana_work(m, t, reach(TB + V(-0.1, 0.52, 0.1), lay, -1), grip(POCKET, in_pocket, -1),
                      grip((0.3, 0.5, 0.5), (1 - lay) * float(t < pocket), -1), grip((0.3, 0.6, 0.5), shown, -1),
                      reach(KEYHOLE + V(-0.03, 0.0, 0.34), to_lock, -1),
                      Body(lean=0.2 * max(lay, to_lock), turn=0.7 * to_lock, shift=V(-0.25, 0, 0.1) * to_lock),
                      look=TB + V(0.4, 0.3, 1.0) if t < pocket else lerp(p_key(t), KEYHOLE, to_lock), left=False)
        if t < picks_down + 0.45:
            tool(m, "pick", p.hand(-1), V(0.5, 0.8, -0.2))
        if key_out - 0.1 <= t < turn_key - 0.3:
            house_key(m, p.hand(-1) + V(0, 0.08, 0), 0.25)
            sparkles(m, t, p.hand(-1) + V(0, 0.3, 0), count=10, radius=0.3, rise=0.2,
                     opacity=0.8 * win(t, key_out, key_out + 0.9, 0.3))

    def p_key(t):
        return W + rot(YW) @ V(-0.3, 1.2, 0.6)  # where she holds the key up, in front of her chest

    def rise(m, t, *bodies, look=None, talk=None, calm=0.5):
        """Sana on her feet from the moment the lock turns: to her doorway, toolbox in hand."""
        up_ = ease(stand_at, stand_at + 0.6, t)
        handle = reach(TB + V(0, 0.74, 0), win(t, stand_at - 0.35, lift_at + 0.15, 0.3), 1)
        p = act(m, t, sana, W, YW, kneel(1 - up_), turn_around(t, walk_at - 0.4, to_dw, 0.5), to_door(t),
                turn_around(t, walk_at + 4 / 3.0 - 0.1, wrap(yaw_dw - YW - to_dw), 0.7),
                handle, grip(CARRY, ease(lift_at, lift_at + 0.4, t), 1), *bodies, look=look, talk=talk, seed=1, calm=calm)
        if t >= lift_at:
            carried(m, p)
        return p

    back_off = rot(yaw_th).T @ (M6 - TH) - V(0, 0, NEAR)

    def backed(m, t, *bodies, look=None):
        """The stranger from the moment the lock turns: off the door and round to face it."""
        return act(m, t, stranger, TH, yaw_th, shuffle(t, closer, 0.0, NEAR, 0.7), recoil(t, turn_key + 0.15, 1.0),
                   shuffle(t, turn_key + 0.3, back_off[0], back_off[2], 1.1, lift=0.2),
                   turn_around(t, turn_key + 1.3, wrap(facing(M6, DW) - yaw_th), 0.7), *bodies, look=look, seed=2)

    def opening(m, t):
        """The door swings in. She stands into her own doorway and he backs off."""
        q = backed(m, t, grip((0.5, 0.3, 0.2), 1, -1), look=out(W + V(0, 2.7, 0), 1.0))
        crowbar_in(m, q)
        p = rise(m, t, grip((0.3, 0.6, 0.42), 1, -1), look=out(TH + eyes_m, 2.5), calm=1.0)
        if t >= stand_at + 0.25:
            house_key(m, p.hand(-1) + V(0, 0.08, 0), p.yaw)

    def six(m, t):
        show = ease(T["six"] - 0.2, T["six"] + 0.5, t) * (1 - ease(T["near"] - 0.5, T["near"] + 0.2, t))
        p = rise(m, t, grip((0.8, 0.5, 0.5), show, -1), grip((0.3, 0.5, 0.4), 1 - show, -1), look=M6 + eyes_m)
        house_key(m, p.hand(-1) + V(0, 0.08, 0), p.yaw)
        sink = ease(T["six"] + 0.3, T["six"] + 1.6, t)
        q = backed(m, t, grip((0.42, 0.55 - 0.5 * sink, 0.3), 1, -1),
                   look=lerp(p.hand(-1) + V(0, 0.3, 0), DW + V(0, 2.7, 0), ease(C["six-sana"] - 0.6, C["six-sana"], t)))
        crowbar_in(m, q, q.hand(-1) + lerp(V(0.2, 0.8, -0.5), V(0.1, -0.9, -0.3), sink))

    def near(m, t):
        frame = ease(T["near"] + 0.3, T["near"] + 1.1, t)
        rise(m, t, reach(V(-0.98, 2.7, -3.84), frame, -1), look=MN + V(0, 2.9, 0))
        q = act(m, t, stranger, MN, facing(MN, DW), shuffle(t, w("wait", "doesn't") - 0.2, 0.0, -0.5, 0.8),
                look_at(t, w("wait", "break"), V(7.0, 1.0, 2.2), lead=0.4, weight=0.6), look=DW + V(0, 2.7, 0), seed=2)
        crowbar_in(m, q)

    face_about = w("four", "asked")

    def at_rail(m, t):
        hang = 1 - ease(face_about - 0.2, face_about + 0.4, t)
        rail = V(RAIL_X - 0.02, 1.9, RAILP[2] + 0.5)
        hands_up = ease(clang + 0.1, clang + 0.75, t)
        q = act(m, t, stranger, RAILP, yaw_rail, turn_around(t, face_about, wrap(facing(RAILP, DW) - yaw_rail), 1.0),
                reach(rail, hang, 1), lean_in(t, T["call"] - 1, face_about, 0.3),
                grip((0.52, 1.75, 0.2), hands_up, 0), Body(shrug=0.5 * hands_up),
                look=V(6.2, -6.0, 2.2) if t < face_about else lerp(V(6, 0.5, 2.5), DW + V(0, 2.7, 0), ease(clang, clang + 0.6, t)),
                seed=2)
        fall = t - slip
        if fall < 0:
            crowbar_in(m, q)
        else:
            rest = RAILP + rot(q.yaw) @ V(-0.75, 0.05, 0.5)
            u = sat(fall / 0.42)
            g = lerp(q.hand(-1), rest, u)
            bounce = 0.12 * abs(sin(9 * (fall - 0.42))) * np.exp(-5 * (fall - 0.42)) if fall > 0.42 else 0.0
            y = lerp(q.hand(-1)[1], 0.05, u * u) + bounce
            tool(m, "crowbar", V(g[0], y, g[2]), lerp(unit(V(0.25, -0.9, 0.3)), unit(V(0.8, 0.02, 0.6)), u))
            impact_burst(m, t - clang, rest, scale=0.5)

    def four(m, t):
        at_rail(m, t)
        rise(m, t, look=RAILP + V(0, 2.9, 0))

    def mira_in(m, t, *bodies, look=None, talk=None):
        rub = win(t, T["voice"] + 0.2, mum + 0.5, 0.35)
        return act(m, t, mira, MI0, yaw_mi, tot(t), grip((0.13, 1.42, 0.52), rub, -1), Body(nod=0.12 * rub), *bodies,
                   look=look, talk=talk, seed=3, calm=1.4)

    def voice(m, t):
        at_rail(m, t)
        rise(m, t, look_at(t, mum + 0.1, MI1 + V(0.2, 1.5, 1.5), lead=0.4), look=RAILP + V(0, 2.9, 0))
        mira_in(m, t, look=DW + V(0.3, 2.7, 1.5), talk=mouth("mum"))

    def last(m, t):
        at_rail(m, t)
        show = win(t, tuck - 0.35, tuck + 0.75, 0.3)
        stow = win(t, tuck + 0.7, tuck + 1.7, 0.3)
        p = rise(m, t, grip((0.3, 0.72, 0.5), show, -1), grip(POCKET, stow, -1),
                 look=lerp(DW + V(0.4, 1.9, 2), MI1 + V(0.2, 1.5, 1.5), ease(tuck + 1.0, tuck + 1.5, t)), talk=mouth("last"))
        if tuck - 0.2 < t < tuck + 1.2:
            notes(m, p.hand(-1) + V(0, -0.05, 0.04), p.yaw, 0.25 * (1 - ease(tuck + 0.3, tuck + 0.8, t)))
        mira_in(m, t, look=DW + V(0.3, 2.7, 1.5))

    def going_home(m, t):
        at_rail(m, t)
        lift = pick_up(t, grab_boots - 0.45, lerp(BOOTS[0], BOOTS[1], 0.5) + V(0, 0.45, 0.02), 1.0, side=-1,
                       carry=(0.34, 0.02, 0.1))
        p = act(m, t, sana, BM, pi, lift, grip(CARRY, 1, 1), turn_around(t, grab_boots + 0.55, turn_home, 0.5), home(t),
                talk=mouth("last"), seed=1, calm=0.5)
        carried(m, p)
        mira_in(m, t, turn_around(t, cut_last - 0.2, turn_mira, 0.6), back_in(t))
        return p

    BLOCK = {
        "hook": hook, "lie": lie, "landing": landing, "claim-ots": claim, "claim-sana": claim,
        "lock-kneel": lock, "lock-face": lock, "slow-top": slow, "fern-two": fern, "plastic-rack": plastic,
        "alone-rack": alone, "alone-sana": alone, "two-high": two, "crowbar-low": crowbar,
        "crowbar-sana": crowbar, "threat-ots": threat_shot, "drop-close": drop, "drop-track": drop,
        "phone-top": phone_shot, "text-pov": phone_shot, "who-two": who, "closer-close": closer_shot,
        "key-ecu": key_shot, "key-lock": key_shot, "key-open": opening, "six-stranger": six, "six-sana": six,
        "near-pull": near, "wait-ots": near, "call-low": at_rail, "call-pov": at_rail, "four-orbit": four,
        "voice-rack": voice, "last-two": last, "last-pull": going_home,
    }
    before = {name: i for i, name in enumerate(order)}

    def animate(m, t):
        name = m.shot
        out = BLOCK[name](m, t)
        i = before[name]
        open_ = swing(t)
        in_lock = turn_key - 0.3 <= t < stand_at + 0.25
        door_leaf(m, open_, key=1.5 * ease(turn_key, turn_key + 0.22, t) if in_lock else None)
        # The toolbox rests by the door from the moment she sets it down until she stands.
        if (i > before["landing"] or (name == "landing" and t >= release)) and (i < before["key-open"] or t < lift_at):
            wrench_in, driver_in = out if name == "slow-top" else (True, not before["slow-top"] < i <= before["plastic-rack"])
            lid = 1.9 * ease(kneel_at + 0.7, kneel_at + 1.2, t) * (1 - ease(picks_down + 0.55, picks_down + 0.95, t))
            toolbox(m, TB, 0.0, lid=lid, wrench=wrench_in, driver=driver_in, picks=t >= picks_down + 0.45)
        if before["lock-face"] <= i < before["key-open"]:  # she pockets it as she stands
            phone(m, glow <= t < flip, down=t >= flip)
        if name != "plastic-rack":
            frond(m, t, 1e9)
        duffel(m, ease(bag_at - 0.5, bag_at + 0.1, t))
        if name == "last-pull" and t >= grab_boots:
            h = out.hand(-1)
            boots(m, (h + V(-0.12, -0.42, 0), h + V(0.12, -0.42, 0.04)))
        else:
            boots(m, BOOTS)
        # Light: the lamp is a warm point source until the flat's own light takes over.
        spill = sat(open_ / OPEN)
        m.uniforms.update(flash=0.1 + 0.14 * spill, burst=tuple(lerp(LAMP, V(0, 3.2, -5.6), spill)))
        if blue(t) < 0.5:
            dust_motes(m, t, LAMP - V(0, 1.4, 0), count=60, span=5, opacity=0.5)
        blue_light(m, t, blue(t))

    # Cameras ----------------------------------------------------------------------------
    warm = dict(light="landing_lamp", shadow=((1, 0, 0), 16))
    cold = dict(light="moonlit", shadow=((1, 0, 0), 16))
    sW = sub(sana, W, YW)
    sD = sub(sana, DW, yaw_dw)
    mD = sub(stranger, MD, yaw_md)
    head_k = W + V(0, head_height(sana) - KNEEL, 0)
    head_d = DW + V(0, head_height(sana), 0)

    def keyed(name, kind, rows, **args):
        """Hand-set camera. ``rows`` are (share of the shot, eye, aim, fov[, bank])."""
        a, z = cut(name)
        rows = [(u, np.array(eye, float), np.array(aim, float), *rest) for u, eye, aim, *rest in rows]
        if len(rows) == 2:
            # One move: let it run from half a shot before the cut to half a shot after, so the picture is
            # already drifting on the first frame, and stretch both ends so the shot still shows first to last.
            (_, *first), (_, *last) = rows
            over = [(q - p) * GLIDE for p, q in zip(first, last)]
            rows = [(-0.5, *(p - d for p, d in zip(first, over))), (1.5, *(q + d for q, d in zip(last, over)))]
        # A held key at each end gives the path zero speed there. Without it the path has a corner, and the
        # review reads the corner's smoothing edge as a one-frame jolt whenever it lands on a frame.
        rows = [(rows[0][0] - 0.25, *rows[0][1:]), *rows, (rows[-1][0] + 0.25, *rows[-1][1:])]
        keys = [(a + (z - a) * u, tuple(map(float, eye)), tuple(map(float, aim)), *map(float, rest))
                for u, eye, aim, *rest in rows]
        shot = Shot(name, a, keys, **{**warm, **args})
        shot.framing = kind
        return shot

    def helped(make, name, *args, kind=None, glide=False, **kw):
        """An engine shot helper between this shot's cuts. ``glide`` keeps the helper's first and last
        framing and replaces its move with the ``keyed`` one, for a helper on two people who stay put."""
        a, z = cut(name)
        shot = make(name, a, z, *args, **{**warm, **kw})
        if glide:
            ends = [shot.spline(t) for t in (a, z)]
            rows = [(u, e[:3], e[:3] + unit(e[3:6]) * e[6], e[7], e[8]) for u, e in zip((0, 1), ends)]
            new = keyed(name, shot.framing, rows, light=shot.light, shadow=shot.shadow, sd=shot.sd, rim=shot.rim)
            for extra in ("focus", "end"):
                if hasattr(shot, extra):
                    setattr(new, extra, getattr(shot, extra))
            shot = new
        if kind:
            shot.framing = kind
        return shot

    def face_cam(name, kind, bearing, distance, height=0.0, fov=40, push=0.12, aim=head_k):
        """Camera on a face from a world bearing, so the side is never guessed."""
        d = V(sin(bearing), 0, cos(bearing))
        return keyed(name, kind, [(u, aim + d * distance * (1 - push * u) + V(0, height, 0), aim, fov) for u in (0, 1)])

    pacing = Subject(lambda t: ahead(MP, yaw_mp, pace_at(t) * stranger.height), yaw_mp,
                     head_height(stranger) / stranger.height, stranger.height, "Stranger")
    hands = W + rot(YW) @ V(-0.15, 1.15, 0.55)
    # The whip rebuilds this shot from samples and drops the ones before the cut, so the eye stays put: a
    # moving eye would get a corner there. The aim and the lens do the travelling.
    key_ecu = keyed("key-ecu", "extreme_close_up", [(0, (-0.25, 1.5, -0.85), hands + V(0.1, -0.2, -0.2), 38),
                                                    (1, (-0.25, 1.5, -0.85), hands + V(0.1, 0.05, -0.1), 33)])
    key_lock = keyed("key-lock", "extreme_close_up", [(0, (-1.15, 3.35, -3.35), (-0.83, 1.8, -3.86), 46),
                                                      (1, (-1.12, 3.25, -3.38), (-0.83, 1.8, -3.86), 44)])
    key_ecu, key_lock = whip_pan(key_ecu, key_lock, duration=0.3, angle=-1.1)
    key_ecu.framing, key_lock.framing = "extreme_close_up", "whip_pan"

    shots = [
        keyed("hook", "pull_back", [(0, (1.87, 1.9, 4.3), HAND + V(-0.15, -0.18, 0), 19), (0.5, (1.9, 1.92, 4.25), HAND + V(-0.15, -0.18, 0), 19),
                                    (0.93, (1.75, 2.35, 8.6), (1.82, 2.12, 0.2), 36), (1, (1.75, 2.35, 8.6), (1.82, 2.12, 0.2), 36)], sd=0.3),
        keyed("lie", "low_angle", [(0, (1.3, 1.5, 3.0), M0 + V(0, 2.7, 0), 40, -8), (1, (1.4, 1.5, 2.75), M0 + V(0, 2.7, 0), 40, -8)]),
        keyed("landing", "crane", [(0, (0.4, 5.9, 7.6), (-0.3, 2.3, -3.0), 50), (1, (0.0, 3.0, 5.4), (-0.4, 2.0, -3.0), 50)]),
        helped(over_shoulder, "claim-ots", mD, sW, glide=True, side=1, back=2.3, out=1.2, fov=38),
        face_cam("claim-sana", "medium", 0.6, 4.2, 0.1, 40, aim=W + V(0, 2.5, 0)),
        keyed("lock-kneel", "medium", [(0, (-0.4, 1.9, 0.8), (-1.6, 1.9, -3.0), 42), (1, (-0.5, 1.2, 0.2), (-1.5, 1.4, -3.0), 42)]),
        face_cam("lock-face", "close_up", 1.75, 2.3, 0.0, 50, 0.12, aim=head_k + V(0.1, -0.1, 0)),
        keyed("slow-top", "top_down", [(0, (-0.55, 4.7, -3.1), (-1.0, 0.45, -3.6), 40), (1, (-0.55, 4.3, -3.1), (-1.0, 0.45, -3.6), 40)]),
        keyed("fern-two", "two_shot", [(0, (-0.3, 2.0, 3.4), (-0.55, 1.95, -2.6), 52), (1, (-0.3, 2.0, 3.0), (-0.55, 1.95, -2.6), 52)]),
        keyed("plastic-rack", "rack", [(-0.1, (4.3, 2.3, -2.85), (1.85, 2.2, -2.3), 50), (0.42, (4.3, 2.3, -2.85), (1.85, 2.2, -2.3), 50),
                                       (0.7, (4.25, 2.3, -2.85), head_k + V(0, -0.1, 0), 24), (1.1, (4.25, 2.3, -2.85), head_k + V(0, -0.1, 0), 24)], sd=0.22),
        keyed("alone-rack", "rack", [(-0.1, (0.05, 0.42, -3.2), (1.54, 0.25, -3.52), 44), (0.22, (0.05, 0.42, -3.2), (1.54, 0.25, -3.52), 44),
                                     (0.5, (0.0, 0.45, -3.15), (2.35, 2.8, -2.85), 44), (1.1, (0.0, 0.45, -3.15), (2.35, 2.8, -2.85), 44)], sd=0.22),
        face_cam("alone-sana", "extreme_close_up", 1.45, 2.9, 0.0, 30, 0.08),
        handheld(helped(high_angle, "two-high", pacing, angle=0.25, elevation=0.45, framing="full", fov=60), amount=1.4, seed=3),
        keyed("crowbar-low", "low_angle", [(0, (3.9, 0.55, 0.5), (2.1, 1.5, -1.8), 56), (1, (3.7, 0.6, 0.3), (2.0, 1.9, -1.8), 56)]),
        face_cam("crowbar-sana", "close_up", 0.8, 3.0, 0.0, 40),
        keyed("threat-ots", "dutch", [(0, (-3.1, 2.0, -1.5), (-0.55, 2.9, -3.4), 50, 7), (1, (-3.0, 2.0, -1.6), (-0.55, 2.9, -3.4), 50, 7)]),
        face_cam("drop-close", "close_up", 0.7, 3.0, 0.5, 40),
        keyed("drop-track", "tracking", [(0, (-0.1, 0.3, -1.2), (-1.0, 0.5, -3.0), 40), (1, (-0.25, 0.22, -1.3), (-0.85, 0.12, -2.55), 36)]),
        keyed("phone-top", "top_down", [(0, (-1.15, 5.6, -0.7), (-1.2, 0.0, -2.3), 44), (1, (-1.15, 5.2, -0.7), (-1.2, 0.0, -2.3), 44)]),
        keyed("text-pov", "pov", [(0, PH + V(0.4, 2.5, 0.62), PH, 25), (1, PH + V(0.36, 2.25, 0.56), PH, 24)]),
        keyed("who-two", "low_angle", [(0, (-1.0, 1.1, 2.3), (-0.95, 2.05, -3.1), 50), (1, (-1.0, 1.1, 1.9), (-0.95, 2.05, -3.1), 50)]),
        handheld(face_cam("closer-close", "close_up", 0.4, 3.0, 0.0, 40, 0.1, aim=head_k + V(0.3, 0, 0)), amount=1.6, seed=5),
        key_ecu, key_lock,
        keyed("key-open", "medium", [(0, (-0.7, 2.0, 2.3), (-0.75, 2.1, -3.4), 50), (1, (-0.6, 2.0, 1.7), (-0.6, 2.2, -3.4), 50)]),
        keyed("six-stranger", "push_in", [(0, (-0.92, 2.9, -3.95), M6 + V(0.1, 2.8, 0), 52), (1, (-0.9, 2.9, -3.8), M6 + V(0.1, 2.8, 0), 48)]),
        keyed("six-sana", "low_angle", [(0, (-1.3, 1.7, -0.9), head_d + V(-0.15, -0.1, 0), 40), (1, (-1.2, 1.7, -1.2), head_d + V(-0.15, -0.1, 0), 40)]),
        keyed("near-pull", "pull_back", [(0, (0.6, 2.5, -0.9), head_d + V(0, -0.3, 0), 44), (1, (1.0, 2.9, 2.4), head_d + V(0, -0.6, 0), 44)]),
        helped(over_shoulder, "wait-ots", sub(stranger, MN, 0), sD, glide=True, side=-1, back=2.2, out=1.0, fov=36),
        keyed("call-low", "low_angle", [(0, (6.7, -0.9, 2.1), RAILP + V(0.35, 2.6, 0.2), 46), (1, (6.6, -0.7, 1.9), RAILP + V(0.35, 2.6, 0.2), 44)]),
        keyed("call-pov", "pov", [(0, (5.5, 2.2, RAILP[2] + 0.3), (6.3, -7.0, 2.6), 58), (1, (5.5, 2.2, RAILP[2] + 0.3), (6.3, -7.0, 2.6), 54)],
              light="moonlit"),
        keyed("four-orbit", "orbit", [(0, (6.5, 3.1, 4.3), (1.6, 1.9, -2.2), 50), (1, (5.5, 2.9, 4.7), (1.6, 1.9, -2.2), 50)], **cold),
        keyed("voice-rack", "rack", [(-0.1, (0.9, 2.45, 0.3), head_d, 34), (0.28, (0.9, 2.45, 0.3), head_d, 34),
                                     (0.52, (0.8, 2.3, 0.6), (-0.3, 1.9, -3.7), 40), (1.1, (0.8, 2.3, 0.6), (-0.3, 1.9, -3.7), 40)],
              sd=0.24, **cold),
        keyed("last-two", "two_shot", [(0, (0.4, 2.0, 0.7), (-0.3, 1.9, -3.7), 42), (1, (0.35, 2.0, 0.4), (-0.3, 1.9, -3.7), 42)], **cold),
        keyed("last-pull", "pull_back", [(0, (0.95, 2.3, 2.6), (0.5, 1.8, -4.0), 40), (0.72, (0.6, 2.6, 6.3), (0.4, 2.2, -4.0), 40),
                                         (1, (0.6, 2.6, 6.3), (0.4, 2.2, -4.0), 40)], sd=0.3, **cold),
    ]

    cues = [
        (pay, "paper_movement"), (pay + 1.2, "paper_movement"), (T["lie"] + 0.2, "rumble"),
        (release, "thump"), (kneel_at + 0.9, "mechanical_click"), (wrong - 0.2, "metal_impact"),
        (twice - 0.1, "metal_impact"), (flick + 0.18, "plastic_click"), (bag_at - 0.3, "object_slide"),
        (draw, "metal_impact"), (taps[0], "thump"), (taps[1], "thump"), (drop_at + 0.28, "metal_impact"),
        (glow - 0.15, "phone_notification"), (closer + 0.35, "heavy_impact"), (turn_key, "mechanical_click"),
        (swing0 + 0.1, "door_open"), (blue0 + 0.6, "suspense_hit"), (clang, "metal_impact"), (shut0 + 0.85, "door_close"),
    ]
    cues += [(T["landing"] - 0.5 + (k + 0.86) / 2.5, "footstep_tile") for k in range(2, 7)]
    cues += [(T["two"] - 0.25 + (k + 0.86) / 2.2, "footstep_tile") for k in range(4)]
    cues += [(blue0 + 0.9 + 0.55 * k, "footstep_concrete") for k in range(9)]
    cues += [(T["voice"] - 0.2 + (k + 0.86) / 2.6, "footstep_wood") for k in range(1, 7)]
    cues = sorted((float(a), n) for a, n in cues if 0 <= a < end)

    scene = Scene(end, shots, world, animate, cast=(sana, stranger, mira), cues=cues,
                  signs=("", "ALMOST THERE", "SANA LOCKS"), shader=SHADER)
    scene.faces = {spec.name: [name for _, name in rows] for spec, rows in FACE.items()}
    return scene
