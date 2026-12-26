# Core explainer kit

Use `python3 run.py assets KEY --json` beside SKILL.md to retrieve the current import, scene function, category and voice. Open Asset Library.html to preview a model or audition a voice. Source builders run offline, without a project dependency.

## Direct a visual explanation

Start with what the viewer should be able to see happening. Use the character’s location to raise the question or show its consequences. Move into the setting or scale where the process can be seen, such as outer space, the inside of a machine, a microscopic field, or a full-frame schematic. A scene change should reveal information. Another angle on the presenter can support a reaction or a transition.

1. **Establish the relationship.** Show the relevant objects together before going close. Establish direction and scale with a wide, cutaway, or comparison. Use a short label when the identity of an object or the conditions of a model need clarification.
2. **Show the process.** Put the cause, motion, and consequence in the shot plan. Follow the moving object or signal and keep its origin and destination readable across cuts. For a comparison, hold the conditions that should stay equal and make the changed quantity visible.
3. **Show the result.** Hold long enough to see what arrived, changed, or stayed the same. Return to the character when the result changes their understanding. Time the narration to the visual action.

### Example · Why the night sky is dark

| Scene | What plays on screen | What to check in proof |
| --- | --- | --- |
| Rooftop observatory | Maya looks through the telescope into a dark gap between stars. Cut through the eyepiece into the thought experiment. | The dark patch is visible before the cut. |
| Imagined eternal, star-filled universe | In a full-frame space view, successive layers of stars fill the gaps in the sky. Mark the view as a thought experiment. | The same patch goes from dark to bright as the layers appear. |
| Star-to-Earth light travel | In a schematic wide view, show Earth and two stars at different distances. Start both pulses at the same moment and animate them at the same speed. Hold on Earth when the nearer pulse arrives and the farther pulse is still in flight. | At phone size, a viewer can identify both sources, the destination, and which pulse reached it. Use this shot for the primary proof. |
| Rooftop return | Match back to the original dark gap, then show Maya’s reaction. | The cut returns to the image that raised the question. |

### Build the cutaways

