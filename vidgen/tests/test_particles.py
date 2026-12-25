import unittest
import numpy as np
from engine.characters import pose, presets
from engine.core import Mesh, V, rot
from engine.effects import Air, breath, powder, smoke, snow
from library import catalog, PARTICLES

O = V(0, 0, 0)


def mesh():
    m = Mesh()
    m.eye = V(6, 3, -8)
    m.air = Air()
    return m


class ParticleEffects(unittest.TestCase):
    def test_snippets_match_previews(self):
        for item in catalog():
            if item["key"] not in PARTICLES:
                continue
            with self.subTest(key=item["key"]):
                scope = {}
                exec(item["code"], scope)
                a, b = mesh(), mesh()
                scope["animate"](a, 0.4)
                item["draw"](b, 0.4)
                np.testing.assert_array_equal(a.air.pack(), b.air.pack())

    def test_transform_time_and_opacity(self):
        origin = V(2, 3, -1)
        for fn in (snow, powder, smoke, breath):
            with self.subTest(fn=fn.__name__):

                def sample(t, o=O, **kw):
                    m = mesh()
                    fn(m, t, o, **kw)
                    return m.air.pack()

                a = sample(0.22)
                b = sample(0.22, origin, scale=1.6, yaw=0.76, opacity=0.45)
                np.testing.assert_allclose(
                    b[:, :3], origin + 1.6 * a[:, :3] @ rot(0.76).T, atol=2e-6
                )
                np.testing.assert_allclose(
                    b[:, 3:5], a[:, 3:5] * [1.6, 0.45], rtol=2e-7
                )
                self.assertFalse(np.array_equal(a, sample(0.67)))
                np.testing.assert_array_equal(a, sample(0.22))
                with self.assertRaises(ValueError):
                    sample(0.22, scale=0)
                with self.assertRaises(ValueError):
                    sample(0.22, opacity=1.1)

    def test_actor_attachment(self):
        for t, turn in ((0.2, -0.7), (0.76, 0.9)):
            m = mesh()
            head, axes = pose(
                m, t, presets.student, V(1, 0, 2), turn=turn, nod=0.1, scale=0.7
            )
            breath(m, t, head, head_axes=axes, scale=0.7)
            local = (m.air.pack()[:, :3] - head) @ axes / 0.7
            self.assertTrue((local[:, 2] > 0.56).all())
            mouth = local[local[:, 2].argmin()]
            np.testing.assert_allclose(mouth, [0, -0.228, 0.57], atol=0.023)

    def test_camera_snow_and_impact(self):
        m = mesh()
        snow(m, 0.5, O, follow_camera=True, span=5, count=51)
        old = Air()
        old.snow(m.eye, 0.5, span=5, count=51)
        np.testing.assert_array_equal(m.air.pack(), old.pack())
        for t in (-0.1, 1.2, 2):
            m = mesh()
            powder(m, t, O, duration=1.2)
            self.assertIsNone(m.air.pack())
        with self.assertRaises(ValueError):
            powder(m, 0, O, duration=0)
        with self.assertRaises(ValueError):
            snow(m, 0, O, span=0)
