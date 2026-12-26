"""Shared colored materials and swept curves for procedural assets."""

from functools import lru_cache

import numpy as np
from PIL import ImageColor
from scipy.interpolate import CubicSpline

from .core import PAINTED, THIN, align, lathe, normals, rot, triangles, unit


@lru_cache(maxsize=256)
def paint(color):
    """Pack RGB into the mesh's float32 seed. All 24-bit integers are exact."""
    r, g, b = ImageColor.getrgb(color)
    return 18, (r << 16) | (g << 8) | b


def tube(m, points, radius, material, axis, *, samples=24, sides=9):
    """Sweep a round section along a spline. Axis is transverse to its tangents."""
    line = CubicSpline(np.arange(len(points)), points)
    u = np.linspace(0, len(points) - 1, samples)
    tangent = unit(line(u, 1))
    across = unit(np.cross(tangent, axis))
    normal = np.cross(across, tangent)
    angles = np.linspace(0, 2 * np.pi, sides)[None, :, None]
    rings = normal[:, None] * np.sin(angles) + across[:, None] * np.cos(angles)
    radii = np.interp(u, np.arange(len(points)), np.broadcast_to(radius, len(points)))
    m.add(line(u)[:, None] + rings * radii[:, None, None], *material, n=rings,
          thin=float(np.max(radii)) < THIN)


# "glass" is the stippled see-through shell and "glow" is unlit emissive paint.
FINISH = {"paint": 18, "wood": 91, "fabric": 92, "metal": 93, "gloss": 94,
          "glass": 19, "glow": 90}


@lru_cache(maxsize=1024)
def _fillet(size, radius, segments):
    """Cuboid with true rounded edges: six face grids projected onto the fillet."""
    half = np.asarray(size, float) * 0.5
    radius = min(radius, half.min())
    inner = half - radius
    arc = radius * np.tan(np.linspace(0, np.pi / 4, segments + 1))
    eye = np.eye(3)
    faces = []
    for axis in range(3):
        for sign in (-1, 1):
            a, b = (axis + 1) % 3, (axis + 2) % 3

            def samples(i):
                return np.concatenate((-(inner[i] + arc[::-1]), inner[i] + arc))

            u, v = np.meshgrid(samples(a), samples(b), indexing="ij")
            if sign < 0:
                u, v = u[::-1], v
            grid = (
                u[..., None] * eye[a]
                + v[..., None] * eye[b]
                + sign * half[axis] * eye[axis]
            )
            faces.append(grid.reshape(-1, 3))
    shell = np.concatenate(faces)
    core = np.clip(shell, -inner, inner)
    normal = unit(shell - core)
    side = 2 * segments + 2
    indices = np.concatenate(
        [triangles(side, side) + side * side * i for i in range(6)]
    )
    return core + normal * radius, normal, indices


def _profile(radii, heights):
    """Double every interior ring so a turned profile keeps crisp shoulders."""
    r, h = [radii[0]], [heights[0]]
    for i in range(1, len(radii) - 1):
        r += [radii[i]] * 2
        h += [heights[i]] * 2
    return r + [radii[-1]], h + [heights[-1]]


