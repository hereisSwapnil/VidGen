"""Kokoro synthesis worker. Run with the private speech interpreter."""

import json
import os
import shutil
import sys
import tempfile
from contextlib import contextmanager
from importlib import import_module
from pathlib import Path

import espeakng_loader
import numpy as np
import soundfile as sf
from misaki.espeak import EspeakFallback, EspeakWrapper

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from voices import VOICES, resolve, sample_path

RATE = 24000


def generate(model, text, speaker, speed):
    return import_module("models." + model).generate(text, speaker, speed)


def samples():
    for p in VOICES.values():
        path = sample_path(p)
        if path.exists():
            continue
        path.parent.mkdir(exist_ok=True)
        pcm = np.concatenate(
            [
                chunk
                for chunk, _ in generate(
                    p["model"], p["sample"], p["speaker"], p["speed"]
                )
            ]
        )
        if not np.isfinite(pcm).all() or not np.any(pcm):
            raise ValueError(f"Invalid sample for {p['id']}")
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            draft = Path(tmp) / path.name
            sf.write(draft, pcm, RATE, subtype="PCM_16")
            draft.replace(path)
        print("Generated", path, flush=True)


@contextmanager
def speech_data():
    """Keep eSpeak's native data path short, even in deeply nested installs."""
    data = Path(espeakng_loader.get_data_path()).resolve()
    # Leave room in the native path buffer for individual data filenames.
    if len(os.fsencode(data)) <= 128:
        yield
        return
    with tempfile.TemporaryDirectory(dir="/tmp" if os.name == "posix" else None) as tmp:
        alias = Path(tmp) / "espeak-ng-data"
        try:
            alias.symlink_to(data, target_is_directory=True)
        except OSError:
            # Windows can require special privileges for directory symlinks.
            shutil.copytree(data, alias)
        # The wrapper resolves its argument. Let eSpeak append the subdirectory.
        EspeakWrapper.set_data_path(tmp)
        try:
            yield
        finally:
            EspeakWrapper.set_data_path(str(data))


def speak(brief, lines, dest):
    chunks, words, beats = [], [], []
    cursor = 0
    for line in lines:
        start = cursor
        voice, model, speaker, speed = resolve(brief, line)
        first = len(words)
        for audio, tokens in generate(model, line["text"], speaker, speed):
            if not np.isfinite(audio).all():
                raise ValueError("Invalid samples")
            for word, start_ts, end_ts in tokens:
                if start_ts is None or end_ts is None:
                    if any(c.isalnum() for c in word):
                        raise ValueError(
                            f"Missing timing for {word!r}. Rephrase the line."
                        )
                    continue
                a = max(cursor / RATE + start_ts, words[-1]["e"] if words else 0)
                b = min(cursor / RATE + end_ts, (cursor + len(audio)) / RATE)
                if b <= a:
                    continue
                words.append(
                    {
                        "w": word,
                        "s": round(a, 5),
                        "e": round(b, 5),
                        "beat": line["id"],
                    }
                )
            chunks.append(audio)
            cursor += len(audio)
        if first == len(words):
            raise ValueError("No timed tokens for " + line["id"])
        beats.append(
            {
                "id": line["id"],
                "text": line["text"],
                "voice": voice,
                "model": model,
                "speaker": speaker,
                "speed": speed,
                "start": start / RATE,
                "end": cursor / RATE,
                "first": first,
                "stop": len(words),
            }
        )
        pause = round(line.get("pause", 0) * RATE)
        chunks.append(np.zeros(pause, dtype=np.float32))
        cursor += pause
    pcm = np.concatenate(chunks)
    sf.write(
        dest / "voice.wav",
        pcm / max(1.0, abs(pcm).max() * 1.01),
        RATE,
        subtype="PCM_16",
    )
    for name, data in (("words", words), ("beats", beats)):
        (dest / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf8")


if __name__ == "__main__":
    with speech_data():
        if sys.argv[1:] == ["--check"]:
            from importlib.metadata import version

            import en_core_web_sm

            import_module("models.kokoro")
            en_core_web_sm.load()
            if not any(EspeakFallback(False).backend.phonemize(["hello"])):
                sys.exit("eSpeak failed the English pronunciation check")
            print("Kokoro", version("kokoro"), "and English pronunciation ready")
        elif sys.argv[1:] == ["--samples"]:
            samples()
        else:
            src, dest = map(Path, sys.argv[1:])
            speak(
                *(
                    json.loads((src / f"{f}.json").read_text(encoding="utf8"))
                    for f in ("brief", "story")
                ),
                dest,
            )
