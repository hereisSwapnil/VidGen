import sys
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from read_time import story_seconds
from voices import VOICES, sample_path
from vidgen import SHOTS, EXPRESSIONS, spoken, story_notes, validate
from timeline import read


def beats(n, words=10, **extra):
    return [dict(id=f"b{i}", text="word " * words, **extra) for i in range(n)]


class StoryEstimate(unittest.TestCase):
    def test_fit_tracks_shipped_samples(self):
        real = model = 0
        for p in VOICES.values():
            with wave.open(str(sample_path(p))) as f:
                real += f.getnframes() / f.getframerate()
            model += story_seconds([dict(text=p["sample"])], p["speed"])
        self.assertLess(abs(model / real - 1), 0.25)

    def test_pauses_speed_and_tail(self):
        line = dict(text="one two three four five six seven eight nine")
        base = story_seconds([line], 1)
        self.assertAlmostEqual(story_seconds([dict(line, pause=1.5)], 1, 0.5), base + 2, 2)
        self.assertGreater(story_seconds([line], 0.8), base)
        self.assertEqual(story_seconds([dict(line, speed=1)], 0.8), base)


class StoryChecks(unittest.TestCase):
    def setUp(self):
        self.b = read(ROOT / "examples/scarf/brief.json")
        self.lines = read(ROOT / "examples/scarf/story.json")

    def test_short_example_stays_quiet(self):
        self.assertEqual(story_notes(self.b, self.lines), [])

    def test_direction_vocabulary(self):
        line = dict(self.lines[0], shot=["wide", "push_in"], subject="June",
                    expression={"june": "determined", "theo": "smirk"},
                    action="ties scarf", sound="wind", seconds=3)
        validate(self.b, [line])
        self.assertEqual(spoken([line]), [self.lines[0]])
        for bad in (dict(shot="zoom"), dict(expression="grumpy"), dict(shot=3),
                    dict(expression={"june": "grin"}), dict(action=4), dict(seconds=0)):
            with self.assertRaises(ValueError):
                validate(self.b, [dict(line, **bad)])
        self.assertEqual(len(SHOTS), 20)
        self.assertEqual(len(EXPRESSIONS), 22)

    def test_vocabulary_matches_the_engine(self):
        from engine.camera import SHOT_HELPERS, shot_for
        from engine.characters import EXPRESSIONS as faces

        self.assertEqual(SHOTS, tuple(SHOT_HELPERS))
        self.assertEqual(sorted(EXPRESSIONS), sorted(faces))
        for name in SHOTS:
            self.assertTrue(callable(shot_for(name)))

    def test_long_target_needs_a_long_planned_script(self):
        b = dict(self.b, target_seconds=100)
        text = " ".join(story_notes(b, self.lines))
        for phrase in ("beats for 100 s", "against a 100 s target", "lack shot"):
            self.assertIn(phrase, text)
        flat = beats(26, shot="medium", subject="lead", expression="neutral", action="stands")
        text = " ".join(story_notes(b, flat))
        for phrase in ("No establishing", "No close-up", "shot types", "emotions", "repeat the shot"):
            self.assertIn(phrase, text)
        self.assertIn("Recorded film runs 60 s", " ".join(story_notes(b, flat, 60)))

    def test_long_beat_and_slow_hook(self):
        text = " ".join(story_notes(self.b, beats(1, 40) + self.lines))
        self.assertIn("Opening beat b0", text)
        self.assertIn("Split it", text)

    def test_longform_example(self):
        folder = ROOT / "examples/longform"
        b, lines = read(folder / "brief.json"), read(folder / "story.json")
        validate(b, lines)
        self.assertEqual(story_notes(b, lines), [])
        self.assertTrue(95 <= story_seconds(lines, b["speed"], b["tail"]) <= 110)


if __name__ == "__main__":
    unittest.main()
