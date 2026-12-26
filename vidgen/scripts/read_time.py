"""Estimate spoken duration from an audition, with separate demonstration holds."""
import argparse
from pathlib import Path
import json
import math
import subprocess


def estimate(sample, seconds, draft, holds):
    counts = [len(t.split()) for t in (sample, draft)]
    if min(counts) < 1 or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Use complete, nonempty spoken texts and a real audition")
    if not math.isfinite(holds) or holds < 0:
        raise ValueError("Additional holds must be finite and nonnegative")
    read = seconds * counts[1] / counts[0]
    return dict(sample_words=counts[0], sample_seconds=round(seconds, 2),
                draft_words=counts[1], estimated_read_seconds=round(read, 2),
                extra_silence_seconds=holds, estimated_total_seconds=round(read+holds, 2))


# Planning constants fitted to this skill's own Kokoro takes. A beat is one
# synthesis segment. It carries about GAP seconds of lead-in and release and
# speaks PACE words per second at speed 1.0. references/runtime.md lists the
# takes and the error of this fit. The recorded take always replaces it.
PACE = 3.6
GAP = 0.6


def story_seconds(lines, speed, tail=0.0):
    """Estimate story.json beats: speech, segment gaps, written pauses, final hold."""
    total = tail
    for line in lines:
        words = len(line["text"].split())
        total += GAP + words / (PACE * line.get("speed", speed)) + line.get("pause", 0)
    return round(total, 2)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sample", type=Path, help="spoken text of the audition, or a story.json with --story")
    cli.add_argument("recording", type=Path, nargs="?")
    cli.add_argument("draft", type=Path, nargs="?")
    cli.add_argument("--holds", type=float, default=0)
    cli.add_argument("--story", action="store_true",
                     help="estimate a story.json before any recording exists")
    cli.add_argument("--speed", type=float, default=0.95)
    cli.add_argument("--tail", type=float, default=0.6)
    args = cli.parse_args()
    if args.story:
        beats = json.loads(args.sample.read_text(encoding="utf-8"))
        words = sum(len(b["text"].split()) for b in beats)
        print(json.dumps(dict(beats=len(beats), words=words,
              written_pauses=round(sum(b.get("pause", 0) for b in beats), 2),
              estimated_total_seconds=story_seconds(beats, args.speed, args.tail)), indent=2))
        raise SystemExit
    if not (args.recording and args.draft):
        cli.error("Give the audition text, its recording and the draft, or use --story")
    length = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams",
        "a:0", "-show_entries", "stream=duration", "-of", "csv=p=0", args.recording])
    data = estimate(args.sample.read_text(encoding="utf-8"), float(length),
                    args.draft.read_text(encoding="utf-8"), args.holds)
    print(json.dumps(data, indent=2))
