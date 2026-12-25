"""Shared voice discovery, casting and sample invalidation."""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VOICES = {}
CAST = {}
for path in sorted((ROOT / "voices").glob("*.json")):
    preset = json.loads(path.read_text(encoding="utf8"))
    key = preset["id"]
    model = preset["model"]
    if key != path.stem or not all(
        re.fullmatch("[a-z][a-z0-9_]*", x) for x in (key, model)
    ):
        raise ValueError(f"Invalid voice or model ID in {path}")
    adapter = ROOT / "models" / f"{model}.py"
    if not adapter.is_file() or not 0.65 <= preset["speed"] <= 1.4:
        raise ValueError(f"Check model and speed in {path}")
    if not all(preset[k].strip() for k in ("name", "speaker", "sample", "note")):
        raise ValueError(f"Missing voice metadata in {path}")
    roles = preset.get("characters", [])
    if not isinstance(roles, list) or not all(isinstance(x, str) and x for x in roles):
        raise ValueError(f"Expected a list of character keys in {path}")
    VOICES[key] = preset
    for role in roles:
        if role in CAST:
            raise ValueError(f"Duplicate voice assignment for {role}")
        CAST[role] = key


def resolve(brief, line):
    key = line.get("voice") or CAST.get(line.get("character"), brief["voice"])
    if key not in VOICES:
        raise ValueError(f"Unknown voice {key}")
    p = VOICES[key]
    speed = line.get("speed", p["speed"] if key != brief["voice"] else brief["speed"])
    return key, p["model"], p["speaker"], speed


def adapter_hash(model):
    return hashlib.sha256(
        (ROOT / "models" / f"{model}.py").read_text(encoding="utf8").encode()
    ).hexdigest()


def sample_path(p):
    fields = [p[k] for k in ("model", "speaker", "sample", "speed")]
    tag = hashlib.sha256(
        json.dumps(fields + [adapter_hash(p["model"])]).encode()
    ).hexdigest()[:12]
    return ROOT / "samples" / f"{p['id']}-{tag}.wav"
