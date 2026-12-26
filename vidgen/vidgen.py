"""Local VidGen production runner. Run from this directory or via an absolute path."""

import argparse, hashlib, json, os, re, runpy, shutil, subprocess as sp, sys, tempfile, zipfile
from pathlib import Path
from timeline import Clock, read, write
from voices import VOICES, adapter_hash, resolve, sample_path
from scripts.read_time import story_seconds

ROOT = Path(__file__).resolve().parent
ENV = ROOT.parent / "runtime"
VOICE = os.environ.get(
    "VIDGEN_VOICE_PYTHON",
    str(ENV / "voice" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")),
)

MODES = ("phrases", "words", "srt", "none")
CHECKS = (
    "story_and_ending",
    "visible_payoff",
    "cast_action_camera",
    "voice_and_pronunciation",
    "sync_and_mix",
    "caption_choice_and_legibility",
    "rights_and_credits",
    "full_playback_with_sound",
)
PROOF_CHECKS = ("evidence", "outcome_reason", "ending_evidence")
# Optional per-beat direction in story.json. It never reaches the voice.
SHOTS = (
    "establishing", "wide", "medium", "close_up", "extreme_close_up", "two_shot",
    "over_shoulder", "low_angle", "high_angle", "top_down", "push_in", "pull_back",
    "orbit", "tracking", "crane", "whip_pan", "dutch", "handheld", "rack", "pov",
)
EXPRESSIONS = (
    "neutral", "smile", "happy", "laugh", "surprised", "shocked", "squint",
    "determined", "blink", "sad", "cry", "angry", "scared", "worried", "thinking",
    "smirk", "wink", "sleepy", "confused", "disgusted", "love", "talk",
)
DIRECTION = ("seconds", "shot", "subject", "expression", "action", "sound")
LONG = 90  # seconds from which the long-form story notes apply


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def key(*values):
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def hashes(root):
    return {
        p.relative_to(root).as_posix(): digest(p)
        for p in sorted(root.rglob("*"))
        if p.is_file()
        and not p.is_symlink()
        and not p.name.startswith(".")
        and "__pycache__" not in p.parts
    }


def question(prompt, options):
    print(prompt)
    for i, o in enumerate(options, 1):
        print(f"  {i}. {o}")
    while True:
        answer = input("Choice (Enter = 1) ").strip() or "1"
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return int(answer) - 1


def intake():
    topic = input("Story, topic, or 'invent one' ").strip() or "invent one"
    audience = (
        input("Audience and tone [general, playful] ").strip() or "general, playful"
    )
    limit = int(
        input("Target seconds, 90-120 recommended, 30 or 60 for a short [100] ") or 100
    )
    voice = list(VOICES)[
        question(
            "English narrator",
            [p["name"] + " · " + p["note"] for p in VOICES.values()],
        )
    ]
    mode = MODES[
        question(
            "Captions", ["Phrases + SRT", "Animated words + SRT", "SRT only", "Off"]
        )
    ]
    style = (
        input("3D world, cast, style, required details [agent chooses] ").strip()
        or "agent chooses"
    )
    sound = question("Sound", ["Score and effects", "Effects only", "Narration only"])
    review = question(
        "Review",
        ["Show me the script, hardest shot and ending before the full render", "Let the agent review them"],
    )
    b = dict(
        topic=topic,
        source="agent pitch" if topic == "invent one" else "user brief",
        audience=audience,
        style=style,
        target_seconds=limit,
        hard_limit=False,
        voice=voice,
        speed=0.95,
        language="en",
        format="vertical",
        music=0.55 if sound == 0 else 0,
        effects=sound != 2,
        tail=0.6,
        captions=mode,
        review=("user", "agent")[review],
        delivery="MP4 and editable project",
    )
    print(json.dumps(b, indent=2))
    b["confirmed"] = input(
        "Use this brief for a vertical 1080x1920 film? [y/N] "
    ).lower() in ("y", "yes")
    return b


def validate(b, lines):
    require(b.get("confirmed") is True, "Complete the brief with the creator first")
    require(
        b["language"] == "en" and b["format"] == "vertical",
        "Supported preset is English vertical",
    )
    require(
        b["voice"] in VOICES and b["captions"] in MODES,
        "Check voice and captions",
    )
    require(
        b["review"] in ("agent", "user")
        and type(b["effects"]) is bool
        and type(b["hard_limit"]) is bool,
        "Check review and sound options",
    )
    require(
        0 <= b["music"] <= 2
        and 0.1 <= b["tail"] <= 10
        and b["target_seconds"] > 0
        and 0.65 <= b["speed"] <= 1.4,
        "Invalid production settings",
    )
    for k in ("topic", "audience", "style", "delivery", "source"):
        require(b[k].strip(), f"Missing {k}")
    require(
        lines and len({x["id"] for x in lines}) == len(lines),
        "Write story.json with unique beat IDs",
    )
    for x in lines:
        require(
            re.fullmatch(r"[a-z][a-z0-9_-]*", x["id"]) and x["text"].strip(),
            "Invalid line",
        )
        require(
            x.get("voice", b["voice"]) in VOICES
            and 0.65 <= x.get("speed", b["speed"]) <= 1.4
            and 0 <= x.get("pause", 0) <= 10,
            "Invalid line settings",
        )
        shots, faces = x.get("shot", []), x.get("expression", [])
        shots = [shots] if isinstance(shots, str) else shots
        faces = list(faces.values()) if isinstance(faces, dict) else faces
        faces = [faces] if isinstance(faces, str) else faces
        require(
            isinstance(shots, list) and all(s in SHOTS for s in shots),
            f"Unknown shot in {x['id']}. Use " + ", ".join(SHOTS),
        )
        require(
            isinstance(faces, list) and all(e in EXPRESSIONS for e in faces),
            f"Unknown expression in {x['id']}. Use " + ", ".join(EXPRESSIONS),
        )
        require(
            all(
                isinstance(x.get(k, ""), str) for k in ("subject", "action", "sound")
            )
            and type(x.get("seconds", 1.0)) in (int, float)
            and x.get("seconds", 1) > 0,
            f"Invalid direction in {x['id']}",
        )


def spoken(lines):
    """Only what the voice needs, so direction edits keep the recorded take."""
    return [{k: v for k, v in x.items() if k not in DIRECTION} for x in lines]


def story_notes(b, lines, measured=None):
    """Mechanical script checks. They flag, never pass, a story. See references/story-longform.md."""
    target, notes = b["target_seconds"], []
    est = story_seconds(lines, b["speed"], b["tail"])
    each = [story_seconds([x], x.get("speed", b["speed"]), 0) for x in lines]
    if each[0] > 5:
        notes.append(
            f"Opening beat {lines[0]['id']} reads about {each[0]:.0f} s. Land the hook image or question inside 3 s."
        )
    for x, s in zip(lines, each):
        if s - x.get("pause", 0) > 8:
            notes.append(
                f"Beat {x['id']} speaks for about {s - x.get('pause', 0):.0f} s. Split it. No single angle or thought should run past 8 s."
            )
    if b["hard_limit"] and est > target:
        notes.append(
            f"Estimated {est:.0f} s exceeds the hard limit of {target} s. Simplify the setup and keep the ending."
        )
    if target >= 45 and len(lines) < target / 8:
        notes.append(
            f"{len(lines)} beats for {target} s. Plan at least {-(-target // 8)} so every beat can carry its own shot and turn."
        )
    if target < LONG:
        return notes
    if est < 0.85 * target:
        notes.append(
            f"Script estimates {est:.0f} s against a {target} s target. Add a missing story step (escalation, turn, payoff). Never pad or slow the voice."
        )
    if measured is not None and measured < 0.85 * target:
        notes.append(
            f"Recorded film runs {measured:.0f} s against a {target} s target. Develop the story or tell the creator the real length."
        )
    plan = [[x["shot"]] if isinstance(x.get("shot"), str) else x.get("shot", []) for x in lines]
    missing = [
        x["id"] for x in lines
        if not all(x.get(k) for k in ("shot", "subject", "expression", "action"))
    ]
    if missing:
        notes.append(
            f"{len(missing)} of {len(lines)} beats lack shot, subject, expression or action: "
            + ", ".join(missing[:8]) + ("..." if len(missing) > 8 else "")
        )
        return notes
    used = {s for p in plan for s in p}
    faces = set()
    for x in lines:
        e = x["expression"]
        faces.update(e.values() if isinstance(e, dict) else [e] if isinstance(e, str) else e)
    if not used & {"establishing", "wide"}:
        notes.append("No establishing or wide shot. Give every location one.")
    if not used & {"close_up", "extreme_close_up"}:
        notes.append("No close-up. Put one on every emotional turn.")
    if len(used) < 6:
        notes.append(f"Only {len(used)} shot types across {len(lines)} beats. Vary the coverage.")
    if len(faces - {"neutral", "talk", "blink"}) < 4:
        notes.append("Fewer than four distinct emotions. Give the cast a change to play.")
    for i in range(len(plan) - 2):
        if plan[i] == plan[i + 1] == plan[i + 2]:
            notes.append(
                f"Beats {lines[i]['id']} to {lines[i + 2]['id']} repeat the shot {'+'.join(plan[i])}. Change angle, size or subject."
            )
            break
    return notes


def story_report(b, lines, measured=None):
    words = sum(len(x["text"].split()) for x in lines)
    est = story_seconds(lines, b["speed"], b["tail"])
    print(
        f"{len(lines)} beats, {words} words, estimated {est:.0f} s"
        + (f", recorded {measured:.1f} s" if measured is not None else "")
        + f", target {b['target_seconds']} s"
    )
    for note in story_notes(b, lines, measured):
        print("Story note:", note)


def doctor():
    for exe in ("ffmpeg", "ffprobe"):
        sp.run([exe, "-version"], stdout=sp.DEVNULL, check=True)
    require(
        "libx264"
        in sp.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True),
        "Need libx264",
    )
    import moderngl

    ctx = moderngl.create_standalone_context(require=330)
    print("OpenGL", ctx.info["GL_RENDERER"], flush=True)
    ctx.release()
    sp.run([VOICE, "-B", ROOT / "scripts/speak.py", "--check"], check=True)
    print("Runtime ready. Voice downloads are checked during synthesis.")


