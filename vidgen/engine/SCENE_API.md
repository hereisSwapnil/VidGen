# Scene API for VidGen

Adapted from NoCodeHack Animation Engine for the local Kokoro pipeline. Use the VidGen commands in [README](../README.md). Only execute trusted scene code. Implement build(clock) in the project's scene.py and return one Scene with length=clock.length. Use [the film example](../examples/scarf/scene.py) for a complete implementation.

Coordinates use +Y up and +Z forward at yaw zero. Rotations are radians except camera bank and vertical field of view in degrees. All times are absolute scene seconds. World geometry is constructed once. The renderer calls animate(m,t) with a fresh mesh for every shutter sample. Compute motion from absolute time with deterministic seeds and handle samples just outside the cut. m.eye and m.shot supply the eye and shot name. Use clock.start(beat) and clock.word(beat,token) for cues. scene.audio_start must be zero. Scene music level is set by the brief.

Find things fast:

| Need | Section |
| --- | --- |
| Frame a subject by name, plan a whole shot list | [Camera](#camera) |
| Lights and graded looks | [Lights and looks](#lights-and-looks) |
| People, presets, proportions | [Cast](#cast) |
| Faces: expressions, gaze, speech, blinks | [Faces](#faces) |
| Gestures, reactions, movement, speech | [Acting](#acting) |
| Rooms, streets, parks, backdrops | [Story sets](#story-sets) |
| Held objects, companions, vehicles | [Props, companions and vehicles](#props-companions-and-vehicles) |
| Rain, fire, confetti, particles | [Effects](#effects) |
| A complete scene to copy | [End-to-end example](#end-to-end-example) |

How to choose a shot, pair a set with a light and stage a scene is in the [direction guide](../docs/direction.md). Every builder with a rendered preview and a snippet is in the asset library: `python3 run.py assets KEY`.

## Camera

`Shot(name, start, keys, light="noon", shadow=((0,0,0),24), sd=.145, fast=(), rush=(), rim=1)` starts at the nearest frame. The first shot starts at zero. Each ends at the next cut or scene end. Use unique names and at least two increasing keys `(time, eye, aim, vertical_fov[, bank])`. Avoid looking exactly straight up or down. A static shot repeats the same view at two times. The focus distance follows the aim point.

The spline smooths position, direction, focus, lens and bank with a Gaussian of width `sd` seconds. Put extra keys beyond cuts to keep moving through them. A hand-keyed move that starts or stops exactly on a cut eases inside the shot and can read as a jolt in the camera check, so pad the keys about half a second past each cut or raise `sd` to .2, which is what the shot helpers use. `fast=((1,2),)` increases shutter samples over a fast move. `rush=((1.3,1.6),)` uses the highest count. `shadow=(center, half_extent)` sizes the static sun projection. A second map follows the focus. `rim=0` disables the character edge light.

### Shot helpers

Import from `engine.camera`. Every helper returns a ready `Shot` and takes `(name, start, end, subject, ...)` plus any `Shot` keyword (`light`, `shadow`, `rim`, `fast`, `rush`). Framing is the world height visible at the subject, so one call works at 9:16 and 16:9 (`aspect=16/9`).

A subject is a ground point, a callable `position(t)` or a `Subject`.

- `Subject(at, facing=None, height=2.85, scale=1.0, name="")`. `facing` is a yaw or `yaw(t)`. Without it a travelling subject faces its direction of travel and a still one faces its partner or +Z. `height` is the head centre above the ground.
- `actor(spec, at, facing=None, scale=1.0, name=None)` builds a `Subject` with the head height of that character's build and `spec.height`. Use it for every preset with a `build`: their heads sit at 2.7 to 2.77, children at 1.7, not at the default 2.85.

| Helper | Extra arguments and defaults | Result |
| --- | --- | --- |
| `establishing` | `angle=0.5, elevation=0.16, move=0.06` | 14 units of height visible. Place and people |
| `wide` | `angle=0.4, elevation=0.08` | 8.5 units. Whole bodies with room |
| `full` | | 5.4 units. Head to toe |
| `medium` | | 3.7 units. Waist up |
| `close_up` | `angle=0.3, elevation=0, move=0.04` | 2.6 units. Head and shoulders |
| `extreme_close_up` | `angle=0.22, move=0.03` | 1.85 units. The face fills the frame |
| `low_angle` | `elevation=-0.42, framing="full"` | From below |
| `high_angle` | `elevation=0.62, framing="full"` | From above |
| `top_down` | `elevation=1.4, view=9.0` | Map view, aimed at the ground point, capped at 1.48 rad |
| `dutch` | `degrees=12, framing="medium"` | Banked horizon |
| `dolly_in`, alias `push_in` | `amount=0.4, framing="medium"` | Travels in by that share of the distance and settles |
| `pull_back` | `amount=1.6, rise=0.22, framing="close_up"` | Starts close, widens and lifts |
| `orbit`, alias `arc` | `sweep=1.2, framing="full"` | Arcs by `sweep` radians, centred on the front |
| `crane` | `rise=0.75, framing="full"` | Rises over the subject. Negative starts high |
| `tracking`, alias `follow` | `path, angle=0.62, lead=0.25, heading=None` | Travels with `position(t)`. `angle` is from the direction of travel |
| `two_shot` | `a, b, side=1, angle=0, margin=1.5, fov=40` | Both subjects, square to their line |
| `over_shoulder` | `who, over, side=1, back=2.6, out=1.3, rise=0.3, fov=34` | `who` past the shoulder of `over` |
| `rack` | `a, b, at=None, duration=0.9, side=1, back=4.2, out=1.6, fov=36` | Holds near `a`, pulls aim and focus to `b` at time `at` |
| `pov` | `viewer, target, fov=52, ahead=0.62, sway=0.02` | What `viewer` sees. `target` is a point, callable or `Subject` |

Wrappers take finished shots: `handheld(shot, end=None, amount=1.0, seed=0)` adds operator sway, `banked(shot, degrees=12, end=None)` tilts the horizon, and `whip_pan(out, into, cut=None, duration=0.42, angle=1.25, end=None)` returns the two shots joined by a fast pan.

All single-subject helpers pass through `framed(name, start, end, who, framing="medium", *, angle=0.35, elevation=0.04, toward=None, move=0.05, swing=0.0, lift=0.0, lead=0.0, bank=0.0, view=None, face=None, fov=None, aspect=9/16, settle=False, target=None, pad=0.0, **shot_args)`, so each accepts those keywords:

- `angle` is the camera position around the subject in radians from their front, `elevation` its height angle. Keep singles within about 0.7 rad (40 degrees) of the eyeline. Past that a face flattens.
- `move` pushes in by that share of the distance (negative pulls back), `swing` arcs and `lift` cranes over the shot. `settle=True` eases the move to rest.
- `view` overrides the visible height, `face` where the head sits from the top of the frame (0 to 1), `fov` the lens.
- `target` aims at a world point or `point(t)` instead of the head, for an object insert.
- `toward` names the partner a still subject faces.

`shot_for(name)` returns the helper for a story.json `shot` name, and `SHOT_HELPERS` lists all twenty. `validate(shots, length, fps=30)` returns the camera check per shot with `passed`.

### Coverage

`coverage(beats, subjects, end, *, pace=3.5, shortest=1.4, side=1, establish=True, reestablish=22.0, seed=0, prefix="", light="noon", **shot_args)` plans a varied, continuous shot list.

- `beats` is `[(start, focus[, mood]), ...]`. `focus` is one subject name, a pair, or `None` for everyone. `mood` is `calm`, `emotional`, `tense`, `action`, `reveal`, `hero` or `group`.
- `subjects` maps names to points, callables or `Subject`. The first two define the line the camera stays on one `side` of.
- Cuts land on beat starts. A beat longer than about 1.6 × `pace` gets extra angles. A beat shorter than `shortest` rides on the previous shot.
- Consecutive shots never share a framing. Singles stay near the eyeline. Coverage tightens as a subject is revisited and re-establishes after `reestablish` seconds of close work.
- `light` is a name or `light(time)`. Each returned shot carries `.framing`, `.mood`, `.focus`, `.size` and `.end`.
- Inside a room pass `establish=False`: the establishing frame is 14 units tall and a room is 6.4, so it would show beyond the walls.

~~~python
from engine.camera import project, metrics
from engine.lighting import SUNS, sunlight
from engine.core import unit

frames = scene.frames("clearing")           # omit the name for all frames
active = scene.shot(15)
eye, basis, lens, vp, focus = project(active.spline(.5))
geometry = scene.geometry(.5, eye, active)
stats = metrics(active, np.array(frames) / scene.fps)
shadow_matrix = sunlight(V(0,0,0), 18, unit(V(*SUNS["noon"][0])), snap=2048)
~~~

## Lights and looks

`light=` on a shot selects a key in `engine.lighting.SUNS`. The sky, fog, rim and grade follow it. `LOOKS[name]` holds the grade for the ten story lights as a `Look` dataclass (`zenith`, `horizon`, `sky`, `clouds`, `stars`, `moon`, `glow`, `key`, `shade`, `haze`, `haze_mix`, `fog`, `rim`, `rim_mix`, `gain`, `lift`, `saturation`, `vignette`, `bloom`). `look(name)` returns it, or the neutral grade for the five original lights.

| Light | Use |
| --- | --- |
| `dawn`, `noon`, `dusk`, `night`, `alpine` | The original suns, ungraded |
| `golden_hour`, `sunset` | Warm low sun outdoors |
| `overcast`, `stormy` | Flat grey day, dark weather. Pair `stormy` with `rain` |
| `moonlit` | Cool night with a moon and stars |
| `neon` | City night with coloured rim |
| `interior_warm`, `interior_cool` | Rooms. The key enters through the open front (+Z) so walls never shade the floor |
| `candlelight` | Dim warm room, campfire, bedside |
| `space` | Black sky with stars for `outer_space` |

To add a light, add a `SUNS` tuple `(direction, dawn, storm)` and optionally a `LOOKS` entry. Each key gets a library card.

## Cast

Use `python3 run.py assets` from the skill directory to see all shared keys. Use `python3 run.py assets KEY` for an example. Follow [the shared asset guide](../docs/asset-library.md) to add presets and builders, and the [cast guide](../docs/custom-characters.md) to design a character.

See [Santa and sleigh recipes](../docs/santa.md) for the `santa` preset, `engine.characters.reindeer`, `engine.props.gift`, `gift_sack`, `engine.vehicles.sleigh` and `santa_sleigh`. Material 18 stores RGB colors via `engine.asset_geometry.paint`.

`engine.characters.presets` holds every shared `CharacterSpec`. Story people: `young_woman`, `young_man`, `businesswoman`, `mother`, `father`, `teen_girl`, `girl`, `boy`, `grandmother`, `grandfather`. The winter cast (`dew`, `pip`, `ren`, `skier`, `guest`, `gunner`, `mayor`, `owner`, `waiter`, `baker`, `driver`), the explainer roles and the topic roles are listed by `python3 run.py assets`. Use the same spec in `Scene.cast` and in the animation. Give repeated actors unique `id` strings for contacts.

~~~python
from dataclasses import replace
from engine.characters import CharacterSpec, pose, rig
from engine.characters.presets import young_woman
from engine.animation import steps, turn, walk, gesture
from engine.core import rot

hero = CharacterSpec("Jo", style="plain", skin="#c98a62", body="#327971", clothes="#ffe487",
                     hair="#251728", mouth="#b8405a", wardrobe="dress", build="woman",
                     hairstyle="ponytail", lashes=True, lips=True, earrings="#ffd166")
sister = replace(young_woman, name="Asha", body="#3d5a99", hairstyle="bob")

def animate(m, t):
    angle = turn(t, 1, 2, -.3, .4)
    head, axes = pose(m, t, hero, V(0,0,0), turn=angle, nod=.1, id="guide")
    walk(m, t, sister, V(-3,0,-1), yaw=.6, stride=.93, cadence=3.4,
         running=True, wave=gesture(t, .5, 1.5), id="runner")
    feet = steps(t*2, lambda j,d: V(.17*d, .2*j, .65*j), heading=lambda j: 0)
    pose(m, t, hero, V(0,.4*t,1.3*t), feet=feet, id="climber")
~~~

`CharacterSpec` fields:

| Field | Values |
| --- | --- |
| `name`, `style` | Styles `plain`, `curl`, `knit`, `swept` take every option below. The winter costumes (`skier`, `guest`, `fur`, `gunner`, `mayor`, `owner`, `waiter`, `baker`, `driver`, `flat`, `bowler`, `brim`, `scarf`) and `santa` have fixed painted details |
| `skin`, `body`, `clothes`, `hair`, `hat`, `cheek`, `eyes`, `mouth` | Hex colors |
| `ratio`, `band` | Bare skull width / height and its check limits |
| `expression` | Resting face, any name in `EXPRESSIONS` |
| `accessory` | Role accessory for the explainer presets |
| `wardrobe` | `""`, `cardigan`, `hoodie`, `tech`, `uniform`, `coat`, `apron`, `jacket`, `sport`, `dress`, `skirt`, `kurta` |
| `build` | `""` (the original bean rig), `woman`, `man`, `girl`, `boy`. A build adds a neck, hands, elbows, knees and legs. It needs one of the four custom styles |
| `hairstyle` | `""` (the style's own hair), `short`, `bob`, `long`, `ponytail`, `bun`, `braid`, `curls`, `pigtails`, `balding` |
| `lashes`, `lips` | Booleans. Lips are painted in the `mouth` color |
| `earrings`, `glasses` | A color switches each on |
| `beard` | `""`, `moustache`, `beard`, in the hair color |
| `age` | `""` or `elder` for soft lines and hair-colored brows |
| `legs` | Trouser or tights color for a build |
| `height` | Multiplies the pose scale. `girl` and `boy` use 0.72, `teen_girl` 0.9 |

- `pose(m,t,spec,o,yaw=0,turn=0,nod=0,lean=0,bank=0,feet=None,bob=0,hands=None,id=None,expression=None,scale=1,*,gaze=None,talk=0.0,blink=0.0,blend=None,shrug=0.0)` returns the head center and orientation. `o` is on the ground. `hands` holds two optional world positions in side order −1 then +1. A hand target beyond reach stretches the arm, so keep targets within `rig(spec).reach`. `feet` takes two `(heel, plant_id[, rotation])` tuples. Use `None` for a swinging foot's plant ID. `shrug` lifts the shoulders from 0 to 1.
- `rig(spec)` returns the `Rig` that `pose`, `walk` and `perform` all draw from: `legs` (hip height), `width`, `shoulder`, `shoulder_y`, `neck`, `upper`, `fore`, `rest` (resting hand), `sway`, `phase`, `ik`, and the properties `reach` (`upper + fore`: 1.10 for children, 1.16 for the classic rig, 1.18 for women, 1.26 for men) and `head` (head centre above the hip). All in rig units before scale.
- Size. A classic bean actor stands 3.4 tall with the head centre at 2.85. A `woman` build stands about 3.25 (head 2.70), a `man` 3.35 (head 2.77), `girl` and `boy` 2.1 (head 1.72). Measure with `engine.animation.head_height(spec, scale=1.0)` instead of assuming.
- `walk(m, t, spec, origin, yaw=0, stride=0.85, cadence=2.3, running=False, wave=0, **pose_args)` takes a fixed origin and yaw, stride in world units and cadence in steps/second. It applies `spec.height`, so ground speed is `stride * cadence * scale * spec.height`. It supplies hands, feet, bob, lean and bank. Pass `hands=[None, point]` to carry something in one hand while walking. `steps(phase,at,heading=None,contact=1)` evaluates a custom route with `at(step_number,side)` and optional yaw per step. Allow adjacent steps outside the shot. `turn` eases between angles and `gesture` returns a 0–1–0 envelope.
- For a custom winter pose, import these helpers from `engine.characters`. For example, `outfit(m,hip,B,head,H,skier,"surprised")` draws torso and head, `mitten(m,hand,elbow,1,B)` adds a glove and `fringe(m,ribbon,B,hip,12,0)` adds tassels to a local N×2×3 strip. `B` and `H` are rotation matrices. `head_form()` returns the cached sculpt, UVs and cheek falloff. Treat cached arrays as read-only.
- Append `(heel,toe)` to `m.soles` for contact shadows on custom rigs. Append `("actor",side,plant_id,heel,toe)` to `m.contacts` only during a plant. Positions must come from the posed rig in world space. Keep the ID unchanged until lift-off.
- At most 18 distinct character materials fit in one frame. A material is one spec in one face state, so 18 actors on screen is the cap.

## Faces

`engine.characters.EXPRESSIONS` lists the 22 names: `neutral`, `smile`, `surprised`, `squint`, `determined`, `blink`, `sad`, `happy`, `laugh`, `angry`, `scared`, `worried`, `shocked`, `thinking`, `smirk`, `wink`, `cry`, `sleepy`, `confused`, `disgusted`, `love`, `talk`. They are the expression vocabulary of story.json.

Pass `expression="laugh"` to `pose`, or set the spec's resting `expression`. Four optional layers sit on top of any expression:

| Argument | Range | Effect |
| --- | --- | --- |
| `gaze=(x, y)` | −1 to 1 each | Moves the pupils. +x is the character's left, +y is up |
| `talk` | 0 to 1 | Opens and rounds the mouth for speech |
| `blink` | 0 to 1 | Closes the lids |
| `blend=(name, weight)` | weight 0 to 1 | Cross-fades toward a second expression |

Faces are parameter vectors, so every change is smooth on the `plain`, `curl`, `knit` and `swept` styles. The winter costumes and `santa` keep their seven hand-painted faces: other names map to the nearest of those, and `gaze`, `talk` and `blend` are ignored (a `blink` above 0.6 shows the painted blink).

## Acting

Import from `engine.animation`. `perform` draws one actor for one moment from layered actions and handles the face, eyes, blinks and speech.

`perform(m, t, spec, o, yaw=0, *actions, face=None, look=None, talk=None, blink=True, **pose_args)`

- `actions` are `Body` values or callables `action(t)`. They add, so `idle(t), wave(t, 1, 3), lean_in(t, 2, 4)` layers three.
- `face` is an expression name or `[(time, name), ...]`. Cues cross-fade over 0.22 s. An action with its own face (facepalm, recoil, cheer) takes over while it plays and hands the face back.
- `look` is a world point or `point(t)` the head and eyes hold.
- `talk` is a 0 to 1 mouth level or a `Talk`. A `Talk` also adds speech gestures.
- `blink=True` adds irregular, repeatable blinks.
- Other keywords go to `pose` (`id`, `scale`, `hands`, `expression`, `gaze`, `blend`).
- Returns a `Performance`: unpack as `head, axes`, or read `.hands`, `.hand(side=1)`, `.between_hands`, `.head`, `.axes`, `.origin`, `.yaw`, `.expression`, `.body`.

Every action takes absolute scene time `t` and a `start`. Feet stay planted unless the action steps.

| Group | Actions |
| --- | --- |
| Base | `idle(t, seed=0.0, amount=1.0)` |
| Head | `nod_yes(t, start, count=2, duration=0.95, depth=0.24)`, `shake_no(t, start, count=2, duration=1.1, angle=0.36)`, `look_at(t, start, target, end=None, lead=0.45, weight=1.0)` |
| Hands | `wave(t, start, end, side=1, speed=15.0)`, `point(t, start, end, target, side=1)`, `clap(t, start, end, rate=4.0)`, `shrug(t, start, duration=1.3)`, `think(t, start, end, side=1)`, `hands_on_hips(t, start, end)`, `facepalm(t, start, end, side=1)`, `talk_gesture(t, talk, side=0, size=1.0)` |
| Body | `lean_in(t, start, end, amount=0.26)`, `recoil(t, start, duration=1.1)`, `slump(t, start, end=None)`, `angry(t, start, end, stomp=True, side=1)`, `cheer(t, start, count=1, duration=1.1, height=0.5)`, `dance(t, start, end, bpm=116.0)` |
| Seat and floor | `sit(t, start, rise=None, drop=0.5, back=0.5, duration=0.9)`, `stand(t, start, drop=0.5, back=0.5, duration=0.9)`, `fall(t, start, get_up=None, duration=0.75, rise=1.2)` |
| Travel | `turn_around(t, start, angle=pi, duration=1.0)`, `skid(t, start, distance=1.0, duration=0.8)`, `sneak(t, start, steps=6, stride=0.46, cadence=1.7)`, `carry(t, start, end, steps=0, stride=0.62, cadence=1.9, at=(0.27, 0.52, 0.5))`, `push(t, start, end, steps=0, stride=0.4, cadence=1.5)`. `travel_distance(steps, stride)` gives the ground covered |
| Objects | `hold(t, start, end, at=(0.3, 0.5, 0.46), side=1)` (`side=0` for both hands), `pick_up(t, start, at, duration=1.3, side=1, low=1.0, release=None, carry=(0.3, 0.5, 0.46))`, `hand_over(t, start, to, duration=1.4, side=1)`, `grab_time(start, duration=1.3)`, `attach(t, grab, hand, home, release=None, dest=None)` |

- `sit` lowers the hips by `drop` rig units and moves them `back` behind the heels. The standing hip is at `rig(spec).legs`, so for a seat anchor at height `h` start from `drop = rig(spec).legs - h / (scale * spec.height)`, stand the actor `back` in front of the seat, and check the frame.
- `pick_up` closes on the prop at `grab_time(start, duration)`. `attach` then returns where the prop is: at `home` before the grab, in the hand after, at `dest` after `release`.
- `hand_over` is called by both actors with the same `to` point. The hands meet at `start + duration / 2`.
- `Body` is the pose delta behind every action: `shift`, `yaw`, `turn`, `nod`, `lean`, `bank`, `hands`, `reach`, `feet`, `look`, `expression`, `strength`, `shrug` (0 to 1 shoulder lift) and `floor` (0 to 1 seat on the ground). Write a custom action by returning one.

Face and speech tools:

- `talk_envelope(clock, beat=None, rate=5.4, attack=0.045, release=0.1)` returns a `Talk` from the take's word timings, for one beat id, a list of ids or the whole take. `Talk(t)` is mouth openness, `.energy(t)`, `.beat(t)` and `.speaking(t)` drive gestures. There is no phoneme lip sync: the mouth flaps per syllable-length slice.
- `emote(t, cues, blink=True, every=3.3, seed=0.0)` returns the expression name at `t` with blinks. `emote_blend(t, cues, fade=0.22)` returns `(name, (next_name, weight) or None)` for `pose(..., expression=name, blend=...)`.
- `blink_amount(t, every=3.3, seed=0.0, length=0.14)` returns lid closure for `pose(..., blink=...)`.
- `head_height(spec, scale=1.0)` gives the head centre for camera subjects. `expression(name, default="neutral")`, `expressions()` and `supports(arg)` report what the installed rig can draw.

## Story sets

Import from `engine.environments`. Each builder is `name(m, o, *, yaw=0, scale=1, color=..., ...)`, built at cast scale, and returns world-space anchors. Call it in `world(m)`. Every set returns `stage`: clear floor for the cast. Interiors have a back wall, two side walls, an open front toward +Z and no ceiling.

| Set | Options | Anchors |
| --- | --- | --- |
| `living_room` | `color, sofa, night=False` | `sofa`, `armchair`, `table`, `lamp`, `door`, `stage` |
| `kitchen` | `color, cabinets, night=False` | `island`, `counter`, `stove`, `stools`, `door`, `stage` |
| `cafe` | `color, accent, night=False` | `counter`, `barista`, `tables`, `seats`, `door`, `stage` |
| `park` | `color, pond=True` | `stage`, `bench`, `bench_far`, `lamp`, `pond` |
| `meadow` | `color` | `stage`, `tree`, `shade` |
| `forest_path` | `color, density=1.0` | `stage`, `log`, `trail` |
| `main_street` | `color, night=False` | `stage`, `road`, `bench`, `doors`, `lamps` |
| `rooftop` | `color, lights=True` | `stage`, `sofa`, `door`, `edge`, `bulbs` |
| `outer_space` | `color, planet, surface=True` | `stage`, `flag`, `planet` |
| `campsite` | `color, lit=True` | `fire`, `seats`, `tent`, `stage`, `lake` |
| `ground_plane` | `color, size=90.0, relief=0.0, kind="ground"` | `center`. `kind` is `ground`, `leaf`, `water`, `paint` or `gloss` |
| `hills_backdrop` | `color, width=150.0, height=14.0, layers=3` | `center` |
| `skyline_backdrop` | `color, width=150.0, height=36.0, lit=0.3, seed=0` | `center` |
| `treeline_backdrop` | `color, width=110.0, height=13.0, seed=0` | `center` |

Seat anchors (`sofa`, `armchair`, `bench`) sit on the cushion. `stools`, `tables`, `seats`, `doors`, `lamps`, `bulbs` and `trail` are N×3 arrays. The backdrops' origin is their front edge and they run along X: place one 20 units or more behind a small set on a `ground_plane`.

`engine.environments.kit` holds the parts these sets are built from, for a custom set at the same scale: `Set(m, o, yaw, scale)`, then `ground`, `rolling`, `ridge`, `path`, `tree`, `bush`, `grass`, `rock`, `cloud`, `floor`, `wall` (with `openings`), `window`, `door`, `rug`, `picture`, `shelf`, `plant`, `lamp`, `pendant`, `street_lamp`, `bench`, `fence`, `building` and `beams`. Finishes are `paint`, `wood`, `fabric`, `metal`, `gloss`, `leaf`, `ground`, `water`, `glass`, `lit` and `glow`.

The winter, explainer and topic sets are unchanged:

~~~python
from engine.environments import terrain, pine, bank, house, tower, bridge, frost, lantern, bell

def world(m):
    a = np.linspace(-60,60,101)
    terrain(m, a, a, lambda x,z: .01*x**2)
    pine(m, V(4,0,1), 5, phase=.8)
    bank(m, V(4,0,1), (2,.6,1))
    top = house(m, V(0,0,-10), w=8, h=7, c=.7, shop=True)   # returns the chimney position
    tower(m, V(-12,12,-10))                                  # origin is the top deck
    bridge(m, V(0,0,14))                                     # origin is the walking surface
    frost(m, top, .4)
    lantern(m, V(2,2,2))
    bell(m, V(3,3,3), wool=True)
~~~

## Props, companions and vehicles

Builders share one signature: `name(m, o, *, yaw=0, scale=1, color=..., ...)` for a static model in `world`, or `name(m, t, o, ...)` for an animated one in `animate`. The origin is the bottom centre. Each returns world-space anchors. The [story kit](../docs/story-kit.md) lists every key with its anchors.

**Held props.** A prop a hand can take returns a `grip` anchor. `engine.props.hold(m, builder, hand, *args, grip="grip", yaw=0, scale=1, **options)` draws the prop so that anchor lands on a hand position and returns the prop's anchors. For an animated prop pass its time first: `hold(m, birthday_cake, hand, t)`. Name another anchor with `grip="body"`.

~~~python
from engine.animation import hold, idle, perform
from engine.props import hold as hold_prop
from engine.props import umbrella

def animate(m, t):
    actor = perform(m, t, hero, V(0,0,0), 0, idle(t), hold(t, 0, 60))
    hold_prop(m, umbrella, actor.hand(1), color="#e45647")
~~~

**Companions.** `dog`, `cat` and `songbird` live in `engine.props` and draw directly, outside `Scene.cast`. `dog(m, t, o, *, yaw=0, scale=1, color, pose="stand", cadence=3.0, phase=0, look=0, happy=True, collar, id=None)` and `cat(..., eyes, stripes=True)` take `pose` of `stand`, `walk`, `run` or `sit`. `songbird(m, t, o, *, flying=False, cadence=4.0, belly, look=0)` hops or flaps. They animate in place: move the origin to travel. Anchors: `head`, `mouth` (bird: `beak`), `back`, `tail`, `collar` (dog), `axes`.

**Vehicles.** From `engine.vehicles`. Seat anchors are on the cushion: pose a rider with the hips there.

| Vehicle | Options | Anchors |
| --- | --- | --- |
| `car` | `roof=True, spin=0, lights=False, sign=None` | `driver`, `passenger`, `rear_seat`, `wheel`, `door`, `roof`, `hood`, `trunk` |
| `city_bus` | `lights=False` | `door`, `driver`, `roof`, `stop` |
| `auto_rickshaw` | `hood, spin=0, lights=False` | `driver`, `passenger`, `step`, `roof`, `grips` |
| `scooter` | `spin=0, lights=False` | `seat`, `pillion`, `feet`, `left_grip`, `right_grip`, `grips` |
| `bicycle` | `spin=0, basket=False` | `seat`, `left_grip`, `right_grip`, `basket`, `grips`, `pedals` |
| `sailboat(m, t, o)` | `sail, sway=1` | `helm`, `deck`, `bow`, `mast` |
| `rowboat` | `oars=True` | `seat`, `bench`, `bow`, `grips` |
| `rocket(m, t, o)` | `thrust=0, body` | `nose`, `window`, `nozzle`, `hatch` |
| `hot_air_balloon(m, t, o)` | `accent, burner=1` | `basket`, `rim`, `top` |

`spin` is the wheel angle in radians: drive it with distance / wheel radius. Aircraft, the helicopter, the sleigh and the nature vehicles are listed by `python3 run.py assets`.

**Building your own.** `engine.asset_geometry.Frame(m, o, yaw, scale)` gives a compound model uniform local coordinates: `point`, `box`, `ball`, `rbox`, `turned`, `drum`, `capsule`, `tube`, `torus`, `surface`, `slab`, `cone`, `line`, `ring`, `path`, `cylinder`, `place` (a static builder inside the frame), `moving` (an animated one) and `anchors(**points)` to return world-space contact points. Return a `grip` anchor from anything a hand should hold. Shape methods take `finish=` from `paint`, `wood`, `fabric`, `metal`, `gloss`, `glass` and `glow`. Painted parts get the same ink contour and warm back-rim as the cast, drawn by the renderer: rods under 0.014 radius and plates under 0.028 thick stay unoutlined so digits, ticks and spokes read cleanly. `engine.core.soften(radii, heights)` resamples a short lathe profile into a smooth one for `turned` and `Mesh.shape`.

## Effects

Import from `engine.effects`. Particle builders share `name(m, t, o, *, yaw=0, scale=1, opacity=1, ...)`, run in `animate` and depth-test against geometry.

| Effect | Options | Use |
| --- | --- | --- |
| `snow`, `powder`, `smoke`, `breath` | See the [explainer kit](../docs/explainer.md#snowfall-powder-smoke-and-cold-breath) | Winter |
| `rain` | `count=700, span=18, height=14, slant=0.16, color, splashes=True, follow_camera=False` | Streaks with ground splashes at `o` |
| `dust_motes` | `count=150, span=8, color` | Glowing dust in a sunbeam or old room |
| `sparkles` | `count=60, radius=1.5, rise=0.9, swirl=1.0, color` | Stars spiralling up around a gift or transformation |
| `fire` | `color, light=0.22, smoke=True, embers=True` | Flames above `o`. `light` warms nearby surfaces |
| `confetti` | `count=150, span=7, height=8, burst=None, colors` | Falling paper. `burst` seconds for a cannon pop |
| `falling_leaves` | `count=44, span=11, height=8, colors` | Leaves or petals |
| `fireflies` | `count=34, span=11, height=3.6, color` | Blinking lights over grass |
| `speed_lines` | `count=54, length=3.2, span=5.5, speed=26, color` | Streaks along local +Z. Yaw to match the action |
| `impact_burst` | `duration=0.6, color, dust=True` | Pass seconds since contact as `t`. Ring, sparks, flash, dust |
| `hearts` | `count=12, span=1.5, rise=3.2, color` | Hearts rising from `o` |
| `light_rays` | `count=7, length=10, spread=5, direction=(-0.35,-1,0.25), color` | Shafts falling from `o` |
| `fog_bank` | `count=30, span=16, depth=7, height=1.3, color` | Low mist at `o` |
| `emergency_lights` | `count=6, reach=7, rate=1.15, colors=(blue, red)` | Alternating flash and sweeping beams from `o`. Does not relight the set |

`impact_burst` and `powder` are one-shots: pass `t - contact_time`. The rest loop on absolute time. The explainer overlays (`highlight_glow`, `spotlight`, counters, arrows and the rest) are in the [explainer kit](../docs/explainer.md).

For custom particles use the mesh's `Air`:

~~~python
from engine.effects import KINDS, chunks, slab

def particles(m, t, head, axes):
    fx = m.air                         # the renderer supplies Air()
    fx.snow(m.eye, t, count=500, span=16)
    fx.breath(head, axes, t)
    fx.smoke(V(1,4,0), t, r=1)
    fx.powder(V(0,0,0), t-1, size=1.2)
    fx.emit(V(0,1,0), .1, .7, 0, .3)   # center, radius, opacity, kind, noise seed
    fx.emit(V(0,2,0), .05, .9, KINDS["streak"], .1, axis=V(0,.4,0), color="#cfe3ff")
    slab(m, 3 % len(chunks()), V(1,.4,0), V(.4,.1,.2), rot(t))
    rows = fx.pack()                   # N×11 float32 array or None
~~~

`Air.emit(p, r, a, k, i, axis=None, color=None)` takes N×3 centers and broadcastable arrays. Kinds: 0 flake, 1 powder, 2 steam, 3 smoke, 4 streak, 5 glow, 6 sparkle, 7 flame, 8 confetti, 9 leaf, 10 heart, 11 beam, 12 fog, 13 ring. Kinds 4 and up take a hex `color`. `axis` is a world half-length vector that stretches a particle into a streak or beam. `pack()` returns N×11 rows: center, radius, opacity, kind, seed, axis and tint. The first seven columns are the original layout. `powder` takes normalized age in [0,1).

The scene may update `m.uniforms` with `flash` (intensity), `burst` (world position), `tm` (shader clock), `normalBlend` or `glint`. Optional `Scene(shader=...)` takes trusted GLSL defining `deform(inout vec3 p,inout vec3 n)` for terrain and `paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit)` for surfaces. See the red scarf shader in the film example.

## End-to-end example

A complete `scene.py`: a story set, a light look, planned coverage, two performances with expression cues, speech from the take's word timings, and a picked-up prop. It renders as written.

~~~python
from math import pi

from engine.animation.acting import (attach, grab_time, hold, idle, lean_in, nod_yes, perform,
                                     pick_up, talk_envelope, wave)
from engine.camera import actor, coverage, validate
from engine.characters.presets import girl, mother
from engine.core import V
from engine.effects import dust_motes
from engine.environments import kitchen
from engine.props import hold as hold_prop
from engine.props import mug
from engine.scene import Scene


def build(clock):
    end = clock.length
    said = talk_envelope(clock, "ask")             # mouth and speech gestures for one beat

    def world(m):
        kitchen(m, V(0, 0, 0))                      # returns island, counter, stove, stools, door, stage

    stage = V(0, 0, 4.4)                            # the kitchen's "stage" anchor: clear floor for acting
    mum_at, kid_at = stage + V(-1.1, 0, 0), stage + V(1.2, 0, 0.2)
    shelf = V(0.4, 1.69, 1.2) + V(-0.9, 0, 1.0)     # mug rests on the island top
    lift = 1.0                                      # pick-up starts here

    def animate(m, t):
        mum = perform(
            m, t, mother, mum_at, pi / 2,           # yaw: face +X, toward the girl
            idle(t), pick_up(t, lift, shelf, low=0.0), nod_yes(t, 4.2),
            face=[(0, "neutral"), (2.4, "smile"), (4.0, "happy")],
            look=kid_at + V(0, 2.2, 0), id="mum",
        )
        grip = attach(t, grab_time(lift), mum.hand(1), shelf)
        hold_prop(m, mug, grip, color="#e9604a")    # the mug's "grip" anchor lands on the hand
        perform(
            m, t, girl, kid_at, -pi / 2,
            idle(t, seed=2), wave(t, 0.3, 1.6), lean_in(t, 2.2, 3.6),
            face=[(0, "happy"), (2.0, "talk"), (3.8, "laugh")],
            look=mum.head, talk=said, id="kid",
        )
        dust_motes(m, t, stage + V(0, 2.5, 0), span=5, opacity=0.6)

    shots = coverage(
        [(0, None), (2.0, "kid", "calm"), (3.8, "mum", "emotional"), (5.4, ("mum", "kid"), "group")],
        {"mum": actor(mother, mum_at, pi / 2), "kid": actor(girl, kid_at, -pi / 2)},
        end, light="interior_warm", establish=False, shadow=(tuple(stage), 9),
    )
    assert all(v["passed"] for v in validate(shots, end).values())
    return Scene(end, shots, world, animate, cast=(mother, girl))
~~~

To render it without a voice take, give `build` a stand-in clock:

~~~python
from types import SimpleNamespace
from engine.renderer import Renderer

words = [dict(beat="ask", w=w, s=2 + .34 * i, e=2.27 + .34 * i) for i, w in enumerate("can I have the red one".split())]
scene = build(SimpleNamespace(length=7.0, words=words))
frame = Renderer(scene).draw(100, still=True)   # 540 × 960 BGR array
~~~

## Geometry reference


~~~python
from engine.core import (Mesh, V, up, eye3, rot, tilt, roll, align, unit, ease, lerp,
                         sat, smooth, lathe, normals, triangles, roundmesh)
m = Mesh()
o = V(0,0,0)
R = rot(.2) @ tilt(.3) @ roll(.4)
axis = align(unit(V(1,2,0)))            # local Y follows the supplied vector
point = lerp(o, up, ease(0,1,sat(.5)))
path = smooth([(0,0,0), (1,1,2)], .15) # first column is time, path(.5,1) gives velocity
q = lathe([.4,.4,.1], [0,1,2], 24)
n = normals(q, closed=True)
indices = triangles(3,24)
sphere = roundmesh(24,16)
m.add(q, 44, c=.3, n=n, uv=q)
m.ball(o, (.5,.7,.5), 24, R=R, n=16, m=10)
m.rod(o, up, .03, 35, n=12)
m.leg(o, V(.1,.5,0), up, -1, r=.03)
m.box(o, (2,.8,.2), 50, R=eye3)
m.shape(o, [.4,.4,.1], [0,1,2], 44, n=32, depth=.8)
buffers = m.pack()                     # vertices and indices, or None
~~~

`ball` takes radii. `box` takes full dimensions. `add` takes a rows×columns×3 surface and computes normals unless provided. `k` is the material number and `c` is its optional variation. Useful materials include 8 for limbs, 20 for terrain, 21 for mountains, 22 for bark, 23 for needles, 24 for snow, 25 for stone, 31 for cream, 32 for red, 34 for a lit window, 35 for navy, 38 for masonry, 43 for fragments, 44 for wood, 46 for warm light, 48 for brass and 49 for water. `signs=("LODGE","OPEN","CAFÉ")` supplies optional text for boxes 37 (along Z), 50 and 51 (along X).

## Review and pass criteria

The runner writes checks.json and feet.json inside the proof and export directories and exits 1 on failure. A video can be the whole story or one shot with a unique frame count. Head and contact checks use the scene in both modes. Keep the video in sync with the scene.

| Check | How to read the result |
|---|---|
| Head | A straight-on GPU pass isolates the sculpt without headwear or outline. The pixel bounding box gives width divided by height. |
| Rim | Every sixth frame, a geometry pass labels the shaded edge and adjacent cheek. Compare linear BT.709 luminance of the graded frame or supplied video with the 17 nearest interior samples within 15% face width. Median paired gain must be at least 20%. The caption band is excluded. No pairs fails the check. |
| Feet | The fixed first plant and current float32 heel and toe are projected through the same moving camera at 1080×1920. Maximum visible drift must stay below 2 px. The cast needs a visible held plant. Swap variants also compare corresponding contacts across renders. |
| Camera | Each shot reports speed, acceleration, jerk and full-basis rotation including bank. Excess above the larger immediate neighbor must stay below 5% of peak jerk and 0.1° of rotation. Peak jerk under 1 unit/s³ counts as 1. Cuts are excluded. |

