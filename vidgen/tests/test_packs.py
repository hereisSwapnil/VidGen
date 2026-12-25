"""Behavioral checks for packs 2–8 and the scenes shipped beside the library."""

import inspect
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from engine import characters, props, effects, environments, vehicles
from engine.audio.assets import BEDS, EFFECTS
from engine.audio.packs import CUES, SPACES, SCORES, cue_audio
from engine.core import Mesh, V, rot
from library import inventory

PACKS = {
    "aviation": 39,
    "retail": 33,
    "medical": 48,
    "digital": 39,
    "nature": 39,
    "habits": 28,
    "micro": 27,
}
O = V(0, 0, 0)


class TopicPacks(unittest.TestCase):
    def test_placement_and_animation(self):
        counts = dict.fromkeys(PACKS, 0)
        items = {a["key"]: a for a in inventory()}
        for module in (characters, props, effects, environments, vehicles):
            for key, fn in inspect.getmembers(module, inspect.isfunction):
                pack = fn.__module__.split(".")[-1]
                if pack not in PACKS or key.startswith("_"):
                    continue
                counts[pack] += 1
                with self.subTest(key=key):
                    self.assertEqual(items[key]["subcategory"].lower(), pack)
                    animated = "t" in inspect.signature(fn).parameters

                    def draw(t, o=O, **options):
                        m = Mesh()
                        fn(m, *([t] if animated else []), o, **options)
                        v, i = m.pack()
                        self.assertTrue(np.isfinite(v).all())
                        self.assertLess(i.max(), len(v))
                        return v

                    a = draw(0.19)
                    b = draw(0.19, V(3, 2, 1), scale=0.83, yaw=0.47, color="#1234ab")
                    np.testing.assert_allclose(
                        b[:, :3], V(3, 2, 1) + 0.83 * a[:, :3] @ rot(0.47).T, atol=3e-6
                    )
                    self.assertFalse(
                        np.array_equal(a[:, 10], b[:, 10]), "color override unused"
                    )
                    if animated:
                        self.assertFalse(
                            np.array_equal(a, draw(0.74))
                            and np.array_equal(a, draw(1.15))
                        )
                        np.testing.assert_array_equal(a, draw(0.19))
        for k, n in PACKS.items():
            self.assertGreaterEqual(counts[k], n)

    def test_model_controls(self):
        m = Mesh()
        anchors = props.window_pressure_layers(m, O, gap=0.5, scale=2, yaw=np.pi / 2)
        np.testing.assert_allclose(np.array(anchors["panes"])[:, 0], [-1, 0, 1])
        self.assertAlmostEqual(props.shopping_cart(m, O)["basket"][1], 0.8)
        self.assertEqual(len(props.supermarket_shelf(m, O, stocked=False)["levels"]), 4)
        self.assertLess(
            characters.tardigrade(m, 0, O, curl=1)["mouth"][2],
            characters.tardigrade(m, 0, O)["mouth"][2],
        )
        self.assertAlmostEqual(props.progress_bar(m, O, value=0.5)["edge"][0], 0)
        self.assertGreater(
            effects.island_movement(m, 3, O)["center"][0],
            effects.island_movement(m, 0, O)["center"][0],
        )
        self.assertNotEqual(
            vehicles.excavator(m, 0, O)["bucket"][1],
            vehicles.excavator(m, 0.5, O)["bucket"][1],
        )
        with self.assertRaises(ValueError):
            props.airplane_window(m, O, shade=1.2)

    def test_workload_capacity_keeps_layout_at_every_state(self):
        def shape(extra, origin=O, **options):
            mesh = Mesh()
            anchors = effects.workload_capacity(mesh, 0, origin, extra=extra, **options)
            return mesh.pack()[0], anchors

        normal, anchors = shape(0)
        full, full_anchors = shape(1)
        self.assertGreater(len(full), len(normal))
        np.testing.assert_array_equal(full[:, :3].min(0), normal[:, :3].min(0))
        np.testing.assert_array_equal(full[:, :2].max(0), normal[:, :2].max(0))
        for key in anchors:
            np.testing.assert_array_equal(anchors[key], full_anchors[key])
        origin = V(1, 2, 3)
        _, transformed = shape(0.4, origin, yaw=np.pi / 2, scale=0.5)
        for key in anchors:
            np.testing.assert_allclose(
                transformed[key], origin + 0.5 * rot(np.pi / 2) @ anchors[key]
            )

    def test_sound_registry(self):
        self.assertTrue(CUES.keys() <= EFFECTS.keys())
        self.assertTrue((SPACES.keys() | SCORES.keys()) <= BEDS.keys())
        for k in CUES:
            a = cue_audio(k)
            self.assertLessEqual(abs(a).max(), 0.126)
            np.testing.assert_array_equal(a, cue_audio(k))

    def test_demonstrations(self):
        source = Path(__file__).resolve().parents[1] / "examples/packs/scene.py"
        demos = runpy.run_path(str(source))
        self.assertEqual(len(demos["DEMOS"]), 7)
        for key in demos["DEMOS"]:
            with self.subTest(key=key):
                scene = demos["build"](SimpleNamespace(length=4), key)
                self.assertIn(scene.cues[0][1], EFFECTS)
                frames = [
                    scene.geometry(t, V(0, 3, 8), scene.shots[0]).pack()[0]
                    for t in (0, 1.9, 3.97)
                ]
                self.assertTrue(all(np.isfinite(a).all() for a in frames))
                self.assertFalse(np.array_equal(frames[0], frames[1]))
