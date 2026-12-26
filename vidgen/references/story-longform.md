# Long-form stories · 90 to 180 seconds

Read this before writing any film of 90 seconds or more, and before pitching. For 15 to 60 seconds use [short structures](story-shorts.md). Word budgets and the estimator are in [runtime](runtime.md). A complete worked plan is in [Wrong Address](../examples/longform/plan.md). Study the method and write original material. Never reuse its plot, names or lines.

A long film fails in the middle. Ninety seconds is 22 beats, and a premise with one idea runs out at beat 8. Everything below exists to give the middle and the ending work to do.

## The contract

Every long-form script meets all twelve. Each is checked in the [rubric](#self-review-rubric).

1. **Hook inside 3 seconds.** A concrete image or a question. A strange act beats a strange fact. No greeting, no "have you ever wondered", no scene-setting before the act.
2. **An open loop by 10 seconds.** One question the viewer cannot answer yet and wants to. Close it on screen. Never close it early and never leave it open.
3. **A lead who wants something.** Named, visible, with something to lose. The lead's choices cause the ending. If removing the lead's decision leaves the outcome unchanged, the lead is the wrong character.
4. **Escalation in three steps.** Each step changes the situation: a new fact, a higher cost, a closed exit. Three bigger versions of the same event count as one step.
5. **A midpoint turn.** Between 45 and 60 percent of the runtime the lead's current tactic stops working. The second half cannot be more of the first half.
6. **A reversal or reveal that recontextualises the opening.** After it, the first line or first image means something else. It comes from a choice the lead makes, shown as an action.
7. **Setups and payoffs.** Plant early, pay late. At least three plants. Each plant has a job in its own scene so it does not look like a clue. Every payoff has a plant. Every plant is paid.
8. **Specifics.** "Two small yellow boots" over "signs of a child". A number, a colour, an object, a name. If a sentence could appear in any film about the topic, replace it.
9. **A pattern interrupt every 8 to 12 seconds.** Something changes for the eye or ear: a new angle size, a sound, a silence, a prop entering, a jump in time, a direct question. See [interrupts](#pattern-interrupts).
10. **Narration adds what the picture cannot.** Motive, time, a lie, a number. Never caption the picture with the voice. Let the strongest image play under silence or under a line about something else.
11. **A last line that lands.** Short, concrete, and it turns a planted phrase. It is spoken by or about the lead. It does not explain the story.
12. **A final image that resolves.** Muted, the last frame shows what changed. It answers the first image.

## Order of work

Do these in order. Do not write narration until step 5.

1. **Write the truth first.** In three sentences, what really happens and why, with nothing hidden. For a twist, this is the story the viewer only understands at the end.
2. **Choose what the viewer believes.** Write the wrong reading they will hold for the first two thirds and the single action that breaks it. Both readings must fit every shot. If the wrong reading needs a lie from the narrator, restage it. The narrator may withhold. Characters may lie.
3. **Fix the two ends.** Write the first image and first line beside the last image and last line. Finish: "At first ___ looks like ___. After ___ does ___, the same ___ means ___."
4. **Build the middle from consequences.** List the lead's want, the obstacle, tactic 1, why it fails, tactic 2, what it costs. Place the midpoint turn. Then list three plants and where each pays.
5. **Pick a structure** below and fill its beat sheet with one sentence of visible action per step. Check the times against the film length.
6. **Write the beats.** One thought per beat, 8 to 12 words, spoken English, concrete nouns, active verbs. Put "but" or "so" between adjacent beats in your head. Where only "and then" fits, a cause is missing.
7. **Direct every beat** with the fields in [writing for the screen](#writing-for-the-screen).
8. **Run the rubric. Revise. Run it again.** Two full revisions minimum. Log each in the episode record with what failed and what changed.
9. **Check the numbers** with `python3 run.py story PROJECT`.

## Structures

Pick by the question the viewer is waiting on. Each sheet gives the job of every step and its window at three lengths. Words are budgeted at 2.4 per second of film, which already allows for pauses. A step may hold fewer words than shown, not more. Steps can trade a few seconds. The midpoint turn and the reversal cannot move by more than 5 percent.

| Viewer's question | Structure |
| --- | --- |
| Why is she doing that? | [Twist story](#twist-story) |
| How did that happen? | [Mystery and reveal](#mystery-and-reveal) |
| Can the weaker one win? | [Underdog](#underdog) |
| What would happen if? | [What-if thought experiment](#what-if-thought-experiment) |
| Why does this work? | [Explainer with a character](#explainer-with-a-character) |
| Who is the fool here? | [Fable with a sting](#fable-with-a-sting) |
| How are these two connected? | [Dual timeline](#dual-timeline) |
| Will they make it in time? | [Countdown](#countdown) |

### Twist story

Use when the truth is simple and the misreading is natural. The viewer must be able to rewatch and find every clue.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Hook | A strange act and the question it raises. State the wrong belief as fact if the narrator can do it honestly. | 0–5 s · 10 w | 0–7 s · 15 w | 0–11 s · 25 w |
| False picture | Place, lead, want, and the reason the viewer assumes the obvious reading. Plant two details here. | 5–20 s · 35 w | 7–26 s · 45 w | 11–40 s · 70 w |
| Escalation ×3 | Three steps. Each changes what we fear, not how loud it is. Plant the third detail. | 20–43 s · 55 w | 26–58 s · 75 w | 40–86 s · 110 w |
| Midpoint turn | The lead's current tactic stops working. The other side gains the advantage. | 43–52 s · 20 w | 58–70 s · 30 w | 86–104 s · 45 w |
| Low point | The lead's cover story or first plan fails in the open. | 52–59 s · 15 w | 70–79 s · 20 w | 104–119 s · 35 w |
| Reversal | One choice by the lead shows the truth. Show it as an action with an object. | 59–70 s · 25 w | 79–94 s · 35 w | 119–140 s · 50 w |
| Recontextualise | Replay two or three planted details with their new meaning, one line each. Give the reason for the lead's choice. | 70–81 s · 25 w | 94–108 s · 35 w | 140–162 s · 55 w |
| Sting and final image | One last turn that raises the stakes after the fact. Last line, then a silent image. | 81–90 s · 20 w | 108–120 s · 30 w | 162–180 s · 45 w |

Fails when: the twist depends on information that was never on screen, the narrator lied, or the reveal changes a fact but not a feeling.

### Mystery and reveal

Use when the effect is visual and the cause can be shown in one shot. The viewer plays detective beside the lead.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Impossible result | Open on the effect with no cause in frame. | 0–6 s · 15 w | 0–8 s · 20 w | 0–13 s · 30 w |
| Who needs the answer | The lead, what it costs them not to know, and a deadline. | 6–16 s · 25 w | 8–22 s · 35 w | 13–32 s · 45 w |
| Obvious theory | Test it on screen. Kill it with a visible result. | 16–31 s · 35 w | 22–41 s · 45 w | 32–61 s · 70 w |
| Second theory | Test it. It half works and leaves one clue that fits nothing. | 31–45 s · 35 w | 41–60 s · 45 w | 61–90 s · 70 w |
| Midpoint turn | The leftover clue makes it personal or makes it worse. | 45–54 s · 20 w | 60–72 s · 30 w | 90–108 s · 45 w |
| Third look | The lead goes back to the opening image and notices what was always in frame. | 54–65 s · 25 w | 72–86 s · 35 w | 108–130 s · 55 w |
| Reveal | Replay the opening event from the reverse angle so the cause is seen, not told. | 65–79 s · 35 w | 86–106 s · 50 w | 130–158 s · 65 w |
| Consequence | What the lead now does differently. Last line and final image. | 79–90 s · 25 w | 106–120 s · 35 w | 158–180 s · 55 w |

Fails when: the cause is told in a paragraph, the theories are straw men, or the answer was unguessable.

### Underdog

Use when two approaches can face the same visible test. The win must come from what made the lead look weak.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Mismatch | The lead and the favourite in one frame. | 0–6 s · 15 w | 0–8 s · 20 w | 0–13 s · 30 w |
| Want and rule | Why the lead needs this now. State how winning is judged. | 6–18 s · 30 w | 8–24 s · 40 w | 13–36 s · 55 w |
| Attempt 1 | Fails for a reason we can see. Plant the lead's odd habit or flaw. | 18–31 s · 30 w | 24–41 s · 40 w | 36–61 s · 60 w |
| Attempt 2 | The lead copies the favourite and fails worse. | 31–43 s · 30 w | 41–58 s · 40 w | 61–86 s · 60 w |
| Midpoint turn | The flaw from attempt 1 turns out to do something the favourite cannot. | 43–52 s · 20 w | 58–70 s · 30 w | 86–104 s · 45 w |
| Costly preparation | The lead gives something up to build on the flaw. | 52–63 s · 25 w | 70–84 s · 35 w | 104–126 s · 55 w |
| The test | Same rule for both. Show the favourite's run first, then the lead's, with no cutaway at the decisive moment. | 63–77 s · 35 w | 84–103 s · 45 w | 126–155 s · 70 w |
| Result | The verdict, the doubter's reaction, last line, final image. | 77–90 s · 30 w | 103–120 s · 40 w | 155–180 s · 60 w |

Fails when: the favourite loses through bad luck, the judge bends the rule, or the lead wins by trying harder at the same method.

### What-if thought experiment

Use for an idea with consequences that chain. One character lives through all of them.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Hook | The what-if as one image inside an ordinary day. | 0–5 s · 10 w | 0–7 s · 15 w | 0–11 s · 25 w |
| The rule | Change exactly one thing. Say what stays the same. | 5–14 s · 20 w | 7–19 s · 30 w | 11–29 s · 45 w |
| Consequence 1 | Fun and expected. Let the character enjoy it. | 14–27 s · 30 w | 19–36 s · 40 w | 29–54 s · 60 w |
| Consequence 2 | Follows from the first and is less obvious. A cost appears. | 27–41 s · 35 w | 36–55 s · 45 w | 54–83 s · 70 w |
| Midpoint turn | The change turns on the character personally. | 41–52 s · 25 w | 55–70 s · 35 w | 83–104 s · 50 w |
| Consequence 3 | Jump in scale to the whole street, city or planet. | 52–67 s · 35 w | 70–89 s · 45 w | 104–133 s · 70 w |
| Reversal | The wish removes the thing the character wanted it for. | 67–81 s · 35 w | 89–108 s · 45 w | 133–162 s · 70 w |
| Return | The opening image, altered. Last line. | 81–90 s · 20 w | 108–120 s · 30 w | 162–180 s · 45 w |

Fails when: consequences are a list in any order, more than one thing was changed, or nobody on screen pays a price. Label speculation as speculation and verify any real-world fact used as a premise.

### Explainer with a character

Use for a mechanism. The character is wrong first, so the viewer is allowed to be wrong too.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Problem and wrong guess | A character with a concrete problem states a prediction most viewers share. | 0–7 s · 15 w | 0–10 s · 25 w | 0–14 s · 35 w |
| The bet | What the character loses if wrong. Freeze before the test so the viewer commits. | 7–16 s · 20 w | 10–22 s · 30 w | 14–32 s · 45 w |
| Test 1 | The prediction fails on screen. | 16–29 s · 30 w | 22–38 s · 40 w | 32–58 s · 60 w |
| Partial model | A first explanation in everyday words. It is true but incomplete. | 29–41 s · 30 w | 38–55 s · 40 w | 58–83 s · 60 w |
| Midpoint turn | A counterexample breaks the partial model. | 41–52 s · 25 w | 55–70 s · 35 w | 83–104 s · 50 w |
| Controlled change | Vary one thing. Show both states in the same frame and scale. | 52–67 s · 35 w | 70–89 s · 45 w | 104–133 s · 70 w |
| The rule, used | One spoken sentence. The character applies it to a new case and predicts correctly. | 67–81 s · 35 w | 89–108 s · 45 w | 133–162 s · 70 w |
| Return | The opening problem solved with the rule. Last line and final image. | 81–90 s · 20 w | 108–120 s · 30 w | 162–180 s · 45 w |

Fails when: the character only listens, the rule arrives before the failed prediction, or the demonstration cannot show both states. Verify every factual claim and record sources. See [development](development.md#claims-and-sources).

### Fable with a sting

Use for a simple world and a hard point. The lesson is never spoken. The sting makes the viewer the doubter.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Strange ritual | The lead does something that looks foolish. Start on the act. | 0–6 s · 15 w | 0–8 s · 20 w | 0–13 s · 30 w |
| The judgment | A doubter says what the viewer thinks. | 6–18 s · 30 w | 8–24 s · 40 w | 13–36 s · 55 w |
| Rising cost ×3 | The ritual repeats. Each time it costs the lead more: money, sleep, standing. | 18–41 s · 55 w | 24–55 s · 75 w | 36–83 s · 115 w |
| Midpoint turn | The crowd joins in or turns on the lead, for the wrong reason. | 41–52 s · 25 w | 55–70 s · 35 w | 83–104 s · 50 w |
| Crisis | The ritual appears to have failed. | 52–63 s · 25 w | 70–84 s · 35 w | 104–126 s · 55 w |
| Hidden purpose | The purpose is seen working. Nobody explains it. | 63–76 s · 30 w | 84–101 s · 40 w | 126–151 s · 60 w |
| Sting | One more turn that implicates the doubter or shows who else knew. | 76–85 s · 20 w | 101–113 s · 30 w | 151–169 s · 45 w |
| Final image | No moral is spoken. | 85–90 s · 10 w | 113–120 s · 15 w | 169–180 s · 25 w |

Fails when: someone states the moral, the purpose works by luck, or the lead is right from the start and merely waits.

### Dual timeline

Use when a cause and its effect are far apart in time. The cut between timelines does the work a narrator would do.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Two images | Same place or object at two times. Give each timeline its own light and palette. | 0–7 s · 15 w | 0–10 s · 25 w | 0–14 s · 35 w |
| Two wants | What the lead of timeline A wants, then B. Keep both to one sentence. | 7–22 s · 35 w | 10–29 s · 45 w | 14–43 s · 70 w |
| Rhymes ×3 | Cross-cut on matched actions. Each cut answers a question left by the other line. | 22–43 s · 50 w | 29–58 s · 70 w | 43–86 s · 105 w |
| Midpoint turn | An object passes from A to B. The viewer forms a theory about the link. | 43–52 s · 20 w | 58–70 s · 30 w | 86–104 s · 45 w |
| Divergence | A fails where B seems to succeed. | 52–63 s · 25 w | 70–84 s · 35 w | 104–126 s · 55 w |
| Collision | The true link: same person, cause and effect, or the order was reversed. | 63–77 s · 35 w | 84–103 s · 45 w | 126–155 s · 70 w |
| Replay | A's opening image again, now with B's knowledge. | 77–85 s · 20 w | 103–113 s · 25 w | 155–169 s · 35 w |
| Final image | One frame that holds both times. | 85–90 s · 10 w | 113–120 s · 15 w | 169–180 s · 25 w |

Fails when: the timelines look alike, the link is announced by the narrator, or one timeline is only backstory with no want of its own.

### Countdown

Use when a visible clock can pressure a physical task. The deadline turns out to be about something else.

| Step | Job | 90 s | 120 s | 180 s |
| --- | --- | --- | --- | --- |
| Deadline | The task and the time in one sentence. Put a clock in frame. | 0–5 s · 10 w | 0–7 s · 15 w | 0–11 s · 25 w |
| The plan | Three steps, said aloud. | 5–14 s · 20 w | 7–19 s · 30 w | 11–29 s · 45 w |
| Step 1 | Works, and costs more time than planned. | 14–27 s · 30 w | 19–36 s · 40 w | 29–54 s · 60 w |
| Step 2 | Breaks. The lead improvises. | 27–41 s · 35 w | 36–55 s · 45 w | 54–83 s · 70 w |
| Midpoint turn | The clock was wrong or the goal changes. | 41–52 s · 25 w | 55–70 s · 35 w | 83–104 s · 50 w |
| Sacrifice | The lead gives up the original goal for the real one. | 52–65 s · 30 w | 70–86 s · 40 w | 104–130 s · 60 w |
| Last seconds | One continuous action. Stay on the hands and the clock. | 65–79 s · 35 w | 86–106 s · 50 w | 130–158 s · 65 w |
| Zero | The result, then what the deadline was for. Last line and final image. | 79–90 s · 25 w | 106–120 s · 35 w | 158–180 s · 55 w |

Fails when: the clock is forgotten for more than 15 seconds, steps go to plan, or the lead beats the deadline by being faster instead of by choosing differently.

## Pattern interrupts

Mark one on the beat plan at least every 12 seconds. Vary the kind. Three cuts of the same size in a row do not count.

- **Size jump.** Wide to extreme close-up, or the reverse. Skip medium.
- **Angle with meaning.** Top-down for a plan or a trap, low angle when someone gains power, point of view when a character learns something.
- **Sound in.** One hard effect on a contact: a click, a drop, a ring.
- **Sound out.** Cut the music before the turn. Two seconds of room tone is louder than a sting.
- **A prop enters.** The crowbar, the letter, the key.
- **Time jump or replay.** "Two minutes earlier." A replay from the reverse angle.
- **A counted beat.** A number that climbs or falls each time it returns.
- **Direct question** to the viewer, once per film at most.
- **Stillness.** After fast cutting, hold one face for three seconds.

## Writing for the screen

The script is the shot list. Every beat in story.json carries its spoken line and its direction, so coverage and acting are decided while writing, not found in the edit.

| Field | Required | What to write |
| --- | --- | --- |
| `id` | yes | Lowercase anchor used by the scene clock: `hook`, `turn`, `key`. |
| `text` | yes | The spoken words only. No stage directions, no speaker labels. |
| `pause` | no | Silence after the line in seconds. Use it for reactions and reveals. |
| `seconds` | plan | Estimated length of the beat including its pause. |
| `shot` | plan | One name or a list from the shot vocabulary: a framing, optionally a move. |
| `subject` | plan | What fills the frame. One thing. |
| `expression` | plan | One name from the expression vocabulary, or a map of character key to name. |
| `action` | plan | What moves, in one or two sentences. A verb the rig can perform. |
| `sound` | plan | The effect, ambience change or deliberate silence. `none` is a valid choice. |

Fields marked plan are required for films of 90 seconds or more and recommended below that. They never reach the voice, so editing them keeps the recorded take.

```json
{"id": "alone", "text": "Live alone? she asked. He smiled. All alone.", "pause": 0.9,
 "seconds": 4.1, "shot": ["close_up", "rack"],
 "subject": "two small yellow boots by the mat, then his smile above them",
 "expression": {"sana": "worried", "stranger": "smile"},
 "action": "Focus starts on the boots and pulls to his face. Her eyes drop to the boots.",
 "sound": "music out, lamp hum only"}
```

**Shot vocabulary.** `establishing`, `wide`, `medium`, `close_up`, `extreme_close_up`, `two_shot`, `over_shoulder`, `low_angle`, `high_angle`, `top_down`, `push_in`, `pull_back`, `orbit`, `tracking`, `crane`, `whip_pan`, `dutch`, `handheld`, `rack`, `pov`.

**Expression vocabulary.** `neutral`, `smile`, `happy`, `laugh`, `surprised`, `shocked`, `squint`, `determined`, `blink`, `sad`, `cry`, `angry`, `scared`, `worried`, `thinking`, `smirk`, `wink`, `sleepy`, `confused`, `disgusted`, `love`, `talk`.

How to choose each, and how they are staged, is in the [director's guide](animation-engine.md#coverage-from-the-beat-plan). Each shot name is an `engine.camera` helper and each expression name is an argument to `pose` and `perform`: see the [direction guide](../docs/direction.md) for the mapping and the [scene API](../engine/SCENE_API.md) for signatures.

Rules while writing beats:

- **Story event picks the shot.** A plant gets an extreme close-up that seems to be about something else. A lie gets a two-shot so both faces are readable. A realisation gets a push-in on the face. A power shift gets a change of camera height. A reveal of place gets a pull-back or crane.
- **Every emotional turn gets a close-up** and a named expression change, from one name to another.
- **Give each character an arc of faces.** List the expressions per character in order. If a character holds one expression for more than three beats without a reason, they are not reacting.
- **Write what the voice does not say.** When the picture carries the clue, the line talks about something else. In the sample above the narrator never mentions the boots.
- **Action must be animatable.** Walk, turn, kneel, sit, point, reach, pick up, put down, hand over, push, pull, look, flinch, step back, raise hands. One clear action per beat.
- **Write sound as cause.** An effect belongs on a contact the viewer can see or is about to see.

## Self-review rubric

Answer every question with pass or fail and one line of evidence that cites a beat id or a time. Record it in the episode record. One fail means revise. Do not record voice with a fail open. Score the script as written, not the film you imagine.

| # | Pass or fail |
| --- | --- |
| 1 | Is there a concrete image or question inside 3 seconds, with no greeting and no setup before it? |
| 2 | Is one open loop stated by 10 seconds, and is it closed on screen before the last line? |
| 3 | Does a named lead want something specific, and can they lose it? |
| 4 | Are there three escalations that each change the situation, not the volume? |
| 5 | Is there a midpoint turn between 45 and 60 percent that removes the lead's current tactic? |
| 6 | Is the reversal caused by the lead's choice, shown as an action, and does it change what the opening means? |
| 7 | Is every plant paid and every payoff planted? List the pairs. Are there at least three? |
| 8 | Does nothing get solved by coincidence, luck, or a character who arrives uninvited? |
| 9 | Does every narrated line add something the picture alone would not give? |
| 10 | Is the moral left unsaid? |
| 11 | Is there a pattern interrupt at least every 12 seconds? List them with times. |
| 12 | Is the final sentence 8 words or fewer, does it turn a planted phrase, and does the final image resolve with the sound off? |
| 13 | Can you retell the film in two sentences using "because" and "so"? |
| 14 | Does every beat carry a shot, a subject, an expression and an action, and does `run.py story` report no notes? |

Three cold tests after the rubric:

- **Audio only.** Read the lines aloud without the plan. Can a listener say who wanted what and what changed?
- **Picture only.** Read only the subject and action columns. Can a viewer follow the story muted?
- **Swap.** Swap two middle beats. If nothing breaks, one of them is not caused by the other. Fix or cut.

## Weak patterns to reject

| Pattern | How it looks | Fix |
| --- | --- | --- |
| Moral stated outright | "And that is why kindness always wins." | Cut the line. End on the action that shows it. |
| Coincidence solves the problem | A stranger, a storm or a phone call fixes things. | Coincidence may start trouble. The lead's earlier choice must end it. Plant that choice. |
| Narrator describes the picture | "She picks up the key and opens the door" over exactly that. | Say the motive, the time or the lie. Or say nothing. |
| Flat middle | Attempts 1, 2 and 3 are the same attempt, larger. | Change the tactic or the cost at each step. Add the midpoint turn. |
| Ending that announces the result | "In the end, she won the race." | Show the result. Spend the last line on what it cost or what it now means. |
| Greeting hook | "Hi, today we are going to look at" | Start on the act or the question. |
| Twist with no clues | The reveal uses a fact the viewer never saw. | Plant it twice in scenes where it has another job. |
| Passive lead | Things happen to the lead until someone rescues them. | Give the deciding action to the lead or change leads. |
| Narrator lies | The voice states something false to protect the twist. | Withhold, or put the false statement in a character's mouth. |
| Abstraction | "She felt a deep sense of loss." | An object and an action: she sets two places at the table. |
| Borrowed plot | A known film, book or franchise with the names changed. | Start from a strange act you have not seen before. |
| Padding to length | Adjectives, repeated facts, a slow voice. | Add a story step: an escalation, a turn, a payoff. |

## Three rewrites

Original outlines written for this guide. Each shows a draft that would pass a spelling check and fail the rubric, and the rewrite.

### Fable with a sting · the hill of holes

**Weak draft.**

1. An old woman, Wren, dreams of an orchard on the bare hill above her village.
2. Nobody will help, so she digs alone for years.
3. The villagers laugh at her.
4. At last the trees grow and the village is sorry.
5. Narrator: "Patience and hard work always pay off."

Fails 1 (no image), 4 (one step repeated), 5, 6 (nothing is recontextualised), 10. The lead only endures.

**Rewrite.**

1. Hook: "Wren buried an empty tin on the hill. Then she told the whole village she had lost a treasure up there." Extreme close-up of the tin going into the earth. A boy's kite is in the sky behind her (plant).
2. Open loop: why lie about a treasure?
3. Escalation: a boy, Kito, digs beside her. Then neighbours dig at night with lanterns. Then the hill is two hundred holes and the village demands she say where it is.
4. Midpoint turn: Kito's spade rings on metal. The crowd opens the tin. Empty. They throw down their spades and leave.
5. Low point: Wren alone among the holes at dusk. She is smiling (the tell).
6. Reversal: at dawn she walks hole to hole with a sack of saplings, dropping one in each. Crane up: the holes are in rows. Nobody digs two hundred holes for an old woman's orchard. Everybody digs for gold.
7. Sting: Kito is already there, filling a hole. He flew his kite from that hill the day she buried the tin. He saw.
8. Last line: "Kito had brought his own tree." Final image: years later, the hill in blossom, one tree a different kind.

Why it works: the hook is the act that looked like the crime. The crowd turning is the midpoint. The reversal changes the meaning of the lie, and the sting changes the meaning of the boy.

### Explainer with a character · the steel bowl

**Weak draft.**

1. "Have you ever wondered why huge steel ships float?"
2. Steel is denser than water.
3. A floating object pushes water aside, and the water pushes back.
4. If the water pushed aside weighs as much as the ship, the ship floats.
5. "And that is why ships float."

Fails 1, 3 (nobody wants anything), 4, 5, 12. Every line is true and nothing happens. The claims still need sources.

**Rewrite.**

1. Hook: "Dani bet her lunch that this steel plate would sink." She drops it off the dock. It sinks. Smirk.
2. The bet: her boss, Halima, fishes it out and says, same plate, same weight, and it will float.
3. Test 1: Halima hammers the plate into a shallow bowl. It floats. Dani's face.
4. Partial model: "It's hollow, so it's lighter." Halima puts the bowl on a scale. Same number.
5. Midpoint turn: Dani loads bolts into the bowl to sink it. It sits lower with each handful and still floats. She marks the waterline with chalk. Now she is the one asking why.
6. Controlled change: two bowls from equal plates, one wide, one squeezed narrow. Same load. The narrow one goes under. A cutaway shows how much water each pushed aside.
7. The rule, used: it floats while the water it shoves aside weighs as much as it does. Dani predicts how many bolts the wide bowl takes. She is off by one.
8. Return: crane up from the bowl to the hull on the slipway behind them. Last line: "Dani paid for lunch. Halima let her keep the chalk."

Why it works: the wrong guess belongs to a person with something to lose. The midpoint turns the doubter into the investigator. The rule arrives after two failures, and the viewer watches it used. Verify the physics and record the source before recording.

### Countdown · the wrong nineteen

**Weak draft.**

1. A teacher, Noor, counts her class before the bus leaves and one child is missing.
2. She searches the playground.
3. She searches the hall.
4. She finds him asleep on the back seat of the bus.
5. "Everyone was safe after all."

Fails 4 (three searches, one tactic), 5, 6, 8 (found by luck), 12.

**Rewrite.**

1. Hook: "The bus leaves in ninety seconds, and Noor is holding the wrong child's hand." A clock on the school wall. A small hand in hers.
2. The plan: count the line, find her missing boy, swap. Twenty yellow caps. She is new this week (plant).
3. Step 1: she counts twenty. One too many, not one too few. Forty seconds gone.
4. Step 2: she asks the child his teacher's name. He says hers. The clock passes one minute.
5. Midpoint turn: she asks the next child in line. A different teacher's name. And the next.
6. Sacrifice: she lets go of the plan and looks up at the sign above the queue. Top-down shot: two identical lines of yellow caps, two buses.
7. Last seconds: she runs the length of the playground with one child. Stay on their hands and the clock.
8. Zero: the doors of the other bus close behind them. Her own nineteen cheer. Last line: "She had been holding the only right one."

Why it works: the hook states the problem wrong on purpose and stays honest, since she believes it. Each step changes the question instead of repeating the search. The reversal is her choice to stop searching and look up, and it flips the first line.
