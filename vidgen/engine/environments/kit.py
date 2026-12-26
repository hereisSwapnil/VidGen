"""Shared set-building kit: finishes, landforms, planting, architecture and dressing.

Everything draws through ``Set``, a ``Frame`` with the full list of surface
finishes, so each piece follows the set's origin, yaw and scale. Measurements
use the cast's scale: a standing adult is about 3.4 units tall, a door 4.4,
a table top 1.5 and a room wall 6.4.
"""

from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame, paint
from ..core import align, lathe, roundmesh, tilt, unit

# Shader finishes. 18 and 91-93 are the original paint, wood, fabric and metal.
FINISHES = {
    "paint": 18,
    "wood": 91,
    "fabric": 92,
    "metal": 93,
    "gloss": 94,
    "leaf": 95,
    "ground": 96,
    "water": 97,
    "glass": 98,
    "lit": 99,
    "glow": 90,
}


def rng(seed):
    """Deterministic generator for scatter. Every set owns its seeds."""
    return np.random.default_rng(seed)


def shade(color, amount):
    """Lighten (amount > 0) or darken a hex color. Keeps scatter in one palette."""
    r, g, b = ((paint(color)[1] >> s) & 255 for s in (16, 8, 0))
    target = 255 if amount > 0 else 0
    return "#%02x%02x%02x" % tuple(round(c + (target - c) * abs(amount)) for c in (r, g, b))


def blend(a, b, t):
    """Mix two hex colors."""
    pa, pb = paint(a)[1], paint(b)[1]
    return "#%02x%02x%02x" % tuple(
        round(((pa >> s) & 255) * (1 - t) + ((pb >> s) & 255) * t) for s in (16, 8, 0)
    )


class Set(Frame):
    """Frame with every finish and a few primitives the base class lacks."""

    def box(self, center, size, color, rotation=None, *, finish="paint"):
        axes = self.axes if rotation is None else self.axes @ rotation
        self.mesh.box(self.point(center), size, FINISHES[finish], paint(color)[1], axes, scale=self.scale)

    def ball(self, center, size, color, *, finish="paint", rotation=None, n=21, m=13):
        axes = self.axes if rotation is None else self.axes @ rotation
        self.mesh.ball(
            self.point(center), np.asarray(size) * self.scale, FINISHES[finish], paint(color)[1], axes, n=n, m=m
        )

    def line(self, a, b, r, color, *, finish="paint", glow=False, sides=10, top=None):
        delta = np.asarray(b, float) - a
        points = lathe([r, r if top is None else top], [0, np.linalg.norm(delta)], sides)
        axes = self.axes @ align(delta)
        self.mesh.add(
            (points @ axes.T) * self.scale + self.point(a),
            90 if glow else FINISHES[finish],
            paint(color)[1],
        )

    def turned(self, base, radii, heights, color, *, finish="paint", sides=24, rotation=None, depth=1):
        """Lathe a profile about local Y. Close the ends with tiny radii."""
        axes = self.axes if rotation is None else self.axes @ rotation
        self.mesh.shape(
            self.point(base),
            self.scale * np.asarray(radii, float),
            self.scale * np.asarray(heights, float),
            FINISHES[finish],
            paint(color)[1],
            axes,
            sides,
            depth,
        )

    def drum(self, base, r, h, color, *, top=None, finish="paint", sides=24, rotation=None):
        """Closed cylinder or cone standing on ``base``."""
        top = r if top is None else top
        self.turned(
            base,
            [0.001, r, r, max(top, 0.001), max(top, 0.001), 0.001],
            [0, 0, 0.001 * h, 0.999 * h, h, h],
            color,
            finish=finish,
            sides=sides,
            rotation=rotation,
        )

    def sheet(self, x, z, height, color, *, finish="ground"):
        """Height field over local X and Z samples. ``height(x, z)`` takes arrays."""
        gx, gz = np.meshgrid(np.asarray(x, float), np.asarray(z, float))
        gy = np.broadcast_to(height(gx, gz), gx.shape).astype(float)
        local = np.stack((gx, gy, gz), 2)
        dx = np.gradient(gy, axis=1) / np.maximum(np.gradient(gx, axis=1), 1e-9)
        dz = np.gradient(gy, axis=0) / np.maximum(np.gradient(gz, axis=0), 1e-9)
        normal = unit(np.stack((-dx, np.ones_like(gy), -dz), 2))
        # Rows run along +Z and columns along +X, which winds the top face upward.
        self.mesh.add(
            (local @ self.axes.T) * self.scale + self.origin,
            FINISHES[finish],
            paint(color)[1],
            n=normal @ self.axes.T,
            uv=local,
        )

    def disc(self, center, r, color, *, finish="ground", sides=40, squash=1.0):
        """Flat ellipse lying on the ground, a hair above ``center``."""
        self.turned(center, [0.001, r, r, 0.001], [0, 0, 0.012, 0.012], color, finish=finish, sides=sides, depth=squash)

    def blob(self, center, size, color, *, finish="leaf", seed=0, lumps=0.16, n=19, m=12):
        """Lumpy ellipsoid for crowns, hedges, boulders and clouds."""
        q = roundmesh(n, m).copy()
        a = np.arctan2(q[:, :, 0], q[:, :, 2])
        bump = (
            1
            + lumps * np.sin(3 * a + seed * 1.7) * np.cos(2.2 * q[:, :, 1] * pi + seed)
            + 0.6 * lumps * np.sin(5 * a - seed * 2.3 + 4 * q[:, :, 1])
        )
        bump[:, -1] = bump[:, 0]
        p = q * bump[:, :, None] * np.asarray(size, float)
        self.mesh.add(
            (p @ self.axes.T) * self.scale + self.point(center),
            FINISHES[finish],
            paint(color)[1],
            unit(p / np.asarray(size, float) ** 2) @ self.axes.T,
            q,
        )