The renderer builds `world(m)` once for the whole timeline. Place static sets at separate origins and aim each shot into its own set, or use the shot name in `animate(m, t)` via `m.shot` to draw only the geometry needed in that shot. Place camera targets and geometry in the same coordinates. The `space` light preset supplies a starry sky look. Stage the stars, Earth and light paths in the foreground of the shot using the `globe` prop or project geometry, emissive spheres and animated lines. Use the [shot helpers](direction.md#from-storyjson-to-a-shot) to frame the demonstration and track the pulse when its travel is the subject. Time the cut and motion with the recorded beat and word cues.

Review the main demonstration in the silent proof clip. For an explanation that spans shots, also inspect the adjoining proof clips and their cut-board frames for continuity. Use `--shot` for supplemental proofs and keep the primary `proof_shot` in the brief for finish and release. Match the evidence to the visual claim, such as “the near pulse reaches Earth while the far pulse is still visible on its path.” A passing camera check establishes camera behavior.

## Place actors and objects

Use +Y up, +Z forward, yaw in radians and a positive uniform scale. A standing adult is 3.25 to 3.4 units tall depending on the build. Measure with `engine.animation.head_height(spec)`. Provide the same preset to Scene.cast and pose or walk. The foot origin stays on the floor when scaled. Hand and foot overrides use world coordinates. Give repeated actors unique names and contact IDs. The role accessories move with the head or torso.

```python
from engine.characters import pose
from engine.characters.presets import scientist
from engine.core import V
from engine.environments import diagram_space
from engine.props import desk, laptop
from engine.effects import percentage_counter

def world(m):
    diagram_space(m, V(0, 0, 0))
    surface = desk(m, V(-1, 0, 0), scale=1.1)
    laptop(m, surface["top"], scale=1.1)

def animate(m, t):
    pose(m, t, scientist, V(1.4, 0, 0), scale=1)
    percentage_counter(m, t, V(-1, 2.8, 0), end=75, duration=2, scale=.65)

# Scene argument cast=(scientist,)
```

Use a static builder in world and a time-dependent builder in animate. Pass elapsed shot seconds to restart motion at a cut. Animate any static builder by varying its arguments inside animate. Use color for the principal material. Use dataclasses.replace for costume and expression changes. To act a presenter rather than stand them up, use `perform` with gestures, expression cues and `talk_envelope` from the [direction guide](direction.md#acting-cookbook), and frame them with the [shot helpers](direction.md#from-storyjson-to-a-shot). Story sets, everyday props, vehicles and weather are in the [story kit](story-kit.md).

The models supply geometry and placement anchors. They do not simulate collisions. Keep paths clear of furniture, leave space behind a laptop hinge and place flat signs slightly in front of the supporting wall. Desk, table and book return top. Chair returns seat. The studio platform and hospital mattress return stage and bed. Pin labels to the timeline events or the comparison panel centers. Check hand contact after scaling.

## Cast and voices

| Voice | Default character keys |
| --- | --- |
| documentary_warm | explainer_narrator_male, pilot |
| documentary_clear | explainer_narrator_female, office_worker |
| education_bright | student, store_employee |
| science_calm | scientist, doctor |
| character_chat | passenger, shopper, crowd_person |
| mystery_serious | engineer |

The six presets reuse Kokoro speakers. Explicit story line voices override these defaults. See [casting](audio.md) for speed and sample controls.

## Builder keys

| Group | Subcategory | Keys |
| --- | --- | --- |
| Props | Furniture | desk, chair, table |
| Props | Stationery | notebook, book, pen, clipboard |
| Props | Devices | smartphone, tablet, laptop, desktop_computer, monitor, keyboard, mouse |
| Props | Time and navigation | wall_clock, digital_timer, map_board, globe |
| Props | Signage and optics | warning_sign, question_mark_sign, arrow_pointer, magnifying_glass |
| Props | Data | chart_graph, timeline, measurement_ruler |
| Environments | Work and learning | modern_office, classroom, laboratory, hospital_room, research_facility, warehouse |
| Environments | Streets and stages | city_street, indoor_studio, diagram_space, microscopic_space |
| Effects | Emphasis and inspection | highlight_glow, spotlight, outline_reveal, transparent_cutaway, x_ray_view |
| Effects | Guides and motion | blueprint_overlay, grid_overlay, measurement_lines, animated_arrows |
| Effects | Data and comparison | number_counter, percentage_counter, timeline_animation, before_after_transition, split_screen_comparison |

The map and globe are schematic. Use accurate project artwork for geography. The magnifier frames its subject without optical zoom. Effects are world-space graphics. The spotlight depicts a beam without changing scene lighting. The cutaway uses dithered transparency around a replaceable core. The X-ray is a stylized bone scan. Comparison effects provide colored panels and positioning anchors. They do not composite camera feeds. Place overlays clear of opaque geometry and face them toward the camera.

## Source

VidGen authored the procedural kit and original sample sentences for this library. The rigs extend the bundled animation engine and the previews use the bundled Kokoro adapter. See [component notices](../notices/README.md). No external model files or episode media are required for the visual assets.

## Snowfall, powder, smoke and cold breath

These four winter particles share their shader with the twelve [story effects](story-kit.md#effects) such as rain, fire and confetti. The particle cards show repeating transparent WebP previews. The source builders use the same particle shader in a scene. Use `scale` for both travel distance and particle size, `yaw` to turn the local axes and `opacity` from 0 to 1. Existing `m.air` calls remain available. These are visual effects. They depth-test against geometry and do not detect collisions.

- `snow` fills a cube centered on the origin. Use `follow_camera=True` for a moving camera. Adjust `count` and `span` together to control density.
- `powder` takes elapsed seconds since impact and emits nothing outside the chosen duration. The card repeats for inspection. A scene call produces one burst.
- `smoke` rises from the supplied vent position. Turn the drift with yaw.
- `breath` follows the head returned by pose. Use the actor's scale and head axes to keep the source at the mouth as the actor turns.

```python
from engine.characters import pose
from engine.characters.presets import student
from engine.core import V
from engine.effects import breath, powder, smoke, snow

def animate(m, t):
    head, axes = pose(m, t, student, V(0, 0, 0), scale=.9)
    breath(m, t, head, head_axes=axes, scale=.9)
    snow(m, t, V(0, 0, 0), follow_camera=True, count=1200, span=10)
    powder(m, t - 1.2, V(0, 0, .3), duration=.85)
    smoke(m, t, V(-2, 2, -3), yaw=.4, scale=.65)

# Scene argument cast=(student,)
```
