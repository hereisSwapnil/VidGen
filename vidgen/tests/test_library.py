import inspect
import unittest
from unittest.mock import patch

import numpy as np

from engine import animation, characters, environments, props, vehicles
from engine.camera import SHOT_HELPERS, Shot
from engine.characters import CharacterSpec, presets
from engine.core import Mesh, V
from engine.effects import Air
from engine.lighting import SUNS
from library import ACTING_CARDS, PARTICLE_KEYS, PARTICLES, catalog, inventory


class AssetLibrary(unittest.TestCase):
    def test_public_assets_have_examples(self):
        assets = catalog()
        keys = {item["key"] for item in assets}
        self.assertEqual(len(keys), len(assets))
        self.assertTrue(SUNS.keys() <= keys)
        for name, preset in vars(presets).items():
            if not name.startswith("_") and isinstance(preset, CharacterSpec):
                self.assertIn(name, keys)
        for module in (props, environments, vehicles):
            exports = getattr(
                module,
                "__all__",
                [
                    name
                    for name, fn in inspect.getmembers(module, inspect.isfunction)
                    if fn.__module__ == module.__name__ and not name.startswith("_")
                ],
            )
            for name in exports:
                self.assertIn(name, keys)

    def test_inventory_and_new_preset(self):
        with patch.object(presets, "test_bus_driver", CharacterSpec("Bus Driver", "swept"), create=True):
            (entry,) = inventory("test_bus_driver")
            self.assertEqual(entry["name"], "Bus Driver")
            self.assertIn("import test_bus_driver", entry["code"])
            self.assertNotIn("draw", entry)
        with self.assertRaisesRegex(ValueError, "Unknown asset"):
            inventory("missing/asset")

    def test_new_builders(self):
        def parcel(m, o, *, color="teal"):
            """Small delivery parcel."""
            m.box(o, (1, 1, 1), 44)

        def delivery_van(m, t, o):
            m.box(o + V(0, 0, t), (1, 2, 3), 44)

        def fox(m, t, o):
            m.ball(o, 1, 44)

        parcel.__module__ = "engine.props.parcel"
        delivery_van.__module__ = "engine.vehicles.van"
        fox.__module__ = "engine.characters.fox"
        with (
            patch.object(props, "parcel", parcel, create=True),
            patch.object(vehicles, "delivery_van", delivery_van, create=True),
            patch.object(vehicles, "__all__", [*vehicles.__all__, "delivery_van"]),
            patch.object(characters, "fox", fox, create=True),
        ):
            items = {item["key"]: item for item in catalog()}
            self.assertIn("from engine.props import parcel", items["parcel"]["code"])
            self.assertIn("def world(m)", items["parcel"]["code"])
            self.assertEqual(items["parcel"]["note"], "Small delivery parcel.")
            self.assertIn("delivery_van(m, t,", items["delivery_van"]["code"])
            self.assertEqual(items["fox"]["group"], "Characters")
            for key in ("parcel", "delivery_van", "fox"):
                m = Mesh()
                items[key]["draw"](m, 0.25)
                self.assertGreater(m.count, 0)

    def test_scene_snippets(self):
        # Only execute the examples authored in the skill's own source.
        for item in catalog():
            with self.subTest(asset=item["key"]):
                scope = {}
                exec(item["code"], scope)  # noqa: S102 - exercise the trusted local snippets verbatim
                if item["group"] == "Lighting":
                    self.assertEqual(scope["shot"].light, item["key"])
                    continue
                if item["group"] == "Shots":
                    cut = [scope["shot"], *filter(None, [scope.get("landing")])]
                    for shot in cut:
                        self.assertIsInstance(shot, Shot)
                    for label, shots, at, square in item["stills"]:
                        self.assertTrue(np.isfinite(shots[0].spline(at)).all())
                    continue
                m = Mesh()
                m.eye = V(-3, 3, 7)
                m.air = Air()
                if "animate" in scope:
                    scope["animate"](m, 0.4)
                else:
                    scope["world"](m)
                self.assertTrue(m.count or m.air.rows)

    def test_direction_cards(self):
        items = {item["key"]: item for item in catalog()}
        for name in characters.EXPRESSIONS:
            card = items["face_" + name]
            self.assertEqual(card["group"], "Expressions")
            self.assertIn(f'expression="{name}"', card["code"])
            self.assertEqual(len(card["stills"]), 1)
        # Every story.json shot name has a card whose snippet calls the real helper.
        for name, helper in SHOT_HELPERS.items():
            card = items["shot_" + name]
            self.assertEqual(card["group"], "Shots")
            self.assertIn(name + "(", card["code"])
            self.assertIs(getattr(__import__("engine.camera", fromlist=[name]), name), helper)
        self.assertIn("coverage(", items["shot_coverage"]["code"])
        self.assertGreaterEqual(len(items["shot_coverage"]["stills"]), 3)
        for name in ACTING_CARDS:
            card = items["act_" + name]
            self.assertEqual(card["group"], "Acting")
            self.assertTrue(callable(getattr(animation, name)))
            self.assertIn(name + "(t", card["code"])
            # The preview holds one mid-action moment whatever time it is given.
            a, b = Mesh(), Mesh()
            a.eye = b.eye = V(-3, 3, 7)
            a.air, b.air = Air(), Air()
            card["draw"](a, 0.0)
            card["draw"](b, 2.0)
            self.assertEqual(a.count, b.count)
        self.assertIn("talk_envelope(", items["act_talk_envelope"]["code"])

    def test_story_assets_are_grouped(self):
        items = {item["key"]: item for item in catalog()}
        for key in ("dog", "cat", "songbird"):
            self.assertEqual(items[key]["group"], "Characters")
            self.assertTrue(items[key]["note"].startswith("Animals · "))
        for key in ("young_woman", "mother", "grandfather"):
            self.assertTrue(items[key]["note"].startswith("Story · "))
        for key in PARTICLES:
            card = items[PARTICLE_KEYS.get(key, key)]
            self.assertEqual((card["group"], card["particle"]), ("Effects", key))
        # The rain ambience bed already owns the key "rain".
        self.assertEqual(inventory("rain")[0]["group"], "Ambience")
        self.assertIn("import rain", inventory("rain_effect")[0]["code"])
        for key in ("rain", "confetti", "hearts", "fog_bank"):
            self.assertIn(key, PARTICLES)