# Landforms ---------------------------------------------------------------------------------


def ground(s, size, color, *, height=None, finish="ground", step=1.0, center=(0, 0)):
    """Rectangular ground sheet. ``height(x, z)`` adds relief around a flat stage."""
    w, d = size
    nx, nz = max(2, int(w / step) + 1), max(2, int(d / step) + 1)
    x = np.linspace(-w / 2, w / 2, nx) + center[0]
    z = np.linspace(-d / 2, d / 2, nz) + center[1]
    s.sheet(x, z, height or (lambda a, b: 0 * a), color, finish=finish)
    return x, z


def rolling(amplitude=1.0, flat=6.0, falloff=6.0, seed=0.0, lift=0.0):
    """Height function: gentle hills that leave a flat stage around the origin."""

    def height(x, z):
        r = np.hypot(x, z)
        rise = np.clip((r - flat) / falloff, 0, 1)
        rise = rise * rise * (3 - 2 * rise)
        waves = (
            0.55 * np.sin(0.21 * x + seed)
            + 0.45 * np.cos(0.17 * z + 1.3 * seed)
            + 0.3 * np.sin(0.43 * x + 0.37 * z + 2 * seed)
        )
        return rise * (amplitude * (0.55 + 0.45 * waves) + lift * (r - flat) / 20)

    return height


def ridge(s, z, width, height, color, *, seed=0, finish="ground", samples=64, depth=5.0, x=0.0, peaks=5):
    """One background layer: a long silhouette of hills with real depth and both faces."""
    u = np.linspace(-1, 1, samples)
    profile = (
        0.5
        + 0.3 * np.sin(peaks * 1.1 * u + seed)
        + 0.16 * np.sin(peaks * 2.7 * u + 2.1 * seed)
        + 0.07 * np.sin(peaks * 6.1 * u + seed * 3.3)
    )
    profile = np.clip(profile, 0.05, None) * height * (1 - 0.82 * u**4)
    v = np.linspace(-1, 1, 9)
    px = x + u[None, :] * width / 2 + 0 * v[:, None]
    pz = z + v[:, None] * depth / 2 + 0 * u[None, :]
    py = profile[None, :] * np.sqrt(np.clip(1 - v[:, None] ** 2, 0, 1)) ** 0.8
    local = np.stack((px, py, pz), 2)
    dy_u = np.gradient(py, axis=1) / (width / samples)
    dy_v = np.gradient(py, axis=0) / (depth / 8)
    normal = unit(np.stack((-dy_u, np.ones_like(py), -dy_v), 2))
    s.mesh.add(
        (local @ s.axes.T) * s.scale + s.origin,
        FINISHES[finish],
        paint(color)[1],
        n=normal @ s.axes.T,
        uv=local,
    )


