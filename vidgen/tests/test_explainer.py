import inspect
import unittest
import numpy as np
from engine import props, effects, environments
from engine.animation import walk
from engine.characters import presets, pose
from engine.core import V, Mesh, rot
from library import inventory
from voices import CAST

O = V(0, 0, 0)


class CoreKit(unittest.TestCase):
    def test_geometry_and_motion(self):
        entries = {a["key"]: a for a in inventory()}
        for package, expected in [(props, 25), (environments, 10), (effects, 14)]:
            builders = [
                fn
                for name, fn in inspect.getmembers(package, inspect.isfunction)
                if fn.__module__.endswith(".explainer")
            ]
            self.assertGreaterEqual(len(builders), expected)
            for fn in builders:
                with self.subTest(key=fn.__name__):
                    self.assertTrue(entries[fn.__name__]["subcategory"])
                    moving = "t" in inspect.signature(fn).parameters

                    def vertices(t, o=O, yaw=0, scale=1, **options):
                        mesh = Mesh()
                        fn(
                            mesh,
                            *([t] if moving else []),
                            o,
                            yaw=yaw,
                            scale=scale,
                            **options,
                        )
                        v = mesh.pack()[0]
                        self.assertTrue(np.isfinite(v).all())
                        return v

                    a = vertices(0.27)
                    offset = V(1, 3, -2)
                    b = vertices(0.27, offset, 0.64, 1.7)
                    np.testing.assert_allclose(
                        b[:, :3], offset + 1.7 * a[:, :3] @ rot(0.64).T, atol=3e-6
                    )
                    self.assertFalse(
                        np.array_equal(a[:, 10], vertices(0.27, color="#ac231c")[:, 10])
                    )
                    if moving:
                        self.assertFalse(
                            np.array_equal(a[:, :3], vertices(0.79)[:, :3])
                        )
                        np.testing.assert_array_equal(a, vertices(0.27))

    def test_contacts_and_counts(self):
        m = Mesh()
        o = V(4, 2, 1)
        self.assertEqual(props.desk(m, o, scale=2)["top"][1], 5)
        self.assertEqual(props.chair(m, o, scale=2)["seat"][1], 4)
        self.assertAlmostEqual(environments.hospital_room(m, o)["bed"][1], 3.42)
        for t, value in [(-1, 0), (0.5, 50), (2, 100)]:
            self.assertEqual(effects.percentage_counter(m, t, O), value)
            self.assertEqual(effects.number_counter(m, t, O, end=400), value * 4)
        for t, i in [(0, 0), (1, -1)]:
            np.testing.assert_allclose(
                effects.timeline_animation(m, t, O)["cursor"][:2],
                props.timeline(m, O)["events"][i][:2],
            )
        with self.assertRaises(ValueError):
            props.desk(m, O, scale=0)

    def test_cast(self):
        roles = "explainer_narrator_male explainer_narrator_female scientist engineer doctor pilot passenger shopper store_employee office_worker student crowd_person".split()
        self.assertEqual(len({CAST[k] for k in roles}), 6)
        for role in roles:
            spec = getattr(presets, role)
            m = Mesh()
            m.eye = V(0, 3, 8)
            o = V(3, 1, 2)
            pose(m, 0.25, spec, o, scale=0.5)
            self.assertEqual(len(m.contacts), 2)
            for _, _, _, foot, toe in m.contacts:
                self.assertAlmostEqual(foot[1], 1)
                self.assertAlmostEqual(toe[1], 1)
            walk(m, 0.3, spec, o, scale=0.6)
            self.assertTrue(np.isfinite(m.pack()[0]).all())
