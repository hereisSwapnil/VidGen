import unittest
from dataclasses import replace

import numpy as np
from engine.asset_geometry import Frame
from engine.characters import _palette, pose, presets
from engine.core import Mesh, V, rot


class VisualQuality(unittest.TestCase):
    def test_support_planes_and_normals(self):
        for material in ("wood", "fabric", "paint", "metal"):
            m = Mesh()
            f = Frame(m, V(1, 0, 4), 0.7, 1.8)
            f.box((0, 0.5, 0), (2, 1, 3), "#da8524", finish=material)
            v, idx = m.pack()
            local = (v[:, :3] - f.origin) @ rot(0.7) / 1.8
            np.testing.assert_allclose(local.min(0), [-1, 0, -1.5], atol=1e-6)
            np.testing.assert_allclose(local.max(0), [1, 1, 1.5], atol=1e-6)
            np.testing.assert_allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=1e-6)
            self.assertGreater(len(v), 24)
            self.assertLess(idx.max(), len(v))

    def test_continuous_ring(self):
        m = Mesh()
        Frame(m, V(0, 0, 0), 0.71, 0.61).ring((0, 1, 0), 0.9, 0.05, "navy")
        self.assertEqual(len(m.v), 1)
        rows = m.v[0].reshape(-1, 13, 11)
        np.testing.assert_allclose(rows[0], rows[-1], atol=1e-6)
        self.assertTrue(np.isfinite(rows).all())

    def test_costume_preserves_expression_and_cast(self):
        for spec in (presets.parent, presets.child, presets.cybersecurity_engineer):
            m = Mesh()
            m.eye = V(0, 2, 7)
            for mood in presets._EXPRESSIONS:
                pose(m, 0.2, spec, V(0, 0, 0), expression=mood)
            palette = _palette(m, [spec])
            for index in range(len(presets._EXPRESSIONS)):
                _, code, actor = palette[index, 0]
                self.assertEqual(
                    divmod(int(code), 8),
                    (presets._WARDROBES.index(spec.wardrobe), index),
                )
                self.assertEqual(actor, 1)
            with self.assertRaises(ValueError):
                replace(spec, wardrobe="missing")
