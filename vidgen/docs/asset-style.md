# Asset look: make new assets match the cast

Read this before adding or reshaping a prop, vehicle or set. [The asset guide](asset-library.md) covers where source goes and how the catalog finds it. This page covers what the asset must look like.

The cast sets the standard: a dark ink contour, a warm rim on the side away from the light, rounded forms, and material detail in the shader. An asset that is a few flat-colored boxes will look out of place next to them.

## What the renderer gives you for free

Do not rebuild these by hand.

| Effect | Applies to | Source |
| --- | --- | --- |
| Ink contour | Every part with finish `paint`, `wood`, `fabric`, `metal` or `gloss` | Hull pass in [the renderer](../engine/renderer/__init__.py) and [model.vert.glsl](../engine/renderer/shaders/model.vert.glsl) |
| Warm back-rim | The same finishes, on curved surfaces only | [model.frag.glsl](../engine/renderer/shaders/model.frag.glsl) |
| Soft shadows, cool fill, sky bounce | All painted parts | Same shader |
| Smooth spheres | `Mesh.ball` and `Frame.ball` on props | [core.py](../engine/core.py) |

The contour keeps a steady width on screen, so a pen and a bus get the same line weight.

## Choose the asset type

| You are making | Type | Builder shape |
| --- | --- | --- |
| Something a character holds, sits on or stands beside | Prop | `def name(m, o, *, yaw=0, scale=1, color=...)`, return a `grip` anchor if it is held |
| A prop with moving parts | Animated prop | `def name(m, t, o, *, ...)`, pose from absolute time |
| Something a character rides or that travels | Vehicle | Same two shapes, return `seat` and other contact anchors |
| A place for a scene | Story set | Build from [the kit](../engine/environments/kit.py), return anchors including `stage` |
| Distant scenery | Backdrop | Kit `ridge`, `rolling`, `building` |
| A person | Character preset | A `CharacterSpec`, see [character construction](custom-characters.md) |
| Smoke, sparks, rain | Effect | Particle builder in `engine.effects` |

Reuse before you add. Run `python3 run.py assets --json` and check that no existing key already covers it, possibly with a different `color`.

## Choose the finish

Every `Frame` shape method takes `finish=`. Pick by material, not by color.

| Finish | Use for | Reads as |
| --- | --- | --- |
| `paint` | Default. Plastic, painted metal, card, rubber | Matte with faint grain |
| `wood` | Furniture, planks, handles, crates | Growth rings along the part |
| `fabric` | Cushions, clothes, curtains, bags | Fine weave, almost no shine |
| `metal` | Legs, frames, tools, trim | Brighter on top, strong highlight |
| `gloss` | Ceramic, lacquer, car paint, phone shells | Tight highlight plus sky reflection |
| `glass` | Windows, lenses, jars | Stippled see-through shell |
| `glow` | Screens, lamps, lit signs, LEDs | Unlit, holds its color in any light |

Sets built with the kit also have `leaf`, `ground`, `water` and `lit`. These four carry no ink contour, by design.

A single asset should use two or three finishes. All-`paint` is the most common reason an asset looks basic.

## Shape rules

1. **Round the edges.** Use `rbox` with a `radius`, `drum`, `capsule`, `turned` and `ball`. A plain `box` at least 0.045 across is rounded for you. Hard corners get a broken contour and no rim.
2. **Smooth short profiles.** A lathe profile with fewer than ten points shows facets. Wrap it: `f.turned(base, *soften(radii, heights), color)` with `soften` from `engine.core`. Use `crisp=True` or `cone` when a hard shoulder is intended.
3. **Thickness decides the outline.** Rods under 0.014 radius and plates under 0.028 thick get no contour. Use that on purpose:
   - Printed marks, digits, tick lines, spokes, wires: keep them thin so they read as flat marks.
   - Buttons, handles, trim, knobs: make them 0.03 or thicker so they carry a line.
4. **Build from at least three scales of form.** One main mass, two or three secondary parts, then small details such as a seam, a foot, a screw or a label. The cast has all three, and an asset with only the main mass reads as a placeholder.
5. **Keep a bottom-center origin**, +Y up, +Z forward, radians. Draw every part through one `Frame` so `yaw` and `scale` reach all of it, including anchors.

## Color rules

1. Give the main body a `color` parameter with a default. Fix the accent colors.
2. Use two or three hues per asset: one body color, one dark neutral, one bright accent.
3. Reuse the shared constants so assets sit together:

   | Name | Value | Use |
   | --- | --- | --- |
   | `INK` | `#203249` | Dark trim, tyres, frames, screen bezels |
   | `PAPER` | `#fff3d8` | Labels, pages, light panels |
   | `GOLD` | `#ffb632` | Accents, handles, highlights |
   | `AQUA` | `#39c5c5` | Screen content, cool accents |
   | `RED` | `#e65342` | Warnings, buttons, warm accents |
   | `STEEL` | `#90aaba` | Bare metal, device shells |

   They live in [props/explainer.py](../engine/props/explainer.py). Natural colors such as `LEAF` and `BARK` are in [props/everyday.py](../engine/props/everyday.py).
4. Avoid pure black, pure white and fully saturated primaries. The shader tints shadows blue-violet and lit sides warm, and extreme colors clip.
5. Do not paint shading, outlines or highlights into the model with darker or lighter parts. The shader already does it, and baked shading goes wrong when the light changes.

## Example at the expected level

```python
from ..asset_geometry import Frame
from ..core import soften
from .explainer import GOLD, INK, PAPER


def thermos(m, o, *, yaw=0, scale=1, color="#2f8f83"):
    """Carry · Steel flask with a screw cup and a carry loop."""
    f = Frame(m, o, yaw, scale)
    f.turned((0, 0, 0), *soften([0.001, 0.07, 0.075, 0.075, 0.06, 0.001],
                                [0, 0, 0.02, 0.3, 0.34, 0.34]), color, finish="gloss")
    f.drum((0, 0.375, 0), 0.058, 0.07, "#90aaba", axis=(0, 1, 0), finish="metal")
    f.torus((0, 0.33, 0), 0.062, 0.006, INK, axis=(0, 1, 0))      # thin seam, no contour
    f.rbox((0, 0.16, 0.074), (0.07, 0.09, 0.006), PAPER, radius=0.003)  # thin label
    f.tube([(0.07, 0.3, 0), (0.12, 0.2, 0), (0.07, 0.1, 0)], 0.016, GOLD)  # thick loop, outlined
    return f.anchors(grip=(0, 0.18, 0), top=(0, 0.41, 0))
```

It has a rounded main mass, three finishes, three hues, thin flat marks, one thick outlined detail and a `grip` anchor.

## Check before handoff

1. `python3 run.py assets KEY --json` shows the right group, name and snippet.
2. `python3 ../build.py` from the skill folder passes. A framing error names the key and the angle.
3. In **Asset Library.html**, open the new card next to a character card and compare all four views:
   - The contour is continuous around the silhouette.
   - No face is one flat untextured color larger than a quarter of the card.
   - No facets show on round parts.
   - Small marks are clean, with no doubled or smeared lines. If they smear, make them thinner than 0.028.
4. Render it once inside a set with a character under `noon` and under `night` or `interior_warm`. Colors should hold in both.

## Changing the look itself

The contour width, rim strength and finishes live in the three shader files linked above and in `THIN` and `PAINTED` in [core.py](../engine/core.py). A change there alters every asset, so rebuild the library and review several groups, not only the asset you were working on. The cast's own contour comes from a separate hull built in `Mesh.add` and is not affected by the prop pass.
