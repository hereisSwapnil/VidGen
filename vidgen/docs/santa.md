# Santa, reindeer, presents and sleigh

Use these built-in 3D assets in any VidGen episode. The [example scene](../examples/santa/scene.py) contains a complete `build(clock)` with a grounded close-up and a flying tracking shot. It works with your own story and voice timing.

## Complete team

Import these names in your episode and call the assembly once per sample inside `animate`.

```python
from engine.characters.presets import santa
from engine.core import V
from engine.vehicles import santa_sleigh

def animate(m, t):
    santa_sleigh(m, t, V(0, 0, 0))
```

Use `cast=(santa,)` when returning your Scene. This call includes a seated Santa holding the reins, two harnessed reindeer, a sleigh with curled runners, a sack and three wrapped gifts. The origin is on the ground beneath the sleigh. Forward is +Z. All yaw angles are in radians.

| Option | Effect |
| --- | --- |
| `count=1` through `9` | Adds paired rows, with a single leader for odd totals. Each extra row adds about 3 units in front. |
| `color="#143896", trim="#ffcb64"` | Sets the sleigh and collar color, then the rail, runner and accent color. |
| `coat="#87502d", nose="#d42231"` | Sets fur and nose colors for the entire team. |
| `wrapping=("#197763", "#db363b", "#2f70bc")` | Sets the three box colors. Use `loaded=False` for a clear shelf. |
| `turn=-.4, expression="smile"` | Turns Santa's head and selects an existing facial expression. |
| `id="north"` | Gives the driver and each animal distinct contact IDs. Use a different ID for each team. |

For flight, supply the path yourself. For example, inside the flight shot use this call with `u` in seconds since the cut.

```python
santa_sleigh(m, t, V(0, 4, 2*u), flying=True, count=4, yaw=0)
```

Flight cycles the legs and releases ground contacts. Keep the origin fixed while parked. Include a grounded section in the proof shot so the existing feet check sees a held plant. Frame Santa's cheeks above the caption band for the rim check. An entirely airborne proof with a human cast has no held plant. The example uses `ready` as its proof shot.

## Recolor or animate Santa separately

```python
from dataclasses import replace
from engine.characters import pose
from engine.characters.presets import santa
from engine.core import V

driver = replace(santa, body="#174c90", hat="#174c90", clothes="#fff6df")

def animate(m, t):
    pose(m, t, driver, V(0, 0, 0), expression="smile", turn=.25)
```

Use `cast=(driver,)` for that version. The same spec works with `walk` or as `driver=driver` in the complete team. Set `hair` for beard and brow color, `skin` for the face and `cheek` for blush and nose. When Santa is standing beside the vehicle, call `sleigh` for the vehicle alone.

## Separate assets

```python
from engine.characters import reindeer
from engine.core import V
from engine.props import gift, gift_sack
from engine.vehicles import sleigh

def world(m):
    anchors = sleigh(m, V(0, 0, 0), loaded=False, color="#164567")
    gift(m, anchors["cargo"], color="#167f63", ribbon="#ffd065")
    gift_sack(m, V(-2, 0, 0), color="#992737", cord="#ffe082")
    gift(m, V(-2, 0, 1), size=(.7, .5, .6), yaw=.2)

def animate(m, t):
    reindeer(m, t, V(2, 0, 0), scale=.9, coat="#824727",
             collar="#197960", antlers="#462331", id="fern")
```

Only human CharacterSpec instances go in Scene.cast. The reindeer is a separate animal rig. Give each animal a unique ID. Use `harness=False` for a wild deer, or `flying=True, phase=.7` to offset its airborne stride. The return value contains two world-space collar points in local −X, +X order.

Gift sizes are width, box height and depth. Allow extra space for the bow. Both props use bottom-center origins and accept `yaw`. Both sleigh builders return `seat`, `cargo` and `guides` in world coordinates. Draw moving props in `animate` with the same origin and yaw as their support. Use the static `world` function only for items that stay put.