def path(s, points, width, color, *, finish="ground", lift=0.03, samples=40, height=None):
    """Ribbon through local (x, z) points, for trails, roads and streams."""
    pts = np.asarray(points, float)
    u = np.linspace(0, len(pts) - 1, samples)
    cx = np.interp(u, np.arange(len(pts)), pts[:, 0])
    cz = np.interp(u, np.arange(len(pts)), pts[:, 1])
    for _ in range(3):  # round the corners
        cx[1:-1] = (cx[:-2] + 2 * cx[1:-1] + cx[2:]) / 4
        cz[1:-1] = (cz[:-2] + 2 * cz[1:-1] + cz[2:]) / 4
    tx, tz = np.gradient(cx), np.gradient(cz)
    length = np.hypot(tx, tz)
    nx, nz = tz / length, -tx / length
    across = np.linspace(-1, 1, 5)[None, :]
    wobble = 1 + 0.08 * np.sin(np.arange(samples) * 0.9)
    px = cx[:, None] + nx[:, None] * across * width / 2 * wobble[:, None]
    pz = cz[:, None] + nz[:, None] * across * width / 2 * wobble[:, None]
    py = lift * (1 - 0.6 * across**2) + 0 * px
    if height is not None:  # ride over relief so the ground never cuts through
        py = py + height(px, pz) + 0.06 * np.clip(np.hypot(px, pz) / 12 - 0.5, 0, 1)
    local = np.stack((px, py, pz), 2)
    normal = np.broadcast_to(np.array([0.0, 1.0, 0.0]), local.shape)
    s.mesh.add(
        (local @ s.axes.T) * s.scale + s.origin, FINISHES[finish], paint(color)[1], n=normal @ s.axes.T, uv=local
    )


# Planting ----------------------------------------------------------------------------------


def tree(s, p, h=7.0, color="#4f9a45", *, trunk="#7a5236", seed=0, kind="round"):
    """Broadleaf tree with a flared trunk, forked limbs and a clustered crown."""
    x, y, z = p
    r = rng(1000 + seed)
    lean = r.uniform(-0.05, 0.05, 2) * h
    th = h * (0.5 if kind == "round" else 0.34)
    radius = 0.045 * h
    s.turned(
        (x, y - 0.05, z),
        [radius * 1.9, radius * 1.25, radius, radius * 0.86, radius * 0.6],
        [0, 0.08 * th, 0.3 * th, 0.75 * th, th],
        trunk,
        finish="wood",
        sides=10,
    )
    top = np.array([x + lean[0], y + th, z + lean[1]])
    if kind == "round":
        for i in range(3):
            a = seed * 1.3 + i * 2.1
            tip = top + np.array([cos(a) * 0.17 * h, 0.13 * h, sin(a) * 0.17 * h])
            s.line(top - (0, 0.05 * h, 0), tip, radius * 0.5, trunk, finish="wood", sides=7, top=radius * 0.2)
        puffs = [(0, 0.2, 0, 0.3)] + [
            (cos(a) * 0.19, 0.12 + 0.1 * sin(3 * a + seed), sin(a) * 0.19, 0.2 + 0.035 * cos(2 * a + seed))
            for a in np.arange(5) * 2 * pi / 5 + seed
        ]
        puffs.append((0.03, 0.37, -0.02, 0.2))
        for j, (dx, dy, dz, pr) in enumerate(puffs):
            tone = shade(color, 0.14 * (dy - 0.2) / 0.2 + r.uniform(-0.05, 0.05))
            s.blob(
                top + np.array([dx, dy, dz]) * h,
                (pr * h, pr * h * 0.82, pr * h),
                tone,
                seed=seed + j,
            )
    else:  # conifer: stacked skirts with a drooping, scalloped hem
        for j in range(5):
            f = j / 4
            w = h * (0.25 - 0.17 * f)
            base = y + th * 0.75 + (h - th * 0.75) * 0.19 * j
            a = np.linspace(0, 2 * pi, 19)
            ring = lathe([0.02, 0.86, 1.0, 0.72, 0.36, 0.01], [0.16, 0.1, 0.0, 0.3, 0.72, 1.0], len(a))
            ring[:, :, [0, 2]] *= (1 + 0.1 * np.cos(6 * a + seed + j))[None, :, None]
            ring[:, :, 1] -= 0.09 * np.cos(6 * a + seed + j)[None, :] * (ring[:, :, 1] < 0.2)
            ring = ring * (w, h * 0.3, w) + (x + lean[0] * f, base, z + lean[1] * f)
            s.mesh.add(
                (ring @ s.axes.T) * s.scale + s.origin,
                FINISHES["leaf"],
                paint(shade(color, 0.1 * f - 0.05))[1],
                uv=ring,
            )


def bush(s, p, r=0.9, color="#4a9448", *, seed=0, flowers=None):
    x, y, z = p
    for j in range(3):
        a = seed + j * 2.2
        c = (x + 0.5 * r * cos(a), y + r * (0.42 + 0.1 * (j % 2)), z + 0.5 * r * sin(a))
        s.blob(c, (r * 0.75, r * 0.6, r * 0.75), shade(color, 0.08 * j - 0.06), seed=seed + j)
    if flowers:
        g = rng(77 + seed)
        for _ in range(7):
            a, e = g.uniform(0, 2 * pi), g.uniform(0.3, 1.2)
            s.ball(
                (x + r * 0.95 * cos(a) * cos(e), y + r * (0.5 + 0.62 * sin(e)), z + r * 0.95 * sin(a) * cos(e)),
                0.07 * r + 0.03,
                flowers,
                n=9,
                m=6,
            )


