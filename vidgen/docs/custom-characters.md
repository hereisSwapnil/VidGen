# Character construction and continuity

Adapted for VidGen from NoCodeHack's character workflow. This engine builds procedural geometry. A portrait can guide a design, but the agent still constructs the actor. Signatures are in the [scene API](../engine/SCENE_API.md#cast). Acting is in the [direction guide](direction.md#acting-cookbook).

Keep a named record per character with narrative role, silhouette, proportions, skin, clothing, accent colors, hair, accessories, voice, emotional baseline, dominant hand, height next to the hero prop, entrance, exit and what changes. Draw front, three-quarter and profile poses under consistent light. Check the same actor at reading distance beside the rest of the cast.

## Start from a preset

`engine.characters.presets` has ten story people: `young_woman`, `young_man`, `businesswoman`, `mother`, `father`, `teen_girl`, `girl`, `boy`, `grandmother`, `grandfather`. Change a copy and keep the rest.

~~~python
from dataclasses import replace
from engine.characters import CharacterSpec
from engine.characters.presets import grandmother, young_woman

sana = replace(young_woman, name="Sana", body="#2f6f9a", hairstyle="braid", glasses="#3a3340")
nani = replace(grandmother, name="Nani", wardrobe="kurta", body="#8a2f4f", legs="#f3ead8")
~~~

## Design one from scratch

~~~python
from engine.characters import CharacterSpec

lead = CharacterSpec(
    "Ari", style="plain", skin="#aa6843", body="#215a78", clothes="#f89b35",
    hair="#311c36", mouth="#b8405a", expression="neutral",
    build="woman", wardrobe="dress", hairstyle="curls",
    lashes=True, lips=True, earrings="#ffd166",
)
~~~

| Choice | Options | Notes |
| --- | --- | --- |
| `style` | `plain`, `curl`, `knit`, `swept` | The four customizable styles. Each uses the applicable colors for its trim, cap or hair. A `build` needs one of these |
| `build` | `woman`, `man`, `girl`, `boy` | Neck, hands, elbows, knees and legs. Leave empty for the original bean rig |
| `wardrobe` | `dress`, `skirt`, `kurta`, `cardigan`, `hoodie`, `tech`, `uniform`, `coat`, `apron`, `jacket`, `sport` | `body` is the main garment color, `clothes` the trim. `legs` colors trousers or tights |
| `hairstyle` | `short`, `bob`, `long`, `ponytail`, `bun`, `braid`, `curls`, `pigtails`, `balding` | Replaces the style's own hair. Long hair, ponytails and braids sway a little on time |
| Face detail | `lashes`, `lips`, `earrings`, `glasses`, `beard` (`moustache`, `beard`), `age="elder"` | `lips` paints full lips in the `mouth` color. `earrings` and `glasses` take a color |
| `height` | A multiplier | 0.72 for a child, 0.9 for a teenager. `pose`, `walk` and `perform` all apply it |

A woman reads as a woman from silhouette first: the `woman` build with `dress`, `skirt` or `kurta`, a hairstyle with length (`long`, `bob`, `ponytail`, `braid`, `bun`), then `lashes` and `lips`. Check her in a wide shot before adding detail that only shows in a close-up.

Pass the same spec in `Scene.cast`. Use an ID for each person, including extras. For alternate costumes use `dataclasses.replace` on the baseline and compare with the same framing. Confirm bare skull proportions from the intended design. The test band describes that target. Fix the rig when measurements miss it.

The winter costumes (`skier`, `guest`, `fur`, `gunner`, `mayor`, `owner`, `waiter`, `baker`, `driver`, `flat`, `bowler`, `brim`, `scarf`) and `santa` keep fixed painted details and take none of the options above.

## Faces

There are 22 expressions: `neutral`, `smile`, `happy`, `laugh`, `surprised`, `shocked`, `squint`, `determined`, `blink`, `sad`, `cry`, `angry`, `scared`, `worried`, `thinking`, `smirk`, `wink`, `sleepy`, `confused`, `disgusted`, `love` and `talk`. Each has a card under Expressions in the library.

Faces are continuous on the four custom styles. Brows, lids, pupils and the mouth are drawn from parameters, so:

- `pose(..., expression="worried")` sets the face.
- `blend=("scared", 0.6)` cross-fades toward a second face.
- `gaze=(x, y)` moves the pupils, `blink=0..1` closes the lids, `talk=0..1` opens the mouth.
- `perform(..., face=[(time, name), ...], talk=talk_envelope(clock, "beat"))` does all of it from cues and the take's word timings, with blinks.

Speech is a mouth flap from word timings with hand beats. There is no phoneme lip sync, so design the performance around expression, eyes and body. The winter costumes and `santa` keep seven hand-painted faces (`neutral`, `smile`, `surprised`, `squint`, `determined`, `blink`, `sad`). Other names map to the nearest of those, and `gaze`, `talk` and `blend` are ignored. Cast a story's leads from the custom styles.

Up to 18 character materials fit in one frame, one per actor on screen.

## Contact and continuity

~~~python
from engine.animation import attach, grab_time, idle, perform, pick_up
from engine.core import V

def animate(m, t, contact=1.0):
    home = V(0.65, 1.5, 0.3)                                  # on a table top
    actor = perform(m, t, lead, V(0, 0, 0), 0, idle(t),
                    pick_up(t, contact, home, low=0.0),
                    face=[(0, "determined"), (contact + 0.9, "smile")], id="ari")
    m.ball(attach(t, grab_time(contact), actor.hand(1), home), (.16, .16, .16), 32)
~~~

Provide a supporting table or a second hand before pickup. A prop must move with the grip during a hold: draw it at `actor.hand(side)`, or with `engine.props.hold` for a prop with a `grip` anchor. A hand target beyond `rig(spec).reach` stretches the arm, so move the actor closer. In a seated pose, check hips against the seat and both heels against the floor. Test two-person crossing at full frame rate so heads and hands stay distinguishable. Preserve costume color, handedness, scale and prop ownership across shot boundaries.

Heights differ by build: a `woman` stands about 3.25 units, a `man` 3.35, the classic bean rig 3.4, a child at `height=0.72` about 2.1. Frame with `engine.camera.actor(spec, at, facing)` so the camera finds the head, and measure with `engine.animation.head_height(spec)`.