def voice(d, b, lines):
    casting = [resolve(b, line) for line in lines]
    sig = key(spoken(lines), casting, {model: adapter_hash(model) for _, model, _, _ in casting},
              digest(ROOT / "scripts/speak.py"), digest(ROOT / "voices.py"))
    out = d / "audio"
    if out.exists():
        info = read(out / "take.json")
        if info["key"] == sig and all(
            digest(out / p) == h for p, h in info["files"].items()
        ):
            return
    with tempfile.TemporaryDirectory(dir=d) as name:
        tmp = Path(name)
        sp.run([VOICE, ROOT / "scripts/speak.py", d, tmp], check=True)
        write(tmp / "take.json", dict(key=sig, files=hashes(tmp)))
        if out.exists():
            archive = d / "takes"
            archive.mkdir(exist_ok=True)
            out.rename(archive / ("take-" + str(len(list(archive.iterdir())) + 1)))
            if (d / "captions.json").exists():
                (d / "captions.json").rename(
                    archive / f"captions-{len(list(archive.iterdir()))}.json"
                )
        tmp.rename(out)


def auto_captions(c):
    return dict(
        language="en",
        reviewed=False,
        cues=[
            dict(
                startMs=round(x["start"] * 1000),
                endMs=round(x["end"] * 1000),
                spoken=x["text"],
                en=x["text"],
            )
            for x in c.beats.values()
        ],
    )


