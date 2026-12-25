import unittest
from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from engine.animation import walk
from engine.asset_geometry import paint
from engine.characters import pose, reindeer
from engine.characters.presets import santa
from engine.core import Mesh, V, rot
from engine.props import gift, gift_sack
from engine.vehicles import santa_sleigh, sleigh
from examples.santa.scene import build


def mesh():
    m = Mesh()
    m.eye = V(-4, 3, 6)
    return m


class SantaAssets(unittest.TestCase):
    def test_standalone(self):
        m = mesh()
        custom = replace(santa, name="Guide", body="#175689", hat="#165234")
        pose(m, 0, custom, V(0, 0, 0), expression="blink")
        self.assertEqual(m.materials, [(custom, "blink")])
        self.assertEqual(len(m.contacts), 2)
        walk(m, 0.4, santa, V(3, 0, 0), wave=0.7)
        gift(m, V(0, 0, 2), color="#123456")
        gift_sack(m, V(1, 0, 2), color="#fedcba")
        data, indices = m.pack()
        self.assertTrue(np.isfinite(data).all())
        self.assertLess(indices.max(), len(data))
        colors = set(data[data[:, 9] == 18, 10])
        self.assertTrue({0x123456, 0xFEDCBA, 0x165234} <= colors)
        self.assertEqual(paint("white"), (18, 0xFFFFFF))

    def test_ground_and_flight(self):
        before, after = mesh(), mesh()
        for m, t in [(before, 0), (after, 0.47)]:
            reindeer(m, t, V(2, 0, 1), scale=0.78, yaw=0.32)
        self.assertEqual(len(before.contacts), 4)
        for a, b in zip(before.contacts, after.contacts):
            np.testing.assert_allclose(a[3:], b[3:])
            self.assertAlmostEqual(a[3][1], 0)
        airborne = mesh()
        santa_sleigh(airborne, 0.5, V(0, 4, 0), flying=True)
        self.assertFalse(airborne.contacts)

    def test_teams_and_repeatability(self):
        for count in (1, 2, 3, 8, 9):
            m = mesh()
            santa_sleigh(m, 0.17, V(0, 0, 0), count=count)
            self.assertEqual(len({row[:3] for row in m.contacts}), 2 + 4 * count)
            self.assertTrue(np.isfinite(m.pack()[0]).all())
        scene = build(SimpleNamespace(length=4))

        def sample(t):
            return scene.geometry(t, V(0, 3, 4), scene.shot(round(30 * t))).pack()[0]

        first = sample(3)
        self.assertFalse(np.array_equal(first, sample(3.3)))
        np.testing.assert_array_equal(first, sample(3))

    def test_transforms_and_cargo(self):
        bare, full = mesh(), mesh()
        a = sleigh(bare, V(0, 0, 0))
        b = sleigh(full, V(0, 0, 0), loaded=True)
        self.assertLess(bare.count, full.count)
        for key in a:
            np.testing.assert_allclose(a[key], b[key])
        m, moved = mesh(), mesh()
        offset, angle = V(6, 2, -4), 0.83
        R = rot(angle)
        moved.eye = offset + R @ m.eye
        base = santa_sleigh(m, 0.23, V(0, 0, 0), count=3)
        turned = santa_sleigh(moved, 0.23, offset, yaw=angle, count=3)
        for key in base:
            np.testing.assert_allclose(np.asarray(base[key]) @ R.T + offset, turned[key])
        np.testing.assert_allclose(np.asarray(m.soles) @ R.T + offset, moved.soles)

        # Rod and sphere tessellation is world-aligned. Compare the swept reins
        # at every ring center, independently of vertex order around each ring.
        def reins(model):
            return np.array(
                [
                    v[:, :3].reshape(9, 9, 3)[:, :-1].mean(axis=1)
                    for v in model.v
                    if len(v) == 81 and v[0, 10] == paint("#562436")[1]
                ]
            )

        self.assertEqual(reins(m).shape, (4, 9, 3))
        np.testing.assert_allclose(reins(m) @ R.T + offset, reins(moved), atol=2e-6)

    def test_invalid_parameters(self):
        for count in (0, 1.5, 10):
            with self.assertRaises(ValueError):
                santa_sleigh(mesh(), 0, V(0, 0, 0), count=count)
        with self.assertRaises(ValueError):
            reindeer(mesh(), 0, V(0, 0, 0), scale=-1)
        with self.assertRaises(ValueError):
            gift(mesh(), V(0, 0, 0), size=(1, 0, 1))
