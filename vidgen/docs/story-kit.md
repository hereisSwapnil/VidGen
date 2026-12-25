# Story kit: sets, props, companions, vehicles and effects

The index of everything added for story films: where people live, what they hold, what they ride and what the air does. Signatures are in the [scene API](../engine/SCENE_API.md). Staging, pairing and scale are in the [direction guide](direction.md). Each key has a rendered card and a snippet: `python3 run.py assets KEY`, or search Asset Library.html for `Story`, `Carry`, `Home`, `Road` and the other subcategory words below.

All builders take a world origin, `yaw` in radians, a positive uniform `scale` and a main `color`, and return world-space anchors. Static builders go in `world(m)`. Builders that take `t` go in `animate(m, t)`.

## People

Ten presets in `engine.characters.presets` with human builds: `young_woman`, `young_man`, `businesswoman`, `mother`, `father`, `teen_girl`, `girl`, `boy`, `grandmother`, `grandfather`. Change a copy with `dataclasses.replace`, or design a new `CharacterSpec` with the [cast guide](custom-characters.md). `girl` and `boy` carry `height=0.72`, `teen_girl` 0.9, the grandparents 0.92 and 0.95, so pass no extra scale.

The explainer and topic roles (scientist, doctor, pilot, shopper and the rest) are in the [core kit](explainer.md) and the [topic packs](topic-packs.md).

## Sets

From `engine.environments`. Every set returns `stage`, the clear floor for the cast. Interiors are open toward +Z with no ceiling.

| Key | What it is | Anchors |
| --- | --- | --- |
| `living_room` | Lounge with sofa, armchair, rug, shelves and a garden window | `sofa`, `armchair`, `table`, `lamp`, `door`, `stage` |
| `kitchen` | Counters, stove, fridge, sink window and a breakfast island | `island`, `counter`, `stove`, `stools`, `door`, `stage` |
| `cafe` | Service counter, menu board, window seats and round tables | `counter`, `barista`, `tables`, `seats`, `door`, `stage` |
| `park` | Winding path, benches, lamps, flower beds, a pond and tree lines | `stage`, `bench`, `bench_far`, `lamp`, `pond` |
| `meadow` | Wildflowers, one great tree, rolling hills and far ridges | `stage`, `tree`, `shade` |
| `forest_path` | Trail through tall woods with ferns, boulders and a fallen log | `stage`, `log`, `trail` |
| `main_street` | Shopfronts, sidewalk, crossing, lamps and far towers | `stage`, `road`, `bench`, `doors`, `lamps` |
| `rooftop` | Terrace above the city with parapet, stair hut, string lights and skyline | `stage`, `sofa`, `door`, `edge`, `bulbs` |
| `outer_space` | Cratered moon surface under a ringed planet | `stage`, `flag`, `planet` |
| `campsite` | Clearing with a tent, log seats and a campfire by a lake | `fire`, `seats`, `tent`, `stage`, `lake` |
| `ground_plane` | Wide ground under a smaller set. `kind` is `ground`, `leaf`, `water`, `paint` or `gloss` | `center` |
| `hills_backdrop`, `skyline_backdrop`, `treeline_backdrop` | Far background layers. The origin is the front edge | `center` |

