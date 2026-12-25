"""US English Kokoro adapter. Yield mono 24 kHz PCM and local word timings."""
from functools import cache

from kokoro import KPipeline


@cache
def pipeline():
    return KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device="cpu")


def generate(text, speaker, speed):
    for result in pipeline()(text, voice=speaker, speed=speed):
        yield result.audio.detach().cpu().numpy().reshape(-1), [
            (token.text, token.start_ts, token.end_ts) for token in result.tokens or []
        ]
