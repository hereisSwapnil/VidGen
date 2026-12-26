import unittest
from dataclasses import replace

import numpy as np

from engine.animation import walk
from engine.characters import EXPRESSIONS, CharacterSpec, _palette, outfit, pose, presets
from engine.characters.faces import FACES, PARAMS, ROWS, face_rows
from engine.core import Mesh, V

O = V(0, 0, 0)
REQUIRED = (
    "neutral smile surprised squint determined blink sad happy laugh angry scared worried "
    "shocked thinking smirk wink cry sleepy confused disgusted love talk"
).split()
PEOPLE = (
    "young_woman businesswoman mother teen_girl girl boy young_man father grandmother grandfather"
).split()


def mesh():
    m = Mesh()
    m.eye = V(0, 2, 7)
    return m


def row(spec, expression, **acting):
    m = mesh()
    pose(m, 0.3, spec, O, expression=expression, **acting)
    return dict(zip(PARAMS, _palette(m, [spec])[0, 9:].ravel()))


class Expressions(unittest.TestCase):
    def test_every_expression_is_distinct(self):
        self.assertEqual(EXPRESSIONS[:7], presets._EXPRESSIONS)
        self.assertTrue(set(REQUIRED) <= set(EXPRESSIONS))
        self.assertEqual(ROWS, 18)
        for spec in (presets.young_woman, presets.explainer_narrator_male, presets.dew, presets.santa):
            faces = {}
            for name in EXPRESSIONS:
                rows = face_rows(spec, name)
                self.assertEqual(rows.shape, (9, 3))
                self.assertTrue(np.isfinite(rows).all())
                faces[name] = rows.tobytes()
                self.assertEqual(replace(spec, expression=name).expression, name)
            self.assertEqual(len(set(faces.values())), len(EXPRESSIONS))
        with self.assertRaises(ValueError):
            CharacterSpec("x", expression="grumpy")
        with self.assertRaises(ValueError):
            pose(mesh(), 0, presets.dew, O, expression="grumpy")
        self.assertTrue(set(FACES["cry"]) <= set(PARAMS))

    def test_legacy_codes_and_many_materials(self):
        # Winter costumes read the nearest original mood from the first row.
        for spec in (presets.mayor, presets.cashier):
            m = mesh()
            for name in EXPRESSIONS[:18]:
                pose(m, 0.1, spec, O, expression=name)
            palette = _palette(m, [spec])
            wardrobe = presets._WARDROBES.index(spec.wardrobe)
            for index, name in enumerate(EXPRESSIONS[:18]):
                high, mood = divmod(int(palette[index, 0, 1]), 8)
                self.assertEqual(high, wardrobe)
                self.assertLess(mood, 7)
                if index < 7:
                    self.assertEqual(mood, index)
            self.assertEqual(palette.shape, (18, ROWS, 3))

    def test_acting_defaults_and_layers(self):
        spec = presets.young_woman
        plain, same = mesh(), mesh()
        pose(plain, 0.3, spec, O, expression="smile")
        pose(same, 0.3, spec, O, expression="smile", gaze=(0, 0), talk=0, blink=0, blend=("angry", 0))
        self.assertEqual(plain.materials, [(spec, "smile")])
        self.assertEqual(same.materials, plain.materials)
        np.testing.assert_array_equal(plain.pack()[0], same.pack()[0])

        rest = row(spec, "neutral")
        self.assertGreater(row(spec, "neutral", talk=1)["mouth_open"], rest["mouth_open"] + 0.08)
        self.assertLess(row(spec, "neutral", talk=0.4)["mouth_open"], row(spec, "neutral", talk=0.9)["mouth_open"])
        self.assertAlmostEqual(row(spec, "neutral", blink=1)["eye_open"], 0)
        self.assertAlmostEqual(row(spec, "neutral", blink=0.5)["eye_open"], 0.5)
        look = row(spec, "neutral", gaze=(0.6, -3))
        self.assertAlmostEqual(look["gaze_x"], 0.6, places=5)
        self.assertAlmostEqual(look["gaze_y"], -1)
        half = row(spec, "happy", blend=("angry", 0.5))
        a, b = row(spec, "happy"), row(spec, "angry")
        for key in ("brow_tilt", "mouth_curve", "lid_bottom"):
            self.assertAlmostEqual(half[key], (a[key] + b[key]) / 2, places=5)
        full = row(spec, "happy", blend=("angry", 1))
        self.assertAlmostEqual(full["brow_tilt"], b["brow_tilt"], places=5)
        with self.assertRaises(ValueError):
            pose(mesh(), 0, spec, O, blend=("grumpy", 0.5))
        with self.assertRaises(ValueError):
            pose(mesh(), 0, spec, O, talk=float("nan"))

        # Acting reaches the face through walk, outfit and scaled poses too.
        m = mesh()
        walk(m, 0.4, spec, O, talk=0.5, gaze=(1, 0))
        pose(m, 0.4, spec, V(2, 0, 0), scale=0.5, blink=1)
        outfit(m, V(4, 1, 0), np.eye(3), V(4, 2.5, 0), np.eye(3), spec, "sad", talk=0.3)
        self.assertEqual(len(m.materials), 3)
        self.assertTrue(all(len(key) == 3 for key in m.materials))
        self.assertTrue(np.isfinite(_palette(m, [spec])).all())

    def test_people_and_hairstyles(self):
        for key in PEOPLE:
            spec = getattr(presets, key)
            with self.subTest(key=key):
                self.assertTrue(spec.build and spec.hairstyle)
                m = mesh()
                head, axes = pose(m, 0.2, spec, O)
                data, indices = m.pack()
                self.assertTrue(np.isfinite(data).all())
                self.assertLess(indices.max(), len(data))
                # Only the skull pole and the cap's folded rim may be degenerate.
                length = np.linalg.norm(data[:, 3:6], axis=1)
                self.assertLess(length.max(), 1.0001)
                self.assertGreater(np.mean(length > 0.9999), 0.97)
                self.assertEqual(len(m.contacts), 2)
                self.assertAlmostEqual(data[:, 1].min(), 0, delta=0.06)
                self.assertGreater(head[1], 1.2)
        women = [getattr(presets, k) for k in ("young_woman", "businesswoman", "mother", "grandmother")]
        self.assertTrue(all(s.build == "woman" and s.lashes and s.lips for s in women))
        self.assertTrue(presets.explainer_narrator_female.build == "woman")
        self.assertLess(presets.girl.height, 0.8)
        self.assertEqual((presets.grandmother.age, presets.grandfather.age), ("elder", "elder"))
        self.assertGreater(len({getattr(presets, k).skin for k in PEOPLE}), 6)

        def top(spec):
            m = mesh()
            pose(m, 0, spec, O)
            return m.pack()[0][:, 1].max()

        self.assertLess(top(presets.girl), 0.8 * top(presets.young_woman))
        base = presets.young_woman
        sizes = set()
        for style in presets._HAIRSTYLES[1:]:
            for wardrobe in ("dress", "skirt", "kurta", "hoodie"):
                m = mesh()
                pose(m, 0.3, replace(base, hairstyle=style, wardrobe=wardrobe), O, turn=0.6, nod=0.2)
                data = m.pack()[0]
                self.assertTrue(np.isfinite(data).all())
            sizes.add(len(data))
        self.assertGreater(len(sizes), 6)
        # Hair under a knit hat, and detail flags in the palette.
        m = mesh()
        knit = replace(base, style="knit", hairstyle="braid")
        pose(m, 0, knit, O)
        self.assertIn(17, set(m.pack()[0][:, 9]))
        flags = int(row(presets.grandfather, "neutral")["flags"])
        self.assertEqual(flags & (8 | 16 | 32 | 256), 8 | 16 | 32 | 256)
        self.assertEqual(int(row(base, "neutral")["flags"]) & 6, 6)
        for bad in (dict(build="giant"), dict(hairstyle="mohawk"), dict(beard="goatee"),
                    dict(age="baby"), dict(height=0), dict(style="mayor", build="man")):  # fmt: skip
            with self.assertRaises(ValueError):
                replace(base, **bad)

    def test_defaults_keep_the_classic_rig(self):
        spec = CharacterSpec("Plain", "plain", wardrobe="jacket")
        self.assertEqual((spec.build, spec.hairstyle, spec.lashes, spec.height), ("", "", False, 1.0))
        m = mesh()
        pose(m, 0.2, spec, O)
        kinds = set(m.pack()[0][:, 9])
        self.assertIn(8, kinds)  # stick limbs and mittens
        built = mesh()
        pose(built, 0.2, replace(spec, build="man"), O)
        self.assertNotIn(8, set(built.pack()[0][:, 9]))


if __name__ == "__main__":
    unittest.main()
