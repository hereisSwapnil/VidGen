# Episode record

Fill this in order. Sections 1 to 5 are complete before voice. The guides are in the skill directory under `references/`: `development.md`, `story-longform.md`, `story-shorts.md`, `runtime.md` and `animation-engine.md`.

## 1 · Brief

- Audience, tone, target seconds, hard or flexible limit
- What the viewer should feel, learn or discover
- Fictional or factual, evidence needed
- Voice, captions, sound, delivery, review mode
- Material to preserve, restrictions, deadline, who approves

## 2 · Premise

| Premise with its strange act | Lead and want | Second half | Ending changes the opening how | Showable | Buildable | Score /12 | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |

- Chosen premise and structure:
- Truth, in three plain sentences:
- What the viewer believes until the turn, and the action that breaks it:
- "At first ___ looks like ___. After ___ does ___, the same ___ means ___."
- "Because ___ chose ___ when ___ went wrong, ___ happened, and now ___."
- First image and first line:
- Last line and final image:

## 3 · Cast and acting plan

| Key | Who | Look and silhouette | Wants | Public face | Private face | Expressions in order |
| --- | --- | --- | --- | --- | --- | --- |

- Voice per role and why:
- Location list with the establishing shot for each:
- Story props, where each is first seen and where it pays:

## 4 · Beat plan

One row per spoken beat, mirrored in story.json. Shot and expression use the vocabularies in the long-form guide. Mark the hook, each escalation, the midpoint turn, the reversal and the last line in the first column.

| Beat id and job | Start s | Est. s | Line | Shot | Subject | Expression per character | Action | Sound | Interrupt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

| Plant | Beat | Its job in that scene | Payoff | Beat |
| --- | --- | --- | --- | --- |

**Coverage summary**

- Beats, shots, average shot length:
- Longest held angle, seconds and reason:
- Establishing shot per location (beat ids):
- Close-up on each emotional turn (beat ids):
- Side of the line the camera keeps, and where it crosses:
- Pattern interrupts with times, longest gap:
- Words, written pauses, estimated seconds from `run.py story`:

**Visual explainer scene plan**

Group beats by setting or scale. Include the visuals promised in the pitch. Give each essential claim an action or comparison the viewer can follow with narration and captions off.

| Scene and beat ids | Setting or scale and transition in | Claim or question | Camera subject | Visible action and result | What the viewer should be able to tell from the picture |
| --- | --- | --- | --- | --- | --- |

## 5 · Rubric before voice

Pass or fail with a beat id or time as evidence. One fail means revise.

| # | Question | Draft 1 | Draft 2 | Final | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Image or question inside 3 s, no greeting | | | | |
| 2 | Open loop by 10 s, closed on screen | | | | |
| 3 | Named lead wants something and can lose it | | | | |
| 4 | Three escalations that change the situation | | | | |
| 5 | Midpoint turn at 45 to 60 percent | | | | |
| 6 | Reversal from the lead's choice changes the opening | | | | |
| 7 | Every plant paid, every payoff planted, three or more | | | | |
| 8 | Nothing solved by coincidence | | | | |
| 9 | Narration adds what the picture cannot | | | | |
| 10 | Moral unsaid | | | | |
| 11 | Interrupt at least every 12 s | | | | |
| 12 | Last line lands, final image resolves muted | | | | |
| 13 | Retold in two sentences with because and so | | | | |
| 14 | Every beat directed, `run.py story` reports no notes | | | | |

- Audio-only test, picture-only test, swap test:
- For a visual explainer, do the planned pictures show the central cause and result during the corresponding spoken beats? Record the scene and beat ids.
- Revision log: draft, what failed, what changed.
- For a contest: what qualifies, each side's plan, the shared test, the visible result.

## 6 · Claims

| Script line | Source and support | Status | Revised wording |
| --- | --- | --- | --- |

## 7 · Voice

- Estimated seconds, recorded seconds, target. If the take is under 85 percent of a target of 90 s or more, which story step was added:

| Take | Phrase and time | Intention heard | Pronunciation and recording defects | Keep or retake and why |
| --- | --- | --- | --- | --- |

## 8 · Shot plan

Built from the beat plan after the recording. One row per shot, with times from audio/beats.json and audio/words.json.

- Primary proof and the first shot needed to understand the ending. Set proof_shot to the main demonstration for an explainer or the hardest shot for other films. Set ending_shot in the brief if needed.
- For a visual explainer, carry the scene plan into the shot names and acceptance tests.
- For a key prop: introduction, silhouette, size in frame, contrast, close-up, contact or handoff, reaction.

| Shot name | In / out s | Onset word | Shot type and move | Subject and action | Expression at in → out | Light | Sound cue | Acceptance test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## 9 · Assets

| Key or ID | Shared asset or episode asset | Overrides | Source, license, credit | Status |
| --- | --- | --- | --- | --- |

## 10 · Review and playback log

- Proof review: reason for the outcome, what reads in the muted ending at phone size, time of the decisive action and reaction, what the voice adds. Record the reviewer's decision for both clips and the script together.
- Coverage check on the proof: shot count, average length, any angle over 8 s, any emotional turn without a close-up, any face that does not change.
- For a visual explainer, review the scene transitions and watch the essential demonstrations without narration or captions. Record the shot, where to find it, the visible cause and result, and any framing or timing fix. Recheck those moments in the captioned master and cite the main demonstration under visible_payoff.
- Master review: the same moments in the captioned cut. Timecodes for story_and_ending and visible_payoff separately. Flag any difference from the plan.

| Version and time | Test or device | Expected | Observed | Fix | Retest status |
| --- | --- | --- | --- | --- | --- |

## 11 · Handoff

- Current stage and last approved files
- Voice, settings, measured length
- Proof path and observations, final export and checks
- Remaining decision or blocker, smallest next step
- Checks not performed
- Title, description, cover and credits if requested