def stage(d, label, sig, action):
    dest = d / label / sig[:16]
    mark = dest / ".built.json"
    if mark.exists():
        state = read(mark)
        if state["key"] == sig and all(
            (dest / p).is_file() and digest(dest / p) == h
            for p, h in state["files"].items()
        ):
            print("Reusing", dest)
            return dest
        raise ValueError(
            f"Changed files in {dest}. Preserve those changes by moving the folder before rebuilding."
        )
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        action(Path(tmp))
        write(Path(tmp) / ".built.json", dict(key=sig, files=hashes(Path(tmp))))
        for p in sorted(Path(tmp).iterdir(), key=lambda p: p.name.startswith(".")):
            p.replace(dest / p.name)
    print("Built", dest)
    return dest


def run(d, cmd, shot=None):
    b, lines = read(d / "brief.json"), read(d / "story.json")
    validate(b, lines)
    if cmd == "story":
        return story_report(b, lines)
    import studio

    voice(d, b, lines)
    c = Clock(d)
    caps = d / "captions.json"
    if not caps.exists():
        write(caps, auto_captions(c))
    print(f"{c.frames} frames, {c.length:.3f} seconds", flush=True)
    story_report(b, lines, c.length)
    if cmd == "voice":
        return
    scene = runpy.run_path(str(d / "scene.py"))["build"](c)
    require(
        len(scene.frames()) == c.frames and scene.audio_start == 0,
        "Use clock.length with no audio offset",
    )
    require(all(0 <= t < c.length for t, _ in scene.cues), "Sound cue outside timeline")
    plan = dict(
        frames=c.frames,
        cast=[vars(s) for s in scene.cast],
        cues=scene.cues,
        shots=[
            dict(
                name=s.name,
                first=scene.frames(s.name).start,
                stop=scene.frames(s.name).stop,
                keys=s.keys,
                light=s.light,
            )
            for s in scene.shots
        ],
    )
    write(d / "timeline.json", plan)
    art = hashes(d / "art")
    visual = key(
        digest(d / "scene.py"),
        art,
        plan,
        hashes(d / "audio"),
        {k: v for k, v in hashes(ROOT / "engine").items() if not k.endswith(".md")},
        digest(ROOT / "timeline.py"),
        b["style"],
    )
    shot = shot or b.get("proof_shot", scene.shots[0].name)
    who = b["review"]
    ending = studio.ending_frames(scene, c)
    proof = stage(
        d, "proofs", key(visual, shot, ending.start, who, digest(ROOT / "studio.py")),
        lambda p: studio.proof(scene, p, shot, ending, d / "audio/voice.wav"),
    )
    gate = proof / "review.json"
    if not gate.exists():
        write(gate, dict(reviewer=who, approved=False, **dict.fromkeys(PROOF_CHECKS, "")))
    if cmd == "proof":
        print(f"Ending from {ending.start / scene.fps:.3f}s with dry voice:", proof / "ending.mp4")
        print("Review", gate)
        return
    require(
        digest(d / "scene.py") != digest(ROOT / "templates/scene.py"),
        "Replace the rehearsal with an original scene before rendering",
    )
    validate_proof(read(gate), who, gate)
    if b["captions"] == "phrases":
        with tempfile.TemporaryDirectory() as tmp:
            studio.english.prepare(caps, c.frames, Path(tmp), draft=True)
    sound = stage(
        d,
        "sound",
        key(
            visual,
            b["music"],
            b["effects"],
            hashes(d / "assets"),
            read(d / "sound.json") if (d / "sound.json").exists() else [],
            digest(ROOT / "studio.py"),
        ),
        lambda p: studio.stems(scene, c, p),
    )
    picture = stage(d, "picture", visual, lambda p: studio.render(scene, p))
    if cmd == "render":
        return
    sig = key(
        visual,
        hashes(picture),
        hashes(sound),
        b["captions"],
        read(caps)["cues"] if b["captions"] in ("phrases", "srt") else "",
        digest(ROOT / "scripts/finish.py"),
        digest(ROOT / "scripts/english.py"),
    )
    export = stage(
        d,
        "exports",
        sig,
        lambda p: studio.master(scene, c, picture / "clean.mp4", sound, p),
    )
    review = export / "review.json"
    if not review.exists():
        write(
            review,
            dict(master=digest(export / "film.mp4"), checks={k: "" for k in CHECKS}),
        )
    write(
        d / "latest.json",
        {
            k: str(p.relative_to(d))
            for k, p in dict(
                proof=proof, picture=picture, sound=sound, export=export
            ).items()
        },
    )
    print("Playback review", review)
    if cmd == "release":
        validate_review(read(review), digest(export / "film.mp4"))
        if b["captions"] in ("phrases", "srt"):
            require(read(caps).get("reviewed") is True, "Complete the caption review")
        require((d / "credits.md").read_text().strip(), "Complete credits")
        archive = d / f"release-{sig[:16]}.zip"
        with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
            for folder in (
                export,
                picture,
                sound,
                proof,
                d / "art",
                d / "audio",
                d / "assets",
            ):
                for rel in hashes(folder):
                    z.write(folder / rel, (folder / rel).relative_to(d))
            for name in (
                "story.json",
                "brief.json",
                "timeline.json",
                "sound.json",
                "captions.json",
                "latest.json",
                "credits.md",
                "episode.md",
                "scene.py",
            ):
                path = d / name
                if path.is_file():
                    z.write(path, path.name)
            z.writestr(
                "REBUILD.md",
                "Install the accompanying VidGen skill. Open latest.json to locate the active media. Run python3 run.py finish PROJECT from the skill directory to rebuild from the stored take. Review the new output before distribution.",
            )
        print("Released", archive)


