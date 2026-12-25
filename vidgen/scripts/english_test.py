import json
from pathlib import Path
import tempfile
import unittest

from english import prepare
from finish import cues


class CaptionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.sheet = self.root / "en.json"
        self.data = json.loads((Path(__file__).resolve().parents[1] /
                                "templates/captions.en.json").read_text(encoding="utf-8"))
        self.data["reviewed"] = True

    def render(self):
        self.sheet.write_text(json.dumps(self.data), encoding="utf-8")
        return prepare(self.sheet, 120, self.root)

    def test_translation_and_gap(self):
        windows, text = self.render()
        self.assertEqual([w[:3] for w in windows], [(0,51,"lower"), (57,120,"upper")])
        self.assertNotIn("दुकान", text)
        srt = self.root / "out.en.srt"
        srt.write_text(text, encoding="utf-8")
        self.assertEqual(cues(srt, 120), [(0,1700), (1900,4000)])

    def test_english_read(self):
        cue = self.data["cues"][0]
        cue["spoken"] = cue["en"] = "The ticket cost ₹1,250."
        self.assertIn(cue["spoken"], self.render()[1])

    def test_review_required(self):
        self.data["reviewed"] = False
        with self.assertRaises(ValueError):
            self.render()

    def test_invalid_cue(self):
        original = self.data["cues"][1]
        for change in [{"en":"दुकान बंद थी।"}, {"startMs":1699}, {"endMs":4001},
                       {"en":"🎶"}, {"en":"A"*44}, {"en":"one\ntwo\nthree"}, {"lane":"offscreen"},
                       {"en":"<b>Title</b>"}, {"endMs":2100}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.data["cues"][1] = {**original, **change}
                self.render()


if __name__ == "__main__":
    unittest.main()
