"""Build or inspect a vertical 1080x1920, 30 fps speech-led master. Python 3.10+."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile
from fractions import Fraction

FPS = 30


def probe(path, kind):
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", kind + ":0",
        "-show_streams", "-of", "json", path])
    streams = json.loads(data)["streams"]
    if not streams:
        raise ValueError(f"{path}: missing {kind} stream")
    return streams[0]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def picture(path):
    v = probe(path, "v")
    require((v["width"], v["height"]) == (1080, 1920)
            and Fraction(v["avg_frame_rate"]) == Fraction(v["r_frame_rate"]) == FPS,
            "Supply 1080x1920 30 fps CFR picture")
    require(abs(float(v.get("start_time", 0))) < 1/FPS, "Rebase picture to zero")
    frames = int(v["nb_frames"])
    require(abs(float(v["duration"])*FPS - frames) < 0.51, "Frame count mismatch")
    return v, frames


def check_audio(path, frames, master=False):
    a = probe(path, "a")
    delta = float(a["duration"]) - frames/FPS
    require(abs(float(a.get("start_time", 0))) < 1/FPS, "Rebase audio to zero")
    require(abs(delta) <= (0.05 if master else 0.001),
            f"Audio differs by {delta:.3f}s. Supply a full-length premix.")
    return a


def cues(path, frames):
    result = []
    blocks = path.read_text(encoding="utf-8-sig").strip().split("\n\n")
    for n, block in enumerate(blocks, 1):
        lines = block.splitlines()
        require(3 <= len(lines) <= 4 and lines[0] == str(n)
                and all(line.strip() for line in lines[2:]), f"Invalid caption {n}")
        times = []
        for stamp in lines[1].split(" --> "):
            m = re.fullmatch(r"(\d\d):([0-5]\d):([0-5]\d),(\d{3})", stamp)
            require(m, f"Invalid timestamp {stamp}")
            h, minute, sec, ms = map(int, m.groups())
            times.append(((h*60+minute)*60+sec)*1000+ms)
        start, end = times
        require(start >= (result[-1][1] if result else 0)
                and start < end and end*FPS <= frames*1000+FPS,
                f"Overlap or out of range at cue {n}")
        result.append((start, end))
    return result


def build(args):
    from PIL import Image
    _, frames = picture(args.picture)
    check_audio(args.mix, frames)
    if __package__:
        from .english import prepare
    else:
        from english import prepare
    args.srt = args.output.with_suffix(".en.srt")
    require(not args.output.exists() and not args.srt.exists(), "Use new output paths")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        windows, subtitles = prepare(args.translation, frames, root, draft=getattr(args,"draft",False))
        blank = root / "empty.png"
        timeline = [blank] * frames
        for start, stop, lane, layer in windows:
            with Image.open(layer) as text:
                overlay = Image.new("RGBA", (1080, 1520))
                overlay.paste(text, (0, 0 if lane == "upper" else 1300))
                overlay.save(layer)
            for i in range(start, min(stop, frames)):
                timeline[i] = layer
        # All frames, including gaps, have the same geometry.
        Image.new("RGBA", (1080, 1520)).save(blank)
        for i, card in enumerate(timeline):
            os.link(card, root / f"{i:07}.png")
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
            "-i", args.picture, "-i", args.mix, "-framerate", str(FPS), "-i", root / "%07d.png",
            "-filter_complex", "[0:v][2:v]overlay=0:130[out]",
            "-map", "[out]", "-map", "1:a:0", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "16", "-preset", "medium", "-c:a", "aac", "-ar", "48000",
            "-b:a", "256k", "-movflags", "+faststart", args.output], check=True)
    args.srt.write_text(subtitles, encoding="utf-8")
    return frames


def verify(path, srt, expected):
    v, frames = picture(path)
    require(expected is None or expected == frames, "Unexpected master length")
    a = check_audio(path, frames, True)
    require((v["codec_name"], v["pix_fmt"], a["codec_name"], a["sample_rate"])
            == ("h264", "yuv420p", "aac", "48000"), "Unexpected delivery format")
    windows = cues(srt, frames) if srt is not None else []
    run = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", path,
        "-map", "0:v:0", "-map", "0:a:0", "-af", "ebur128=peak=true",
        "-f", "null", "-"], stderr=subprocess.PIPE, text=True)
    require(run.returncode == 0, run.stderr[-1600:])
    summary = run.stderr.rsplit("Summary:", 1)[-1]
    loudness, peak = [float(re.search(p, summary).group(1)) for p in
                      (r"I:\s+(\S+) LUFS", r"Peak:\s+(\S+) dBFS")]
    require(math.isfinite(peak) and loudness > -70, "Silent audio")
    require(peak <= -1 and -16 <= loudness <= -14,
            f"Remix and verify. Measured {loudness} LUFS, {peak} dBTP")
    print(json.dumps(dict(file=str(path), frames=frames, seconds=frames/FPS,
                          channels=a["channels"], srt_cues=len(windows), LUFS=loudness,
                          true_peak_dBTP=peak, decode="passed",
                          playback="pending", visible_captions="unchecked"), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    for key in ("picture", "mix", "translation", "output"):
        b.add_argument(key, type=Path)
    v = sub.add_parser("verify")
    v.add_argument("output", type=Path)
    v.add_argument("--srt", type=Path, required=True)
    v.add_argument("--frames", type=int)
    args = parser.parse_args()
    expected = build(args) if args.command == "build" else args.frames
    verify(args.output, args.srt, expected)
