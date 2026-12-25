# Editing, sound and release

## Editing and captions

Edit timing by adjusting the performance, camera keys and shot boundaries in scene.py. The timeline file records a generated summary. Do not edit that summary directly. Use phrases for most narration. The runner starts captions.json from full spoken lines. Split at meaning boundaries and adjust startMs, endMs, en, spoken and optional lane (upper or lower) using audio/words.json as a guide. Keep the full thought, avoid spoiling a reveal, and verify timing by ear. A phrase must last at least 800 ms and allow 50 ms per character. Inter Bold layout allows two lines and an 832-pixel width. Check at phone size and keep faces, numbers and hands clear.

Phrases mode uses a common source for the overlay and SRT. Words mode uses the engine's animated Fredoka overlay and generates word-level SRT from the same timing data. The overlay can carry a preceding short article into the next word. SRT only uses captions.json without burning it. None omits both. The review flag on a generated cue sheet starts false. Review it against the final voice. Correct mistakes before release.

## Sound

Use [audio assets](../docs/audio.md) for character voices, shared ambience and score selection.

Dialogue stays dry until the 48 kHz stereo mix. Add scene.cues as pairs of absolute seconds and engine event names. Use step, click, pass, thump, chime, wind, ski, crack or rumble. The internal score is a synthesized pizzicato waltz. Start music around 0.5 and remove it when it competes with speech. The mixer ducks music under the voice and measures the encoded result. For realism use cleared sounds. Log origin, author, terms and modifications in credits.md.

Place audio files in assets. For an optional additional track write sound.json as an array of events such as

~~~json
[
  {"file":"room.wav","stem":"ambience","at":0,"db":-21},
  {"file":"latch.wav","stem":"effects","at":3.45,"db":-10}
]
~~~

An event plays from its beginning and is cropped at the film end. Prepare fades, loops and trims before importing. Stem score adds to the built-in music. To replace the built-in music, put `"replace":true` on a score event and keep the brief music gain above zero. Zero mutes all score events. Listen in mono. Check breaths, impact sync, silence and the last consonant. Dialogue, score, effects and ambience are separate pre-master WAVs. mix.wav includes the master limiter.

## Fixing problems

- Setup failed. Verify uv, internet access for dependencies, Python 3.12, FFmpeg with libx264 and the GPU context. Headless servers may need a configured graphical session. Do not silently replace the requested 3D result with static images.
- Kokoro cannot load. Check the separate voice environment, English spaCy model and local Hugging Face cache. For the first download allow normal network access. Keep HF_HUB_OFFLINE enabled only after the required files exist.
- Timing anchor missing. Check the token text and beat ID, then correct the scene. Keep directions out of the spoken text. For a flexible target, preserve needed story beats and report the measured length. For a hard limit, simplify and rerecord, preserving the ending. A new take archives the preceding audio and captions under takes.
- Head, rim, camera or foot test fails. Inspect checks.json and feet.json. Compare the same frames. Adjust proportions, lighting and focal framing, add smoother camera keys, or correct planted coordinates. See the engine API for measurements. Passing numbers still require seeing the shot.
- Previous cut returns. The runner caches the voice, proof, picture, mix and export separately. Keep scene logic in scene.py, visual inputs in art, imported sounds in assets, and cue edits in captions.json. Move a generated directory aside to force a fresh version after external dependency changes. Avoid concurrent writers to one project.
- Broken review. Keep review.json with its proof or export. A new creative version gets a new review. An altered generated file fails integrity checks. Restore the original or move the changed directory aside before rerunning.

## Release checklist

Compare the final sequence with the promise made in the opening. Use the actual encoded picture and sound for these two independent entries in the export review.

- **story_and_ending** — Record timecoded observations of the setup, the decision or demonstration, and its consequence in the encoded film. State how the observed change leads to the ending. For a contest explain both results using the same rule. Check any last-minute reveal against that rule.
- **visible_payoff** — Identify the specific action, object or expression that communicates the answer at phone size, where it appears and how long it remains clear. Check the subject's apparent size, visual competition at the busiest point and clearance from captions and frame edges. Check contact, transfer and reaction where applicable. Describe what you saw even if it differs from the intended shot.

Leave the relevant field blank and revise if the conclusion requires the production notes, the picture contradicts the voice, or a joke or decorative effect takes the place of a visible answer. Automated checks can detect missing entries and technical faults. The reviewer must judge the story and clarity.

Read latest.json after finishing. Look at sheet.jpg, then watch film.mp4 normally with sound. Inspect each cut, the middle of gestures, final line and tail. Check it muted, listen to the soundtrack without picture, and compare the captions against the voice. Verify credits and permission to redistribute every source file. Record concrete timecoded evidence for every field in the export review. Record what was checked when captions were intentionally disabled. Leave unresolved checks empty. Missing continuous playback keeps draft status.

The encoded preset checks the 30 fps frame count, 1080 × 1920 geometry, H.264 yuv420p, AAC 48 kHz, complete decode, loudness from −16 to −14 LUFS and true peak at or below −1 dBTP. A master can differ from picture by at most 50 ms. The runner checks the export again with the engine. Use release after review to create a project ZIP. Share the skill ZIP separately to rebuild. Review the archive before external distribution.
