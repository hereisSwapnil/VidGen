# Directing an original 3D film

Use [the API](../engine/SCENE_API.md) beside [the annotated working example](../examples/scarf/scene.py). The NoCodeHack engine is inside this skill. The runner imports its scene, camera, pose, renderer, audio and checks directly. Use VidGen commands throughout.

## Story review

Start with the audience's question. Finish this sentence in plain language before writing dialogue. “Because ___ chose ___ when ___ went wrong, ___ happened, and now ___.” For a mystery, substitute the clue that changes our understanding. For an explainer, connect the prediction, demonstration and result. Keep deliberate ambiguity where the brief calls for it.

1. **Give the lead something to do.** Show what they stand to lose. Let a first attempt expose a problem. Show what they notice, change or give up. Imagine removing their decision. If the outcome stays the same, revise the action or make the real decision maker the lead.
2. **Make the middle change the odds.** Give the alternative a fair chance. Let a setback force a new tactic, reveal a cost or change a relationship. Three bigger versions of the same stunt count as one idea. Keep the strongest and spend the remaining time on the response.
3. **Make the result fair.** For contests, establish what qualifies, what wins and how viewers will tell. Demonstrate any ambiguous term like “perfect.” Show why each strategy could work, apply the same test to both, and show what passes or fails. Give the judge, rival or narrator a short reason if the rule is hard to infer. Check whether a surprise would disqualify the winner under the stated rules.
4. **Answer the question before the joke.** Pair each planted clue, unusual sound and direct question with its answer. Remove distracting clues. Try one ending where a character acts differently and another where an earlier detail acquires meaning. Keep the one that makes the change clearer. A joke should reward what the viewer just learned. End on a look or action if the line adds nothing.
5. **Test the cut.** Retell it once using “because” and “so.” Check what the pictures prove with the last line removed. Time the attempt, turn, result and reaction separately. If the cut feels rushed, identify the missing action before adding seconds. If the setup drags, cut a repeated claim. A beat count alone says nothing about whether the story works.

### Stage the decisive object

Show the object before the audience needs to recognize it. For a prize, establish its identity separately from the entries. Design a distinctive silhouette, material, scale reference and detail specific to the event. Show the test, the verdict, the transfer and the recipient's reaction in readable order. Keep the award and hands clear of the caption lane and frame edges. Use an insert if a small object matters. Give a transformation an observable cause and show both states.

Play the sequence once at phone size with sound off. Describe what changed hands, who earned it and what the other character did next. If the object reads as a colored dot or could be mistaken for an earlier prop, change its shape, framing, contrast or hold, then retest. Listen with the picture hidden for any question the script forgets to answer. Apply the same check to a clue, demonstration or changed relationship when there is no physical prize.

## Write the pictures before dialogue

For a reversal, try the engine's eight beats. Write a visible action for each, then compress adjacent beats for short formats. The following original example follows an inventor in a parade.

| Beat | Dramatic job | Frame and sound decision |
|---|---|---|
| 1 | A strange choice makes a promise | An inventor cuts a hole in her prize umbrella. Start on scissors closing. |
| 2 | Stakes establish what could go wrong | Pull back to the wind parade and its finish arch. A ribbon snaps taut. |
| 3 | A doubter voices what we think | A spectator shelters his cake and points at the hole. Hold his incredulous look. |
| 4 | A rival shows a seemingly better choice | A huge solid canopy fills the frame and blocks her from view. |
| 5 | Escalate two or three times | Flags snap, hats lift and the rival's feet scrape the ground. Shorten each hold. |
| 6 | Pay off the failure physically | The rival's canopy flips inside out in a gust. Stay wide enough to see why. |
| 7 | Show the mechanism | The inventor's little vent flutters. Use a cutaway and a familiar visual analogy. Verify real claims separately. |
| 8 | Return to the promise | The spectator cuts a hole in his napkin canopy. Reveal the untouched cake. |

