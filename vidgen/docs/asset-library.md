# Add and maintain shared assets

Work from the directory containing [SKILL.md](../SKILL.md). On Windows use `python` for the launcher. An agent handling an asset request can finish this workflow without starting a film, synthesizing audio or asking the film questionnaire.

For speech models, speaker presets, sound effects, original music and ambience use [the audio guide](audio.md). Audio entries carry playable previews and production recipes.

For what a new asset must look like (finish, shape, outline and color rules) read [the asset look guide](asset-style.md) first.

## Find the right asset

Run `python3 run.py assets` for the live source inventory. Run `python3 run.py assets driver` for one example. Append `--json` to either command for an array of records with `key`, `name`, `group`, `note`, `code` and optional voice metadata. This reads the shared engine. It does not scan projects or parse the dashboard. If the render interpreter is missing, run `python3 setup_runtime.py --render-only`. See [setup](../README.md#setup).

Open **Asset Library.html** beside SKILL.md to compare rendered views. Its previews are embedded WebP images, including animated loops for [particle effects](story-kit.md#effects). Three groups document direction instead of models: **Expressions** (one face per name), **Shots** (one frame per camera helper, with start and end frames for moves) and **Acting** (one mid-action pose per helper). Their keys start with `face_`, `shot_` and `act_`, and each preview is rendered by the snippet the card shows. The original 3D geometry is built by Python on each render. The page works offline and reflects the last successful build. Reload it after a rebuild. Bookmarks are local to the browser and use the asset key.

For a one-off variation, keep the change in the episode's `scene.py`. Use `dataclasses.replace` on a preset or pass builder options. Keep project art in `art/` and imported audio in `assets/`. Record the selected asset key, settings and any credits in the episode. For a reusable addition, follow the steps below.

## Where to place source

All paths are relative to the skill directory. Choose a unique, stable, lowercase Python identifier such as `shuttle_driver`. Keys are shared across all categories. Check the inventory before naming an asset.

| Kind | Source | How the catalog finds it |
| --- | --- | --- |
| Human preset | [engine/characters/presets.py](../engine/characters/presets.py) | A public module-level CharacterSpec instance |
| Companion animal | [engine/props/creatures.py](../engine/props/creatures.py) | Export from `engine.props`, then register it under Characters in [library.py](../library.py) as `dog` is |
| Animal or separate rig | [engine/characters/](../engine/characters/) | Export a function beginning with `(m, t, o)` from the package |
| Prop | [engine/props/](../engine/props/) | Export a static or animated builder |
| Vehicle or complete assembly | [engine/vehicles/](../engine/vehicles/) | Export a builder and include its name in `__all__` |
| Set or scenery | [engine/environments/](../engine/environments/) | Export a builder, then supply preview options if needed |
| Story set | [engine/environments/story.py](../engine/environments/story.py) | Build it from [the kit](../engine/environments/kit.py), return anchors including `stage`, export it from the package |
| Lighting | [engine/lighting/__init__.py](../engine/lighting/__init__.py) | Add a unique entry in `SUNS` following the existing tuple format, and optionally a graded `Look` in `LOOKS` |
| Camera helper | [engine/camera/shots.py](../engine/camera/shots.py) | Export it from `engine.camera`, add a row to `SHOT_CARDS` in [library.py](../library.py). A new story.json name also goes in `SHOT_HELPERS` and `SHOTS` in [vidgen.py](../vidgen.py) |
| Acting helper | [engine/animation/acting.py](../engine/animation/acting.py) | Export it from `engine.animation`, add a row to `ACTING_CARDS` in [library.py](../library.py) |
| Expression | [engine/characters/faces.py](../engine/characters/faces.py) | Add to `FACES`. The card appears on its own. Add the name to `EXPRESSIONS` in [vidgen.py](../vidgen.py) |
| Effect | [engine/effects/__init__.py](../engine/effects/__init__.py) | Add an explicit recipe and demonstration in [library.py](../library.py) |

## Human example

The key `driver` already exists. To add a second driver, put a new definition in [presets.py](../engine/characters/presets.py) under its own key. The following examples illustrate additions and are not bundled presets.

```python
shuttle_driver = CharacterSpec(
    "Shuttle Driver", style="swept", skin="#b87952",
    body="#315e91", clothes="#ffcf63", hair="#322038",
    expression="smile",
)
```

Use `plain`, `knit`, `curl` or `swept` for customizable styling, with the optional `build`, `wardrobe`, `hairstyle` and face detail fields described in [character construction](custom-characters.md). Older winter costumes have fixed shader details. For a new silhouette, append to `_STYLES` without reordering existing values, implement the geometry in [the rig](../engine/characters/__init__.py) and review the numeric style branches in [costume.glsl](../engine/renderer/shaders/costume.glsl). A new style label alone cannot change the model. Check the front, profile and back under consistent lighting. See [character continuity](custom-characters.md).

In the episode, pass the same spec to `pose` or `walk` and to `Scene.cast`. Give each actor a unique name and contact ID. With the new preset, `python3 run.py assets shuttle_driver` prints the import and pose call. Standalone animal rigs draw directly and stay outside the human cast.

## Prop example

Create `engine/props/parcel.py`. Use a bottom-center origin, +Y up, +Z forward and radians. Apply the same transform to every part, including attachment points. Give every optional parameter a default and describe the asset in the first line of its docstring. Start that line with a subcategory and ` · `, such as `Carry · `, to group the card. For compound models use `engine.asset_geometry.Frame`, which applies origin, yaw and scale to every part and returns anchors with `anchors(...)`. Return a `grip` anchor from anything a hand should hold, so `engine.props.hold` can place it. The renderer outlines painted parts in ink to match the cast, so model details as real geometry at least 0.028 thick when they should carry a contour, and thinner when they should read as a flat mark.

```python
from ..asset_geometry import paint
from ..core import V, rot


def parcel(m, o, *, color="#a65d32", yaw=0):
    """Cardboard parcel with a cream tape band."""
    axes = rot(yaw)
    center = o + axes @ V(0, .2, 0)
    m.box(center, (.65, .4, .46), *paint(color), axes)
    m.box(center, (.08, .405, .465), *paint("#ffe3ac"), axes)
    return {"top": o + axes @ V(0, .4025, 0)}
```

Add `from .parcel import parcel as parcel` to [engine/props/__init__.py](../engine/props/__init__.py). If a package defines `__all__`, add the name there too. Keep helper names private with a leading underscore. A file alone does not expose a builder. Discovery reads public functions defined within each package and exported under their original names.

## Vehicles and moving assets

Use `def van(m, o, *, color=..., yaw=0)` for a parked model, or `def van(m, t, o, *, color=..., yaw=0)` for a model with animated parts. Put the implementation in `engine/vehicles/van.py`, import it in [engine/vehicles/__init__.py](../engine/vehicles/__init__.py) and append `"van"` to the existing `__all__` list. Keep prior exports.

The generated snippet puts static assets in `world(m)` and time-dependent assets in `animate(m, t)`. Recompute poses from absolute time so seeking and shutter samples agree. Return useful world-space anchors such as the seat, handle or cargo shelf. Account for yaw and scale. For a moving vehicle draw the driver and held objects using those same anchors. See [the sleigh](../engine/vehicles/sleigh.py) and [its use](santa.md). Assemblies that introduce a human actor also need a cast import and a cast note in the recipe.

## Custom previews

Most builders need no dashboard edit. For a required argument, a preferred angle, an alternate title or a variant, import the public function in [library.py](../library.py) and call `model(...)` inside `catalog()` before the automatic builder loop. For example, after adding the parcel, import `parcel` from `engine.props` and add

```python
model("Parcel", "Props", parcel, "Taped cardboard box.",
      kwargs={"color": "#a65d32"}, angle=-.7, elevation=.4)
```

Keep the base entry keyed by the function name. Give any second variant a different `key=`. For an unusual signature or custom effect, use `add(...)` with a matching snippet and draw function. For a manually registered exported builder also call `registered.add(fn)` before discovery, as for terrain. For particles export the builder from `engine.effects` and set its title, example arguments and square camera in `PARTICLES`. The library calls the same builder for the snippet and transparent animation. Keys are shared with audio: when a builder name is already an audio key, as `rain` is, give the card another key in `PARTICLE_KEYS`. Use [the template](../templates/library.html.in) for layout or filter changes. Preserve its single catalog placeholder.

## Verify and hand off

1. Run `python3 run.py assets KEY --json` and verify the category, name, import, arguments and cast. Test new behavior in `tests/`, including contact, rotation, recoloring or repeatability where relevant. `python3 run.py test` runs the offline suites and executes trusted catalog snippets.
2. In the source repository run `python3 ../build.py` from the skill folder. It runs the tests, renders previews, writes `Asset Library.html` and packages `../VidGen.zip`. An installed skill can run `python3 run.py library` to run tests and replace only the dashboard. No background process watches edits.
3. Open the refreshed dashboard. Search for the new name, check the correct category and inspect the angled, front, side and back views. Effects, lights and expressions have a single demonstration. Moving shots show a start and an end frame. For motion, check multiple times in a test scene. A still cannot establish movement or contact quality.
4. If a build fails, fix the reported key, signature, geometry, framing or context error and rerun. The previous successful dashboard and ZIP may still exist. Confirm the new entry before reporting success. For packaging changes check the ZIP in a fresh directory and run its tests.
5. Return the stable key, recipe, dashboard path, checks and remaining limitations. Keep projects, caches, credentials, generated media and virtual environments outside shared source. Preserve fonts, licenses and notices. If a new asset needs a new file type, review the repository packaging rules before distribution.

