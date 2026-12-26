import unittest
from math import pi

import numpy as np

from engine import animation as an
from engine import camera as cam
from engine.characters import pose, rig
from engine.characters.presets import pip
from engine.core import Mesh, V

A, B = V(-1.3, 0, 0), V(1.3, 0, 0)
T = 3.0


def walker(t):
    return V(-3 + 1.9 * t, 0, 2.2)


def shots():
    a, b = cam.Subject(A, facing=pi / 2, name="a"), cam.Subject(B, facing=-pi / 2, name="b")
    mid = cam.Subject((A + B) / 2, name="all")
    out = [
        f(f.__name__, 0, T, who)
        for f, who in [
            (cam.establishing, mid), (cam.wide, mid), (cam.full, a), (cam.medium, a), (cam.close_up, a),
            (cam.extreme_close_up, a), (cam.low_angle, a), (cam.high_angle, a), (cam.top_down, mid),
            (cam.dolly_in, a), (cam.pull_back, a), (cam.orbit, a), (cam.crane, mid), (cam.dutch, a),
            (cam.tracking, walker),
        ]
    ]
    out += [
        cam.crane("crane_down", 0, T, mid, rise=-0.7),
        cam.two_shot("two_shot", 0, T, a, b),
        cam.over_shoulder("over_shoulder", 0, T, a, b),
        cam.rack("rack", 0, T, a, b),
        cam.pov("pov", 0, T, a, b),
        cam.handheld(cam.medium("handheld", 0, T, a), T, 2),
        cam.banked(cam.close_up("banked", 0, T, a), 10),
        cam.medium("landscape", 0, T, a, aspect=16 / 9),
    ]
    return out


def mesh():
    m = Mesh()
    m.eye = V(-4, 3, 6)
    return m


ACTIONS = {
    "idle": lambda t: an.idle(t),
    "nod_yes": lambda t: an.nod_yes(t, 0.2),
    "shake_no": lambda t: an.shake_no(t, 0.2),
    "shrug": lambda t: an.shrug(t, 0.2),
    "point": lambda t: an.point(t, 0.2, 2.2, V(4, 3.5, 3)),
    "wave": lambda t: an.wave(t, 0.2, 2.2),
    "clap": lambda t: an.clap(t, 0.2, 1.4),
    "cheer": lambda t: an.cheer(t, 0.2, count=2),
    "facepalm": lambda t: an.facepalm(t, 0.2, 2.2),
    "think": lambda t: an.think(t, 0.2, 2.4),
    "look_at": lambda t: an.look_at(t, 0.2, V(5, 4, 1), 2.2),
    "lean_in": lambda t: an.lean_in(t, 0.2, 2.2),
    "recoil": lambda t: an.recoil(t, 0.2),
    "slump": lambda t: an.slump(t, 0.2, 2.6),
    "angry": lambda t: an.angry(t, 0.2, 2.2),
    "hands_on_hips": lambda t: an.hands_on_hips(t, 0.2, 2.2),
    "sit": lambda t: an.sit(t, 0.2, 2.0),
    "stand": lambda t: an.stand(t, 1.0),
    "hold": lambda t: an.hold(t, 0.2, 2.0),
    "pick_up": lambda t: an.pick_up(t, 0.2, V(1.2, 0.15, 1.0), release=2.4),
    "hand_over": lambda t: an.hand_over(t, 0.2, V(1.1, 2.0, 0.9)),
    "skid": lambda t: an.skid(t, 0.2),
    "turn_around": lambda t: an.turn_around(t, 0.2),
    "quarter_turn": lambda t: an.turn_around(t, 0.2, -pi / 2, 0.7),
    "sneak": lambda t: an.sneak(t, 0.2),
    "carry": lambda t: an.carry(t, 0.3, 3.5, steps=5),
    "push": lambda t: an.push(t, 0.3, 3.5, steps=5),
    "dance": lambda t: an.dance(t, 0.2, 2.4),
    "fall": lambda t: an.fall(t, 0.2, get_up=1.8),
    "layered": lambda t: an.idle(t) + an.wave(t, 0.4, 2) + an.nod_yes(t, 1) + an.lean_in(t, 0.5, 2.5),
}


