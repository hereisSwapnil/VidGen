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


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sample", type=Path)
    cli.add_argument("recording", type=Path)
    cli.add_argument("draft", type=Path)
    cli.add_argument("--holds", type=float, default=0)
    args = cli.parse_args()
    length = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams",
        "a:0", "-show_entries", "stream=duration", "-of", "csv=p=0", args.recording])
    data = estimate(args.sample.read_text(encoding="utf-8"), float(length),
                    args.draft.read_text(encoding="utf-8"), args.holds)
    print(json.dumps(data, indent=2))
