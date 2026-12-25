import json, math, wave


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p, x):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(
        json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    tmp.replace(p)


class Clock:
    def __init__(self, project):
        self.project = project
        self.brief = read(project / "brief.json")
        a = project / "audio"
        self.beats = {b["id"]: b for b in read(a / "beats.json")}
        self.words = read(a / "words.json")
        with wave.open(str(a / "voice.wav")) as f:
            self.seconds = f.getnframes() / f.getframerate()
        self.frames = math.ceil((self.seconds + self.brief["tail"]) * 30)
        self.length = self.frames / 30
        last = 0
        for w in self.words:
            if not last <= w["s"] < w["e"] <= self.seconds + 0.001:
                raise ValueError(f"Check token {w}")
            last = w["e"]
        if self.brief["hard_limit"] and self.length > self.brief["target_seconds"]:
            raise ValueError(
                "Take exceeds hard limit. Revise the read, never trim the ending."
            )

    def start(self, key):
        return self.beats[key]["start"]

    def word(self, key, word, index=0):
        matches = [
            w["s"]
            for w in self.words
            if w["beat"] == key and w["w"].casefold() == word.casefold()
        ]
        if index >= len(matches):
            raise ValueError(f"Missing anchor {key}/{word}/{index}")
        return matches[index]
