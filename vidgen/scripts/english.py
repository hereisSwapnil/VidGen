"""Reviewed meaning units -> English subtitles and transparent text layers."""
import json
import math
from pathlib import Path
import unicodedata

from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[1] / "fonts" / "Inter-Bold.ttf"


def stamp(ms):
    minutes, ms = divmod(ms, 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{ms//1000:02},{ms%1000:03}"


def layout(value, font):
    # An explicit break protects names and semantic groups.
    words = value.split()
    options = [value.splitlines()]
    if "\n" not in value:
        options += [[" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))]
    def width(lines):
        return max(font.getlength(line) for line in lines)
    for lines in sorted(options, key=lambda x: (len(x), width(x))):
        if len(lines) <= 2 and width(lines) <= 832:
            return lines
    raise ValueError("Split this cue at a meaning boundary: " + value)


def prepare(path, frames, root, draft=False):
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("language") != "en" or (not draft and doc.get("reviewed") is not True) or not doc.get("cues"):
        raise ValueError("Supply complete English cues reviewed against the locked voice")
    font = ImageFont.truetype(str(FONT), 58)
    missing = bytes(font.getmask(chr(0x10ffff)))
    blocks, windows = [], []
    previous = 0
    for i, cue in enumerate(doc["cues"], 1):
        a, b, value = cue["startMs"], cue["endMs"], cue["en"]
        lane = cue.get("lane", "lower")
        if not (type(a) is type(b) is int and previous <= a < b and
                b <= round(frames*1000/30) and lane in ("upper", "lower")):
            raise ValueError(f"Check cue {i} timing or placement")
        if not cue["spoken"].strip() or not value.strip() or any(
                c.isalpha() and "LATIN" not in unicodedata.name(c, "") for c in value):
            raise ValueError(f"Review English translation for cue {i}")
        if any(c in value for c in "<>{}\\") or any(
                c != "\n" and not c.isprintable() for c in value):
            raise ValueError(f"Plain text only in cue {i}")
        value = "\n".join(" ".join(line.split()) for line in value.split("\n"))
        if any(not line for line in value.split("\n")) or b-a < max(800, len(value)*50):
            raise ValueError(f"Empty or too fast at cue {i}. Rephrase or retime.")
        if any(bytes(font.getmask(c)) == missing for c in set(value) if not c.isspace()):
            raise ValueError(f"Missing font glyph at cue {i}")
        text = "\n".join(layout(value, font))
        image = Image.new("RGBA", (1080, 220))
        draw = ImageDraw.Draw(image)
        style = dict(font=font, spacing=6, align="center", stroke_width=5)
        x, y, r, d = draw.multiline_textbbox((0, 0), text, **style)
        if r-x > 860 or d-y > 196:
            raise ValueError(f"Unsafe text bounds at cue {i}")
        draw.multiline_text((508-(x+r)/2, 110-(y+d)/2), text, fill="white",
                            stroke_fill="#10131c", **style)
        layer = root / f"text-{i}.png"
        image.save(layer)
        windows.append((math.ceil(a*30/1000), math.ceil(b*30/1000), lane, layer))
        blocks.append(f"{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n")
        previous = b
    return windows, "\n".join(blocks)
