import json
import unittest

import numpy as np
from engine.audio.assets import BEDS, EFFECTS, bed, preview
from library import inventory
from voices import CAST, VOICES, resolve


class AudioTests(unittest.TestCase):
    def test_cast_and_override(self):
        b = {"voice": "af_heart", "speed": 0.95}
        line = {"character": "driver"}
        self.assertEqual(resolve(b, line)[0], CAST.get("driver", b["voice"]))
        self.assertEqual(resolve(b, dict(line, voice="story_soft", speed=1.1))[-1], 1.1)
        self.assertEqual(resolve(b, dict(line, voice="story_soft"))[0], "story_soft")
        self.assertEqual(resolve(b, {})[0], b["voice"])
        with self.assertRaises(ValueError):
            resolve(b, {"voice": "missing"})

    def test_recipes(self):
        entries = {a["key"]: a for a in inventory()}
        for key, p in VOICES.items():
            self.assertEqual(entries[key]["model"], p["model"])
            self.assertEqual(json.loads(entries[key]["code"])["voice"], key)
        for key, voice in CAST.items():
            self.assertEqual(entries[key]["voice"], voice)
        for key, (_, stem, _) in BEDS.items():
            self.assertEqual(json.loads(entries[key]["code"])["stem"], stem)

    def test_beds(self):
        for key in BEDS:
            pcm = bed(key, 0.75)
            self.assertEqual(pcm.shape, (36000, 2))
            self.assertTrue(np.isfinite(pcm).all() and pcm.any())
            np.testing.assert_array_equal(pcm, bed(key, 0.75))

    def test_effects(self):
        for cue in EFFECTS:
            pcm = preview("sfx_" + cue)
            self.assertTrue(np.isfinite(pcm).all() and pcm.any())
