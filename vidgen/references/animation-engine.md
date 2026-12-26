# Directing an original 3D film

Use [the API](../engine/SCENE_API.md) beside [the annotated working example](../examples/scarf/scene.py) and the [long-form story plan](../examples/longform/plan.md). The NoCodeHack engine is inside this skill. The runner imports its scene, camera, pose, renderer, audio and checks directly. Use VidGen commands throughout.

The order is fixed: story review, beat plan with coverage and acting, voice, then geometry. A scene built before the beat plan has one angle and one face.

## Story review

Run the [fourteen question rubric](story-longform.md#self-review-rubric) and record pass or fail with evidence in the episode record. For a short, run the items listed in [short structures](story-shorts.md#draft-and-direct). Then finish this sentence in plain language: "Because ___ chose ___ when ___ went wrong, ___ happened, and now ___." For a mystery, substitute the clue that changes our understanding. For an explainer, connect the prediction, demonstration and result.

Five checks the rubric relies on:

1. **The lead acts.** Show what they stand to lose. A first attempt exposes a problem. They notice, change or give something up. Remove their decision in your head. If the outcome stays the same, revise the action or change leads.
2. **The middle changes the odds.** A setback forces a new tactic, reveals a cost or changes a relationship. Three bigger versions of one stunt count as one idea.
3. **The result is fair.** For a contest, establish what qualifies, what wins and how viewers will tell. Apply the same test to both sides. Check that a surprise would not disqualify the winner under the stated rule.
4. **Answers come before jokes.** Pair every planted clue, unusual sound and direct question with its answer. Remove clues that are never paid. End on a look or an action if the line adds nothing.
5. **The cut is tested.** Retell it with "because" and "so". Check what the pictures prove with the last line removed. Time the attempt, turn, result and reaction separately. If it feels rushed, find the missing action before adding seconds.

### Stage the decisive object

Show the object before the audience needs to recognize it. For a prize, establish its identity separately from the entries. Design a distinctive silhouette, material, scale reference and detail specific to the event. Show the test, the verdict, the transfer and the recipient's reaction in readable order. Keep the award and hands clear of the caption lane and frame edges. Use an insert if a small object matters. Give a transformation an observable cause and show both states.

Play the sequence once at phone size with sound off. Describe what changed hands, who earned it and what the other character did next. If the object reads as a colored dot or could be mistaken for an earlier prop, change its shape, framing, contrast or hold, then retest. Listen with the picture hidden for any question the script forgets to answer. Apply the same check to a clue, demonstration or changed relationship when there is no physical prize.

## Coverage from the beat plan

Coverage is the set of shots that tells the story. It is decided per beat in story.json and the episode record, before any geometry. See [writing for the screen](story-longform.md#writing-for-the-screen) for the fields.

Targets for every film:

- **Average shot length 3 to 5 seconds.** A 100 second film has 22 to 32 shots. Count them.
- **No angle held past about 8 seconds** unless one continuous action or a deliberate stillness needs it. Write the reason beside the shot.
- **An establishing shot for every location**, inside the first two beats set there.
- **A close-up on every emotional turn.** The turn is the frame where a face changes.
- **No three consecutive beats in the same shot.** Change size, angle or subject.
- **A motivated camera.** Every move answers a question: where are we, what did she see, who has the advantage now.

Choose each shot by what the beat must do.

| Shot | Use it to | Watch for |
| --- | --- | --- |
| `establishing`, `wide` | Place the cast in the location. Show distance, isolation, the route. Reset after a run of close shots. | Keep story props visible in the wide before they matter. |
| `medium` | Carry dialogue and hand business. | The default. Three in a row is a flat scene. |
| `close_up` | Show a face change: realisation, fear, decision. | Put the eyes in the upper third. Hold through the change. |
| `extreme_close_up` | Plant or pay an object: a key, a hand, an eye, a boot. | Give the object contrast and a still frame. |
| `two_shot` | A lie, a deal, a standoff. Both faces readable. | Stage them at different heights or depths. |
| `over_shoulder` | Put the viewer on one side of a confrontation. | Stay on one side of the line between them until a change of advantage. |
| `low_angle` | Give a character power or menace. | Keep the lamp or sky from flattening the face. |
| `high_angle` | Make a character small, watched or trapped. | Not for neutral beats. |
| `top_down` | Show a plan, a trap, a pattern or the floor between two people. | Give the frame a clear up direction. |
| `pov` | Let the viewer learn something through a character's eyes. | Cut from the character looking, then to what they see. |
| `push_in` | Realisation or pressure building on one face or object. | Slow. End tighter than a close-up only at the peak. |
| `pull_back` | Reveal context that changes the meaning of what we were looking at. | End on a composed frame, not on motion. |
| `tracking` | Travel with a walking character or a moving object. | Leave lead room in the direction of travel. |
| `crane` | Enter or leave a scene. Reveal a pattern on the ground. | One or two per film. |
| `orbit` | A moment where everything changes and nobody moves. | Check occlusion at quarter turns. |
| `whip_pan` | Join two things in one instant: cause and effect, hand and door. | The second frame must be simple. |
| `dutch` | The world tilts for a character: threat, vertigo, a lie landing. | Under 10 degrees. Twice a film at most. |
| `handheld` | Nerves, a search, a chase. | Small amplitude. Never while text must be read. |
| `rack` | Move attention between two depths in one frame: the clue, then the face that has not seen it. | Both subjects need separation in depth. |

Map story events to shots while writing:

- **Plant.** An extreme close-up or the edge of a wide, in a beat that seems to be about something else.
- **Realisation.** Push in on the face. Cut to point of view. Return to the face, changed.
- **Change of advantage.** Change camera height and cross to the other side of the line, once, on the action that causes it.
- **Reveal of place or scale.** Pull back or crane. Hold the end frame for at least a second.
- **Decision.** Close-up, a beat of stillness, then the hand.
- **Final image.** A locked wide or a slow pull back. Hold it through the tail.

Record in the episode record: shot count, average length, the longest held angle and its reason, which side of the line the camera keeps, and the list of pattern interrupts with times.

Every name in the table is a helper of the same name in `engine.camera` (`push_in` is also `dolly_in`), and `shot_for(name)` returns it. The [mapping table](../docs/direction.md#from-storyjson-to-a-shot) gives one working call each, and `coverage(beats, subjects, end)` plans a first pass of the whole list from beat times and moods. Signatures are in the [scene API](../engine/SCENE_API.md#camera). Each shot has a rendered card under Shots in the asset library.

## Acting from the beat plan

Every character has an expression on every beat they are in, and it changes when something happens to them. The expression names are `neutral`, `smile`, `happy`, `laugh`, `surprised`, `shocked`, `squint`, `determined`, `blink`, `sad`, `cry`, `angry`, `scared`, `worried`, `thinking`, `smirk`, `wink`, `sleepy`, `confused`, `disgusted`, `love` and `talk`.

- **Write an arc of faces per character.** List the names in order for each character. A lead in a 100 second film passes through at least five. If the list is one name, the character is furniture.
- **React after the cause.** The eyes turn first, then the head, then the face changes. Hold the new face long enough to read before the next line.
- **Play the gap between public and private face.** A character who is hiding something shows one face to the other character and another to the lens when unobserved. Give those private flashes close-ups.
- **Use `talk` for quoted speech** so the viewer knows whose words the narrator is voicing. Return to the emotion as soon as the quote ends. The engine has no phoneme lip sync, so never rely on mouth shapes to carry a word.
- **Use `blink` on eye shifts and before a decision.** Use `thinking` for a held look away.
- **Pair face with body.** Scared pulls the shoulders up and the weight back. Determined squares the stance. Sad drops the head and slows the walk. Write that in the action field.
- **Listeners act.** In a two-shot, the character not speaking still has an expression and a small action.
- **Size the face for the emotion.** Small changes such as smirk, squint and worried need a close-up. Shocked, laugh and cry read in a medium.

In the scene, `engine.animation.perform` draws an actor from layered actions and expression cues:

~~~python
from engine.animation import idle, perform, recoil, talk_envelope

said = talk_envelope(clock, "lie")                       # mouth and hand beats from the take
perform(m, t, sana, at, yaw, idle(t), recoil(t, clock.word("key", "key")),
        face=[(0, "smile"), (clock.word("alone", "alone"), "worried"), (clock.start("key"), "determined")],
        look=stranger_head, talk=said, id="sana")
~~~

- `face` takes the beat plan's expression names with the time each begins. Cues cross-fade in 0.22 s and a blink lands on each change. For a slower or partial change pass `blend=(name, weight)` to `pose`.
- `look` holds the eyes and head on a world point. `gaze`, `blink` and `talk` are also direct `pose` arguments.
- The action field maps to helpers such as `nod_yes`, `shake_no`, `shrug`, `point`, `wave`, `think`, `lean_in`, `recoil`, `slump`, `sit`, `pick_up`, `hand_over` and `turn_around`. The [acting cookbook](../docs/direction.md#acting-cookbook) has a recipe per situation, the [scene API](../engine/SCENE_API.md#acting) every signature, and the asset library a card per expression and action.

## Story to clock

Use lowercase IDs as enduring anchors, e.g. hook, doubt, test, answer. Keep related phrases together so Kokoro can connect them. Write separate lines for a speaker change or intentional pause. Use words for ambiguous abbreviations, dates and currency. The Kokoro worker concatenates the exact 24 kHz samples, carries segment offsets, and uses its model token durations. Inspect audio/words.json for punctuation, contractions and repeated words. These are timing estimates, so check emphasized contacts against the sound.

- clock.start("doubt") gives the line's recording start, including any natural lead-in.
- clock.word("test","gust",0) finds the first matching token, case insensitive. Adjust the third argument for repetitions. Match the actual token spelling.
- clock.length covers every sample and the chosen final hold rounded up to a whole frame. At 30 fps each frame consumes 1,600 samples at 48 kHz.
- The scene starts at zero. Keep the closing expression through the tail. Do not assign every line exactly one shot. An insert can precede a noun, or a reaction can bridge two lines.

## Design the cast, then block action

Create a cast sheet following [character construction](../docs/custom-characters.md). Use a camera-neutral view to judge silhouette, then inspect the actual lighting and face masks. Build terrain, architecture and fixed props inside world(m). Put every moving prop and animated contact in animate(m,t). Use one coordinate system for the prop and both participants. Never accumulate motion from previous frames. The renderer revisits frames and samples fractional times for blur.

For a catch or handoff, anchor the event to a word or physical marker. Start the eye turn several frames before the shoulder. Offset the elbow and shift the torso toward the support foot. Reach, hold, transfer weight, detach, overshoot slightly and settle. Use one world-space point for both the hand and handle through contact. Transfer parentage only when the receiver is holding the object. Inspect the two frames on either side of each contact. For a throw, after release use position = initial position + velocity × time + half acceleration × time squared. Choose gravity in scene units, account for scale and test impact against the surface. Never stretch the arm to hide a blocking error.

Use walk with local time t minus entrance time. Set stride, cadence and yaw deliberately. During a turn or stair climb use steps with explicit terrain heights and headings. A foot remains stationary through its weighted phase. Use pose for listening and reaction holds. Blink during eye shifts, then let the face read. A second character should respond after the cause. Keep screen direction consistent.

## Camera direction on specific words

For every shot record its first subject, destination, intended emotion, duration, light, onset word, contact, caption lane and visible test. Draw a floor plan with the action axis and camera side. Preview at portrait size. Put the face in the upper half with clearance for hair. Give moving feet and hands room to enter. Take the shot type for each beat from the beat plan. Add an insert or a reaction between beats when it earns its cut.

1. Prefer the [shot helpers](../docs/direction.md#from-storyjson-to-a-shot): they frame a subject by name, keep the face above the caption band and pass the camera check. Hand-key a `Shot` only for a path no helper describes. For that, set a unique shot name, an absolute start in seconds and two or more increasing keys. Each key contains time, camera position, target, vertical FOV in degrees and optional bank. Aim tracks focus. A fixed shot repeats its first pose at the end.
2. For subject height H occupying fraction p of frame height, start near H / (2 p tan(vertical FOV / 2)). Convert degrees to radians in code. A 45° lens and 3.5-unit actor at 75% height start near 5.63 units. Check horizontal clearance separately at 9:16.
3. Establish scale with a wide. Track beside a moving actor with a lead offset. Push toward the decision from the same side of the axis. Use a tighter insert on contact. Reveal by moving around an obstruction. Let motion settle when a viewer must read.
4. Match direction, foreground depth and eyeline across cuts. Use modest bank only when motivated. Avoid a vertical look vector. For fast arcs add intermediate keys and increase sd gradually. Use fast or rush only around necessary motion since these increase shutter sampling.
5. Choose the light per location: `dawn`, `noon`, `dusk`, `night`, `alpine`, or a graded look (`golden_hour`, `sunset`, `overcast`, `stormy`, `moonlit`, `neon`, `interior_warm`, `interior_cool`, `candlelight`, `space`). Use the [pairing table](../docs/direction.md#pairing-sets-lights-and-effects). Size shadow bounds around the action. Check faces against the background and retain a visible rim. Use grounded cast shadows, contact pads, atmospheric particles and foreground parallax to communicate depth. Verify camera paths against trees, walls and props between keys.
6. Render the hardest interaction and the ending together with proof. Use the board to compare the first, middle and last frame of every shot. Inspect motion between those frames in both clips. Pin the hardest shot via proof_shot and extend the ending back to the decisive action via ending_shot if needed.

The Red Scarf is a 16 second film. It uses an early hand-to-post contact, a separate reaction, a high-angle weather change, a reverse view hiding the house, a matching red insert and a moving wide to reveal where both people are going. [Wrong Address](../examples/longform/plan.md) plans 25 beats of coverage and acting for 100 seconds on one landing. Reuse the decision process and build a different cast, location, action and camera for each episode.
