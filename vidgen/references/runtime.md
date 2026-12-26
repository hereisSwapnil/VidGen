# Runtime, pace and word budgets

Use this to size a script before recording, to measure a real audition, and to plan chapters for a long explainer. Story structure is in [long-form stories](story-longform.md).

## Budget before you write

Default film length is 90 to 120 seconds. Plan with these numbers, then replace them with the recording.

| Film length | Beats in story.json | Spoken words | Written pauses | Shots |
| --- | --- | --- | --- | --- |
| 30 s | 7 to 9 | 65 to 80 | 3 s | 8 to 10 |
| 60 s | 14 to 16 | 135 to 155 | 7 s | 15 to 20 |
| 90 s | 21 to 24 | 205 to 230 | 10 to 12 s | 22 to 30 |
| 120 s | 28 to 32 | 275 to 305 | 14 to 17 s | 30 to 40 |
| 180 s | 42 to 46 | 415 to 460 | 22 to 26 s | 45 to 60 |

Rules of thumb at the default speed of 0.95:

- **2.4 spoken words per second of finished film**, range 2.2 to 2.6. This already includes segment gaps, written pauses and the tail.
- **One beat is about 4 seconds**: 8 to 12 words plus its pause. A beat over 25 words speaks for more than 8 seconds. Split it.
- **Leave 10 to 14 percent of the runtime silent.** Put it after the hook question, before the reveal, and under the final image.
- Short connected beats run slower per word than long paragraphs, because each beat is a separate synthesis segment with its own lead-in and release.

Check a draft without recording:

```sh
python3 run.py story ../projects/my-film
python3 scripts/read_time.py --story ../projects/my-film/story.json --speed 0.95 --tail 0.6
```

`run.py story` validates the brief and beats, prints beats, words and the estimate, then lists mechanical story notes. The estimate guides planning. It never sets a voice speed and never proves a duration. `run.py voice` prints the recorded length beside it.

## Where the numbers come from

The estimator in [read_time.py](../scripts/read_time.py) models each beat as 0.6 seconds of segment gap plus words ÷ (3.6 × speed), then adds written pauses and the tail. Those two constants were fitted to three sets of takes made with this skill's Kokoro adapter.

| Take | Words | Segments | Recorded | Model | Error |
| --- | --- | --- | --- | --- | --- |
| The 14 voice samples shipped in `samples/`, one sentence each, preset speeds 0.87 to 1.09 | 122 | 14 | 50.8 s | 43.3 s | 15% under |
| Casting excerpt, [pace-sample.txt](../templates/pace-sample.txt) | 87 | 6 | 28.8 s | 27.8 s | 3% under |
| Full explainer read, [explainer-script.txt](../templates/explainer-script.txt) | 257 | 12 | 70.7 s | 78.6 s | 11% over |

Each shipped sample carries about 0.3 seconds of lead-in and 0.6 seconds of release around roughly 3.2 words per second of speech. Long connected lines ran at 3.0 to 3.6 words per second overall. The fit sits between them, so expect an error of about 15 percent either way. Speakers differ: among the shipped samples `af_nicole` presets are the slowest and `am_fenrir` presets the fastest. A new speaker needs its own audition.

## Estimate from a real audition

Once one representative take exists, prefer it over the constants. Record the casting excerpt or 6 to 8 beats of the real script in the chosen voice and speed, then scale by word count. Add only the silence the shot plan needs beyond the pauses already in the sample.

```sh
python3 scripts/read_time.py templates/pace-sample.txt "$E/audio/narrator-a/english-narrator.wav" "$E/draft.txt" --holds 6
```

The estimator reads the primary audio stream with FFprobe and counts whitespace-separated words. Supply only the words spoken. Spell out numbers the same way in both texts. Trim unintended leading or trailing silence on a copy first. A rapid performance can understate the time needed to teach a new idea.

## When the take is short or long