def require_evidence(record, fields, location):
    for k in fields:
        value = record.get(k)
        evidence = value.strip() if isinstance(value, str) else ""
        require(
            len(evidence) >= 12
            and not evidence.lower().startswith(
                ("pending", "failed", "todo", "unchecked")
            ),
            f"Pending review of {k} in {location}",
        )


def validate_proof(decision, who, gate):
    require(
        decision.get("reviewer") == who and decision.get("approved") is True,
        f"Pending {who} proof review in {gate}",
    )
    require_evidence(decision, PROOF_CHECKS, gate)


def validate_review(review, h):
    require(review["master"] == h, "Master changed")
    require_evidence(review["checks"], CHECKS, "export review.json")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__,
        epilog="assets [KEY] lists or inspects shared assets. test runs the offline suites. "
        "library runs tests and refreshes the offline dashboard. "
        "story checks a project's script and beat plan without recording.",
    )
    ap.add_argument(
        "command",
        choices="assets test library doctor init example story voice proof render finish release".split(),
    )
    ap.add_argument("project", type=Path, nargs="?", help="Project directory or asset key")
    ap.add_argument("--json", action="store_true", help="Machine-readable output for assets")
    ap.add_argument("--brief", type=Path)
    ap.add_argument("--shot")
    ap.add_argument("--short", action="store_true", help="With example: the 16 second film")
    a = ap.parse_args()
    if a.json and a.command != "assets":
        ap.error("--json is only valid for assets")
    if a.command == "assets":
        from library import inventory

        entries = inventory(str(a.project) if a.project else None)
        if a.json:
            print(json.dumps(entries, indent=2))
        elif a.project:
            entry = entries[0]
            print(entry["name"], "·", entry["group"])
            print(entry["note"], entry["code"], sep="\n\n")
        else:
            for entry in entries:
                print(f"{entry['group']:14} {entry['key']:20} {entry['name']}")
        return
    if a.command in ("test", "library"):
        if a.project or a.shot or a.brief:
            ap.error(f"{a.command} takes no project, --brief or --shot")
        for folder, pattern in (("tests", "test_*.py"), ("scripts", "*_test.py")):
            sp.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", folder, "-p", pattern],
                cwd=ROOT, check=True,
            )
        if a.command == "library":
            if any(not sample_path(p).is_file() for p in VOICES.values()):
                require(Path(VOICE).is_file(), "New voice samples need full setup_runtime.py")
                sp.run([VOICE, "-B", ROOT / "scripts/speak.py", "--samples"], check=True)
            from library import build

            build()
        return
    if a.command == "doctor":
        return doctor()
    if not a.project:
        ap.error("Provide a project folder")
    d = a.project.resolve()
    if a.command in ("init", "example"):
        require(not d.is_relative_to(ROOT), "Keep projects outside the skill, e.g. ../projects/my-film")
        require(not d.exists(), "Choose a new project folder")
        if a.command == "example":
            shutil.copytree(ROOT / "examples" / ("scarf" if a.short else "longform"), d)
            (d / "credits.md").touch()
        else:
            b = read(a.brief) if a.brief else intake()
            d.mkdir(parents=True)
            write(d / "brief.json", b)
            write(d / "story.json", [])
            shutil.copyfile(ROOT / "templates/episode.md", d / "episode.md")
            (d / "credits.md").touch()
            shutil.copyfile(ROOT / "templates/scene.py", d / "scene.py")
        for name in ("assets", "art"):
            (d / name).mkdir(exist_ok=True)
        write(d / "sound.json", [])
        print(d)
    else:
        run(d, a.command, a.shot)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, sp.CalledProcessError) as exc:
        sys.exit(f"VidGen stopped: {exc}")
