# How much time does the story need?

Start with the question the listener should be able to answer. For a detailed explainer, plan **60–150 seconds or longer**. Give the mechanism room to unfold. The story can run beyond 150 seconds whenever the requested depth warrants it. Honor explicit lengths. Use a smaller example from this skill to design a scene inside a longer film.

## Choose the scope before writing

The Earth pilot moved from a passenger to the ocean, atmosphere and orbit. Its last line answered a question the passenger never asked. Here are three ways to fix that, each with a different promise.

| Approximate length | Opening promise | Where the time goes | Payoff |
| --- | --- | --- | --- |
| 60–80 s | Why did my coffee spill when the bus stopped? | Watch the cup, rewind, see what slowed down, predict what happens at the beach. | A match cut turns the small wave in the cup into the Pacific. |
| 90–150 s | What changes outside this bus window if Earth stops turning at noon? | Establish the sea and sun in the first shot. Explain inertia, follow the water, then track the same patch of sunlight. | The spill took a second. The trip back to noon takes a year. |
| 150 s and up | Why can a parked bus be moving so fast? | Follow one passenger from the road to space. Let them calculate the speed from distance and time. Compare an equatorial stop with a stop near a pole, then return to the original view. | The passenger predicts which coast starts with more eastward speed relative to the stopped ground, and why. |

These are alternative **editorial plans**. Keep a required topic even if the film needs a longer route to explain it.

## A deeper explanation in practice

Read the [full spoken script](../templates/earth-story.txt) aloud. The [short casting excerpt](../templates/earth-read.txt) is for comparing voices. Use the [direction file](../templates/earth-direction.txt) separately.

1. **Enter at noon.** Frame the paper cup against the Pacific. Show the clock and sun naturally in the same view. Let the viewer see calm water, then hear brakes. Keep the horizon and the cup rim parallel.
2. **Make a prediction.** Stop on the first drop leaving the rim. Ask what would happen at planetary scale. Wait long enough to form a guess. A visible pause here buys more understanding than another statistic.
3. **Replay from the curb.** Give the cup and liquid the same forward velocity at first. Track both against one roadside post. The hand slows the cup. The coffee initially keeps going until other forces change its motion. Avoid a mysterious forward force arrow. Name inertia after the listener has seen it.
4. **Move the reference point.** The bus parks. Pull back from the window to see the coast moving with the equator. Use one arrow for land and one for water. Freeze the ground only. Let the water arrow continue. This is a thought experiment about initial velocity. It cannot predict a particular wave height or local flood.
5. **Let the window lead the change of subject.** Hold on the reflected sun after the wave. Return to the original noon clock. The viewer has seen what the water does in the first seconds. Now follow the light for much longer. Use a separate schematic so the audience understands that the bus is an observation point in an imagined experiment.
6. **Make the year visible.** Hold a marked Earth in fixed orientation relative to distant stars. Advance its orbit around the Sun. At half an orbit, the marked equatorial site faces away. Complete the orbit to bring the Sun back to its meridian. Cut to the original cup and noon clock with a changed year. Keep the final image quiet.

### Extend only where a listener needs help

For a more detailed chapter, insert a question at the parked bus. “If the bus is parked, how can we be moving? Look at that palm tree. It stays beside your window because it's travelling with you. Now imagine watching from space. In one turn, that tree traces a circle about forty thousand kilometres around. It takes about twenty-four hours. That's how a parked bus can be moving faster than a passenger jet.”

Show the calculation in the illustration. For a latitude comparison use the smaller circle traced near a pole. Keep the consequence limited to **initial speed**. Terrain and water depth affect subsequent damage. For a longer solar-day explanation, first demonstrate one normal noon-to-noon interval, then repeat with rotation disabled. End on the original question. Never stack all three expansions simply to reach a word count.

## Plan and review by ear

- Measure a representative take in the same language and performance style. Estimate duration as draft word count × sample duration / sample word count, plus additional planned silent action. Ordinary breaths already in the sample count once. Use the same tokenization and spoken-out numbers in both texts. Replace estimates with the actual recording.
- Give each chapter an entry question, one observation, its explanation and a consequence that motivates the next question. Write the transition as a spoken line. If “another interesting fact” is doing the work, find a connection or move the tangent.
- For long reads, listen at every chapter boundary. Check the last thought of the previous passage and first thought of the next in one playback. Compare accent, mic distance, energy, tense and pronunciation with the opening. Mark any unwanted speaker change for a retake.
- For the full edit, ask what someone could predict after each chapter. Record a listener's actual answer when available. Label your own retelling as self-review.

The chapter design adapts [Mayer's work on learner-paced segments](https://www.cambridge.org/core/books/abs/multimedia-learning/segmenting-principle/37240877DDA0362355ADB39936027982) to a continuous video. The time ranges are production choices. [NASA Earth facts](https://science.nasa.gov/earth/facts/) supplies the dimensions and periods. [Smithsonian Air and Space](https://howthingsfly.si.edu/ask-an-explainer/if-earth-stopped-rotating-its-axis-what-would-happen) discusses the sudden-stop assumption.

### Estimate from a real audition

Run this from the skill directory after recording the sample. A six-second allowance below is illustrative. Use only the additional silence in the actual shot plan.

```sh
python3 scripts/read_time.py templates/earth-read.txt "$E/audio/narrator-a/english-narrator.wav" templates/earth-story.txt --holds 6
```

The estimator reads the primary audio stream with FFprobe and counts whitespace-separated words. Supply only the words actually spoken. Remove unintended leading or trailing silence on a copy before estimating. A rapid performance can understate the time needed to teach a new idea. This number guides planning and never sets a speed target or a maximum duration.

## What the local rehearsal revealed

The 87-word casting take lasted 28.8 seconds. Its pace predicted an 85-second dry read of the 257-word script. The actual full take ran 70.7 seconds. It compressed the speed explanation and left almost no room to answer the questions. An edited audition ran 82.7 seconds after adding 12 seconds across selected gaps. This was a self-review. The voice still sounded brisk during the speed figure around 0:44. Direct a more measured delivery there before selecting a master. These measurements describe one run. Never infer speaker consistency from a preset name.

Listen for the change around 0:54 when the water question gives the listener room to predict. Around 1:01 the window brings back the sun, then the closing line compares one second with a year. If the performance feels flat inside a phrase, retake the phrase in context. Inserting silence can only change the space around it.

For a clean, dry mono or stereo PCM16 WAV, [holds.py](../scripts/holds.py) inserts silence manually selected by ear. Supply a JSON array of pairs such as `[[4.52,0.3],[8.25,0.45]]`. Each pair uses the original recording time in seconds and the additional duration. The script checks a quiet interval and tapers the edit. Review every join for interrupted phonemes, unnatural breaths and noise changes. Never reuse positions from a different recording. Regenerate alignment, captions and action cues from the edited voice.

```sh
python3 scripts/holds.py "$E/audio/dry.wav" "$E/holds.json" "$E/audio/timed.wav"
```
