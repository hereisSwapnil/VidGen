"""Offline checks for the story sets, light looks, surface finishes and story particles."""

import inspect
import unittest
from pathlib import Path

import numpy as np
from engine import effects, environments
from engine.camera import Shot
from engine.core import Mesh, V, rot
from engine.effects import KINDS, Air
from engine.effects import story as fx
from engine.environments import kit
from engine.environments import story as sets
from engine.lighting import LOOKS, NEUTRAL, SUNS, Look, look

O = V(0, 0, 0)
SHADERS = Path(__file__).resolve().parents[1] / "engine/renderer/shaders"
OLD_SETS = (
    "terrain bank pine frost lantern house bell tower bridge modern_office classroom laboratory "
    "hospital_room warehouse city_street indoor_studio diagram_space ocean island beach mountain "
    "desert forest bedroom home_office study_room supermarket_aisle airport_terminal cave volcano"
).split()
OLD_EFFECTS = "snow powder smoke breath slab chunks rainfall storm fog highlight_glow spotlight".split()
STORY_SETS = (
    "living_room kitchen cafe park meadow forest_path main_street rooftop outer_space campsite "
    "ground_plane hills_backdrop skyline_backdrop treeline_backdrop"
).split()
STORY_FX = (
    "rain dust_motes sparkles fire confetti falling_leaves fireflies speed_lines impact_burst "
    "hearts light_rays fog_bank emergency_lights"
).split()


def mesh():
    m = Mesh()
    m.eye = V(4, 3, 9)
    m.air = Air()
    m.uniforms = {"flash": 0.0, "burst": (0.0, 0.0, 0.0)}
    return m


