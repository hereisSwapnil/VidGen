# From references to an original episode

## Ingest references

For each URL or file, identify the requested video alone, remove playlist parameters, respect access and usage limits, and keep analysis material local and separate from delivery. Use an available video reader or the following local route on authorized inputs. Save one directory per ID. A thumbnail only supports a thumbnail observation. If playback is inaccessible, request the file and continue independent planning.

```sh
# From a new scratch directory. Use the actual extension produced.
yt-dlp --no-playlist -o '%(id)s.%(ext)s' "$URL"
ffprobe -v error -show_streams -show_format -of json "$VIDEO" > probe.json
ffmpeg -i "$VIDEO" -t 5 -vf 'fps=6,scale=150:-2,tile=6x5' -frames:v 1 hook.jpg
ffmpeg -i "$VIDEO" -vf "fps=40/$SECONDS_TOTAL,scale=180:-2,tile=8x5" -frames:v 1 overview.jpg
ffmpeg -ss "$START" -i "$VIDEO" -vf 'scale=160:-2,tile=6x4' -frames:v 1 contact.jpg
ffmpeg -hide_banner -i "$VIDEO" -vn -af ebur128=peak=true -f null - 2> levels.log
```

Set SECONDS_TOTAL from probe duration and START just before a suspected change. Inspect the last frame separately. Watch through with sound where possible. Use the first strip for the premise and the overview to find beat boundaries. Scrub each boundary for exact cuts and caption changes. Check whether foreground and background move differently, a character moves in a locked frame, or the entire crop scales. Count confirmed cuts only. A lighting change can trigger a false cut.

Record source, sampling coverage, language, frame rate, run time, verified transcript, first clear promise, action answering it, framing, motion, caption placement and dwell, prop changes, palette, silence, music and effect onsets. Compute gross words/minute from corrected spoken words × 60 / runtime. Report language and tokenization. Keep speech-only pace separate. Measure caption dwell from visible frames, never transcript segments alone. Distinguish observation, interpretation and proposed transfer. Compare multiple clips before claiming a recurring style. See five local studies if present.

Create a new recipe by filling these fields in the episode folder. Name the audience question, observable answer, evidence burden, five beats, recurring actor, object that changes, diagram or set, camera rule, caption rule, audio motif, likely failure and mute test. Test one new subject before promoting the recipe. Keep all identity-bearing details original.

## Choose a spine

These are short spines of 25 to 75 seconds, useful as scenes inside a longer film. For 90 seconds or more start from [long-form stories](story-longform.md). These timings are starting budgets. Fit them to the actual read. Use the examples as scratch scripts. Verify factual lines before recording.

### Make the science solve someone's problem

Before drawing, finish this sentence in everyday words. “When ___ happens, ___ expects ___ because ___. Seeing ___ changes their mind, so they ___.” The viewer can be the observer. Give the narrator a reason to care about the outcome. Let them make a guess with us, notice one detail and use it to solve the opening problem.

- Choose a plausible misconception only when it helps. Phrase it as a question, show the observation that distinguishes the two predictions, then explain **why** the corrected model works. Let the audience use it once. Never leave the false idea hanging over the cut.
- At every change of scale, carry one thing across the cut. In a braking bus, track a loose ball against a line on the floor. From outside, show the bus slowing beneath the ball. The ball already had forward speed. That explains its motion without inventing a forward shove. Say where the analogy ends.
- Keep one causal question per short. For a sudden halt of Earth's surface, ask “If the ground stopped, what would stop the ocean?” Track one patch of water against the shore, establish that both were moving east together, then show the water retaining its motion relative to the halted coast. Return to the same pier to answer the question. A year-long solar day follows from continued orbital motion and belongs in a separate story unless the opening promised it.
- Read the narration with the screen off. Can a listener explain what changed, why it happened and how that settles the first question? If two scenes can switch places without changing the reasoning, connect them through a prediction or remove the detour.

