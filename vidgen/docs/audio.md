# Casting and sound design

Run commands beside [SKILL.md](../SKILL.md). Use `python3 run.py assets --json` for current assets, including voice model, speaker, speed and assigned character keys. Look up a recipe with `python3 run.py assets driver_casual`. Open **Asset Library.html** to search by speaker, model, scene or character, play and seek in previews, save favorites or copy recipes. Samples are peak-normalized for browsing. Judge the final balance in the mix.

## When the creator delegates

1. Honor named voices, supplied recordings, mute settings and review preferences. Select the narrator for tone and clarity. Use the character's default first, then choose a distinct speaker when two roles in a conversation share a voice. Match the performance to the script. Keep the same speaker across shots.
2. For each line use the character key in `story.json`. An explicit voice ID wins, then the character default, then the brief narrator. Unknown or unmapped roles fall back to narration. Check the actual assignment in `audio/beats.json`. Line speed wins over all defaults. Otherwise the brief speed applies to the narrator and the preset speed to other voices.
3. Each beat's `sound` field in story.json is the plan: a note for the director that never reaches the voice or the mix. Turn each note into a cue in `Scene.cues` or an event in `sound.json`. Match effects to visible contact. Use one background appropriate to the location. Choose a sparse score for dialogue, a lively one for motion or leave room for silence. Write the choices into the project and log sources in credits.md. Avoid doubling existing cues. If asked for approval, offer representative samples first.
4. Run `python3 run.py voice PROJECT` before animating. Listen for pronunciation, roles, timing and pace. The proof uses dry dialogue. Check the separate tracks and final mix after the approved proof. Follow [postproduction](../references/postproduction.md).

Example story with a default and an override

```json
[
  {"id":"pickup","character":"driver","text":"Are we ready to go?"},
  {"id":"reply","character":"santa","voice":"santa_warm","text":"Yes, the gifts are all here."}
]
```

Use a list of events in `sound.json` at the project root. The following plays an outdoor background and replaces the default score. Each shared bed runs from its start time in seconds to the end of the film. Gain is relative in dB. Keep the brief's music gain above zero for scores. Setting effects to false mutes both effects and ambience.

```json
[
  {"stem":"ambience","asset":"pine_air","at":0,"db":-4},
  {"stem":"score","asset":"lantern_glow","at":0,"db":0,"replace":true}
]
```

For an effect, copy the tuple into the scene's cues list, for example `cues=[(clock.start("reply"), "chime")]`. Time a cue to the frame of its cause with the same number that drives the picture: the contact time passed to `impact_burst`, `grab_time(start)` of a `pick_up`, the start of a `recoil`. Ambience, scores and cues that suit the story sets are listed in the [story kit](story-kit.md#sound-that-matches). The visual rain effect has the library key `rain_effect`. `rain` is the ambience bed. The inventory key is `sfx_chime`. The cue name is `chime`. To add effects extend [instrumental](../engine/audio/__init__.py) and EFFECTS in [audio assets](../engine/audio/assets.py). For original music or ambience extend BEDS and bed() there. Return finite stereo samples at 48 kHz for the requested duration. Keep project-only files under the project's assets folder.

## Add a speaker

Copy [a voice preset](../voices/driver_casual.json) into `voices/KEY.json`. Match id to the unique lowercase filename stem. Set model, speaker, speed (0.65 to 1.4), name, note and an original sample sentence. Use an available US English speaker for the bundled Kokoro adapter. Use an empty characters array for an optional voice. To change a default, move the exact visual character key between arrays. Each role can have one default. Avoid changing existing IDs as films refer to them.

## Add a model

Implement `models/KEY.py` using [Kokoro](../models/kokoro.py) as the interface example. The voice worker imports the module referenced by each preset on demand. Provide `generate(text, speaker, speed)` yielding pairs of mono float NumPy arrays at 24 kHz and lists of (word, start, end) tuples in seconds relative to each chunk. Supply real word alignment for every spoken word. Resample and align inside the adapter if needed. Cache loaded models across lines. Add dependencies to the speech requirements and platform lock, keep weights in a local cache and document any setup, usage rights and network requirements. Full setup still includes Kokoro. A model needs at least one voice JSON to appear in the library.

## Verify additions

Run full `python3 setup_runtime.py` for new voices or dependencies. In a checkout run `python3 ../build.py`, or `python3 run.py library` in an installed skill. Both discover presets and generate missing WAVs under `samples/` using the speech runtime. Keep the current samples in Git so render-only builds can work offline. Changing the model adapter, sample text, speed or speaker creates a new fingerprint. Only current samples ship in the ZIP. Rebuild after edits and reload the HTML.

Inspect the new card and its mapped character. Test real narration in a fresh project with a default, an override and a second speaker. Confirm word timing, selected model and voice in the take, then audition the result. For sound changes verify separate stems, score replacement and mute behavior. Preserve existing project takes and review records.

## Topic packs

The [procedural recipes](../engine/audio/packs.py) register one-shot cues, backgrounds and original instrumental scores via the audio assets module. Use the public library keys in [the pack guide](topic-packs.md). For a new cue family, update both the production synthesizer and these recipes.
