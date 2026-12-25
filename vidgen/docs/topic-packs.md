# Explainer packs 2–8

Use `python3 run.py assets --json` beside SKILL.md and filter by `subcategory`. Use `python3 run.py assets KEY --json` for one import, snippet and any default voice. The offline Asset Library supports the same keys and topic words. Start with the [core kit](explainer.md) for shared computers, people, desks and other familiar objects.

| Pack | Search term | Demonstration key | Example reuse |
| --- | --- | --- | --- |
| 2 | Aviation | airplane_window | Animate gap on window_pressure_layers. Use airplane_cockpit for the panel and cockpit_interior for the full set. |
| 3 | Retail | supermarket | Attach a product to the shopping_cart basket anchor. Leave the handle clear for a hand target. |
| 4 | Medical | fear_response | Stage brain_model, nerve_impulse and heartbeat_pulse. Use the core hospital_room for a wider shot. |
| 5 | Digital | password_travel | Use the core desktop, laptop, smartphone and tablet for modern scenes. For period scenes, place `crt_workstation` on the `desk` anchor of `retro_computer_lab`. |
| 6 | Nature | moving_island | Track the returned center against a fixed marker. Reuse helicopter, globe and cloud_movement. |
| 7 | Habits | procrastination | Drive progress_bar with a fraction or use progress_animation. Reuse the core student, office_worker and classroom. |
| 8 | Micro | tardigrade | Animate curl between 0 and 1. Reuse the Medical microscope, bacteria and virus builders. |

## Run a demonstration

[The seven scene builders](../examples/packs/scene.py) are self-contained. Use the installed skill directory as the working directory in the render runtime. This example makes a four-second Scene and renders frame 60 in memory.

```python
from runpy import run_path
from types import SimpleNamespace
from engine.renderer import Renderer

demo = run_path("examples/packs/scene.py")
scene = demo["build"](SimpleNamespace(length=4), "tardigrade")
frame = Renderer(scene).draw(60, still=True)
```

For an episode, start from the relevant demonstration function, pass elapsed shot seconds as t and normalized shot progress as u. Adapt the camera, cast and contact checks to the actual story. The demonstration clips use illustrative timing and one sound cue each.

## Staging and contact

The builders accept a world origin, yaw in radians, positive uniform scale and a main color. The origin usually sits on the supporting surface. Center floating models in the shot using their anchors or camera framing. Wall panels face +Z. For an overhead camera, use a small horizontal offset to avoid a vertical camera singularity. Keep sets static in world. Pass time explicitly in animate for moving objects. Use the same elapsed time for characters and attachments. Time-dependent builders can be sampled out of order.

Static furniture and vehicles provide geometry without automatic collisions. The returned seat, grip, deck, basket, belt, bucket, stage, mouth and other anchors are in world coordinates. Check clearance around racks, cart wheels, counters, wings and rotor blades. Most character presets use pose or walk and Scene.cast. Direct-draw mascots, insects and other animals stay outside the human cast. The child card uses scale 0.68. Animate travel by moving the origin of a walking or flying rig.

Use these stylized models as schematic illustrations. Anatomy, brain signals, medical readings, geological movement, pressure layers, molecular shapes and digital security graphics are simplified. They do not provide measured data, clinical guidance, actual encryption or physical simulations. Barcodes, cards and travel documents are fictional. Keep specific products, researched diagrams and identifying details in the episode.

For a capacity explainer, use `workload_capacity(m, t, o, extra=share)` with a visual share from 0 to 1. Five fixed slots show ordinary work in solid mint and competing work in striped amber. Use the returned label anchors to name each state in the episode. Stage normal, crowded and recovered states so viewers can compare the change at a glance.

## Sound

Use [casting and sound design](audio.md) for production. Announcement cards are playable Kokoro voice lines. Edit the text in story.json and keep the voice key. Use the tuple from an sfx_ card in Scene.cues. Use the event from a location or score card inside the sound.json array. For a location with a matching set, use airport_terminal_ambience or airplane_cabin_ambience for audio. The sounds, reactions and backgrounds are synthesized. Audition them at scene level. Music is original procedural instrumental material with no downloaded recordings.

## Credits

VidGen authored the pack geometry, diagrams, procedural sound recipes, music, sample lines and demonstrations for this library. The characters build on the integrated animation engine. See the [component notices](../notices/README.md) for the engine, fonts and Kokoro. The shipped sources have no dependency on local projects.
