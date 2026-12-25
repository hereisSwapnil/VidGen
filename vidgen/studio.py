"""VidGen shot rendering, sound editing and mastering."""

import subprocess as sp
import cv2
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from engine.renderer import Renderer
from engine.checks import check
from engine.review import grid, sheet
from engine.audio import mix, _meter
from timeline import read
from scripts import finish, english


def plates(renderer, frames, target):
    w, h = renderer.w, renderer.h
    temp = target.with_suffix(".partial.mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{w}x{h}",
        "-r",
        "30",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "fast",
        "-crf",
        "15",
        temp,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for i, f in enumerate(frames):
            if i % 60 == 0:
                print(f"Frame {i + 1} of {len(frames)}", flush=True)
            proc.stdin.write(renderer.draw(f).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Picture encoder failed")
    temp.replace(target)


def ending_frames(scene, clock):
    """Include the final hold and start on a spoken beat, or earlier for a long reveal."""
    cutoff = max(0, clock.frames - 12 * scene.fps)
    start = max(
        (int(b["start"] * scene.fps) for b in clock.beats.values()
         if b["start"] * scene.fps <= cutoff),
        default=0,
    )
    if clock.brief.get("ending_shot"):
        start = min(start, scene.frames(clock.brief["ending_shot"]).start)
    return range(start, clock.frames)


def ending_preview(renderer, frames, voice, dest):
    """Use the dry take so the director can compare the same cut muted and voiced."""
    silent = dest / "ending-silent.mp4"
    plates(renderer, frames, silent)
    sp.run(
        [
            "ffmpeg", "-v", "error", "-n", "-i", silent,
            "-ss", str(frames.start / 30), "-i", voice,
            "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-af", "apad", "-t", str(len(frames) / 30), "-c:a", "aac",
            dest / "ending.mp4",
        ],
        check=True,
    )
    silent.unlink()


def proof(scene, dest, shot, ending, voice):
    r = Renderer(scene, 540, [])
    try:
        items = []
        for s in scene.shots:
            frames = scene.frames(s.name)
            for f in [frames[0], frames[len(frames) // 2], frames[-1]]:
                items.append(
                    (f"{s.name} {f}", cv2.resize(r.draw(f, still=True), (252, 448)))
                )
        for i in range(0, len(items), 18):
            grid(items[i : i + 18], dest / f"board-{i // 18 + 1}.jpg", 6)
        plates(r, scene.frames(shot), dest / "proof.mp4")
        if not check(r, dest)["passed"]:
            raise ValueError("Check failed. See checks.json")
        ending_preview(r, ending, voice, dest)
    finally:
        r.ctx.release()


def render(scene, dest):
    r = Renderer(scene, 1080, [])
    try:
        plates(r, scene.frames(), dest / "clean.mp4")
    finally:
        r.ctx.release()


def stems(scene, clock, dest):
    from engine.audio.assets import BEDS, bed

    sr = 48000
    scene.music = clock.brief["music"]
    if not clock.brief["effects"]:
        scene.cues = []
    dialogue, music, effects = mix(
        scene, clock.project / "audio/voice.wav", scene.frames(), None, split=True
    )
    ambience = np.zeros_like(effects)
    tracks = dict(dialogue=dialogue, score=music, effects=effects, ambience=ambience)
    cues = clock.project / "sound.json"
    events = read(cues) if cues.exists() else []
    if any(
        event["stem"] == "score" and event.get("replace") is True for event in events
    ):
        music.fill(0)
    for event in events:
        stem = event["stem"]
        if stem not in ("score", "effects", "ambience"):
            raise ValueError("Invalid stem")
        if (stem == "score" and not scene.music) or (
            stem != "score" and not clock.brief["effects"]
        ):
            continue
        if "asset" in event:
            key = event["asset"]
            if key not in BEDS or BEDS[key][1] != stem or "file" in event:
                raise ValueError(f"Invalid {stem} asset {key}")
            at = round(sr * event.get("at", 0))
            if not 0 <= at < len(music):
                raise ValueError("Invalid sound start")
            gain = 10 ** (event.get("db", 0) / 20)
            if stem == "score":
                gain *= scene.music
            samples = bed(key, (len(music) - at) / sr)
            tracks[stem][at:at + len(samples)] += samples * gain
            continue
        root = (clock.project / "assets").resolve()
        src = (root / event["file"]).resolve()
        if not src.is_relative_to(root) or not src.is_file():
            raise ValueError("Sound must be in project assets")
        samples = sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                src,
                "-ac",
                "2",
                "-ar",
                "48000",
                "-f",
                "f32le",
                "-",
            ]
        )
        audio = np.frombuffer(samples, "<f4").reshape(-1, 2)
        at = round(sr * event["at"])
        if at < 0 or at >= len(music):
            raise ValueError("Invalid sound start")
        n = min(len(audio), len(music) - at)
        gain = 10 ** (event.get("db", -10) / 20)
        if stem == "score":
            gain *= scene.music
        tracks[stem][at : at + n] += audio[:n] * gain
    envelope = uniform_filter1d(maximum_filter1d(abs(dialogue[:, 0]), 4801), 4801)
    music *= np.interp(envelope, [0, 0.09], [1, 0.48])[:, None]
    for name, data in tracks.items():
        data[-2400:] *= np.linspace(1, 0, 2400)[:, None]
        wavfile.write(dest / f"{name}.wav", sr, data.astype("float32"))
    out = sum(tracks.values())
    for _ in range(4):
        level, _ = _meter(
            ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-"],
            out.astype("<f4").tobytes(),
        )
        out *= 10 ** ((-15 - level) / 20)
        peaks = maximum_filter1d(np.max(abs(out), axis=1), 1201)
        out *= uniform_filter1d(np.minimum(1, 0.74 / np.maximum(peaks, 0.0001)), 741)[
            :, None
        ]
    wavfile.write(dest / "mix.wav", sr, out.astype("float32"))


def subtitles(clock, dest):
    mode = clock.brief["captions"]
    if mode == "none":
        return None
    if mode == "words":
        groups = word_groups(clock)
        cues = [(round(x["s"] * 1000), round(x["e"] * 1000), x["w"]) for x in groups]
    else:
        doc = read(clock.project / "captions.json")
        cues = [(x["startMs"], x["endMs"], x["en"]) for x in doc["cues"]]
    srt = dest / "film.en.srt"
    srt.write_text(
        "\n".join(
            f"{i}\n{english.stamp(a)} --> {english.stamp(b)}\n{text}\n"
            for i, (a, b, text) in enumerate(cues, 1)
        ),
        encoding="utf8",
    )
    finish.cues(srt, clock.frames)
    return srt


def master(scene, clock, picture, sound, dest):
    from types import SimpleNamespace

    mode = clock.brief["captions"]
    target = dest / "film.mp4"
    premix = sound / "mix.wav"
    if mode == "phrases":
        finish.build(
            SimpleNamespace(
                picture=picture,
                mix=premix,
                translation=clock.project / "captions.json",
                output=target,
                draft=True,
            )
        )
        srt = dest / "film.en.srt"
    else:
        srt = subtitles(clock, dest)
        if mode == "words":
            from engine.export import caption

            cap = cv2.VideoCapture(str(picture))

            class Overlay:
                w, h = 1080, 1920

                def draw(self, f):
                    ok, frame = cap.read()
                    if not ok:
                        raise ValueError("Missing source frame")
                    caption(frame, f / 30, groups)
                    return frame

            groups = word_groups(clock)
            try:
                picture = dest / "words.mp4"
                plates(Overlay(), scene.frames(), picture)
            finally:
                cap.release()
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-n",
                "-i",
                picture,
                "-i",
                premix,
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                target,
            ],
            check=True,
        )
        if mode == "words":
            picture.unlink()
    finish.verify(target, srt, clock.frames)
    sheet(target)
    r = Renderer(scene, 540, [])
    try:
        if not check(r, dest, target)["passed"]:
            raise ValueError("See encoded checks.json")
    finally:
        r.ctx.release()


def word_groups(clock):
    groups = []
    for w in clock.words:
        if not any(c.isalnum() for c in w["w"]) and groups:
            groups[-1]["w"] += w["w"]
            groups[-1]["e"] = w["e"]
        else:
            groups.append(w.copy())
    return groups