def grass(s, area, count, color="#5faa4c", *, seed=0, height=0.34, keep=None, flowers=()):
    """Scatter tufts (and optional flowers) over ``area`` = (x0, x1, z0, z1)."""
    g = rng(300 + seed)
    x0, x1, z0, z1 = area
    made = 0
    while made < count:
        x, z = g.uniform(x0, x1), g.uniform(z0, z1)
        made += 1
        if keep and not keep(x, z):
            continue
        y = 0.0
        h = height * g.uniform(0.6, 1.5)
        tone = shade(color, g.uniform(-0.16, 0.2))
        for j in range(3):
            a = g.uniform(0, 2 * pi)
            tip = (x + 0.42 * h * cos(a), y + h, z + 0.42 * h * sin(a))
            s.line((x, y - 0.02, z), tip, 0.045 * h + 0.012, tone, finish="leaf", sides=5, top=0.004)
        if flowers and g.random() < 0.3:
            c = flowers[int(g.integers(len(flowers)))]
            s.line((x, y, z), (x + 0.03, y + h * 1.25, z), 0.012, shade(color, -0.2), finish="leaf", sides=5)
            s.ball((x + 0.03, y + h * 1.28, z), (0.085, 0.05, 0.085), c, n=9, m=6)
            s.ball((x + 0.03, y + h * 1.31, z), 0.035, "#ffd95e", n=7, m=5)


def rock(s, p, r=0.6, color="#8d8f94", *, seed=0):
    x, y, z = p
    s.blob((x, y + 0.36 * r, z), (r, 0.62 * r, 0.8 * r), color, finish="ground", seed=seed, lumps=0.22, n=11, m=8)


def cloud(s, p, r=2.0, color="#ffffff", *, seed=0):
    x, y, z = p
    for j, (dx, dy, pr) in enumerate(((0, 0, 1), (-0.95, -0.14, 0.7), (0.9, -0.1, 0.76), (0.35, 0.36, 0.66), (-1.7, -0.28, 0.42), (1.68, -0.26, 0.45))):
        s.blob((x + dx * r, y + dy * r, z + 0.2 * r * sin(j + seed)), (pr * r, pr * r * 0.66, pr * r * 0.7), color, finish="lit" if color == "#ffffff" else "paint", seed=seed + j, lumps=0.08)


# Architecture ------------------------------------------------------------------------------


def floor(s, size, color, *, kind="plank", center=(0, 0), y=0.0):
    """Finished floor whose top face is at ``y``. Kinds: plank, tile, carpet, plain."""
    w, d = size
    cx, cz = center
    finish = {"plank": "wood", "tile": "gloss", "carpet": "fabric"}.get(kind, "paint")
    s.box((cx, y - 0.1, cz), (w, 0.2, d), color, finish=finish)
    if kind == "plank":
        g = rng(int(w * 7 + d))
        for x in np.arange(-w / 2 + 0.6, w / 2 - 0.05, 0.6):
            s.box((cx + x, y + 0.001, cz), (0.022, 0.004, d - 0.02), shade(color, -0.3))
            for z in g.uniform(-d / 2, d / 2, 2):
                s.box((cx + x - 0.3, y + 0.001, cz + z), (0.58, 0.004, 0.02), shade(color, -0.26))
    elif kind == "tile":
        step = 1.0
        for x in np.arange(-w / 2 + step, w / 2 - 0.05, step):
            s.box((cx + x, y + 0.001, cz), (0.026, 0.004, d - 0.02), shade(color, -0.2))
        for z in np.arange(-d / 2 + step, d / 2 - 0.05, step):
            s.box((cx, y + 0.001, cz + z), (w - 0.02, 0.004, 0.026), shade(color, -0.2))


