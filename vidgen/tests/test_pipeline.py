import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from timeline import Clock, read, write
from vidgen import validate, validate_proof, validate_review, stage, CHECKS, ROOT
from studio import ending_frames, word_groups
from engine.scene import Scene


class Contract(unittest.TestCase):
    def setUp(self):
        self.b = read(ROOT / "examples/scarf/brief.json")
        self.lines = read(ROOT / "examples/scarf/story.json")

    def test_brief(self):
        validate(self.b, self.lines)
        for key, value in (
            ("confirmed", False),
            ("voice", "unknown"),
            ("captions", "auto"),
            ("speed", 0),
            ("review", "maybe"),
        ):
            with self.assertRaises(ValueError):
                validate(dict(self.b, **{key: value}), self.lines)

    def test_story(self):
        for script in ([], self.lines * 2, [dict(self.lines[0], text=" ")]):
            with self.assertRaises(ValueError):
                validate(self.b, script)

    def test_review(self):
        r = dict(master="old", checks={k: "timecoded evidence" for k in CHECKS})
        validate_review(r, "old")
        with self.assertRaises(ValueError):
            validate_review(r, "new")
        r["checks"].pop("visible_payoff")
        with self.assertRaisesRegex(ValueError, "visible_payoff"):
            validate_review(r, "old")
        r["checks"]["visible_payoff"] = "00:14 Theo follows the red marker home."
        r["checks"][CHECKS[-1]] = ""
        with self.assertRaises(ValueError):
            validate_review(r, "old")

    def test_proof_needs_reason_and_picture(self):
        review = dict(reviewer="user", approved=True, evidence="Creator approved both clips.")
        with self.assertRaisesRegex(ValueError, "outcome_reason"):
            validate_proof(review, "user", "proof")
        review["outcome_reason"] = "The scarf stays visible above the snow."
        for incomplete in (None, "", "pending review of last scene"):
            review["ending_evidence"] = incomplete
            with self.assertRaisesRegex(ValueError, "ending_evidence"):
                validate_proof(review, "user", "proof")
        review["ending_evidence"] = "00:14 Theo turns toward the marker."
        validate_proof(review, "user", "proof")
        with self.assertRaises(ValueError):
            validate_proof(review, "agent", "proof")
        review["approved"] = False
        with self.assertRaises(ValueError):
            validate_proof(review, "user", "proof")

    def test_ending_includes_setup_and_tail(self):
        shots = [SimpleNamespace(name="test", start=0), SimpleNamespace(name="result", start=10)]
        scene = Scene(24, shots, None, None)
        c = SimpleNamespace(frames=720, brief={}, beats={"a": {"start": 11.5}, "b": {"start": 13}})
        self.assertEqual(ending_frames(scene, c), range(345, 720))
        c.brief["ending_shot"] = "result"
        self.assertEqual(ending_frames(scene, c), range(300, 720))
        c.brief["ending_shot"] = "missing"
        with self.assertRaisesRegex(ValueError, "Unknown shot"):
            ending_frames(scene, c)
        c.brief = {}
        c.frames = 240
        self.assertEqual(ending_frames(scene, c), range(240))

    def test_cache(self):
        with tempfile.TemporaryDirectory() as temporary:
            d = Path(temporary)
            p = stage(d, "proof", "v1", lambda p: (p / "test").write_text("ok"))
            self.assertEqual(stage(d, "proof", "v1", lambda p: self.fail()), p)
            (p / "test").write_text("edited")
            with self.assertRaises(ValueError):
                stage(d, "proof", "v1", lambda p: self.fail())

    def test_timing(self):
        import wave

        with tempfile.TemporaryDirectory() as temporary:
            d = Path(temporary)
            write(d / "brief.json", self.b)
            a = d / "audio"
            a.mkdir()
            with wave.open(str(a / "voice.wav"), "wb") as f:
                f.setparams((1, 2, 24000, 0, "NONE", "NONE"))
                f.writeframes(bytes(48000))
            write(a / "beats.json", [dict(id="beat", start=0)])
            w = [
                dict(w="Run", s=0.1, e=0.4, beat="beat"),
                dict(w="!", s=0.4, e=0.5, beat="beat"),
            ]
            write(a / "words.json", w)
            c = Clock(d)
            self.assertEqual(c.frames, 50)
            self.assertEqual(c.word("beat", "run"), 0.1)
            self.assertEqual(word_groups(c)[0]["w"], "Run!")
            write(a / "words.json", w[::-1])
            with self.assertRaises(ValueError):
                Clock(d)
            write(a / "words.json", w)
            write(d / "brief.json", dict(self.b, hard_limit=True, target_seconds=1))
            with self.assertRaises(ValueError):
                Clock(d)