`night=True` on `living_room`, `kitchen`, `cafe` and `main_street` switches lamps and windows to night. Pair it with a night light. Options and array-valued anchors are in the [API table](../engine/SCENE_API.md#story-sets). The parts in `engine.environments.kit` build a custom set at the same scale.

## Lights

Ten graded looks beside the original five: `golden_hour`, `sunset`, `overcast`, `stormy`, `moonlit`, `neon`, `interior_warm`, `interior_cool`, `candlelight`, `space`. Set `light=` on a shot or on `coverage`. Which goes with which set is in the [pairing table](direction.md#pairing-sets-lights-and-effects).

## Props

From `engine.props`. Heights are in units at scale 1. A standing adult is about 3.3. A `grip` anchor means a hand can take it with `engine.props.hold(m, builder, hand)`.

**Carry**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `mug` | 0.4 | `drink='#6b3f2a'` | `grip`, `top`, `rim` |
| `water_bottle` | 0.9 |  | `grip`, `top` |
| `backpack` | 1.2 | `trim='#ffb938'` | `grip`, `back`, `top` |
| `duffel_bag` | 0.9 | `open=0.0` (zip, 0 to 1) | `grip`, `top`, `opening`, `left`, `right` |
| `ball` | 0.7 | `patch='#172b44'`, `radius=0.34` | `grip`, `top` |
| `door_key` | 0.1 |  | `grip`, `tip` |
| `envelope` | 0.4 | `seal='#e45647'`, `upright=True` | `grip`, `center` |
| `umbrella` | 2.6 | `open=True` | `grip`, `top` |
| `balloon` | 3.0 | `string=1.9`, `sway=0.0` | `grip`, `center`, `top` |
| `photo_camera` | 0.5 | `flash=False` | `grip`, `lens`, `top` |
| `guitar` | 2.3 |  | `grip`, `body`, `top` |
| `trophy` | 1.0 |  | `grip`, `top`, `cup` |

**Money**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `coin` | 0.4 | `upright=True` | `grip`, `top` |
| `cash_stack` | 0.1 | `notes=6` | `grip`, `top` |
| `banknotes` | 0.3 | `count=3`, `fan=0.3` | `grip`, `top`, `center` |
| `piggy_bank` | 1.0 |  | `slot`, `grip`, `top` |

**Tools**

Hand tools lie flat along X at the origin. Take one with `hold` to put it in a hand.

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `toolbox` | 0.7 | `open=0.0` (lid, 0 to 1), `tools=True` | `grip`, `tray`, `front`, `top` |
| `wrench` | 0.1 |  | `grip`, `jaw`, `top` |
| `screwdriver` | 0.1 |  | `grip`, `tip`, `top` |
| `hammer` | 0.15 |  | `grip`, `head`, `claw`, `top` |
| `crowbar` | 0.1 |  | `grip`, `tip`, `heel`, `top` |
| `lock_pick` | 0.1 |  | `grip`, `tip`, `top` |
| `flashlight` | 0.2 | `lit=True` | `grip`, `lens`, `aim`, `top` |

**Wear and devices**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `boots` | 0.6 | `pair=True` | `grip`, `left`, `right`, `top` |
| `dropped_phone` | 0.05 | `lit=True`, `face_down=False` | `grip`, `screen`, `top` |

For an upright phone in a hand use `smartphone` from the [explainer kit](explainer.md).

**Home**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `table_lamp` | 1.3 | `lit=True` | `bulb`, `top`, `switch` |
| `bed` | 2.6 | `made=True` | `pillow`, `top`, `side`, `foot` |
| `door` | 4.6 | `open=0.0`, `frame='#eef5f6'`, `number=''` (digits on a plaque), `key=None` (key in the lock, turned by radians) | `handle`, `back_handle`, `threshold`, `front`, `back`, `top`, `lock`, `number` |
| `house_window` | 2.9 | `curtains='#e9604a'`, `night=False` | `center`, `sill`, `top` |
| `bookshelf` | 3.9 | `shelves=4` | `levels`, `top` |
| `potted_plant` | 1.5 | `pot='#c9683f'` | `top`, `grip` |
| `picture_frame` | 0.9 | `landscape=True` | `center`, `grip`, `top` |

**Outdoors**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `tree` | 6.3 | `height=6.0`, `fruit=None` | `top`, `shade`, `trunk` |
| `bush` | 1.2 | `flowers=None` | `top` |
| `flower` | 1.1 | `center='#ffb938'` | `grip`, `top` |
| `park_bench` | 2.0 |  | `seat`, `left`, `right`, `back` |
| `street_light` | 7.1 | `lit=True` | `lamp`, `pool`, `top` |
| `sign_post` | 3.8 | `boards=2` | `boards`, `top` |
| `traffic_light` | 5.1 | `state='green'` | `red`, `amber`, `green`, `top` |
| `picket_fence` | 1.5 | `length=4.0` | `left`, `right`, `top` |
| `campfire` (animated) | 1.2 | `lit=True` | `flame`, `seat`, `top` |

**Food**

| Key | Height | Options | Anchors |
| --- | --- | --- | --- |
| `apple` | 0.4 |  | `grip`, `top` |
| `burger` | 0.6 |  | `grip`, `top` |
| `pizza_slice` | 0.1 |  | `grip`, `tip`, `top` |
| `birthday_cake` (animated) | 1.2 | `candles=5`, `lit=True` | `flames`, `top`, `grip` |
| `ice_cream` | 1.1 | `scoops=2` | `grip`, `top` |

`campfire` and `birthday_cake` flicker on absolute time. `table_lamp`, `street_light` and `campfire` take `lit=False`. `door` takes `open` in radians and returns `handle`, `front` and `back` standing points. `park_bench` returns `seat`, `left` and `right` places. `bed` returns `pillow` and `side`. Desks, chairs, devices and signs are in the [core kit](explainer.md).

## Companions

From `engine.props`, listed under Characters in the library. They draw directly and stay out of `Scene.cast`.

| Key | Poses and options | Anchors |
| --- | --- | --- |
| `dog` | `pose` of `stand`, `walk`, `run`, `sit`. `happy=True` wags. `collar` color, `look` turns the head | `head`, `mouth`, `back`, `collar`, `tail`, `axes` |
| `cat` | `pose` of `stand`, `walk`, `run`, `sit`. `eyes`, `stripes=True`, `look` | `head`, `mouth`, `back`, `tail`, `axes` |
| `songbird` | Hops and chirps, or flaps with `flying=True`. `belly` color, `look` | `head`, `beak`, `back`, `axes` |

They animate in place. Move the origin to travel, at about `cadence` steps a second, and give a walking pet the same heading as its owner. Put a held object at `mouth`.

## Vehicles

From `engine.vehicles`.

| Key | What it is | Anchors |
| --- | --- | --- |
| `car` | Compact car. `roof=False` opens the cabin, `sign="#ffcf3a"` adds a taxi roof light in that color | `driver`, `passenger`, `rear_seat`, `wheel`, `door`, `roof`, `hood`, `trunk` |
| `city_bus` | Single-deck bus with doors on +X | `door`, `driver`, `roof`, `stop` |
| `auto_rickshaw` | Three-wheeler with an open cabin | `driver`, `passenger`, `step`, `roof`, `grips` |
| `scooter` | Step-through scooter | `seat`, `pillion`, `feet`, `left_grip`, `right_grip`, `grips` |
| `bicycle` | City bicycle. `basket=True` | `seat`, `left_grip`, `right_grip`, `basket`, `grips`, `pedals` |
| `sailboat` (animated) | Small sloop that rocks on time | `helm`, `deck`, `bow`, `mast` |
| `rowboat` | Two benches and oars | `seat`, `bench`, `bow`, `grips` |
| `rocket` (animated) | Story rocket. `thrust` 0 to 1 lights the exhaust | `nose`, `window`, `nozzle`, `hatch` |
| `hot_air_balloon` (animated) | Striped balloon with a basket | `basket`, `rim`, `top` |

All face +Z. `spin` on the road vehicles turns the wheels: pass distance travelled divided by wheel radius. `lights=True` switches headlamps on. To seat a rider, pose them at the seat anchor with `sit` and send both hands to the grip anchors with `pose(..., hands=[left_grip, right_grip])`. A vehicle moving with a rider uses the same origin and yaw for both, every frame.

## Effects

From `engine.effects`, all in `animate(m, t)`. Library cards loop as transparent previews.

| Key | Subcategory | Use |
| --- | --- | --- |
| `rain` (card `rain_effect`) | Weather | Slanted streaks and splashes. `follow_camera=True` for a moving shot |
| `fog_bank` | Atmosphere | Low mist. Layer two for a thick morning |
| `dust_motes` | Atmosphere | Glowing dust in a sunbeam or an old room |
| `light_rays` | Light | Shafts through a window, canopy or cloud break |
| `emergency_lights` | Light | Alternating blue and red flash from a patrol car or ambulance. Place it off screen or down a stairwell for an arrival |
| `fire` | Atmosphere | Flames, embers and smoke. Place at a campfire's `flame` or the campsite's `fire` |
| `fireflies` | Nature | Blinking lights over grass at dusk |
| `falling_leaves` | Nature | Leaves or, recolored, petals |
| `sparkles` | Magic | Stars spiralling up around a gift or a transformation |
| `hearts` | Emotion | Hearts rising above a head or between two actors |
| `confetti` | Celebration | Falling paper, or a cannon pop with `burst` |
| `speed_lines` | Motion | Streaks along local +Z for a run or a chase |
| `impact_burst` | Impact | Ring, sparks, flash and dust. Pass seconds since contact |

The library key for rain is `rain_effect` because `rain` is the ambience bed. The function is `engine.effects.rain`. Put an effect on the frame of its cause: `impact_burst(m, t - hit, point)` where `hit` is the contact time from the clock.

## Sound that matches

Ambience and score keys for `sound.json`, and cue names for `Scene.cues`, from the [audio guide](audio.md).

| Scene | Ambience | Cues |
| --- | --- | --- |
| Rain on a street | `rain`, `rainstorm`, `city_ambience` | `thunder`, `footstep_concrete`, `water_splash` |
| Room in the rain | `rain_window` | `door_open`, `door_close`, `footstep_wood`, `clock_ticking` |
| Park, meadow, woods | `pine_air`, `mountain_wind` | `insect_buzz`, `footstep_carpet` for grass |
| Cafe, street crowd | `crowd_murmur`, `city_ambience` | `glass_clink`, `phone_ring`, `notification` |
| Camp | `pine_air` | `fire_crackle` |
| Space | `space_ambience` | `servo_movement`, `motor_start` |
| Any reveal or scare | | `reveal_sting`, `suspense_hit`, `small_gasp`, `whoosh_transition` |

Scores for story films: `mystery`, `suspense_build`, `discovery_reveal`, `emotional_reflection`, `light_comedy`, `adventure`.
