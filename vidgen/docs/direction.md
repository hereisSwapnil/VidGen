# Direction: shots, coverage and acting

How to turn a beat plan into camera and performance with the engine. Signatures are in the [scene API](../engine/SCENE_API.md). What each shot is for, and how to plan faces, is in the [director's guide](../references/animation-engine.md#coverage-from-the-beat-plan). Every shot, expression and action here has a rendered card: open Asset Library.html and pick Shots, Expressions or Acting, or run `python3 run.py assets shot_close_up`.

## From story.json to a shot

A beat's `shot` field holds one of twenty names. Each maps to one helper in `engine.camera`. `shot_for(name)` returns it.

| story.json `shot` | Helper | One working call |
| --- | --- | --- |
| `establishing` | `establishing` | `establishing("arrive", 0, 3, pair)` |
| `wide` | `wide` | `wide("geography", 0, 3, pair)` |
| `medium` | `medium` | `medium("line", 0, 3, hero, angle=-0.6)` |
| `close_up` | `close_up` | `close_up("reaction", 0, 3, hero, angle=-0.5)` |
| `extreme_close_up` | `extreme_close_up` | `extreme_close_up("key", 0, 3, hero, target=V(0.4, 1.6, 0.5), view=0.9)` |
| `two_shot` | `two_shot` | `two_shot("deal", 0, 3, hero, friend)` |
| `over_shoulder` | `over_shoulder` | `over_shoulder("answer", 0, 3, hero, friend)` |
| `low_angle` | `low_angle` | `low_angle("power", 0, 3, hero, angle=-0.6)` |
| `high_angle` | `high_angle` | `high_angle("cornered", 0, 3, hero, angle=-0.6)` |
| `top_down` | `top_down` | `top_down("plan", 0, 3, pair)` |
| `push_in` | `push_in` (alias of `dolly_in`) | `push_in("realise", 0, 3, hero, amount=0.4)` |
| `pull_back` | `pull_back` | `pull_back("reveal", 0, 3, hero)` |
| `orbit` | `orbit` (alias `arc`) | `orbit("turning_point", 0, 3, hero, sweep=1.2)` |
| `tracking` | `tracking` (alias `follow`) | `tracking("walk", 0, 3, walker, angle=-0.62)` |
| `crane` | `crane` | `crane("leave", 0, 3, pair, rise=0.75)` |
| `whip_pan` | `whip_pan` | `a, b = whip_pan(medium("ask", 0, 3, hero), close_up("answer", 3, 6, friend))` |
| `dutch` | `dutch` | `dutch("unease", 0, 3, hero, degrees=9)` |
| `handheld` | `handheld` | `handheld(medium("search", 0, 3, hero), amount=2)` |
| `rack` | `rack` | `rack("notice", 0, 3, hero, friend, at=1.5)` |
| `pov` | `pov` | `pov("sees", 0, 3, hero, friend)` |

`full` (head to toe) and `banked(shot, degrees)` exist in the engine without a story.json name. Use them freely in a scene. The calls above run with this setup:

```python
from math import pi
from engine.camera import (Subject, actor, establishing, wide, medium, close_up, extreme_close_up,
                           two_shot, over_shoulder, low_angle, high_angle, top_down, push_in,
                           pull_back, orbit, tracking, crane, whip_pan, dutch, handheld, rack, pov,
                           shot_for)
from engine.characters.presets import father, young_woman
from engine.core import V

hero = actor(young_woman, V(-1.3, 0, 0), pi / 2, name="hero")      # faces +X, toward the friend
friend = actor(father, V(1.3, 0, 0), -pi / 2, name="friend")
pair = Subject(V(0, 0, 0), name="pair")                             # the midpoint of a group

def walker(t):
    return V(-3 + 1.9 * t, 0, 2.2)

shot = shot_for("close_up")("reaction", 0, 3, hero, angle=-0.5)
```

A beat with a list, such as `"shot": ["close_up", "rack"]`, becomes two shots inside that beat. Time each with `clock.start(beat)` and `clock.word(beat, token)`.

## Shot grammar that holds up

- **Use `actor(spec, at, facing)`** for every character with a `build` or a `height`. A bare point assumes a head at 2.85. A woman's is at 2.70 and a child's at 1.72, so a bare point frames above the face.
- **Step off the line.** The default `angle=0.35` is measured from the subject's front. When two people face each other the partner stands in that direction and blocks the lens. Pass an `angle` that puts the camera on your chosen side, as the calls above do, or let `coverage` choose.
- **Keep singles within about 40 degrees of the eyeline** (`angle` between −0.7 and 0.7). Past that a face flattens into a profile and the expression stops reading.
- **One side of the line.** Pick `side=1` or `side=-1` for `two_shot`, `over_shoulder` and `rack` and keep it for the scene. Cross once, on the action that changes who has the advantage.
- **Faces sit high.** The helpers place the head in the upper 45 percent because captions cover 58 to 79 percent of a vertical frame. Change `face=` only with a reason.
- **Moves settle.** `push_in`, `pull_back` and `crane` ease to rest. Hold the end frame at least a second before the cut.
- **Inserts.** `extreme_close_up(..., target=point, view=0.9)` frames an object. `view` is the world height visible, so 0.9 fills the frame with a mug.
- **Wrappers go last.** Build the shot, then wrap it: `handheld(shot, amount=2)`, `banked(shot, 8)`. `whip_pan(out, into)` returns both shots, replacing the two you passed.
- **Check the camera.** `validate(shots, length)` runs the same jerk and rotation limits as the review. Run it in `build` while authoring.

## Coverage in one call

`coverage` plans the whole shot list from beat starts and moods. Use it for the first pass, then replace individual shots where the beat plan asks for something specific.

```python
from engine.camera import coverage, validate

beats = [
    (0.0, None),                         # everyone: opens on an establishing shot
    (3.2, "hero", "calm"),               # medium, then tighter as the hero is revisited
    (6.0, "friend", "tense"),            # dutch, push in, close-up, handheld, low angle
    (9.5, ("hero", "friend")),           # two shot, wide, high angle, orbit, crane
    (13.0, "hero", "emotional"),         # close-up, extreme close-up, push in, over shoulder
    (16.0, None, "reveal"),              # pull back, crane, high angle, wide
]
shots = coverage(beats, {"hero": hero, "friend": friend}, 20.0, pace=3.5, side=1, light="golden_hour")
assert all(v["passed"] for v in validate(shots, 20.0).values())
```

- Build `beats` from the take: `[(clock.start(b["id"]), focus, mood) for b in plan]`.
- Moods and their menus: `calm` (medium, close-up, over shoulder, full, low angle), `emotional` (close-up, extreme close-up, push in, over shoulder), `tense` (dutch, push in, close-up, handheld, low angle), `action` (tracking, handheld, low angle, full, wide), `reveal` (pull back, crane, high angle, wide), `hero` (low angle, push in, orbit, medium), `group` (two shot, wide, high angle, orbit, crane).
- `pace` is the target shot length. 3.5 gives the 3 to 5 second average the standard asks for. A long beat is split into several angles.
- To override one shot, find it by time and swap it: `shots[i] = pull_back(shots[i].name, shots[i].start, shots[i].end, hero)`. Keep the start times unchanged.
- `light` may be a function of time for a film that moves from day to night: `light=lambda t: "sunset" if t < 40 else "moonlit"`.
- Inside a room pass `establish=False` and open on a `wide` or `two_shot`. Pass `shadow=(stage, 9)` so the shadow map covers the room.

## Acting cookbook

`perform` layers actions over an idle and drives the face. Start every actor with `idle(t, seed=n)`, using a different seed per actor so they do not breathe in step.

```python
from engine.animation import idle, lean_in, perform, recoil, talk_envelope, think

def scene_parts(clock):
    said = talk_envelope(clock, "ask")                  # speech for the beat with id "ask"

    def animate(m, t):
        # Listener: thinks, then reacts on the word that lands.
        a = perform(m, t, young_woman, V(-1.3, 0, 0), pi / 2,
                    idle(t), think(t, 1.0, 3.0), recoil(t, 4.2),
                    face=[(0, "neutral"), (1.0, "thinking"), (4.2, "shocked"), (5.6, "worried")],
                    look=V(1.3, 2.7, 0), id="hero")
        # Speaker: mouth and hand beats come from the words of the take.
        b = perform(m, t, father, V(1.3, 0, 0), -pi / 2,
                    idle(t, seed=3), lean_in(t, 3.0, 5.0), talk=said,
                    face=[(0, "smile"), (3.0, "smirk")], look=a.head, id="friend")
        return a, b

    return animate
```

Recipes:

| Beat needs | Do this |
| --- | --- |
| A face that changes on a word | `face=[(clock.start("b1"), "smile"), (clock.word("b2", "gone"), "shocked")]`. Cues cross-fade in 0.22 s and a blink lands on the change |
| A quoted line | `talk=talk_envelope(clock, "beat_id")`. The mouth moves per syllable and the hands beat with it. Use the `talk` expression only when no word timings exist |
| Public face, private face | List both in one cue list: `[(t0, "smile"), (look_away, "worried"), (look_back, "smile")]`, and cut to a close-up for the private half second. `look_away` is when the other character's `look_at` leaves her |
| A custom cross-fade | `pose(..., expression="smile", blend=("scared", w))` with `w` from `ease(a, b, t)`, or `emote_blend(t, cues, fade=0.5)` for a slower fade |
| Eyes lead the turn | `look_at(t, start, target, end)` starts with the eyes, then the head. Put `turn_around` 0.2 s later |
| Glance without turning | `pose(..., gaze=(0.8, 0))` or pass `gaze=` through `perform` |
| Agree, refuse, give up | `nod_yes(t, s)`, `shake_no(t, s)`, `shrug(t, s)` |
| Sit on a seat | Stand the actor at the seat anchor moved `back` units forward, facing out, and layer `sit(t, start, drop=..., back=...)`. See the [API note on `drop`](../engine/SCENE_API.md#acting) |
| Pick up and carry | `pick_up(t, s, at)` on the actor, then draw the prop at `attach(t, grab_time(s), actor.hand(1), at)` |
| Hold a prop | `hold(t, s, e)` on the actor, then `hold_prop(m, mug, actor.hand(1))` |
| Give something | Both actors layer `hand_over(t, s, to)` with the same `to`. Before `s + 0.7` draw the prop in the giver's hand, after it in the receiver's |
| Carry a box in both arms | `carry(t, s, e, steps=5)` and draw the box at `actor.between_hands` |
| Walk while holding | `walk(m, t, spec, origin, hands=[None, point])` and draw the prop at that point |

Limits to design around:

- No phoneme lip sync. Speech is a mouth flap with gestures. Carry meaning with the expression and the body.
- The winter costumes and `santa` have seven painted faces and ignore `gaze`, `talk` and `blend`. Cast story leads from the custom styles.
- At most 18 character materials per frame: 18 actors on screen.
- Actions keep both feet planted except `turn_around`, `skid`, `sneak`, `carry` and `push` with `steps`, and `cheer` and `dance`. Use `walk` for travel and cut or cross-fade into `perform` at the stop. `skid` covers a run that ends.
- A hand target beyond `rig(spec).reach` stretches the arm. Move the actor closer.

## Pairing sets, lights and effects

| Location | Set | Light | Atmosphere |
| --- | --- | --- | --- |
| Home, day | `living_room`, `kitchen` | `interior_warm` | `dust_motes`, `light_rays` |
| Office, clinic, late kitchen | `kitchen`, `cafe`, core explainer rooms | `interior_cool` | |
| Night in, power cut, birthday | `living_room(night=True)` | `candlelight` | `fire` on a candle, `sparkles` |
| Cafe | `cafe` | `interior_warm`, `golden_hour` | `dust_motes` |
| Park, meadow | `park`, `meadow` | `noon`, `golden_hour`, `overcast` | `falling_leaves`, `fireflies` at dusk |
| Woods | `forest_path` | `overcast`, `golden_hour`, `moonlit` | `fog_bank`, `light_rays` |
| City street | `main_street` | `noon`, `sunset`, `neon` with `night=True`, `stormy` | `rain` |
| Rooftop | `rooftop` | `neon`, `moonlit`, `sunset` | `fireflies` as far lights, `confetti` |
| Camp | `campsite` | `moonlit`, `candlelight`, `dusk` | `fire` at the `fire` anchor, `fireflies` |
| Space | `outer_space` | `space` | `sparkles`, `speed_lines` |

- Interiors are lit from the open front. Use `interior_warm`, `interior_cool` or `candlelight` in a room. An outdoor sun there puts the floor in the walls' shadow.
- `outer_space` needs `light="space"` for the black sky and stars.
- A small diorama, such as one bench and a lamp, floats on the sky. Put it on `ground_plane` and close the horizon with `hills_backdrop`, `skyline_backdrop` or `treeline_backdrop` 20 units or more behind it.

## Scale

Sets, props and vehicles are built to the cast. Check a custom prop against these before building.

| Thing | Height in units |
| --- | --- |
| Classic bean actor | 3.4 (head centre 2.85) |
| `woman` build | 3.25 (head 2.70) |
| `man` build | 3.35 (head 2.77) |
| `girl`, `boy` | 2.1 (head 1.72) |
| Door | 4.4 to 4.6 |
| Table and desk top | 1.5 |
| Seat | 1.0 to 1.1 |
| Room wall | 6.4 |
| Street lamp | 6.4 to 7 |

Measure a character with `head_height(spec)` from `engine.animation`. The numbers move when a rig is tuned.