For intimate stories use a choice, misunderstanding, reversal and recognition. For science use a prediction, controlled change, result and explanation. For a supplied script retain its intent. Each cut must reveal new information or change the viewer's relationship to the action. Remove redundant narration. Keep an ending the viewer can recognize without the last line.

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

For every shot record its first subject, destination, intended emotion, duration, light, onset word, contact, caption lane and visible test. Draw a floor plan with the action axis and camera side. Preview at portrait size. Put the face in the upper half with clearance for hair. Give moving feet and hands room to enter. Use an establishing view, a detail insert and a reaction only when each earns its cut.

1. Set a unique shot name, an absolute start in seconds and two or more increasing keys. Each key contains time, camera position, target, vertical FOV in degrees and optional bank. Aim tracks focus. A fixed shot repeats its first pose at the end.
2. For subject height H occupying fraction p of frame height, start near H / (2 p tan(vertical FOV / 2)). Convert degrees to radians in code. A 45° lens and 3.5-unit actor at 75% height start near 5.63 units. Check horizontal clearance separately at 9:16.
3. Establish scale with a wide. Track beside a moving actor with a lead offset. Push toward the decision from the same side of the axis. Use a tighter insert on contact. Reveal by moving around an obstruction. Let motion settle when a viewer must read.
4. Match direction, foreground depth and eyeline across cuts. Use modest bank only when motivated. Avoid a vertical look vector. For fast arcs add intermediate keys and increase sd gradually. Use fast or rush only around necessary motion since these increase shutter sampling.
5. Use dawn, noon, dusk, night or alpine. Size shadow bounds around the action. Check faces against the background and retain a visible rim. Use grounded cast shadows, contact pads, atmospheric particles and foreground parallax to communicate depth. Verify camera paths against trees, walls and props between keys.
6. Render the hardest interaction and the ending together with proof. Use the board to compare the first, middle and last frame of every shot. Inspect motion between those frames in both clips. Pin the hardest shot via proof_shot and extend the ending back to the decisive action via ending_shot if needed.

The Red Scarf uses an early hand-to-post contact, a separate reaction, a high-angle weather change, a reverse view hiding the house, a matching red insert and a moving wide to reveal where both people are going. Reuse this decision process and build a different cast, location, action and camera for each episode.

## Frame the explanation for a phone

Choose the object or action the viewer should notice first in each shot. Block its real-world proportions against a familiar reference such as a hand, desk or doorway. Then check its on-screen size in the actual camera. For a detail too small at that scale, cut closer or use a clearly schematic insert. Keep reference objects and subject sizes consistent across neighboring shots.

Show the normal state before the change. Hold the view long enough to compare the same parts. Give a changing value a readable label or unit. For a diagram, give each important state a shape, position or text cue as well as color. Leave open space around the main action and stop background motion when it competes for attention. Remove props, decorative lines and effects that cross the subject or read as a second explanation.

Check the opening, the busiest moment and the result in a phone-size view of the intended composition, including captions. Look at the edges for cropped props and check that hands, labels, counters and captions stay clear through the whole move. Watch the rough sequence once without sound, then with the script or draft narration. State what changed and what caused the next event from the material shown. Reframe, simplify or add an intermediate state wherever that chain breaks.

## Test the scene before building the film

Frame the main character and decisive object together at delivery size under the intended lighting. Check how the silhouette, setting and materials read against the brief. A generic character scaled down still has the same proportions and posture. For a role that needs a different body, movement or contact, test the specific asset and blocking before planning other scenes around it.

Make a short moving test that shows the object before contact, the action itself, and the new state after contact. Anchor the object and hands in world space during a grip or handoff. Hold briefly after the result so a first-time viewer can name it. If the rig cannot perform the action convincingly, change the staging, build the missing asset or resolve the change in visual direction with the creator. Start the full render after the decisive beat reads.