Research behind these choices includes [Dahlstrom on character, time and cause in science stories](https://doi.org/10.1073/pnas.1320645111) and [Muller and colleagues on physics multimedia](https://doi.org/10.1111/j.1365-2729.2007.00248.x). In the latter experiment, explicitly resolving misconceptions helped first-year physics students learn Newton's laws. The shot plans here are editorial applications.

### Science or mechanism · 30 s

- 0–4. A mechanic shows a gently sloping track with a long central slot and a basket beneath it. A second basket waits at the end. “I only built one track. Why do I need two baskets?” Establish the endpoints together.
- 4–10. “Maybe the heavy one falls through?” Put a small wooden ball and a large steel ball on a balance. The steel ball pulls its side down. Let viewers predict its destination.
- 10–18. Send the heavy ball first. Isolate the contact in an insert. “It touches both edges. There's no room to fall through.” Show the ball rolling along the two edges to the far basket.
- 18–25. Repeat with the small ball, same scale and approach speed. “Watch the gap. This one fits.” Put the impact on the landing frame.
- 25–30. “What about a steel ball this small?” Match its diameter to the wooden one. Let the mechanic point to the basket before it lands. “Same size, same basket.” Check approach speed, shape, friction and tolerances. A simulated scene illustrates a claim and cannot establish it alone.

For other science, write prediction → controlled change → visible outcome → explanation → new test. List constants and units. Use primary sources or a reliable science agency, record the exact claim each supports, and label time compression or invisible forces.

### Astronomy and galaxy stories · 40 s

0–5, a photographer tries to fit a second full Moon into the circle she traced around the first. “I used the same lens. Why won't it fit?” 5–11, align the uncropped pictures at the same angular scale. 11–22, keep her sightline visible as the camera rises to a schematic orbit. Move the Moon closer without changing its diameter. 22–31, widen the two rays from her eye to its edges. “Closer up, the same Moon fills more of your view.” 31–40, return to her tracing. She labels the larger image “closer” and checks the two observation distances. Verify both dates and distances before scripting that result.

Build sky, horizon, observer, orbit, labels and comparison as separate layers. Compute apparent diameter as 2 × asin(radius / center distance) in consistent units. A disc's area changes differently from its diameter. Keep camera zoom out of the measurement. Distinguish phase, distance and brightness. Label schematic scale and sped-up motion. Verify dates, location, time zone, local visibility and comparison baseline with an authoritative ephemeris before using event language. Drop unsupported “tonight” claims.

Galaxy variant, “How far back does this picture look?” Start in an observatory, cut to an emission marker, move a light pulse along a labeled time axis, then return to the detector. Use sourced lookback time and distinguish it from present distance. Mark reconstructed views, false color and artistic sound. A galaxy backdrop alone cannot communicate elapsed time. Keep star coordinates stable across frames and use depth only where the scene warrants it.

### Invented character story · 32 s

0–4, a courier puts a raincoat on a cardboard box. “Every morning, Nila dressed the post.” 4–10, another courier laughs while she gets soaked. 10–17, a wheel hits a puddle. Frame the splash crossing the same parcel. 17–24, tiny dry paper puppets emerge at a school doorway. “The whole cast had to arrive dry.” 24–32, a puppet offers Nila a tiny umbrella. Let the gesture finish in silence. Plant a paper corner in the first shot. Log wet sleeves, parcel orientation, prop owner and the opening seam. If the reveal requires an explanatory paragraph, restage the opening clue.

### Consequence-first mystery · 45–75 s

Start on an impossible result, then rewind once. A baker hears a bell before anyone opens the door. Show the earlier delivery, a mistaken guess, two matched trials, then the overlooked cause. One trial moves the door, the other pulls a taut delivery cord. Draw the cord route in the set before animating. Cut on the bell into the reveal. Replay the opening from the reverse angle. Close the character question with a reaction after the physical question is resolved. Use different set values for present and past and distinct voices only when intelligible.

### Observational comedy · 25–50 s

First-person contradiction → rule → repeated effort → tiny kindness → visual callback. A librarian tests a silence alarm that beeps whenever she silences it. Repeat the same desk framing with a changed expression. Remove the score before the second beep. On the third pass a reader holds up a handwritten thank-you. End with the alarm wearing earmuffs. Leave a measured pause before each response. Captions must not show the punchline during the setup.

### Business, language and other formats

For a deal story, open on a strange decision, pull back to reveal a constraint, stage opposing wants, isolate a document, then return to the changed sign. Use a fictional ledger with units and recompute every number. For a quiz use prompt → silent guess → spoken answer → application → callback. See [the directing exercise](animation-engine.md). For a longer episode, repeat question, evidence and consequence in chapters. Carry a single unresolved character goal through them and make a clean audio bridge between locations.

## Cast and shot construction

1. Lock one character ID per role. Specify height in head units, silhouette, outline, three palette swatches, facial landmarks, left/right markers, clothing layers, handedness and prop grip. Draw front, three-quarter, profile, neutral, anticipation and reaction on a shared baseline. Check at phone size in silhouette. Make pose swaps from this master.
2. A reusable generation brief is “Original bicycle courier Nila, 4 heads tall, broad triangular mustard rain cape, navy bob, one square teal clasp on her left collar. Three-quarter facing viewer right, knees loaded, both hands beneath an unmarked parcel. Soft overcast light from frame left, clean ink contours, transparent background, full boots visible, no text.” Reuse the sheet and change only pose or viewpoint. Check mirrored details. For code, implement the same brief as named paths and pivots. Keep background, hands, parcel, splash and type independent.
3. Choose a single set coordinate system. Draw floor, entrance, exit, action axis, obstacles, key light and lens direction from above. Maintain screen direction across cuts. Cross the axis visibly or bridge with a neutral view. Keep eyelines on the actual target. Render a wide master, insert and reaction from the same action clock.
4. For a 90-frame handoff at 30 fps, frames 0–11 look, 12–23 load, 24–44 extend, 45–50 share grip, 51–65 release, 66–89 settle. Match wrists to one prop transform. Keep the receiving elbow bent, pin planted feet, transfer weight before lifting, offset cape follow-through. Check frames 44, 45, 50, 51. Time contact sound to 45, release rustle to 51. Move keys if the performance calls for it.
5. Lock off for comparisons. For a level push over frames 0–59 set u = clamp(frame/59,0,1), ease = u²(3−2u), crop scale = 1 + 0.12 × ease. Anchor on the clue with overscan. For a tracking move leave lead room. For a crane reveal start close and end above the obstruction. For a true orbit use a 3D set, aim at one target, check occlusion at quarter turns and design side views. Keep roll at zero when the horizon matters. Avoid moving the camera while a critical number must be read.
6. For generative inserts, request one action with explicit start, contact and end states, duration, framing, permitted camera path and immutable details. Test a short segment. Reject added fingers, rewritten signage, identity drift or contact slippage. Rebuild failed interaction with a rig. Preserve prompt, model revision, seed where available and accepted frames.
7. At each cut log the last outgoing and first incoming frame, subject position, gaze, prop state, light and sound bridge. Cut on action for continuity, hold for comprehension, use a hard contrast for comedy. Let incoming ambience precede a location change or carry a reaction across the cut. Use a transition only if it conveys a time or place change.
