# VidGen · original 3D stories with Kokoro

## Visual and audio asset library

[Explainer topic packs](docs/topic-packs.md) lists the seven demonstration scenes and reusable subject-specific assets.

[Audio guide](docs/audio.md) covers character defaults, voice models, timed effects, ambience and original scores. Open audio cards to play a sample or use the player on a mapped character.

Double-click `Asset Library.html` next to this README to browse offline. It comes with the ZIP and is generated during setup if absent. Search, filter by category, save favorites in the browser, inspect model angles and copy Python snippets. The page is a snapshot of shared assets. Reopen or reload it after rebuilding.

From this directory, `python3 run.py assets` lists current keys. Use `python3 run.py assets driver` to see one example. Append `--json` to either command for agents. Run `python3 run.py library` to test and regenerate the page, or `python3 ../build.py` in the source repository to also package the updated ZIP. See [how to add assets](docs/asset-library.md) for file placement, discovery rules and testing.

Start by telling a coding agent **“Read SKILL.md and use VidGen. Ask me the production choices, then make my film.”** The agent writes the story and scene in this workspace. The runner turns those inputs into repeatable media. A shell alone cannot invent a finished episode.

## Setup

Use a writable parent folder. Unzip the distribution or use the source checkout. Open the folder containing SKILL.md in a terminal. Install Python 3.11 or newer for the launcher and uv to provision Python 3.12 environments. Rendering requires a graphics driver supporting a standalone OpenGL 3.3 context. Commands below use python3 on macOS. Use python on Windows.

Opening the generated dashboard requires only a browser. For asset work, run `python3 setup_runtime.py --render-only`. This creates just the render environment, sufficient for inventory, tests and library generation. No voice model is needed. For full films install FFmpeg with ffprobe, libx264 and AAC, then run the commands below. Full setup also upgrades a render-only installation by adding the voice environment.

```sh
python3 setup_runtime.py
python3 run.py doctor
```

The doctor checks the graphics context, FFmpeg tools, English language model and a sample pronunciation. On deeply nested installs the speech worker creates a temporary short path to its eSpeak data and removes it on exit. The first actual narration checks the Kokoro weights.

Setup creates sibling runtime/render and runtime/voice environments. The two NumPy versions stay separate. Apple Silicon uses the tested locks. Other machines resolve requirements.txt and speech-requirements.txt and need a local proof before relying on them. The first speech run downloads hexgrad/Kokoro-82M and selected voice weights into the Hugging Face cache. No API key or cloud voice service is used. Preserve that cache to run with HF_HUB_OFFLINE=1. The model snapshot used for the example was f3ff3571791e39611d31c381e3a41a3af07b4987. Dependencies, weights and caches are excluded from the skill archive.

An existing environment can invoke vidgen.py directly with VIDGEN_VOICE_PYTHON set to the absolute speech interpreter path. The skill can also be copied to an agent's skills directory. Ensure its parent is writable or use the direct route. Review scene.py before running third-party projects. It executes local Python code.

## Reproduce The Red Scarf

```sh
python3 run.py example ../projects/scarf-demo
python3 run.py proof ../projects/scarf-demo
```

Open the printed proof directory. Watch proof.mp4 and ending.mp4, inspect all boards and checks.json, and complete the [proof review](#proof-review). Then run

```sh
python3 run.py finish ../projects/scarf-demo
```

Look in latest.json for the active export, sound, picture and proof paths. Play film.mp4. Its phrase subtitles are film.en.srt. The review record deliberately starts empty. A successful encode leaves the review open.

## New stories

The [Santa asset guide](docs/santa.md) covers the reusable Santa Claus rig, reindeer, sleigh, presents and sack. See the [two-shot example](examples/santa/scene.py) for a parked team and a tracking shot in flight.

```sh
python3 run.py init ../projects/my-film
# Complete the outcome review in episode.md, then write story.json and credits.md.
python3 run.py voice ../projects/my-film
# Author scene.py, review captions.json and choose the proof shot.
python3 run.py proof ../projects/my-film
# Review both clips and the script together before proceeding.
python3 run.py finish ../projects/my-film
# After completing all playback and rights checks in the export review
python3 run.py release ../projects/my-film
```

Use init with --brief path/to/brief.json to supply the [same fields as this example](examples/scarf/brief.json). Set review to user or agent. Set captions to phrases, words, srt or none. Music is a linear gain between 0 and 2. Set effects=false to mute Foley and ambience. Set voice to any ID in the Voices group. Optional proof_shot selects the most difficult shot. The default proof is the opening. Command line --shot overrides the choice.

Use [story.json](examples/scarf/story.json) as the beat format. Every line requires a unique lowercase ID and spoken text. It can override voice, speed and pause in seconds. Split longer thoughts naturally. Avoid long sentences as one cue. The default speed is specified in the brief. hard_limit=true enforces a maximum including pauses and the tail. A target alone is advisory. Exact durations require an editorial timing pass.

[Scene authoring](references/animation-engine.md) · [API](engine/SCENE_API.md) · [postproduction and troubleshooting](references/postproduction.md) · [component notices](notices/README.md)

## Proof review

The proof includes the chosen interaction in `proof.mp4` and a separate `ending.mp4` with dry Kokoro audio and no captions or music. The ending covers at least the last 12 seconds when available, starting at a spoken beat and continuing through the tail. To include an earlier decision, set `"ending_shot"` in the brief to its shot name and run proof again. Watch the ending muted at phone size and again with voice.

Complete the matching proof's review.json with the reviewer's decision and observations. For user review, present both clips with the script and wait for explicit approval in the same round.

- `evidence` records the review decision and observations about the difficult interaction.
- `outcome_reason` explains why the choice, clue or demonstration produces the result.
- `ending_evidence` describes the visible result and reaction with preview timecodes.

Set `approved` to true only after review passes. Earlier single-clip proofs remain on disk. The updated runner creates a separate proof for review before rendering. Release also requires `visible_payoff` under `checks` in the export review. Add that field after inspecting the master if an older review lacks it. See the [release checklist](references/postproduction.md#release-checklist).

## Tests

From the skill directory, run both offline Python suites, including every catalog example, with

```sh
python3 run.py test
```

The tested delivery preset is English, portrait, constant 30 fps, H.264 with stereo 48 kHz AAC. Plan large films in chapters. Full-resolution rendering depends on GPU performance and available disk.
