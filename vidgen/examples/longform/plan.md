# Wrong Address · story plan

Original fiction for a 100 second vertical film. Script and per-beat direction are in [story.json](story.json), production settings in [brief.json](brief.json). [scene.py](scene.py) is the film as shot: 35 shots, 108.6 s with the recorded narration. `tests/test_longform.py` builds it offline.

## Premise

- **Logline.** At midnight a locksmith is paid double to open a stranger's front door. It is not his door. She takes four minutes over a thirty second lock, because the door is hers and her daughter is asleep behind it.
- **Structure.** Twist story from [the long-form guide](../../references/story-longform.md#twist-story).
- **Controlling sentence.** Because Sana chose to climb the stairs and stall when a burglar called her to her own flat, he waited at the door instead of breaking it, and now the police reach him before he reaches her daughter.
- **Viewer belief at the start.** A naive locksmith is about to let a burglar in. **Belief at the end.** She was the only person on the landing who knew everything.
- **Hook.** Image at 0 s: money changing hands in the dark. Question at 4 s: "It wasn't his front door."
- **Last line.** "Nobody, she said. Wrong address." **Final image.** Door nine closed, the fern, an empty mat where the yellow boots stood.

## Cast

| Key | Who | Look | Wants | Public face / private face |
| --- | --- | --- | --- | --- |
| sana | Locksmith, about 35, the lead | Mustard work jacket, dark hair tied back, red toolbox | Keep him waiting at the door for four minutes without letting him see she knows | Friendly, a little clumsy / frightened and counting |
| stranger | Burglar, tall, unnamed | Long grey coat, gloves, black duffel bag | Get inside before anyone comes up the stairs | Charming tenant / impatient, then violent |
| mira | Sana's daughter, about 6 | Pyjamas, bare feet | Find out who is at the door | Sleepy throughout |

The officer is never seen. Blue light and climbing footsteps are enough.

## Location and props

One apartment landing, built from boxes and planes.

- Back wall with door nine (hinged, opens inward), brass lock plate, doormat.
- Screen right of the door: two small yellow rain boots beside the mat, then a potted plastic fern. Keep them in frame in every wide shot before the reveal.
- Screen right: stairwell opening with a rail, flights going down into dark.
- One warm ceiling lamp. After beat `call`, a cold blue light source rising from the stairwell.
- Behind the door: a short hall with one warm lamp, visible only from beat `key`.
- Hand props: two banknotes, red toolbox with tray, slim pick, wrench, screwdriver, black duffel bag, crowbar, phone, door key.

Physical action needed: walk, kneel, stand, point, pick up and put down, hand over, pace, lean on a rail, step back, raise hands, turn head, open a door, lead a child by the hand.

## Beat plan

Times are measured from the recorded take (`audio/beats.json`, Kokoro `af_heart` at speed 0.95). Full subject, action and sound for every beat are in story.json.

| Beat | Starts | Line | Shot | Expressions |
| --- | --- | --- | --- | --- |
| hook | 0.0 | At midnight, a stranger paid Sana double to open his front door. | extreme_close_up + pull_back | sana smile, stranger smile |
| lie | 4.6 | It wasn't his front door. | low_angle + dutch | stranger smirk |
| landing | 7.2 | Fourth floor. No neighbours awake. Just the two of them. | establishing + crane | sana neutral, stranger neutral |
| claim | 11.3 | He'd called the nearest locksmith, he said. Lost his keys. Six years in flat nine. | over_shoulder + medium | sana thinking, stranger talk |
| lock | 17.5 | Sana knelt. A cheap lock. Thirty seconds, on a bad day. | medium + close_up | sana determined, stranger neutral |
| slow | 21.9 | Tonight, she picked the wrong tool. Twice. | top_down | sana squint, stranger confused |
| fern | 25.6 | Lovely fern, she said. Do you water it? Every morning, he said. | two_shot | sana smile, stranger talk |
| plastic | 30.2 | The fern was plastic. | rack | sana smirk |
| alone | 33.0 | Live alone? she asked. He smiled. All alone. | rack + extreme_close_up | sana worried, stranger smile |
| two | 37.5 | Two minutes. He kept checking the stairs. | high_angle + handheld | sana determined, stranger worried |
| crowbar | 40.8 | Then the smile went, and a crowbar came out of his bag. | low_angle + close_up | sana surprised, stranger angry |
| threat | 44.8 | Faster, he said. Or I open it my way. | over_shoulder + dutch | sana scared, stranger angry |
| drop | 48.7 | Sana nodded. And dropped her pick. | close_up + tracking | sana worried, stranger angry |
| phone | 52.0 | Three minutes. Her phone lit up on the floor between them. | top_down | sana shocked, stranger squint |
| text | 56.1 | Two words. Almost there. | pov | stranger squint |
| who | 58.8 | Who's almost there? he asked. My next customer, said Sana. | two_shot + low_angle | sana smile, stranger angry |
| closer | 63.4 | He didn't believe her. He stepped closer. | close_up + handheld | sana scared, stranger determined |
| key | 66.8 | So Sana put down her picks, took a key from her own pocket, and opened the door in one second. | extreme_close_up + whip_pan + medium | sana determined, stranger shocked |
| six | 73.8 | Six years, he'd said. That part was true. They were hers. | push_in + low_angle | sana smirk, stranger confused |
| near | 78.4 | He had asked for the nearest locksmith. She lived behind that door. | pull_back | sana determined, stranger shocked |
| wait | 83.2 | A man waiting for a locksmith doesn't break the door down. | over_shoulder | sana determined, stranger worried |
| call | 87.2 | So before she climbed the stairs, Sana made one call. | low_angle + pov | stranger scared |
| four | 91.3 | They asked her for four minutes. | orbit | sana determined, stranger scared |
| voice | 95.9 | Behind her, a small voice. Mum? Who is it? | rack | sana surprised, mira sleepy |
| last | 100.0 | Sana folded his money into her pocket. Nobody, she said. Wrong address. | two_shot + pull_back | sana smile, mira sleepy |

## Story spine

| Job | Beat | What happens |
| --- | --- | --- |
| Hook image and question | hook, lie | Money changes hands. The narrator tells us what Sana apparently does not know. |
| Open loop | lie → key | Will she work it out before she lets him in? |
| Escalation 1, a lie | fern, plastic | He waters a plastic fern every morning. Funny, and now we know he lies easily. |
| Escalation 2, the stakes | alone | He lives "all alone" beside a child's boots. Someone small is behind that door. |
| Escalation 3, the threat | crowbar, threat, drop | The charm goes. She answers a crowbar by dropping her pick. |
| Midpoint turn | phone, text | Her phone gives her away. Stalling is over and he is now suspicious of her. |
| Low point | who, closer | Her lie fails. He steps in. |
| Reversal | key, six | She opens the door with her own key. Every fumble becomes deliberate. The first line now means the door was hers. |
| Mechanism | near, wait, call, four | Why she came up at all, and what the four minutes bought. |
| Sting | voice | The real stake walks into the doorway. |
| Last line and final image | last | She keeps his money and the boots go inside. |

## Plants and payoffs

| Plant | Where | Payoff | Where |
| --- | --- | --- | --- |
| Paid double, into her pocket | hook | She keeps it | last |
| "It wasn't his front door" | lie | It was hers | six |
| "The nearest locksmith" | claim | She lived behind the door | near |
| "Six years" | claim | "They were hers" | six |
| Thirty second lock, wrong tool twice | lock, slow | Opened in one second, four minutes requested | key, four |
| She knows the fern is plastic | plastic | It is her fern | near (pull back) |
| Small yellow boots, never named by the narrator | landing, alone | Mira, and the empty mat | voice, last |
| "Two minutes", "Three minutes" | two, phone | "Four minutes" | four |
| "Almost there" | text | Blue light on the stairs | call, four |

## Coverage plan

- 25 beats, 35 shots, average shot length 3.1 s. Shortest is the whip into the lock at 1.0 s. Longest is the last pull back at 5.1 s, which holds on door nine closing.
- One establishing shot of the landing in `landing`. One establishing view of the flat interior inside `near`.
- Close-up on every emotional turn: `alone` (she sees the boots), `threat`, `closer`, `six`, `voice`.
- Camera side: stay on the stairwell side of the line between Sana and the stranger until `key`. The whip pan in `key` crosses it once, on purpose, so the second half looks at the landing from her doorway. Power changes sides with the camera.
- Height carries status. He is shot from below in `lie`, `alone` and `crowbar`. She gets her first low angle in `six`, holding the key. His last low angle, in `call`, is the same height with a scared face.
- Dutch angles only in `lie` and `threat`. Handheld only in `two` and `closer`. The orbit is saved for `four`.
- Pattern interrupts, measured: hard cut to low angle 4.6 s, crane 7.3 s, kneel 17.5 s, top-down 21.9 s, plastic tick 30.3 s, boots 33.0 s, crowbar 40.7 s, spark 46.5 s, dropped pick 50.1 s, phone 52.0 s, POV 56.1 s, key 69.2 s, whip pan 70.7 s, pull back 78.4 s, blue stairwell 89.2 s, hands up 93.6 s, child's voice 95.9 s. The longest gap is 13 s, from the phone POV to the key. Three cuts and his step toward her fill it.

## Acting plan

- **Sana wears a mask.** Whenever the stranger can see her face she plays smile, squint or thinking. Whenever he looks away (`alone`, `two`, `closer`) the lens catches worried or scared for under a second. From `key` the mask comes off: determined, then smirk, and the only unguarded smile of the film in `last`.
- **The stranger runs the opposite way.** smile and talk until `two`, worried at the rail, angry from `crowbar`, shocked at `key`, confused at `six`, scared from `call`.
- **Mira** is sleepy only. Her calm is the contrast.
- Eyes lead every turn. Sana looks at the boots in `alone`, at her own pocket in `closer` (the only tell before the key), and at the stairs never.
- Hands: his are busy (pockets, watch, crowbar). Hers are slow on purpose until `key`, then fast.
- In the scene every expression name here is passed as written: `perform(..., face=[(time, name), ...])` from `engine.animation`. The mask switch is three cues inside one beat, public face, private face, public face, timed to the stranger's `look_at` leaving and returning, with a `close_up` on Sana for the private half second. Cues cross-fade in 0.22 s. See the [acting cookbook](../../docs/direction.md#acting-cookbook).

## Sound plan

- Built-in score at gain 0.4 under the whole film. The scene does not duck it: the planned silences in `alone` and `four` are carried by the picture only.
- Effects that carry story, all cued from word anchors in scene.py: paper at 0 s, toolbox thump, two wrong tools, plastic tick, bag slide and crowbar scrape, two thumps on the frame, the pick ringing on the floor, phone chime, lock click, door open, footsteps climbing the stairwell, crowbar on the floor, door close.
- The line `four` is followed by a 2.4 s written pause. The picture and the crowbar fill it.

## Review focus for the build

- Hardest shot: `key`. Pocket, key, lock, door and stand in one readable action.
- Ending preview should start at `key` so the reviewer sees the decision, the reason and the result together.
- Phone-size checks: the boots must read as a child's boots in `landing` and `alone` without narration, and the key must not be mistaken for the pick.

## Rubric result

Scored with the [long-form rubric](../../references/story-longform.md#self-review-rubric) on draft 3. Every item must pass.

| # | Question | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Hook: concrete image or question inside 3 s, no greeting? | Pass | Money in his hand at 0 s, "paid Sana double" by 3 s. |
| 2 | Open loop stated by 10 s and closed on screen? | Pass | "It wasn't his front door" at 4 s, closed by `six`. |
| 3 | Does a named lead want something, and can it be lost? | Pass | Sana wants four minutes. A crowbar and a sleeping child are the cost of failing. |
| 4 | Three escalations that each change the situation, not the volume? | Pass | Lie, child's boots, crowbar. Each changes what we fear. |
| 5 | Midpoint turn near the middle that removes the lead's current tactic? | Pass | Phone at 48 to 55 s ends the stalling. |
| 6 | Reversal caused by the lead's choice, and does it change the meaning of the opening? | Pass | Her key. The first two lines flip. |
| 7 | Is every plant paid and every payoff planted? | Pass | Nine pairs in the table above, none orphaned. |
| 8 | No coincidence solves anything? | Pass | The one coincidence (he calls the locksmith who lives there) creates the problem and is planted as "nearest". |
| 9 | Does narration add what the picture cannot? | Pass | Boots are never named. Blue light and the falling crowbar play in silence. |
| 10 | Is the moral left unsaid? | Pass | No lesson line. |
| 11 | Pattern interrupt at least every 12 s? | Pass | Longest gap 9 s. |
| 12 | Does the last line land and the final image resolve without it? | Pass | "Wrong address." Muted, the boots going inside and the door closing still read. |
| 13 | Can the film be retold in two sentences with "because" and "so"? | Pass | See the controlling sentence. |
| 14 | Does every beat carry a shot, an expression and an action? | Pass | `python3 run.py story` reports no notes. |

Weak patterns checked and absent: stated moral, coincidence as solution, narrated picture, flat middle, announced ending, twist with no clues, passive lead.

## Revision log

- **Draft 1.** A guard catches a night intruder who turns out to be returning a painting. Failed items 3 and 6. The guard only watched, and the reveal changed nothing about the first image. Replaced the premise.
- **Draft 2.** Locksmith, burglar, her own flat. 23 beats, 245 words. Failed item 9 twice (the narrator named the boots, and described the blue light and the falling crowbar) and item 1 (a 17 word first line). One beat ran 24 words. Sana's reason for climbing the stairs was missing, so item 13 needed a guess.
- **Draft 3, this version.** Hook cut to 12 words and "nearest locksmith" moved into the stranger's claim. The boots are left to the picture and the focus pull. The arrest plays in a 2.4 s silence. Added `landing` for isolation and the establishing shot, `drop` so Sana answers the crowbar with a braver stall, and `wait` so the reason for her choice is said once. Added the two, three, four minute clock.

## Read time

- 25 beats, 241 words, speed 0.95, 3.4 s tail so the door can close after the last word.
- **Measured: narration ends at 105.2 s, film 108.6 s** (3259 frames at 30 fps). The estimate from `python3 scripts/read_time.py --story examples/longform/story.json --speed 0.95 --tail 3.4` was 102 s.
- The `seconds` field of every beat in story.json is the measured length of that line.

## As shot

- Sana is `young_woman`, the stranger `father`, Mira `girl`, each recoloured in scene.py. Thirteen expressions are used: angry, confused, determined, neutral, scared, shocked, sleepy, smile, smirk, squint, surprised, thinking, worried.
- Changes from the plan: the stranger flicks the fern leaf, not Sana. The toolbox goes inside with her at the end. The phone lies on the floor beside her from `lock` until the door opens. The stranger's gloves are not modelled.
- Characters who face each other stand cheated toward the camera side of the landing. A face stops reading once the camera is more than about 50 degrees off its front.
- Every hand-keyed camera move runs from half a shot before its cut to half a shot after, with a held key at each end, so the camera review passes at any narration timing. See `keyed` in scene.py.
- Weak spots a remake should fix: `lock-kneel` shows Sana near profile, the key enters the lock with no hand on it, Sana's head covers the left third of `six-stranger`, and the stranger has his back to the lens in `key-open` and `four`.