- **Target is 90 s or more and the take is under 85 percent of it.** The story is missing a step, usually an escalation, the midpoint turn or the payoff of a plant. Add that step. Never pad with adjectives, repeat a fact, or slow the voice below a natural pace.
- **Flexible target, take runs over.** Keep it if every beat passes the [rubric](story-longform.md#self-review-rubric). Tell the creator the measured length and what the extra seconds buy.
- **Hard limit, take runs over.** Simplify the setup, merge repeated attempts or reduce the premise. Keep the reversal, the last line and the final image. Never trim the ending or cut speech in the audio.

## Chapters for a long explainer

Start with the question the listener should be able to answer at the end. For a detailed explainer plan 90 to 180 seconds and give the mechanism room. Use [explainer with a character](story-longform.md#explainer-with-a-character) for the spine and these rules for the chapters.

- Give each chapter an entry question, one observation, its explanation and a consequence that raises the next question. Write the transition as a spoken line. If "another interesting fact" is doing the work, find the connection or cut the tangent.
- Carry one object across every change of scale. A spill in a cup becomes a wave at a coast. Say where the analogy ends.
- Stop for a prediction before each answer. A visible pause there buys more understanding than another statistic.
- Extend only where a listener needs help. Never stack side topics to reach a word count.
- Listen at every chapter boundary: the last thought of one and the first of the next in one playback. Compare accent, energy and pronunciation with the opening. Mark any unwanted change for a retake.
- After each chapter, write what a listener could now predict. Label your own retelling as self-review.

The shipped example is one explainer at three scopes. Each promise needs a different length.

| Length | Opening promise | Where the time goes | Payoff |
| --- | --- | --- | --- |
| 60 to 80 s | Why did my coffee spill when the bus stopped? | Watch the cup, rewind, see what slowed down, predict the beach. | A match cut turns the wave in the cup into the Pacific. |
| 90 to 150 s | What changes outside this bus window if Earth stops turning at noon? | Establish sea and sun in the first shot. Explain inertia, follow the water, then track the same patch of sunlight. | The spill took a second. The trip back to noon takes a year. |
| 150 s and up | Why can a parked bus be moving so fast? | Follow one passenger from road to space. Compute the speed from distance and time. Compare equator and pole. | The passenger predicts which coast starts with more eastward speed, and why. |

Read the [full spoken script](../templates/explainer-script.txt) aloud for the middle scope. Use the [casting excerpt](../templates/pace-sample.txt) to compare voices and the [direction note](../templates/voice-direction.txt) as a model for directing a read. [NASA Earth facts](https://science.nasa.gov/earth/facts/) supplies the dimensions and periods. [Smithsonian Air and Space](https://howthingsfly.si.edu/ask-an-explainer/if-earth-stopped-rotating-its-axis-what-would-happen) discusses the sudden-stop assumption. The chapter design adapts [Mayer's segmenting principle](https://www.cambridge.org/core/books/abs/multimedia-learning/segmenting-principle/37240877DDA0362355ADB39936027982) to continuous video.

### What the rehearsal revealed

The 87 word casting take predicted an 85 second dry read of the 257 word script. The full take ran 70.7 seconds, compressed the speed explanation and left no room to answer its own questions. An edited audition ran 82.7 seconds after adding 12 seconds across selected gaps. This was a self-review. Lesson: a scaled estimate misses how a model rushes long lines. Split long lines into beats, write the pauses into story.json, and listen.

## Add thinking pauses to a finished take

Prefer writing `pause` on the beat and recording again. For a clean, dry mono or stereo PCM16 WAV that must be kept, [holds.py](../scripts/holds.py) inserts silence at positions chosen by ear. Supply a JSON array of pairs such as `[[4.52,0.3],[8.25,0.45]]`: original recording time in seconds and the added duration.

```sh
python3 scripts/holds.py "$E/audio/dry.wav" "$E/holds.json" "$E/audio/timed.wav"
```

The script checks for a quiet interval and tapers the edit. Review every join for interrupted phonemes, unnatural breaths and noise changes. Never reuse positions from a different recording. Regenerate alignment, captions and action cues from the edited voice. If a phrase sounds flat, retake the phrase in context. Silence only changes the space around it.