class Frame:
    """Uniform local coordinates for compound models and their contact points."""

    def __init__(self, m, o, yaw, scale):
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("Expected positive finite scale")
        self.mesh, self.origin, self.axes, self.scale = m, o, rot(yaw), scale
        self.yaw = yaw

    def point(self, xyz):
        return self.origin + self.axes @ np.asarray(xyz) * self.scale

    def box(self, center, size, color, rotation=None, *, finish="paint"):
        axes = self.axes if rotation is None else self.axes @ rotation
        self.mesh.box(
            self.point(center),
            size,
            FINISH[finish],
            paint(color)[1],
            axes,
            scale=self.scale,
        )

    def ball(self, center, size, color, rotation=None, *, finish="paint"):
        self.mesh.ball(
            self.point(center),
            np.asarray(size) * self.scale,
            FINISH[finish],
            paint(color)[1],
            self.axes if rotation is None else self.axes @ rotation,
            n=25,
            m=17,
        )

    def rbox(
        self, center, size, color, rotation=None, *, radius=0.08, finish="paint",
        segments=4,
    ):
        """Box with a chosen edge radius. A radius of half the smallest side gives a pill."""
        axes = self.axes if rotation is None else self.axes @ rotation
        local, normal, indices = _fillet(
            tuple(float(x) for x in size), float(radius), segments
        )
        m = self.mesh
        a = np.empty((len(local), 11), "f4")
        a[:, :3] = (local * self.scale) @ axes.T + self.point(center)
        a[:, 3:6] = normal @ axes.T
        a[:, 6:9] = local
        seed = paint(color)[1]
        if FINISH[finish] in PAINTED and min(size) * self.scale < 2 * THIN:
            seed = -seed  # hairline plate: no ink hull
        a[:, 9:] = (FINISH[finish], seed)
        m.v.append(a)
        m.i.append(indices + m.count)
        m.count += len(local)

    def turned(
        self, base, radii, heights, color, rotation=None, *, depth=1, n=32,
        finish="paint", crisp=False,
    ):
        """Lathe a profile about local +Y, or about the Y axis of `rotation`.

        Start and end the radii near zero to close the ends. `crisp` keeps
        hard shoulders between segments instead of blending them.
        """
        if crisp:
            radii, heights = _profile(list(radii), list(heights))
        q = lathe(radii, heights, n)
        q[:, :, 2] *= depth
        axes = self.axes if rotation is None else self.axes @ rotation
        self.mesh.add(
            (q * self.scale) @ axes.T + self.point(base),
            FINISH[finish],
            paint(color)[1],
            uv=q,
        )

    def drum(
        self, center, r, length, color, *, axis=(1, 0, 0), bevel=0.12,
        finish="paint", n=32,
    ):
        """Closed cylinder centered on a point, with softened rims, along any local axis."""
        b = min(bevel * r, 0.5 * length)
        h = 0.5 * length
        self.turned(
            center,
            [0.001, r - b, r, r, r - b, 0.001],
            [-h, -h, -h + b, h - b, h, h],
            color,
            align(np.asarray(axis, float)),
            n=n,
            finish=finish,
        )

    def capsule(self, a, b, r, color, *, r2=None, finish="paint", n=14):
        """Limb or handle with round ends. `r2` tapers the far end."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        r2 = r if r2 is None else r2
        length = np.linalg.norm(b - a)
        if length < 1e-9:
            return self.ball(a, r, color, finish=finish)
        u = np.linspace(0, np.pi / 2, 5)
        radii = np.concatenate((r * np.sin(u), r2 * np.cos(u)))
        heights = np.concatenate((-r * np.cos(u), length + r2 * np.sin(u)))
        radii[[0, -1]] = 0.001 * max(r, r2)
        self.turned(a, radii, heights, color, align(b - a), n=n, finish=finish)

    def tube(self, points, r, color, *, axis=(0, 0, 1), samples=24, sides=10,
             finish="paint"):
        """Smooth swept rod through local points. `r` may vary per point."""
        world = [self.point(p) for p in points]
        tube(
            self.mesh,
            world,
            np.asarray(r, float) * self.scale,
            (FINISH[finish], paint(color)[1]),
            self.axes @ np.asarray(axis, float),
            samples=samples,
            sides=sides,
        )

    def torus(self, center, radius, thickness, color, *, axis=(0, 0, 1),
              fraction=1, start=0, finish="paint", flat=1, segments=40):
        """Ring about any local axis. `flat` squashes the section along the axis."""
        a = (
            2 * np.pi * (start + fraction * np.linspace(0, 1, segments + 1))
        )[:, None, None]
        b = np.linspace(0, 2 * np.pi, 13)[None, :, None]
        radial = np.concatenate((np.sin(a), np.zeros_like(a), np.cos(a)), axis=2)
        out = np.array([0, 1.0, 0])
        local = radius * radial + thickness * (radial * np.cos(b) + out * flat * np.sin(b))
        normal = unit(radial * np.cos(b) * flat + out * np.sin(b))
        axes = self.axes @ align(np.asarray(axis, float))
        self.mesh.add(
            self.point(center) + (local @ axes.T) * self.scale,
            FINISH[finish],
            paint(color)[1],
            n=normal @ axes.T,
            uv=local,
            thin=thickness * self.scale < THIN,
        )

    def surface(self, grid, color, *, finish="paint", closed=False, flip=False,
                two_sided=False):
        """Add a rows×columns×3 grid of local points, such as a hull, sail or leaf."""
        grid = np.asarray(grid, float)
        if flip:
            grid = grid[::-1]
        world = (grid * self.scale) @ self.axes.T + self.origin
        material = FINISH[finish], paint(color)[1]
        raw = np.cross(*np.gradient(world, axis=(1, 0))) if not closed else None
        normal = normals(world, closed)
        # Collapsed rows, such as the head of a sail, borrow the average facing.
        weak = np.linalg.norm(normal if raw is None else raw, axis=2) < 1e-9
        if weak.any():
            normal[weak] = unit(normal[~weak].mean(0)) if (~weak).any() else [0, 1, 0]
        self.mesh.add(world, *material, n=normal, uv=grid, closed=closed)
        if two_sided:
            # A second skin just behind the first lights the reverse correctly.
            back = (world - normal * 0.03 * self.scale)[::-1]
            self.mesh.add(back, *material, n=-normal[::-1], uv=grid[::-1], closed=closed)

    def slab(self, corners, thickness, color, *, finish="paint"):
        """Flat plate through four coplanar local corners given in outline order."""
        q = np.asarray(corners, float)
        up = unit(np.cross(q[1] - q[0], q[3] - q[0]))
        top, bottom = q + up * thickness / 2, q - up * thickness / 2
        material = FINISH[finish], paint(color)[1]
        faces = [(top[[0, 1, 3, 2]], up), (bottom[[0, 1, 3, 2]], -up)]
        for i in range(4):
            j = (i + 1) % 4
            edge = np.array([top[i], top[j], bottom[i], bottom[j]])
            faces.append((edge, unit(np.cross(q[j] - q[i], up))))
        for points, normal in faces:
            world = (points * self.scale) @ self.axes.T + self.origin
            n = np.broadcast_to(normal @ self.axes.T, (2, 2, 3))
            self.mesh.add(world.reshape(2, 2, 3), *material, n=n,
                          uv=points.reshape(2, 2, 3))

    def cone(self, base, r, h, color, *, finish="paint", n=32):
        self.turned(base, [0.001, r, 0.001], [0, 0, h], color, n=n, finish=finish,
                    crisp=True)

    def anchors(self, **points):
        """World-space anchors from local points, for return values."""
        return {k: self.point(v) for k, v in points.items()}

    def line(self, a, b, r, color, *, glow=False):
        delta = np.asarray(b) - a
        points = lathe([r, r], [0, np.linalg.norm(delta)], 12)
        axes = self.axes @ align(delta)
        self.mesh.add(
            (points @ axes.T) * self.scale + self.point(a),
            90 if glow else 18,
            paint(color)[1],
            thin=r * self.scale < THIN,
        )

    def ring(
        self, center, radius, thickness, color, segments=32, fraction=1, *, glow=False
    ):
        # A continuous torus sector avoids gaps and hard joins between rods.
        a = np.linspace(0, 2 * np.pi * fraction, max(segments, 48) + 1)[:, None, None]
        b = np.linspace(0, 2 * np.pi, 13)[None, :, None]
        radial = np.concatenate((np.sin(a), np.cos(a), np.zeros_like(a)), axis=2)
        normals = radial * np.cos(b) + np.array([0, 0, 1]) * np.sin(b)
        local = radius * radial + thickness * normals
        self.mesh.add(
            self.point(center) + (local @ self.axes.T) * self.scale,
            90 if glow else 18,
            paint(color)[1],
            n=normals @ self.axes.T,
            uv=local,
            thin=thickness * self.scale < THIN,
        )

    def place(self, builder, xyz, scale=1, yaw=0, **options):
        return builder(
            self.mesh,
            self.point(xyz),
            scale=self.scale * scale,
            yaw=self.yaw + yaw,
            **options,
        )

    def path(self, points, r, color, *, glow=False):
        for a, b in zip(points, points[1:]):
            if np.linalg.norm(np.subtract(b, a)) > 1e-8:
                self.line(a, b, r, color, glow=glow)

    def cylinder(self, base, r, h, color, *, top=None):
        """Closed vertical drum or tapered section."""
        top = r if top is None else top
        self.mesh.shape(
            self.point(base),
            self.scale
            * np.array([0.001, r, r, max(0.001, top), max(0.001, top), 0.001]),
            self.scale * np.array([0, 0, 0.001 * h, 0.999 * h, h, h]),
            *paint(color),
            self.axes,
            32,
        )

    def moving(self, builder, t, xyz, scale=1, yaw=0, **options):
        return builder(
            self.mesh,
            t,
            self.point(xyz),
            scale=self.scale * scale,
            yaw=self.yaw + yaw,
            **options,
        )


def hold(m, builder, hand, *args, grip="grip", yaw=0, scale=1, **options):
    """Draw a prop so that its named anchor lands on a hand position.

    ``builder`` is any prop that returns anchors, such as ``engine.props.mug``.
    For an animated prop pass its time first: ``hold(m, campfire, hand, t)``.
    Returns the builder's anchors in world space.
    """
    from .core import Mesh, V

    origin = V(0, 0, 0)
    anchors = builder(Mesh(), *args, origin, yaw=yaw, scale=scale, **options)
    if not anchors or grip not in anchors:
        raise ValueError(f"{builder.__name__} has no {grip!r} anchor")
    return builder(
        m, *args, np.asarray(hand, float) - anchors[grip], yaw=yaw, scale=scale, **options
    )