class Direction(unittest.TestCase):
    def test_shots_pass_camera_limits(self):
        for shot in shots():
            with self.subTest(shot.name):
                v = cam.validate([shot], T)[shot.name]
                self.assertTrue(np.isfinite(list(v.values())).all())
                self.assertLess(v["isolated_jerk_pct"], 5)
                self.assertLess(v["isolated_rotation_deg"], 0.1)
                eye = shot.spline(np.linspace(0, T, 13))[:, :3]
                self.assertGreater(eye[:, 1].min(), 0.2)

    def test_camera_check_holds_at_any_cut_time(self):
        # An eased corner must not read as a one-frame jolt wherever narration puts the cut.
        rng = np.random.default_rng(3)
        a, b = cam.Subject(A, facing=pi / 2, name="a"), cam.Subject(B, facing=-pi / 2, name="b")
        for _ in range(25):
            s = float(rng.uniform(0, 110))
            e = s + float(rng.uniform(1, 7))
            made = [
                cam.close_up("c", s, e, a), cam.medium("m", s, e, a), cam.two_shot("t", s, e, a, b),
                cam.over_shoulder("o", s, e, a, b), cam.orbit("r", s, e, a), cam.push_in("p", s, e, a),
                cam.tracking("k", s, e, walker), cam.pov("v", s, e, a, b),
                cam.Shot("glide", s, [(s - 1, (0, 3, 8), (0, 2.5, 0), 30), (e + 1, (2, 3, 7), (0, 2.5, 0), 30)]),
            ]
            frames = np.arange(int(np.ceil(s * 30)), int(e * 30)) / 30
            for shot in made:
                got = cam.metrics(shot, frames)
                self.assertLess(got["isolated_jerk_pct"], 4, shot.name)
                self.assertLess(got["isolated_rotation_deg"], 0.05, shot.name)

    def test_shot_for_builds_every_story_name(self):
        a, b = cam.Subject(A, facing=pi / 2, name="a"), cam.Subject(B, facing=-pi / 2, name="b")
        pair = ("two_shot", "over_shoulder", "rack", "pov")
        for name in cam.SHOT_HELPERS:
            with self.subTest(shot=name):
                make = cam.shot_for(name)
                if name == "whip_pan":
                    built = make(cam.medium("out", 0, T, a), cam.close_up("in", T, 2 * T, b))
                elif name == "handheld":
                    built = (make(cam.medium("held", 0, T, a)),)
                elif name == "tracking":
                    built = (make(name, 0, T, walker),)
                else:
                    built = (make(name, 0, T, a, b) if name in pair else make(name, 0, T, a),)
                for shot in built:
                    self.assertIsInstance(shot, cam.Shot)
                    self.assertTrue(np.isfinite(shot.spline(T / 2)).all())
        self.assertIs(cam.shot_for("push_in"), cam.dolly_in)
        with self.assertRaisesRegex(ValueError, "Unknown shot"):
            cam.shot_for("zoom")

    def test_whip_pan(self):
        a = cam.medium("a", 0, 6, cam.Subject(A, facing=pi / 2))
        b = cam.close_up("b", 3, 6, cam.Subject(B, facing=-pi / 2))
        a, b = cam.whip_pan(a, b)
        report = cam.validate([a, b], 6)
        self.assertTrue(all(v["passed"] for v in report.values()))
        self.assertGreater(report["a"]["rotation_step_degrees"], 3)
        self.assertTrue(a.rush and b.rush)

    def test_framing_keeps_face_high_and_inside(self):
        who = cam.Subject(A, facing=0.4)
        for make in (cam.medium, cam.close_up, cam.extreme_close_up, cam.full, cam.wide):
            shot = make("s", 0, T, who)
            _, _, _, vp, _ = cam.project(shot.spline(1.5))
            clip = vp @ np.append(who.head(1.5), 1)
            x, y = clip[:2] / clip[3]
            self.assertLess(abs(x), 0.5, make.__name__)
            self.assertTrue(0.05 < y < 0.6, make.__name__)  # above the caption band

    def test_coverage(self):
        def june(t):
            return A if t < 60 else A + V(0, 0, 1.6 * (min(t, 66) - 60))

        beats = [(0, None), (4.2, "june"), (8.1, "theo"), (11, "june", "emotional"), (15.5, ("june", "theo")),
                 (19, "theo", "tense"), (22.4, "june"), (27, "theo"), (30.2, "june", "emotional"),
                 (36, None, "reveal"), (41, "theo", "hero"), (45.5, "june", "tense"), (49, "theo", "emotional"),
                 (49.8, "june"), (54, ("june", "theo")), (60, "june", "action"), (66, "theo"),
                 (70, "june", "emotional"), (75, None), (80, "june", "hero"), (84, None, "reveal"), (91.5, "june")]
        plan = cam.coverage(beats, {"june": june, "theo": B}, 92.0, pace=3.5)
        starts = [s.start for s in plan]
        self.assertEqual(starts[0], 0)
        self.assertEqual(plan[0].framing, "establishing")
        self.assertEqual(len({s.name for s in plan}), len(plan))
        self.assertTrue(all(a.framing != b.framing for a, b in zip(plan, plan[1:])))
        lengths = np.diff(starts + [92.0])
        self.assertGreaterEqual(lengths.min(), 1.4)
        self.assertTrue(2.5 <= lengths.mean() <= 5)
        self.assertGreaterEqual(len({s.framing for s in plan}), 8)
        self.assertTrue({4.2, 8.1, 11, 36, 60} <= set(starts))  # cuts sit on beat starts
        self.assertTrue(all(v["passed"] for v in cam.validate(plan, 92.0).values()))
        # The camera never crosses the line between the two while they stand facing.
        for s in plan:
            if s.start < 60:
                self.assertGreater(s.spline(s.start + 0.5)[2], 0, s.name)
        again = cam.coverage(beats, {"june": june, "theo": B}, 92.0, pace=3.5)
        self.assertEqual([s.keys for s in plan], [s.keys for s in again])

    def test_actions_are_finite_and_feet_stay_planted(self):
        o = V(0.7, 0, -0.4)
        for name, action in ACTIONS.items():
            with self.subTest(name):
                plants, last = {}, {}
                for f in range(0, 130):
                    t = f / 30
                    m = mesh()
                    p = an.perform(m, t, pip, o, 0.3, action(t), face=[(0, "smile"), (1, "worried")], id="x")
                    data, indices = m.pack()
                    self.assertTrue(np.isfinite(data).all())
                    self.assertLess(indices.max(), len(data))
                    self.assertTrue(np.isfinite(p.head).all() and np.isfinite(np.array(p.hands)).all())
                    self.assertEqual(len(m.soles), 2)
                    for actor, side, plant, heel, toe in m.contacts:
                        key = (side, plant)
                        now = np.array([heel, toe], "f4")
                        if key in plants and last[key] == f - 1:
                            self.assertLess(np.abs(now - plants[key]).max(), 1e-5, f"{name} frame {f}")
                        else:
                            plants[key] = now
                        last[key] = f
                        self.assertLess(abs(heel[1]), 1e-6)
                self.assertTrue(plants)

    def test_scale_and_default_match_pose(self):
        a, b = mesh(), mesh()
        head, axes = pose(a, 0.4, pip, V(1, 0, 2), 0.5)
        got, same = an.perform(b, 0.4, pip, V(1, 0, 2), 0.5, blink=False)
        np.testing.assert_allclose(got, head, atol=1e-9)
        np.testing.assert_allclose(same, axes, atol=1e-9)
        np.testing.assert_allclose(np.array(b.contacts[0][3]), np.array(a.contacts[0][3]), atol=1e-9)
        big = an.perform(mesh(), 0.4, pip, V(1, 0, 2), 0.5, an.wave(0.4, 0, 2), scale=2, blink=False)
        small = an.perform(mesh(), 0.4, pip, V(1, 0, 2), 0.5, an.wave(0.4, 0, 2), blink=False)
        np.testing.assert_allclose(big.hand(1) - V(1, 0, 2), 2 * (small.hand(1) - V(1, 0, 2)), atol=1e-6)

    def test_builds_and_heights_match_pose(self):
        from dataclasses import replace

        from engine.characters import presets

        specs = [replace(pip, **{"height": 1.3})] if hasattr(pip, "height") else []
        specs += [s for s in vars(presets).values() if getattr(s, "build", "")][:4]
        for spec in specs:
            with self.subTest(spec.name):
                a, b = mesh(), mesh()
                head, _ = pose(a, 0.7, spec, V(1, 0, 2), 0.5, lean=0.2)
                got = an.perform(b, 0.7, spec, V(1, 0, 2), 0.5, lean=0.2, blink=False)
                np.testing.assert_allclose(got.head, head, atol=1e-6)
                self.assertAlmostEqual(an.head_height(spec), head[1], delta=0.12 * getattr(spec, "height", 1))
                got = an.perform(mesh(), 0.7, spec, V(1, 0, 2), 0.5, an.wave(0.7, 0, 2), blink=False)
                who = cam.actor(spec, V(1, 0, 2))
                self.assertAlmostEqual(who.head(0)[1], an.head_height(spec), places=6)
                self.assertLess(np.linalg.norm(got.hand(1) - head), 2.2 * who.scale)

    def test_reach_and_look(self):
        target = V(6, 3, 4)
        p = an.perform(mesh(), 2.0, pip, V(0, 0, 0), 0, an.point(2.0, 0.2, 4, target), blink=False)
        shoulder = p.origin + V(0.33, 2.23, 0.03)
        # A point is a straight arm: close to the rig's full reach, never past it.
        reach = rig(pip).reach
        self.assertLess(np.linalg.norm(p.hand(1) - shoulder), reach + 0.06)
        self.assertGreater(np.linalg.norm(p.hand(1) - shoulder), 0.85 * reach)
        self.assertGreater((p.hand(1) - shoulder) @ (target - shoulder), 0)
        left = an.perform(mesh(), 3.0, pip, V(0, 0, 0), 0, look=V(5, 2.85, 1), blink=False)
        right = an.perform(mesh(), 3.0, pip, V(0, 0, 0), 0, look=V(-5, 2.85, 1), blink=False)
        self.assertGreater(left.axes[0, 2], 0.5)
        self.assertLess(right.axes[0, 2], -0.5)

    def test_faces_and_speech(self):
        have = an.expressions()
        for name in ("happy", "laugh", "angry", "scared", "worried", "shocked", "thinking", "smirk", "wink",
                     "cry", "sleepy", "confused", "disgusted", "love", "talk", "nonsense"):
            self.assertIn(an.expression(name), have)
        cues = [(0, "smile"), (2, "sad"), (4, "shocked")]
        seen = {an.emote(f / 30, cues) for f in range(300)}
        self.assertIn("blink", seen)
        self.assertEqual(an.emote(1.0, cues, blink=False), "smile")
        self.assertEqual(an.emote(3.0, cues, blink=False), "sad")
        self.assertEqual(an.emote(5.0, cues, blink=False), an.expression("shocked"))
        words = [dict(w="a", s=0.5, e=0.8, beat="x"), dict(w="longer", s=0.9, e=1.5, beat="x"),
                 dict(w="late", s=4.0, e=4.3, beat="y")]
        talk = an.talk_envelope(words, "x")
        levels = [talk(f / 60) for f in range(360)]
        self.assertTrue(0 <= min(levels) and max(levels) <= 1)
        self.assertGreater(max(levels[30:90]), 0.6)
        self.assertEqual(talk(0.2), 0)
        self.assertEqual(max(levels[200:]), 0)  # the other beat is silent
        self.assertGreater(talk.energy(1.0), 0.5)
        self.assertEqual(talk.energy(3.0), 0)
        p = an.perform(mesh(), 1.1, pip, V(0, 0, 0), 0, talk=talk, face=cues)
        self.assertTrue(np.isfinite(p.head).all())

    def test_walk_accepts_carried_hands(self):
        m = mesh()
        hand = V(0.3, 1.9, 0.6)
        an.walk(m, 0.4, pip, V(0, 0, 0), hands=[None, hand])
        self.assertTrue(np.isfinite(m.pack()[0]).all())


if __name__ == "__main__":
    unittest.main()