def wall(s, a, b, height, color, *, thick=0.24, openings=(), trim="#f4efe6", base=True, y=0.0, crown=True, finish="paint"):
    """Wall from local (x, z) ``a`` to ``b`` with cut-outs.

    ``openings`` holds ``(offset, width, sill, top)`` measured along the wall from ``a``.
    A door is an opening with ``sill=0``. Both faces are finished. Returns ``(at, R)``:
    ``at(offset, height, out)`` gives local coordinates with ``out`` toward the room,
    and ``R`` turns a box so its X runs along the wall.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = float(np.linalg.norm(b - a))
    along = (b - a) / length
    inward = np.array([-along[1], along[0]])
    turn = np.arctan2(along[0], along[1]) - pi / 2  # local +X of the piece runs along the wall
    from ..core import rot as _rot

    R = _rot(turn)

    def at(u, v, out=0.0):
        q = a + along * u + inward * out
        return (q[0], y + v, q[1])

    def piece(u0, u1, v0, v1, c=color, t=thick, out=0.0, fin=finish):
        if u1 - u0 < 1e-6 or v1 - v0 < 1e-6:
            return
        s.box(at((u0 + u1) / 2, (v0 + v1) / 2, out), (u1 - u0, v1 - v0, t), c, R, finish=fin)

    cuts = sorted(openings)
    cursor = 0.0
    for u, w, sill, top in cuts:
        piece(cursor, u, 0, height)
        piece(u, u + w, 0, sill)
        piece(u, u + w, top, height)
        cursor = u + w
    piece(cursor, length, 0, height)
    if base:
        cursor = 0.0
        for u, w, sill, top in cuts:
            if sill <= 0.01:
                piece(cursor, u, 0, 0.3, trim, 0.1, thick / 2 + 0.03)
                cursor = u + w
        piece(cursor, length, 0, 0.3, trim, 0.1, thick / 2 + 0.03)
    if crown:
        piece(0, length, height - 0.16, height + 0.06, trim, thick + 0.12)
    return at, R


def window(s, at, R, u, w, sill, top, *, frame="#f4efe6", pane="#bfe6ff", lit=False, thick=0.24, curtains=None, bars=(1, 1), view=False):
    """Fill an opening with a frame, muntins, sill and glass (or a lit pane)."""
    h = top - sill
    mid = (u + w / 2, sill + h / 2)
    for du in (-w / 2, w / 2):
        s.box(at(mid[0] + du, mid[1]), (0.14, h + 0.14, thick + 0.1), frame, R)
    for dv in (-h / 2, h / 2):
        s.box(at(mid[0], mid[1] + dv), (w + 0.14, 0.14, thick + 0.1), frame, R)
    for i in range(1, bars[0] + 1):
        s.box(at(u + w * i / (bars[0] + 1), mid[1]), (0.07, h, 0.09), frame, R)
    for i in range(1, bars[1] + 1):
        s.box(at(mid[0], sill + h * i / (bars[1] + 1)), (w, 0.07, 0.09), frame, R)
    s.box(at(mid[0], sill - 0.06, 0.16), (w + 0.4, 0.1, 0.5), frame, R)
    if view:
        # A lit card and hedge tops beyond the wall give the opening daylight and parallax.
        s.box(at(mid[0], mid[1] + 0.3, -1.3), (w + 2.2, h + 2.2, 0.05), pane, R, finish="lit")
        s.box(at(mid[0], sill - 0.5, -1.26), (w + 2.2, 1.4, 0.05), blend(pane, "#4f9a45", 0.55), R, finish="lit")
        for i in range(3):
            s.blob(at(u + w * (0.12 + 0.38 * i), sill - 0.1 + 0.25 * (i % 2), -0.8), (0.95, 0.75, 0.4), blend(pane, "#3f8c4a", 0.8), seed=i, finish="lit")
    else:
        s.box(at(mid[0], mid[1]), (w, h, 0.03), pane, R, finish="lit" if lit else "glass")
    if curtains:
        for d in (-1, 1):
            for j in range(4):
                s.box(
                    at(mid[0] + d * (w / 2 + 0.26 - 0.2 * j), mid[1] - 0.12, 0.2 + 0.035 * (j % 2)),
                    (0.22, h + 0.7, 0.09),
                    shade(curtains, 0.1 * (j % 2)),
                    R,
                    finish="fabric",
                )
        s.line(at(u - 0.75, top + 0.36, 0.22), at(u + w + 0.75, top + 0.36, 0.22), 0.035, "#6b4a35", finish="metal")


def door(s, at, R, u, w, top, *, color="#8a5a3c", frame="#f4efe6", swing=0.0, thick=0.24, knob="#e0b152"):
    """Paneled door in an opening that starts at the floor. ``swing`` opens it (radians)."""
    for du in (-0.07, w + 0.07):
        s.box(at(u + du, top / 2), (0.14, top, thick + 0.1), frame, R)
    s.box(at(u + w / 2, top + 0.07), (w + 0.28, 0.14, thick + 0.1), frame, R)
    from ..core import rot as _rot

    L = R @ _rot(-swing)
    hinge = np.array(at(u, 0.0, 0.0))
    ex = L @ np.array([1.0, 0, 0])
    ez = L @ np.array([0, 0, 1.0])

    def on(du, v, out=0.0):
        return hinge + ex * du + ez * out + np.array([0, v, 0])

    s.box(on(w / 2, top / 2), (w - 0.04, top - 0.04, 0.12), color, L, finish="wood")
    for v0, v1 in ((0.35, top * 0.42), (top * 0.5, top - 0.35)):
        for side in (-1, 1):
            s.box(on(w / 2, (v0 + v1) / 2, 0.065 * side), (w - 0.5, v1 - v0, 0.03), shade(color, -0.14), L, finish="wood")
    for side in (-1, 1):
        s.ball(on(w - 0.22, top * 0.46, 0.13 * side), 0.075, knob, finish="metal", n=11, m=7)


def rug(s, center, size, color, *, border="#f3e9d6", y=0.0, round_=False):
    x, z = center
    if round_:
        s.turned((x, y, z), [0.001, size[0] / 2, size[0] / 2, 0.001], [0, 0, 0.035, 0.035], border, finish="fabric", sides=40, depth=size[1] / size[0])
        s.turned((x, y + 0.004, z), [0.001, size[0] / 2 - 0.22, size[0] / 2 - 0.22, 0.001], [0, 0, 0.035, 0.036], color, finish="fabric", sides=40, depth=size[1] / size[0])
        return
    s.box((x, y + 0.02, z), (size[0], 0.04, size[1]), border, finish="fabric")
    s.box((x, y + 0.025, z), (size[0] - 0.4, 0.04, size[1] - 0.4), color, finish="fabric")
    s.box((x, y + 0.03, z), (size[0] - 1.0, 0.04, size[1] - 1.0), shade(color, 0.16), finish="fabric")


def picture(s, at, R, u, v, w, h, color, *, frame="#6f4a32", seed=0):
    """Framed print on a wall: sky, hill and sun blocks in the given palette."""
    s.box(at(u, v, 0.16), (w + 0.18, h + 0.18, 0.08), frame, R, finish="wood")
    s.box(at(u, v, 0.19), (w, h, 0.04), shade(color, 0.55), R)
    s.box(at(u, v - h * 0.27, 0.2), (w, h * 0.46, 0.04), color, R)
    s.box(at(u + w * 0.18 * cos(seed), v + h * 0.17, 0.2), (h * 0.24, h * 0.24, 0.045), blend(color, "#ffd166", 0.75), R)


def shelf(s, at, R, u, v, w, *, color="#8a5a3c", books=True, seed=0):
    """Wall shelf with a row of books and a small plant."""
    s.box(at(u, v, 0.32), (w, 0.09, 0.5), color, R, finish="wood")
    for du in (-w / 2 + 0.2, w / 2 - 0.2):
        s.box(at(u + du, v - 0.16, 0.2), (0.07, 0.3, 0.26), shade(color, -0.2), R, finish="wood")
    if books:
        g = rng(40 + seed)
        x = -w / 2 + 0.2
        tones = ("#d9534f", "#3f7cac", "#f0ad4e", "#5aa469", "#8e6bbf", "#f4efe6", "#2f4858")
        while x < w / 2 - 0.9:
            bw, bh = g.uniform(0.09, 0.17), g.uniform(0.42, 0.62)
            s.box(at(u + x + bw / 2, v + 0.045 + bh / 2, 0.3), (bw, bh, 0.36), tones[int(g.integers(len(tones)))], R)
            x += bw + 0.012
        plant(s, at(u + w / 2 - 0.42, v + 0.045, 0.32), 0.42, seed=seed)


def plant(s, p, h=1.6, *, pot="#d9825b", color="#3f9a5f", seed=0):
    """Potted plant with arching leaves."""
    x, y, z = p
    pr = 0.2 * h
    s.turned((x, y, z), [0.001, pr * 0.72, pr, pr * 1.06, pr * 0.9, 0.001], [0, 0, 0.3 * h, 0.31 * h, 0.33 * h, 0.33 * h], pot, finish="gloss", sides=18)
    g = rng(500 + seed)
    for j in range(9):
        a = j * 2.399 + seed
        reach = g.uniform(0.3, 0.52) * h
        rise = g.uniform(0.5, 0.95) * h
        mid = (x + 0.5 * reach * cos(a), y + 0.33 * h + rise * 0.8, z + 0.5 * reach * sin(a))
        tip = (x + reach * cos(a), y + 0.33 * h + rise * 0.72, z + reach * sin(a))
        s.line((x, y + 0.3 * h, z), mid, 0.016 * h, shade(color, -0.15), finish="leaf", sides=5)
        s.ball(
            tuple(0.5 * (np.array(mid) + tip)),
            (0.19 * h, 0.035 * h, 0.085 * h),
            shade(color, g.uniform(-0.1, 0.16)),
            finish="leaf",
            rotation=_yaw(-a) @ _roll(-0.25),
            n=9,
            m=7,
        )


def _yaw(a):
    from ..core import rot as _rot

    return _rot(a)


def _roll(a):
    from ..core import roll as _r

    return _r(a)


def lamp(s, p, h=4.2, *, color="#ffe2a8", stand="#3b3f4a", lit=True):
    """Floor lamp with a drum shade. Returns the bulb position."""
    x, y, z = p
    s.drum((x, y, z), 0.42, 0.07, stand, finish="metal")
    s.line((x, y, z), (x, y + h * 0.84, z), 0.045, stand, finish="metal")
    s.turned((x, y + h * 0.78, z), [0.001, 0.5, 0.36, 0.001], [0, 0, h * 0.22, h * 0.22], color, finish="lit" if lit else "fabric", sides=24)
    return s.point((x, y + h * 0.86, z))


def pendant(s, p, drop=1.4, *, color="#ffe2a8", shade_color="#2f4858", r=0.5):
    """Ceiling pendant hanging from ``p``."""
    x, y, z = p
    s.line((x, y, z), (x, y - drop, z), 0.018, "#222831")
    s.turned((x, y - drop - 0.42, z), [r, r * 0.92, 0.12, 0.05], [0, 0.06, 0.38, 0.44], shade_color, finish="metal", sides=24)
    s.ball((x, y - drop - 0.36, z), (r * 0.6, 0.1, r * 0.6), color, finish="lit")


def street_lamp(s, p, h=6.4, *, color="#2c3440", light="#ffe9b0", arm=1.0, yaw=0.0):
    x, y, z = p
    s.turned((x, y, z), [0.001, 0.26, 0.2, 0.1, 0.085], [0, 0, 0.5, 0.75, h], color, finish="metal", sides=12)
    tip = (x + arm * cos(yaw), y + h + 0.1, z - arm * sin(yaw))
    s.line((x, y + h - 0.05, z), tip, 0.06, color, finish="metal")
    s.ball((tip[0], tip[1] - 0.12, tip[2]), (0.36, 0.14, 0.36), color, finish="metal")
    s.ball((tip[0], tip[1] - 0.22, tip[2]), (0.27, 0.12, 0.27), light, finish="lit")
    s.mesh.ball(s.point((tip[0], tip[1] - 0.3, tip[2])), 0.1 * s.scale, 90, paint(light)[1], s.axes)
    return s.point((tip[0], tip[1] - 0.3, tip[2]))


def bench(s, p, w=3.4, *, color="#9a6a45", metal="#2c3440", yaw=0.0):
    """Slatted park bench. The seat is 1.05 above ``p`` and faces local +Z at yaw 0."""
    R = _yaw(yaw)
    o = np.asarray(p, float)

    def at(x, y, z):
        return o + R @ np.array([x, y, z])

    for j in range(4):
        s.box(at(0, 1.02, -0.36 + 0.24 * j), (w, 0.08, 0.2), color, R, finish="wood")
    for j in range(3):
        s.box(at(0, 1.42 + 0.3 * j, -0.52 - 0.06 * j), (w, 0.2, 0.07), color, R @ tilt(-0.2), finish="wood")
    for d in (-1, 1):
        x = d * (w / 2 - 0.3)
        s.box(at(x, 0.5, 0.3), (0.1, 1.0, 0.1), metal, R, finish="metal")
        s.box(at(x, 1.05, -0.56), (0.1, 2.1, 0.1), metal, R @ tilt(-0.2), finish="metal")
        s.box(at(x, 0.96, -0.08), (0.1, 0.08, 0.95), metal, R, finish="metal")
        s.box(at(x, 1.52, -0.02), (0.12, 0.08, 0.86), metal, R, finish="metal")
        s.box(at(x, 1.24, 0.38), (0.1, 0.5, 0.08), metal, R, finish="metal")
    return {"seat": s.point(at(0, 1.06, -0.05))}


def fence(s, a, b, *, h=1.5, color="#f4efe6", gap=0.42, y=0.0):
    """Picket fence between two local (x, z) points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = float(np.linalg.norm(b - a))
    along = (b - a) / length
    R = _yaw(np.arctan2(along[0], along[1]) - pi / 2)
    n = max(2, int(length / gap))
    for i in range(n + 1):
        q = a + along * length * i / n
        post = i % 6 == 0
        s.box((q[0], y + (h + 0.25 if post else h) / 2, q[1]), (0.16 if post else 0.2, h + 0.25 if post else h, 0.16 if post else 0.06), color, R, finish="wood")
    mid = (a + b) / 2
    for v in (0.35 * h, 0.8 * h):
        s.box((mid[0], y + v, mid[1]), (length, 0.11, 0.07), shade(color, -0.08), R, finish="wood")


