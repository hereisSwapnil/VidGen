"""Ready-to-use staging example. Supply an episode clock with at least 3 seconds."""

from math import sin

import numpy as np

from engine.camera import Shot
from engine.characters.presets import santa
from engine.core import V, ease
from engine.environments import pine, terrain
from engine.scene import Scene
from engine.vehicles import santa_sleigh


def build(clock):
    end = clock.length
    cut = round(0.5 * end * 30) / 30

    def world(m):
        axis = np.linspace(-50, 50, 32)
        terrain(m, axis, axis, lambda x, z: 0)
        for j in range(12):
            pine(m, V(8 + 2 * sin(j), 0, j * 3 - 14), 5 + sin(j * 6), phase=j)
            pine(m, V(j * 3 - 14, 0, -9), 6 + sin(j * 4), phase=j)

    def animate(m, t):
        flying = m.shot == "flight"
        u = (t - cut) / (end - cut)
        origin = V(0, 3 + 0.15 * sin(5 * t), 6 * u) if flying else V(0, 0, 0)
        santa_sleigh(m, t, origin, flying=flying, turn=-0.58 + 0.35 * ease(0, cut, t), nose="#d5212e")
        m.air.snow(m.eye, t, count=280, span=15)

    shots = [
        Shot(
            "ready",
            0,
            [
                (0, (-2.56, 3.63, 4.22), (0, 2.33, 0.27), 44),
                (cut, (-3.48, 3.75, 4.1), (0, 2.26, 0.29), 46),
            ],
        ),
        Shot(
            "flight",
            cut,
            [
                (cut, (-9.2, 7.6, 7.4), (0, 4.58, 1.75), 70),
                (end, (-9.2, 7.6, 13.4), (0, 4.58, 7.75), 70),
            ],
        ),
    ]
    return Scene(end, shots, world, animate, cast=(santa,))
