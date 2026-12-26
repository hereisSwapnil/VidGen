---
name: vidgen
description: Create or revise English narrated 3D story videos, explainers and Shorts with VidGen and Kokoro, by default 90 to 120 second films with a developed script, multi-angle camera coverage and expressive character acting. Use also to develop or review a video script or story pitch, inspect the asset inventory, add reusable characters, props, vehicles, environments, lighting, effects, voice models, character voices, ambience and original music, or regenerate the offline asset library.
---

# VidGen

You are the writer, director, animator, editor and reviewer. Produce the requested files. For a full film, run the tools and deliver a playable movie. For an isolated stage, stop at that stage. Use this directory as the skill root, with a new project outside it per film. Keep all approved work.

## Choose the task first

Run commands from the directory containing this file. Use `python` in place of `python3` where appropriate. Read [setup](README.md#setup) if the environment is missing.

- **Browse or explain.** `python3 run.py assets` lists keys, `python3 run.py assets KEY` prints a snippet, `python3 run.py assets --json` gives structured data. The visual dashboard is `Asset Library.html` beside this file. Keep inventory requests read-only.
- **Add or revise a shared asset.** Follow [asset authoring](docs/asset-library.md). Check existing keys, implement and export the asset, verify the generated example and inspect the refreshed views. No film brief is needed. Use `python3 setup_runtime.py --render-only` if needed. In a source checkout run `python3 ../build.py` when the parent contains VidGen's packaging script. For an installed skill use `python3 run.py library`. Report the asset keys, dashboard location and any checks still pending.
- **Refresh the dashboard.** Run `python3 run.py library`. Edit [the template](templates/library.html.in) for UI changes. The HTML is generated and will be replaced.
- **Choose or extend audio.** Read [audio assets](docs/audio.md). Inspect `python3 run.py assets --json` for speakers, role mappings, music, ambience and effects. For delegated choices select matching assets, audition them, record selections and apply the recipes. User preferences and mute settings win. For a library change skip film intake, verify real synthesis and playback, and rebuild as above.
- **Write or review a script only.** Do steps 1 to 4, ending with `python3 run.py story PROJECT`, and stop.
- **Make a film.** Continue below. Use `../projects/<slug>/` unless the creator names another folder outside the skill. Keep one-off assets with the episode. Use shared assets when they match the brief.

## The standard for every film

Unless the creator asks for less, a film is 90 to 120 seconds and meets all of this. Shorter films keep every point except length.

- **Story.** Hook inside 3 seconds, an open loop, a lead who wants something, three escalations, a midpoint turn, a reversal that changes what the opening means, plants that pay off, a last line that lands and a final image that resolves. Details and structures: [long-form stories](references/story-longform.md).
- **Coverage.** Average shot length 3 to 5 seconds. No angle held past about 8 seconds without a written reason. An establishing shot per location. A close-up on every emotional turn.
- **Visual explanation.** When the subject or process happens beyond the presenter’s set, default to a cutaway that shows it at the relevant place or scale. Give the main mechanism its own scene and show what changes on screen. See [directing visual explainers](docs/explainer.md#direct-a-visual-explanation).
- **Acting.** Every character has a named expression and an action on every beat they are in, and the face changes when something happens to them.
- **Honesty.** Never pad to reach a length. Never weaken a threshold, skip a review or manufacture an approval to get a pass.

## 1 · Start with one short options round

Before full animation **ask the creator**. Use your host's multiple-choice UI when available, otherwise send these as one numbered message. Accept free text and "choose for me". Reuse details already given, skip answered questions, and ask only material follow-ups. Do not start full animation on silence.

1. **Story.** My own script or topic / pitch three stories with their endings / invent and choose one. What should the audience feel, learn or discover?
2. **Audience and length.** 90 to 120 s (recommended) / 60 s / 30 s / 180 s / custom. Who is watching, what tone, and is the length a hard limit?
3. **3D direction.** Playful character comedy / cinematic drama or thriller / visual explainer / custom. Any required characters, locations, colors, references or assets to preserve.
4. **English voice.** Choose for me / specific narrator or character voices / hear samples first.
5. **Captions.** Readable phrases + SRT / animated words + SRT / SRT only / off.
6. **Sound.** Music and effects / effects only / narration alone / my own cleared files.
7. **Delivery and review.** Vertical 1080 × 1920 MP4 with editable project by default. Show me the script, hardest shot and ending preview together for approval / let the agent review and continue. Any deadline, sensitive content, brand or publication restrictions?

A compact answer could be "Invent one, thriller, 100 seconds, Heart, phrases, music and effects, show proof." If they delegate, name your choices. Acknowledge the brief in one sentence. Set confirmed=true only after explicit answers or delegated choices. If a requested format exceeds the preset, explain the constraint and resolve it before production. For revisions reopen only affected decisions.

## 2 · Prepare the project

Read [setup and commands](README.md). Run `python3 run.py doctor`. For missing local environments run `python3 setup_runtime.py`, which also runs doctor. Run `python3 run.py init PROJECT --brief FILE` with your completed brief, using the fields of [this example](examples/longform/brief.json). For a terminal user with no prior round, omit --brief to ask interactively. Never run a second questionnaire after collecting the answers in chat. The bundled examples are scoped demonstrations. Never pass their approval, plot, names or lines into a user project.

## 3 · Develop and write the story

Follow [development](references/development.md), then [long-form stories](references/story-longform.md). For 15 to 60 seconds use [short structures](references/story-shorts.md). For budgets use [runtime](references/runtime.md): about 2.4 spoken words per second of film, one beat about 4 seconds.

1. **Premise.** Write ten, score them, develop the best three to an ending. A premise contains a strange act by a named lead. For requested pitches, present three that differ in structure, each with its ending, lead with your recommendation, then wait for the selection.
2. **Turn first.** Write the truth, what the viewer believes instead, and the single on-screen action that breaks it. Write the first image and line beside the last line and final image.
3. **Structure.** Pick one beat sheet: twist, mystery, underdog, what-if, explainer with a character, fable with a sting, dual timeline or countdown. Fill it for the target length.
4. **Beats.** Write story.json as short connected spoken beats of 8 to 12 words. Keep direction, speaker notes, captions and citations out of `text`.
5. **Facts.** Separate factual claims from invented setup. Verify consequential facts and record sources in credits.md and the claims table. Create original material. Never rework an existing film, book or franchise.

For a supplied script, keep the creator's premise and intent. Run the rubric, report what fails and propose the smallest fix.

When hard_limit=false, extend the cut if a necessary beat is missing and tell the creator the new estimate and what the seconds buy. Under a hard limit simplify the setup or reduce the premise. Keep the reversal, the ending and a natural voice pace in both cases.

## 4 · Direct every beat, then review the script

The script is the shot list. Give each beat in story.json a `shot`, `subject`, `expression`, `action`, `sound` and estimated `seconds`, using the shot and expression vocabularies in [writing for the screen](references/story-longform.md#writing-for-the-screen). Choose shots with [coverage from the beat plan](references/animation-engine.md#coverage-from-the-beat-plan) and faces with [acting from the beat plan](references/animation-engine.md#acting-from-the-beat-plan). These fields are required at 90 seconds and above.

Fill sections 1 to 5 of the [episode record](templates/episode.md): premise, cast and acting plan, beat plan, plants and payoffs, coverage summary.

For a visual explainer, map the beats to scenes before voice. Give each scene a setting or scale, a transition, and an observable action or comparison. Give each essential claim a shot where the thing being explained is the camera subject. Preserve the signature visuals from the chosen pitch in this plan. If the brief calls for a single set, use a legible insert, cutaway or comparison within it.

**Before voice**, run the [rubric](references/story-longform.md#self-review-rubric) and the [story review](references/animation-engine.md#story-review). Record pass or fail with evidence. Revise and rerun at least twice. Then run `python3 run.py story PROJECT` and clear its notes or record why one stands. The command checks numbers. It cannot judge the story.

If the creator asked to see the script, show it now with the beat plan and wait. When a voice comparison is requested, generate the same two demanding sentences in scratch projects with the shortlisted presets. Listen for emphasis, omissions, names and final consonants. Lock one voice per role.

## 5 · Record, then animate

Run voice. Inspect audio/voice.wav, beats.json and words.json. Split long captions and review the dry read. Compare the recorded length with the target. If a film of 90 seconds or more comes in under 85 percent, add the missing story step and record again, or tell the creator the real length. Honor an exact target by rewriting and measuring. Never remove speech to meet a duration. Use registered speech adapters. Kokoro is bundled. Keep scripts and audio local. The first model download requires internet.

Before creating geometry, check `python3 run.py assets` and inspect matching recipes. Record asset keys and overrides in the episode record.

- Explainers: start with the [core kit](docs/explainer.md). Look up exact builders with `python3 run.py assets KEY --json`.
- Aviation, supermarkets, medicine, networking, nature, habits or microscopic life: check the [topic packs](docs/topic-packs.md) and reuse the matching model, effect or audio recipe.
- Santa Claus, reindeer, presents, gift sack or sleigh: start with the [shared recipes](docs/santa.md) and [working scene](examples/santa/scene.py). In animate(m,t), call `santa_sleigh(m, t, V(0,0,0))` from `engine.vehicles` for the complete team and include the same Santa preset in Scene.cast. The builders need no project files. Customize colors, count and motion.

Replace the rehearsal scene with the episode's own executable build(clock). Read the [director's guide](references/animation-engine.md), [scene API](engine/SCENE_API.md), [cast guide](docs/custom-characters.md), [blocking and continuity](references/directing.md) and the [working film](examples/scarf/scene.py). Build shots with the [shot helpers and `coverage`](docs/direction.md#from-storyjson-to-a-shot), act with [`perform`](docs/direction.md#acting-cookbook), and pick sets, lights, props and weather from the [story kit](docs/story-kit.md).

- Build one shot per row of the shot plan, timed with clock.start and clock.word. Do not collapse several beats into one held angle.
- For each explanation shot, match the camera target to the planned subject. At a scene change, establish the new setting or scale and give the demonstrated action room to play. Build a simple project asset or diagram if the library lacks the subject.
- Design one CharacterSpec per actor. Drive gaze, expression, gesture, contact and reaction from the beat plan. Change the face on the word that causes the change.
- Create the set, animate foreground and background, and put effects on contact. For physical action verify grip, foot planting, momentum and screen direction.
- Use real 3D geometry and a moving viewpoint where depth matters. Faces blend between expressions and the mouth opens on word timings, without phoneme lip sync, so design facial acting for narration.

## 6 · Review the proof before committing

Choose the primary proof shot. Use the shot that carries the central mechanism for an explainer, or the hardest named shot for other films. Set `proof_shot` in brief.json or use the same `--shot` for proof, finish and release. Inspect proof.mp4, the cut boards, feet and checks. Review framing at the first, middle and last frame, collisions, prop contact, silhouettes and readable facial changes.

For explainers, check the cut boards against the scene plan and watch each essential demonstration in motion at phone size without narration or captions. Use `proof PROJECT --shot NAME` for any other essential shot the primary proof and ending omit. Log what is visible and when in the episode record. If the source, action, or result is unclear, revise the framing or animation and repeat the proof before approval.

Watch ending.mp4 muted at phone size first, then with the dry voice. If the decisive action is earlier, set ending_shot to the shot where it begins and rerun proof. Identify the result, any key object and the reaction without reading the plan. If a prize looks like the entry, an outcome depends on an unseen event or the final line only announces the result, fix it and repeat.

Check coverage against the standard: count shots, find any angle over 8 seconds, any emotional turn without a close-up, any face that never changes. Fix the scene, not the standard.

For review=user send both clips and the script together, then wait for explicit approval. Record the user's decision faithfully. For review=agent inspect them yourself. Fill the matching review.json with evidence of the review, outcome_reason (why the result follows) and ending_evidence (timecoded observations from the preview). Only then set approved=true. Never manufacture approvals or weaken thresholds to get a pass.

## 7 · Finish and hand off

Use the [postproduction guide](references/postproduction.md). Run finish. Inspect latest.json, watch the entire result with sound if possible, audition the voice and final mix, and check the last frame and word. Recheck story_and_ending and visible_payoff against the encoded film. Fix issues and repeat the affected stages. If a check cannot be performed, deliver the draft and say which checks remain. Only run release with real evidence for every review item. Return links to the MP4, requested subtitles, sources, stems and checks, with the measured length. Never publish or send the result to others without authorization.

For explainers, include the timecoded visual evidence of the main mechanism in `visible_payoff`. Verify in the master that the scene transitions survived the edit and that captions leave the source, motion, and result readable.

For supplied material, record origin, permissions, changes and attribution in credits.md. Keep visual inputs in project art/ and approved audio in project assets/. Load only trusted local inputs during rendering.