def building(s, p, size, color, *, floors=None, seed=0, roof="#3a4250", lit=0.35, shop=None, trim="#f4efe6", glass="#9fc6e0", warm="#ffd98a"):
    """City block with windows on all four faces, a cornice, parapet and roof clutter.

    ``shop`` paints a storefront with an awning on the +Z face in that color.
    ``lit`` is the share of windows that glow, so the same block reads by night.
    """
    x, y, z = p
    w, h, d = size
    g = rng(900 + seed)
    floors = floors or max(1, int(round(h / 3.6)))
    fh = h / floors
    s.box((x, y + h / 2, z), (w, h, d), color)
    s.box((x, y + 0.25, z), (w + 0.12, 0.5, d + 0.12), shade(color, -0.3))
    s.box((x, y + h + 0.12, z), (w + 0.34, 0.26, d + 0.34), trim)
    s.box((x, y + h + 0.5, z), (w + 0.1, 0.56, d + 0.1), shade(color, -0.12))
    s.box((x, y + h + 0.76, z), (w - 0.3, 0.1, d - 0.3), roof)
    for j in range(1, floors):
        s.box((x, y + j * fh, z), (w + 0.1, 0.12, d + 0.1), shade(color, 0.16))
    # windows per face
    for face in range(4):
        span = w if face % 2 == 0 else d
        depth = d if face % 2 == 0 else w
        R = _yaw(face * pi / 2)
        cols = max(1, int(span / 2.1))
        for j in range(floors):
            if face == 0 and j == 0 and shop:
                continue
            for i in range(cols):
                u = (i + 0.5) / cols * span - span / 2
                c = np.array([x, y, z]) + R @ np.array([u, j * fh + fh * 0.56, depth / 2 + 0.02])
                ww, wh = min(1.15, span / cols * 0.56), fh * 0.5
                s.box(c, (ww + 0.18, wh + 0.18, 0.1), trim, R)
                on = g.random() < lit
                s.box(c + R @ np.array([0, 0, 0.04]), (ww, wh, 0.06), warm if on else glass, R, finish="lit" if on else "gloss")
                s.box(c + R @ np.array([0, 0, 0.06]), (0.06, wh, 0.05), trim, R)
                s.box(c + R @ np.array([0, -wh / 2 - 0.1, 0.1]), (ww + 0.34, 0.09, 0.26), trim, R)
    front = z + d / 2
    if shop:
        s.box((x, y + fh * 0.5, front + 0.03), (w - 0.5, fh * 0.78, 0.1), "#2b3440")
        s.box((x - w * 0.14, y + fh * 0.5, front + 0.07), (w * 0.5, fh * 0.6, 0.06), "#e9c98f" if lit > 0.5 else "#cfeaf5", finish="lit" if lit > 0.5 else "gloss")
        s.box((x + w * 0.3, y + fh * 0.42, front + 0.07), (w * 0.2, fh * 0.76, 0.08), shade(shop, -0.3), finish="wood")
        s.box((x, y + fh * 0.98, front + 0.2), (w - 0.2, 0.5, 0.26), shop)
        for i in range(8):
            u = (i + 0.5) / 8 * (w - 0.2) - (w - 0.2) / 2
            s.box((x + u, y + fh * 0.84, front + 0.62), ((w - 0.2) / 8, 0.09, 1.0), shop if i % 2 else trim, tilt(0.32), finish="fabric")
    else:
        s.box((x, y + 1.1 * 2, front + 0.03), (1.9, 4.4, 0.12), trim)
        s.box((x, y + 2.1, front + 0.07), (1.5, 4.0, 0.1), shade(color, -0.45), finish="wood")
        s.box((x, y + 0.15, front + 0.5), (2.4, 0.3, 0.9), shade(color, -0.3))
    # roof clutter
    s.box((x + w * 0.22, y + h + 1.25, z - d * 0.15), (1.3, 1.0, 1.3), shade(roof, 0.25), finish="metal")
    s.drum((x - w * 0.24, y + h + 0.78, z + d * 0.1), 0.55, 1.3, shade(roof, 0.12), finish="metal", sides=14)
    s.drum((x - w * 0.24, y + h + 2.08, z + d * 0.1), 0.62, 0.34, shade(roof, -0.1), top=0.05, finish="metal", sides=14)


def beams(s, w, d, h, color="#7a5236", *, count=2, front=None):
    """Exposed ceiling beams across an open-topped room. Lights hang from them."""
    front = d / 2 if front is None else front
    for i in range(count):
        z = -d / 2 + (front + d / 2) * (i + 0.6) / (count + 0.2)
        s.box((0, h + 0.28, z), (w + 0.3, 0.44, 0.36), color, finish="wood")
    return h + 0.06