class World(unittest.TestCase):
    def test_old_names_remain(self):
        for name in OLD_SETS:
            self.assertTrue(callable(getattr(environments, name)), name)
        for name in OLD_EFFECTS:
            self.assertTrue(callable(getattr(effects, name)), name)
        for name in ("dawn", "noon", "dusk", "night", "alpine"):
            self.assertEqual(len(SUNS[name]), 3)
            self.assertIs(look(name), NEUTRAL)
        self.assertEqual(
            list(inspect.signature(Air.emit).parameters)[:6], ["self", "p", "r", "a", "k", "i"]
        )

    def test_story_sets(self):
        for name in STORY_SETS:
            with self.subTest(set=name):
                fn = getattr(environments, name)
                self.assertIs(fn, getattr(sets, name))
                self.assertTrue(fn.__doc__.startswith("Story · "))

                def build(o=O, **options):
                    m = Mesh()
                    anchors = fn(m, o, **options)
                    v, i = m.pack()
                    self.assertTrue(np.isfinite(v).all())
                    self.assertLess(i.max(), len(v))
                    np.testing.assert_allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=1e-4)
                    return v, anchors

                a, anchors = build()
                np.testing.assert_array_equal(a, build()[0])  # seeded scatter repeats
                offset = V(3, 1, -2)
                b, moved = build(offset, yaw=0.6, scale=0.8)
                np.testing.assert_allclose(b[:, :3], offset + 0.8 * a[:, :3] @ rot(0.6).T, atol=2e-4)
                self.assertFalse(np.array_equal(a[:, 10], build(color="#123456")[0][:, 10]))
                self.assertIsInstance(anchors, dict)
                for key, value in anchors.items():
                    points = np.reshape(value, (-1, 3)) if len(value) else np.zeros((0, 3))
                    again = np.reshape(moved[key], (-1, 3)) if len(value) else points
                    np.testing.assert_allclose(again, offset + 0.8 * points @ rot(0.6).T, atol=1e-6)
                # A stage must be clear: nothing solid between knee and head height at its center.
                if "stage" in anchors:
                    near = a[np.linalg.norm(a[:, [0, 2]] - anchors["stage"][[0, 2]], axis=1) < 0.7]
                    self.assertFalse(((near[:, 1] > anchors["stage"][1] + 0.8) & (near[:, 1] < 3.4)).any())

    def test_interiors_stay_open(self):
        for name in ("living_room", "kitchen", "cafe"):
            m = Mesh()
            getattr(environments, name)(m, O)
            v = m.pack()[0]
            front = v[(v[:, 2] > 4.5) & (v[:, 1] > 0.5) & (v[:, 1] < 6)]
            self.assertEqual(len(front), 0, name)  # no front wall for the camera to hit
            self.assertLess(v[:, 0].min(), -7.5)
            self.assertGreater(v[:, 0].max(), 7.5)  # both side walls exist

    def test_kit_finishes_and_parts(self):
        codes = set(kit.FINISHES.values())
        self.assertEqual(len(codes), len(kit.FINISHES))
        vert = (SHADERS / "model.vert.glsl").read_text()
        frag = (SHADERS / "model.frag.glsl").read_text()
        self.assertIn("finishKind<=99", vert)
        for code in (94, 95, 96, 97, 98, 99):
            self.assertIn(f"finishKind=={code}", frag)
        for finish in kit.FINISHES:
            m = Mesh()
            s = kit.Set(m, V(1, 0, 2), 0.4, 1.5)
            s.box((0, 0.5, 0), (2, 1, 1), "#da8524", finish=finish)
            s.ball((0, 2, 0), 0.5, "#da8524", finish=finish)
            s.drum((2, 0, 0), 0.4, 1.2, "#da8524", finish=finish)
            v = m.pack()[0]
            self.assertTrue(np.isfinite(v).all())
            self.assertEqual(set(v[:, 9]), {kit.FINISHES[finish]})
        m = Mesh()
        s = kit.Set(m, O, 0, 1)
        at, R = kit.wall(s, (-4, -3), (4, -3), 6, "#ffffff", openings=((1, 2, 0, 4.4), (4.5, 2, 1.5, 4.5)))
        np.testing.assert_allclose(at(0, 0, 0), (-4, 0, -3))
        np.testing.assert_allclose(at(2, 1, 0.5), (-2, 1, -2.5))  # ``out`` points into the room
        v = m.pack()[0]
        hole = v[(v[:, 0] > -2.8) & (v[:, 0] < -1.2) & (v[:, 1] > 0.6) & (v[:, 1] < 4.0)]
        self.assertEqual(len(hole), 0)  # the door opening is empty
        self.assertEqual(kit.shade("#808080", 0), "#808080")
        self.assertEqual(kit.blend("#000000", "#ffffff", 1), "#ffffff")

    def test_looks(self):
        self.assertEqual(NEUTRAL, Look())
        self.assertTrue(LOOKS.keys() <= SUNS.keys())
        names = "golden_hour sunset overcast stormy moonlit neon interior_warm interior_cool candlelight space"
        for name in names.split():
            with self.subTest(light=name):
                direction, dawn, storm = SUNS[name]
                self.assertGreater(direction[1], 0.1)  # the key always comes from above
                self.assertTrue(0 <= dawn <= 1 and 0 <= storm <= 1)
                values = look(name).uniforms()
                self.assertEqual(values.keys(), NEUTRAL.uniforms().keys())
                for value in values.values():
                    self.assertTrue(np.isfinite(value).all() and np.min(value) >= -0.05)
                Shot("s", 0, [(0, (0, 2, 8), (0, 2, 0), 40), (1, (0, 2, 8), (0, 2, 0), 40)], light=name)
        common = (SHADERS / "common.glsl").read_text()
        for uniform in NEUTRAL.uniforms():
            self.assertTrue(
                uniform in common or uniform in (SHADERS / "finish.frag.glsl").read_text(), uniform
            )
        # Interior keys enter through the open front so standing walls do not shade the floor.
        for name in ("interior_warm", "interior_cool", "candlelight"):
            self.assertGreater(SUNS[name][0][2], 0.4)

    def test_story_particles(self):
        for name in STORY_FX:
            with self.subTest(effect=name):
                fn = getattr(effects, name)
                self.assertIs(fn, getattr(fx, name))
                self.assertIn(" · ", fn.__doc__)

                def sample(t, o=O, **options):
                    m = mesh()
                    fn(m, t, o, **options)
                    return m.air.pack()

                a = sample(0.22)
                self.assertEqual(a.shape[1], 11)
                self.assertTrue(np.isfinite(a).all())
                self.assertTrue((a[:, 3] > 0).all() and (a[:, 4] >= 0).all() and (a[:, 4] <= 1.0001).all())
                self.assertTrue(set(a[:, 5]) <= set(KINDS.values()))
                origin = V(2, 3, -1)
                b = sample(0.22, origin, scale=1.6, yaw=0.76, opacity=0.45)
                np.testing.assert_allclose(b[:, :3], origin + 1.6 * a[:, :3] @ rot(0.76).T, atol=3e-5)
                np.testing.assert_allclose(b[:, 7:10], 1.6 * a[:, 7:10] @ rot(0.76).T, atol=3e-6)
                np.testing.assert_allclose(b[:, 3:5], a[:, 3:5] * [1.6, 0.45], rtol=2e-6)
                np.testing.assert_array_equal(b[:, 10], a[:, 10])
                self.assertFalse(np.array_equal(a, sample(0.31)))
                np.testing.assert_array_equal(a, sample(0.22))
                with self.assertRaises(ValueError):
                    sample(0.22, scale=0)
                with self.assertRaises(ValueError):
                    sample(0.22, opacity=1.5)

    def test_one_shots_and_light(self):
        for t in (-0.1, 0.61, 5):
            m = mesh()
            effects.impact_burst(m, t, O)
            self.assertIsNone(m.air.pack())
        m = mesh()
        effects.confetti(m, -1, O, burst=-0.5)
        self.assertIsNone(m.air.pack())
        effects.confetti(m, 0, O, burst=0.4)
        self.assertGreater(m.air.pack()[:, 1].max(), 0.5)
        m = mesh()
        effects.fire(m, 0.3, V(1, 0, 2))
        self.assertGreater(m.uniforms["flash"], 0.1)
        np.testing.assert_allclose(m.uniforms["burst"], (1, 0.9, 2))
        m = mesh()
        effects.fire(m, 0.3, O, light=0)
        self.assertEqual(m.uniforms["flash"], 0.0)
        bare = Mesh()
        bare.air = Air()
        effects.fire(bare, 0.3, O)  # no uniforms on a bare mesh is fine
        self.assertIsNotNone(bare.air.pack())

    def test_air_rows(self):
        air = Air()
        air.emit(V(0, 1, 0), 0.1, 0.7, 0, 0.3)
        air.emit(np.zeros((4, 3)), 0.1, 0.5, 4, 0.2, axis=V(0, 1, 0), color="#ff8000")
        air.emit(np.zeros((2, 3)), 0.1, 0.5, 8, 0.2, color=["#ff0000", "#0000ff"])
        rows = air.pack()
        self.assertEqual(rows.shape, (7, 11))
        np.testing.assert_allclose(rows[0], [0, 1, 0, 0.1, 0.7, 0, 0.3, 0, 0, 0, 0], atol=1e-7)
        np.testing.assert_array_equal(rows[1:5, 7:10], np.tile([0, 1, 0], (4, 1)))
        np.testing.assert_array_equal(rows[:, 10], [0, 0xFF8000, 0xFF8000, 0xFF8000, 0xFF8000, 0xFF0000, 0x0000FF])
        old = Air()
        old.snow(V(0, 0, 0), 0.4)
        old.smoke(V(0, 2, 0), 0.4)
        self.assertEqual(old.pack().shape[1], 11)
        self.assertFalse(old.pack()[:, 7:].any())


if __name__ == "__main__":
    unittest.main()
