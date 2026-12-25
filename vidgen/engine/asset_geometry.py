"""Shared colored materials and swept curves for procedural assets."""

from functools import lru_cache

import numpy as np
from PIL import ImageColor
from scipy.interpolate import CubicSpline

from .core import align, lathe, rot, unit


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
    m.add(line(u)[:, None] + rings * radii[:, None, None], *material, n=rings)


FINISH = {"paint": 18, "wood": 91, "fabric": 92, "metal": 93}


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

    def ball(self, center, size, color):
        self.mesh.ball(
            self.point(center),
            np.asarray(size) * self.scale,
            *paint(color),
            self.axes,
            n=25,
            m=17,
        )

    def line(self, a, b, r, color, *, glow=False):
        delta = np.asarray(b) - a
        points = lathe([r, r], [0, np.linalg.norm(delta)], 12)
        axes = self.axes @ align(delta)
        self.mesh.add(
            (points @ axes.T) * self.scale + self.point(a),
            90 if glow else 18,
            paint(color)[1],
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
