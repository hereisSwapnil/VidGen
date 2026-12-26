"""The Wrong Address example builds offline from its own story, with no recording."""

import json
import re
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from engine.camera import project
from engine.camera.shots import validate
from examples.longform.scene import build

HERE = Path(__file__).resolve().parents[1] / "examples/longform"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?|[^\sA-Za-z0-9]")


def clock():
    """Word timings spread evenly over each beat's planned seconds, as speech synthesis would report them."""
    brief = json.loads((HERE / "brief.json").read_text())
    words, beats, t = [], {}, 0.0
    for beat in json.loads((HERE / "story.json").read_text()):
        tokens = TOKEN.findall(beat["text"])
        step = beat["seconds"] / len(tokens)
        beats[beat["id"]] = {"start": t, "end": t + beat["seconds"]}
        words += [
            {"w": w, "s": t + i * step, "e": t + (i + 1) * step, "beat": beat["id"]}
            for i, w in enumerate(tokens)
        ]
        t += beat["seconds"] + beat.get("pause", 0)
    frames = int(np.ceil((t + brief["tail"]) * 30))

    def word(key, text, index=0):
        hits = [w["s"] for w in words if w["beat"] == key and w["w"].casefold() == text.casefold()]
        return hits[index]

    return SimpleNamespace(
        brief=brief, beats=beats, words=words, seconds=t, frames=frames, length=frames / 30,
        start=lambda key: beats[key]["start"], word=word,
    )


class Longform(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clock = clock()
        cls.scene = build(cls.clock)

    def test_length_and_coverage(self):
        shots = self.scene.shots
        self.assertGreaterEqual(self.clock.length, 90)
        self.assertEqual(len(shots), 35)
        self.assertEqual(shots[0].start, 0)
        starts = [s.start for s in shots] + [self.clock.length]
        holds = np.diff(starts)
        self.assertTrue((holds > 0.6).all(), holds)
        self.assertLess(holds.max(), 8.5)
        self.assertLess(holds.mean(), 5)
        framings = {s.framing for s in shots}
        self.assertGreaterEqual(len(framings), 12, framings)
        for name in ("close_up", "extreme_close_up", "over_shoulder", "top_down", "pov", "low_angle",
                     "two_shot", "rack", "whip_pan", "orbit", "pull_back"):
            self.assertIn(name, framings)
        for a, b in zip(shots, shots[1:]):
            self.assertNotEqual((a.framing, a.name), (b.framing, b.name))

    def test_cameras_pass_review_limits(self):
        report = validate(self.scene.shots, self.clock.length)
        failed = {k: v for k, v in report.items() if not v["passed"]}
        self.assertFalse(failed)

    def test_expressions(self):
        planned = {name for rows in self.scene.faces.values() for name in rows}
        self.assertGreaterEqual(len(planned), 8, planned)
        self.assertEqual(len(self.scene.faces), 3)
        drawn, cast = set(), set()
        for shot in self.scene.shots:
            frames = self.scene.frames(shot.name)
            for f in (frames[0], frames[len(frames) // 2], frames[-1]):
                t = f / 30
                m = self.scene.geometry(t, project(shot.spline(t))[0], shot)
                data, indices = m.pack()
                self.assertTrue(np.isfinite(data).all(), shot.name)
                self.assertLess(indices.max(), len(data))
                self.assertLessEqual(len(m.materials), 18)
                drawn |= {row[1] for row in m.materials}
                cast |= {row[0].name for row in m.materials}
        self.assertEqual(cast, {"Sana", "Stranger", "Mira"})
        self.assertGreaterEqual(len(drawn), 8, drawn)

    def test_is_self_contained(self):
        source = (HERE / "scene.py").read_text()
        self.assertNotIn("projects/", source)
        self.assertEqual(self.scene.signs[1], "ALMOST THERE")


if __name__ == "__main__":
    unittest.main()
