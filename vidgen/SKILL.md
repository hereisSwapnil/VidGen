---
name: vidgen
description: Create or revise English narrated 3D videos, stories, explainers and Shorts with VidGen and Kokoro. Use also to inspect the asset inventory, add reusable characters, props, vehicles, environments, lighting, effects, voice models, character voices, ambience and original music, or regenerate the offline asset library.
---

# VidGen

You are the writer, director, animator, editor and reviewer. Produce the requested files. For a full film, run the tools and deliver a playable movie. For an isolated stage, stop at that stage. Use this directory as the skill root, with a new project outside it per film. Keep all approved work.

## Choose the task first

Run commands from the directory containing this file. Use `python` in place of `python3` where appropriate. Read [setup](README.md#setup) if the environment is missing.

- **Browse or explain** — Use `python3 run.py assets` for keys, `python3 run.py assets KEY` for a snippet or `python3 run.py assets --json` for structured data. The visual dashboard is `Asset Library.html` beside this file. Open it in a browser for visual inspection. Keep inventory requests read-only.
- **Add or revise a shared asset** — Follow [asset authoring](docs/asset-library.md). Check existing keys, implement and export the asset, verify the generated example and inspect the refreshed views. A library change does not require a film brief. Use `python3 setup_runtime.py --render-only` if needed. In a source checkout run `python3 ../build.py` when the parent contains VidGen's packaging script. For an installed skill use `python3 run.py library`. Report the asset keys, dashboard location and any checks still pending.
- **Refresh the dashboard** — Run `python3 run.py library`. It checks the snippets and generates the page from source. Edit [the template](templates/library.html.in) for UI changes. The HTML is generated and will be replaced.
- **Make a film** — Continue below. Use `../projects/<slug>/` unless the creator specifies another folder outside the skill. Keep one-off assets with the episode. Use shared assets when they match the brief.

- **Choose or extend audio** — Read [audio assets](docs/audio.md). Inspect `python3 run.py assets --json` for the current speakers, role mappings, music, ambience and sound effects. For delegated choices select matching assets, audition them, record selections and apply the recipes. Give user preferences and mute settings priority. For a library change skip film intake, verify real synthesis and playback, and rebuild as above.

## 1 · Start with one short options round

Before full animation **ask the creator**. Use your host's multiple-choice UI when available, otherwise send these as one numbered message. Accept free text and "choose for me". Reuse details already given. Skip answered questions, include the known choices in the summary, and ask only material follow-ups. Do not start full animation on silence.

1. **Story** — supply my own script or topic / pitch three stories for me to choose from / invent and choose one. What should the audience learn, feel or discover?
2. **Audience and length** — 15–30 s / 45–60 s / 90–120 s / custom. Who is watching, what tone, and is the duration a hard limit?
3. **3D direction** — playful character comedy / cinematic adventure / visual explainer / custom. Include any required characters, locations, colors, references and assets to preserve.
4. **English voice** — choose for me / specific narrator or character voices / hear samples first. Use the current voice inventory and confirm pace if needed.
5. **Captions** — readable phrases + SRT / animated words + SRT / SRT only / off.
6. **Sound** — music and effects / effects only / narration alone / my own cleared files.
7. **Delivery** — vertical 1080 × 1920 MP4 with editable project by default. Show the script, proof clips and ending preview for my approval / let the agent review and continue. Any deadline, sensitive content, brand or publication restrictions?

A compact answer could be “Invent one, family comedy, 30 seconds, Michael, phrases, effects only, show proof.” Present three distinct loglines with endings if requested, then wait for the selection. If they delegate, name your choices. Acknowledge the brief in one sentence. Set confirmed=true only after explicit answers or delegated choices. If a requested format exceeds the preset, explain the constraint and resolve it before committing to production. For revisions reopen only affected decisions.

## 2 · Prepare the project

Read [setup and commands](README.md). Run `python3 run.py doctor`. For missing local environments run `python3 setup_runtime.py`, which also runs doctor. Use `python3 run.py init PROJECT --brief FILE` with your completed [brief](examples/scarf/brief.json). For a terminal user with no prior round, omit --brief to ask interactively. Never run a second questionnaire after collecting the answers in chat. The sample is an explicitly scoped demonstration. Never pass its approval or plot into a new user project.

## 3 · Write and direct

For original stories, develop the outcome **before pitching**. Give each pitch a want, a credible obstacle, a choice and a consequence. Include why the ending happens. If the result is obvious from the premise, find a harder choice or a real risk of failure. Keep the creator's chosen premise and intent when revising.

Read the [director's guide](references/animation-engine.md). Decide what the viewer should understand from the final image. Write two possible first shots and their endings. Use the eight-beat reversal for a surprising decision, or [another narrative structure](references/story-shorts.md) when appropriate. For a longer explainer use [development](references/development.md) and [chapter timing](references/earth-read.md). Distinguish a factual claim from an invented setup, verify consequential facts and record sources in credits.md. Study patterns in references and create original material.

**Before voice**, run the [story review](references/animation-engine.md#story-review) and record it in episode.md. Explain what the lead tried, what went wrong, what they changed and why that mattered. For contests, give both entrants plausible strategies, show the same test and explain each result. Resolve questions raised by the script. Compare two endings, including one driven by changed behavior. Remove the final sentence and check whether the viewer can still understand the outcome. Rewrite any missing link before proceeding.

For an explainer, write the audience question and a one-sentence answer in everyday language. Give each technical term a visible example when it first matters. Storyboard the critical sequence as before → change → result, with the same object or process recognizable across states. Read the script aloud and check that a viewer could repeat the causal chain in their own words. Defer dates, names and statistics until they help answer the question.

For a character story, state what the lead believes, avoids or wants at the start and what their last action reveals about them. Use a detail planted early so the viewer can recognize the change. If the only payoff is that a task succeeds, revise the choice or relationship that makes the task matter. Give each spoken line a job the image cannot already do, such as revealing doubt, asking for help or changing a relationship. Leave silence where the action or reaction supplies the meaning.

Budget time for the decisive action, explanation and reaction first. Compare the measured dry read with the agreed runtime before building the scenes. If it runs long, shorten repeated setup and narration over unchanged pictures first. For a flexible target, give the creator the revised estimate and name the action or reaction each added stretch makes room for. Preserve the resolution and a natural voice pace.

Write story.json as short connected spoken beats. Keep direction, speaker notes, captions and citations outside the spoken text. Fill out the relevant [production notes](templates/episode.md). If requested, show the script before synthesizing. When a voice comparison is requested, generate the same two challenging sentences in scratch projects using the shortlisted presets. Listen for emphasis, omissions, names and final consonants. Lock one voice per role.

## 4 · Time the performance and animate

Before creating geometry, check `python3 run.py assets` and inspect matching recipes. Record asset keys, overrides and episode-specific changes in episode.md. See [directing](references/directing.md) for blocking and continuity.

For explainers, start with the [core kit](docs/explainer.md) for the cast, mapped voices, furniture, devices, teaching props, sets and animated diagrams. Look up the exact builder with `python3 run.py assets KEY --json`.

Before animating the full film, make a representative style frame and a timed rough sequence of the decisive beat. Use the target aspect ratio, actual hero assets and planned caption lane. For explainers, test the order and reading time. For character stories, test the most demanding action at its final camera scale, including the lead's choice, physical contact and visible result. Use the [feasibility check](references/animation-engine.md#test-the-scene-before-building-the-film) to revise staging or resolve a style mismatch before continuing.

For aviation, supermarkets, medicine, networking, nature, habits or microscopic life, check the [topic packs and demonstration scenes](docs/topic-packs.md). Filter the inventory by subcategory and reuse the matching model, effect or audio recipe before making a new asset.

For Santa Claus, reindeer, wrapped presents, a gift sack or a Christmas sleigh (sledge), start with the [shared asset recipes](docs/santa.md) and [working scene](examples/santa/scene.py). In animate(m,t), call `santa_sleigh(m, t, V(0,0,0))` from `engine.vehicles` for the complete team. Include the same Santa preset in Scene.cast. Reuse these builders directly and customize their colors, count and motion. They require no project files.

Run voice. Inspect audio/voice.wav, beats.json and words.json. When revising a rejected voice or script, synthesize the opening exchange and the payoff before committing to the full take. Check whether the speakers sound like people addressing each other, whether the stress lands on the intended words, and whether a pause gives the viewer room to see the action. Rewrite or recast a read that still sounds like a summary. If listening is unavailable, provide the dry take and keep performance review pending. Split long captions. Use clock.start and clock.word in scene.py. Honor an exact target by rewriting and measuring. Never remove speech to meet duration. Use registered speech adapters. Kokoro is bundled. Keep scripts and audio local. The first model download requires internet.

Replace the rehearsal scene with the episode's own executable build(clock). Read [scene API](engine/SCENE_API.md), [cast guide](docs/custom-characters.md) and [working film](examples/scarf/scene.py). Design one CharacterSpec per actor. Assign gaze, expression, gesture, contact and reaction. Plan the camera on spoken words, create the set, animate foreground and background, and put effects on contact. For physical action verify grip, foot planting, momentum and screen direction. Use real 3D geometry and a moving viewpoint where depth matters. Design facial acting for narration. This build has expression poses without phoneme lip sync.

## 5 · Review the proof before committing

Run proof with the hardest named shot. Inspect proof.mp4, the cut boards, feet and checks. Review framing at the first, middle and last frame, collisions, prop contact, silhouettes and readable facial changes. Keep the same --shot for later commands or set proof_shot in brief.json.

Watch ending.mp4 muted at phone size first, then with the dry voice. If the decisive action is earlier, set ending_shot to the shot where it begins and rerun proof. Identify the result, any key object and the reaction without reading the plan. Check the explanation against the picture. If a prize looks like the entry, an outcome depends on an unseen event or the final line merely announces the result, fix it and repeat.

Watch the moving critical sequence from setup through action to result for stories and explainers. Set ending_shot to the first shot needed to see those events, or include the missing shots in a separate moving rough sequence. Before consulting the plan, describe what each actor or system actually did and what changed. At phone size, check that the subject, motion and caption lane stay readable. Then compare against the narration and shot plan. Rewrite, animate or reframe any decisive action that the words describe but the picture skips. When an independent reviewer is already available, have them do the same retell before sharing the plan.

For review=user send the script and proof clips together, including the full critical sequence, then wait for explicit approval. Record the user's decision faithfully. For review=agent inspect them yourself. Use the existing fields in the matching review.json. In evidence, identify the clip and timecodes for the visible setup, decisive action and resulting state. Describe what appears at each timecode. In outcome_reason, explain why the result follows. In ending_evidence, describe what reads in the ending and when. Only then set approved=true. Never manufacture approvals or weaken thresholds to get a pass.

## 6 · Finish and hand off

Use the [postproduction guide](references/postproduction.md). Run finish. Inspect latest.json, watch the entire result with sound if possible, audition the voice and final mix, and check the last frame and word. Recheck story_and_ending and visible_payoff against the encoded film. Fix issues and repeat the affected stages. If a check cannot be performed, deliver the draft and say which checks remain. Only run release with actual evidence for every review item. Return links to the MP4, requested subtitles, sources, stems and checks. Never publish or send the result to others without authorization.

For supplied material, record origin, permissions, changes and attribution in credits.md. Keep visual inputs in project art/ and approved audio in project assets/. Load only trusted local inputs during rendering.
