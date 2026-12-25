"""Replace this rehearsal with the episode's original acting and camera design."""

import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.core import V
from engine.characters import pose, CharacterSpec
from engine.animation import gesture, turn
from engine.environments import terrain, pine


def build(clock):
    lead = CharacterSpec("Lead", "curl", body="#147d80", clothes="#ffbb42")
    end = clock.length

    def world(m):
        axis = np.linspace(-30, 30, 32)
        terrain(m, axis, axis, lambda x, z: 0)
        for x in (-4, 3, 5):
            pine(m, V(x, 0, -4), 6)

    def act(m, t):
        u = gesture(t, 0.1 * end, 0.8 * end)
        pose(
            m,
            t,
            lead,
            V(0, 0, 0),
            turn=turn(t, 0, end, -0.4, 0.5),
            hands=[None, V(0.55, 1.4 + u, 0.23)],
            expression="smile" if u > 0.5 else "neutral",
        )

    camera = Shot(
        "rehearsal",
        0,
        [(0, (-1, 2, 6), (0, 1.85, 0), 51), (end, (1, 2, 5), (0, 2, 0), 49)],
        light="dawn",
    )
    return Scene(end, [camera], world, act, cast=(lead,))
