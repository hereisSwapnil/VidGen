"""Build the offline visual library with the same geometry and shaders as an episode."""

import base64
import inspect
import io
import json
import tempfile
from math import atan, degrees
from pathlib import Path

import cv2
import numpy as np
from engine import characters, effects, props, vehicles
from engine import environments as env
from engine.audio.assets import BEDS, EFFECTS
from engine.audio.assets import preview as sound_preview
from engine.camera import Shot, project
from engine.camera import shots as shot_grammar
from engine.characters import CharacterSpec, pose, presets, reindeer
from engine.core import Mesh, V, rot, unit, up
from engine.effects import Air, slab
from engine.lighting import SUNS
from engine.props import gift, gift_sack
from engine.renderer import Renderer
from engine.scene import Scene
from engine.vehicles import santa_sleigh, sleigh
from PIL import Image
from scipy.io import wavfile
from voices import CAST, VOICES, sample_path

ROOT = Path(__file__).resolve().parent
O = V(0, 0, 0)
LIBRARY = ROOT / "Asset Library.html"


def builders():
    """Discover public builders exported by the four trusted engine packages."""
    for module, category in (
        (characters, "Characters"),
        (props, "Props"),
        (vehicles, "Vehicles"),
        (env, "Environments"),
    ):
        for name in getattr(module, "__all__", vars(module)):
            fn = getattr(module, name)
            if name.startswith("_") or not inspect.isfunction(fn):
                continue
            if not (
                fn.__module__ == module.__name__
                or fn.__module__.startswith(module.__name__ + ".")
            ):
                continue
            if module is characters and list(inspect.signature(fn).parameters)[:3] != [
                "m",
                "t",
                "o",
            ]:
                continue  # Exclude pose, costume, and other rig helpers.
            if name != fn.__name__:
                raise ValueError(
                    f"Export {fn.__name__} under its original name instead of {name}"
                )
            yield fn, category


def audio_entries():
    for key, p in VOICES.items():
        roles = ", ".join(p.get("characters", []))
        yield {
            "key": key,
            "name": p["name"],
            "group": "Voices",
            "model": p["model"],
            "speaker": p["speaker"],
            "characters": p.get("characters", []),
            "speed": p["speed"],
            "note": f"{p['note']} · {p['model']} / {p['speaker']} · {p['speed']}×. "
            + (f"Default for {roles}. " if roles else "")
            + f"“{p['sample']}”",
            "code": json.dumps(
                {
                    "id": "line_one",
                    "voice": key,
                    "speed": p["speed"],
                    "text": p["sample"],
                }
            ),
        }
    for cue, (name, note, _) in EFFECTS.items():
        yield {
            "key": "sfx_" + cue,
            "name": name,
            "group": "Sound effects",
            "note": note + ". Add to Scene.cues in seconds.",
            "code": f'(0.5, "{cue}")',
        }
    for key, (name, stem, note) in BEDS.items():
        event = {"stem": stem, "asset": key, "at": 0, "db": 0}
        if stem == "score":
            event["replace"] = True
        yield {
            "key": key,
            "name": name,
            "group": "Music" if stem == "score" else "Ambience",
            "note": note + ". Add to sound.json.",
            "code": json.dumps(event),
        }


def combined(visuals):
    entries = visuals + list(audio_entries())
    if len({a["key"] for a in entries}) != len(entries):
        raise ValueError("Duplicate audio or visual asset key")
    for item in entries:
        if " · " in item["note"]:
            item["subcategory"] = item["note"].split(" · ", 1)[0]
        if item["group"] == "Characters" and item["key"] in CAST:
            item["voice"] = CAST[item["key"]]
    return entries


def audio_preview(key):
    if key in VOICES:
        rate, pcm = wavfile.read(sample_path(VOICES[key]))
        mono = pcm.astype(float)
    else:
        rate = 24000
        mono = sound_preview(key).mean(axis=1)[::2]
    peak = np.max(np.abs(mono))
    if not np.isfinite(peak) or peak <= 0:
        raise ValueError(f"Bad preview for {key}")
    mono = mono / peak
    wave = [
        round(float(np.max(np.abs(part))) * 100) for part in np.array_split(mono, 48)
    ]
    buf = io.BytesIO()
    wavfile.write(buf, rate, (mono * 24000).astype("<i2"))
    return {
        "audio": "data:audio/wav;base64," + base64.b64encode(buf.getvalue()).decode(),
        "wave": wave,
        "duration": round(len(mono) / rate, 1),
        "views": [],
    }


def inventory(key=None):
    fields = ("key", "name", "group", "note", "code")
    entries = combined([{k: item[k] for k in fields} for item in catalog()])
    entries = [a for a in entries if key is None or a["key"] == key]
    if not entries:
        raise ValueError(f"Unknown asset {key!r}. Run run.py assets to list keys.")
    return entries


def catalog():
    items = {}

    def add(
        key, name, group, draw, code, note, angle=-0.54, elevation=0.32, light="noon", stills=None
    ):
        if key in items:
            raise ValueError(f"Duplicate library key: {key}")
        items[key] = {
            # Full-frame previews: (label, shots, time in seconds, square crop).
            **({"stills": stills} if stills else {}),
            "key": key,
            "name": name,
            "group": group,
            "draw": draw,
            "code": code,
            "note": note,
            "angle": angle,
            "elevation": elevation,
            "light": light,
        }

    people = {
        k: v
        for k, v in vars(presets).items()
        if not k.startswith("_") and isinstance(v, CharacterSpec)
    }
    for style in presets._STYLES:
        if style not in {spec.style for spec in people.values()}:
            people[style] = CharacterSpec(style.title(), style)
    roles = {
        "Retail": {
            "supermarket_shopper",
            "store_manager",
            "cashier",
            "stock_worker",
            "delivery_worker",
        },
        "Digital": {"cybersecurity_engineer", "computer_user"},
        "Habits": {"future_self", "comfort_self", "inner_voice", "parent", "child"},
        "Story": set(STORY_CAST),
    }
    for key, spec in people.items():
        topic = next((topic for topic, keys in roles.items() if key in keys), None)
        prefix = f"{topic} · " if topic else ""
        size = ", scale=0.68" if key == "child" else ""
        name = {
            "fur": "Fur hat",
            "flat": "Flat cap",
            "brim": "Wide brim",
            "bowler": "Bowler hat",
            "plain": "Plain character",
            "scarf": "Scarf style",
        }.get(key, spec.name[:1].upper() + spec.name[1:])
        source = (
            f"from engine.characters.presets import {key}"
            if hasattr(presets, key)
            else f'from engine.characters import CharacterSpec\n{key} = CharacterSpec("{name}", "{spec.style}")'
        )
        add(
            key,
            name,
            "Characters",
            lambda m, t, s=spec, scale=0.68 if key == "child" else 1: pose(
                m, t, s, O, scale=scale
            ),
            f"{source}\nfrom engine.characters import pose\nfrom engine.core import V\n\ndef animate(m, t):\n"
            f"    pose(m, t, {key}, V(0, 0, 0){size})\n\n# Scene argument: cast=({key},)",
            f"{prefix}{spec.style.title()} style · {spec.expression.title()} expression. Use pose or walk to animate.",
            -0.34,
            0.13,
        )

    registered = set()

    def model(
        name, group, fn, note, *, kwargs=None, angle=-0.64, elevation=0.32, key=None
    ):
        kwargs = kwargs or {}
        registered.add(fn)
        signature = inspect.signature(fn)
        moving = list(signature.parameters)[:2] == ["m", "t"]
        try:
            signature.bind(*([None, 0, O] if moving else [None, O]), **kwargs)
        except TypeError as exc:
            raise ValueError(
                f"{fn.__name__}: {exc}. Supply preview kwargs in library.py catalog()."
            ) from exc
        module = fn.__module__.split(".")[1]
        code = f"from engine.{module} import {fn.__name__}\nfrom engine.core import V\n"
        if fn is santa_sleigh:
            code += "from engine.characters.presets import santa\n"
        code += "\ndef animate(m, t):\n" if moving else "\ndef world(m):\n"
        args = ["m", "t", "V(0, 0, 0)"] if moving else ["m", "V(0, 0, 0)"]
        args.extend(f"{k}={v!r}" for k, v in kwargs.items())
        if (
            "scale" in signature.parameters
            and "yaw" in signature.parameters
            and "scale" not in kwargs
        ):
            args.extend(["yaw=0", "scale=1"])
        code += f"    {fn.__name__}({', '.join(args)})"
        if fn is santa_sleigh:
            code += "\n\n# Scene argument: cast=(santa,)"

        def draw(m, t):
            fn(m, *([t, O] if moving else [O]), **kwargs)

        add(key or fn.__name__, name, group, draw, code, note, angle, elevation)

    model(
        "Reindeer",
        "Characters",
        reindeer,
        "Animated four-legged rig with optional harness and flight.",
        kwargs={"coat": "#af6037", "harness": True},
        angle=-0.92,
        elevation=0.18,
    )
    model(
        "Christmas sleigh",
        "Vehicles",
        sleigh,
        "Curled runners, bench and cargo shelf. Set loaded=True to add gifts.",
        kwargs={"color": "#b50930", "loaded": False},
        angle=-1.03,
        elevation=0.43,
    )
    model(
        "Santa’s team",
        "Vehicles",
        santa_sleigh,
        "Santa, sleigh, gifts and 1–9 reindeer. Set flying=True for flight.",
        kwargs={"count": 2},
        angle=-1.11,
        elevation=0.32,
    )
    model(
        "Wrapped gift",
        "Props",
        gift,
        "Change the box size, wrapping color and ribbon.",
        kwargs={"color": "#009889", "ribbon": "#ffcc3d"},
        elevation=0.49,
    )
    model(
        "Gift sack",
        "Props",
        gift_sack,
        "A gathered cloth sack with a tied cord.",
        kwargs={"color": "#086653", "cord": "#ffbf36"},
    )
    model(
        "Lantern",
        "Props",
        env.lantern,
        "A warm light in a snow-capped metal frame.",
        angle=-0.32,
    )
    model(
        "Brass bell",
        "Props",
        env.bell,
        "A cast bell with a clapper and mounting stem.",
        elevation=0.1,
    )
    model(
        "Wool bell",
        "Props",
        env.bell,
        "A wrapped variant with a ribbon.",
        kwargs={"wool": True},
        key="wool",
    )
    model(
        "Icicle",
        "Props",
        env.frost,
        "Hangs down from the supplied position.",
        kwargs={"length": 0.62},
    )
    model(
        "Alpine lodge",
        "Environments",
        env.house,
        "Snow-covered house with lit windows and a chimney.",
    )
    model(
        "Village shop",
        "Environments",
        env.house,
        "Shop variant with a striped awning and a sign.",
        kwargs={"shop": True},
        key="shop",
        angle=-0.42,
    )
    model(
        "Snowy pine",
        "Environments",
        env.pine,
        "Change height and phase for a varied forest.",
        kwargs={"h": 5},
    )
    model(
        "Snowbank",
        "Environments",
        env.bank,
        "Set the three radii to shape a snow drift.",
        kwargs={"size": (2, 0.9, 1.2)},
    )
    model(
        "Clock tower",
        "Environments",
        env.tower,
        "Includes a spiral staircase, lanterns and a bell. Origin at the deck.",
    )
    model(
        "Timber bridge",
        "Environments",
        env.bridge,
        "Snowy viaduct on tall trestles. Origin at the walkway.",
        angle=-0.38,
    )
    for fn, angle in ((props.dog, -0.95), (props.cat, -0.95), (props.songbird, -0.8)):
        # Companions are built in engine.props and cast beside the people.
        model(
            fn.__name__.title(),
            "Characters",
            fn,
            inspect.getdoc(fn).splitlines()[0],
            angle=angle,
            elevation=0.16,
        )
    for fn, angle in ((vehicles.bicycle, -1.12), (vehicles.scooter, -1.05)):
        # Two-wheelers read from the side. The default angle shows them almost end on.
        model(
            fn.__name__.title(),
            "Vehicles",
            fn,
            inspect.getdoc(fn).splitlines()[0],
            angle=angle,
            elevation=0.2,
        )
    x = np.linspace(-5, 5, 48)
    add(
        "terrain",
        "Rolling terrain",
        "Environments",
        lambda m, t: env.terrain(
            m, x, x, lambda a, b: 0.6 * np.sin(a) + 0.3 * np.cos(b)
        ),
        "import numpy as np\nfrom engine.environments import terrain\n\ndef world(m):\n"
        "    x = np.linspace(-5, 5, 48)\n    terrain(m, x, x, lambda a, b: .6*np.sin(a)+.3*np.cos(b))",
        "A snow surface shaped by a height function.",
        elevation=0.6,
    )
    registered.add(env.terrain)
    for fn in (
        effects.highlight_glow,
        effects.spotlight,
        effects.outline_reveal,
        effects.transparent_cutaway,
        effects.x_ray_view,
        effects.grid_overlay,
        effects.blueprint_overlay,
        effects.measurement_lines,
        effects.animated_arrows,
        effects.number_counter,
        effects.percentage_counter,
        effects.timeline_animation,
        effects.before_after_transition,
        effects.split_screen_comparison,
    ):
        model(
            fn.__name__.replace("_", " ").title(),
            "Effects",
            fn,
            fn.__doc__,
            angle=-0.18,
            elevation=0.14,
        )
    for fn in vars(effects).values():
        if (
            inspect.isfunction(fn)
            and fn.__module__.startswith("engine.effects.")
            and not fn.__name__.startswith("_")
            and fn not in registered
            and fn.__name__ not in PARTICLES
        ):
            model(
                fn.__name__.replace("_", " ").title(),
                "Effects",
                fn,
                fn.__doc__,
                angle=-0.24,
                elevation=0.18,
            )
    # Option variants worth a card of their own. The base card keeps the builder's key.
    for fn, name, note, kwargs, key in (
        (props.door, "Numbered Door", "Home · Door with a brass number plaque and the key in the lock.",
         {"number": "9", "key": 0.0}, "door_numbered"),
        (props.toolbox, "Open Toolbox", "Tools · Lid raised over the tray, with a wrench and a screwdriver.",
         {"open": 1.0}, "toolbox_open"),
        (props.duffel_bag, "Open Duffel Bag", "Carry · Holdall unzipped along the top.",
         {"open": 1.0}, "duffel_bag_open"),
        (props.dropped_phone, "Dropped Phone, Face Down", "Devices · Phone lying on its screen.",
         {"face_down": True}, "dropped_phone_face_down"),
    ):
        model(fn.__name__.replace("_", " ").title(), "Props", fn, inspect.getdoc(fn).splitlines()[0])
        model(name, "Props", fn, note, kwargs=kwargs, key=key)
    for fn, category in builders():
        if fn not in registered:
            label = fn.__name__.replace("_", " ").title()
            summary = (inspect.getdoc(fn) or label).splitlines()[0]
            if fn.__name__ == "airplane_top_view":
                model(label, category, fn, summary, angle=0, elevation=100)
            elif fn.__name__ == "airplane_side_profile":
                model(label, category, fn, summary, angle=0, elevation=0.01)
            else:
                model(label, category, fn, summary)
    add(
        "slab",
        "Ice fragments",
        "Effects",
        lambda m, t: slab(m, 3, O, V(0.8, 0.28, 0.6), rot(0.4)),
        "from engine.effects import slab\nfrom engine.core import V, rot\n\ndef animate(m, t):\n"
        "    slab(m, 3, V(0, 0, 0), V(.8, .28, .6), rot(t))",
        "One of 129 deterministic pieces for impacts and debris.",
    )
    for light in SUNS:
        add(
            light,
            light.title(),
            "Lighting",
            village,
            f'from engine.camera import Shot\n\nshot = Shot("{light}", 0, [\n'
            f'    (0, (-11, 6, 20), (0, 3.7, 0), 62),\n    (3, (-10, 6, 20), (0, 3.7, 0), 62),\n], light="{light}")',
            "Apply this sky and sunlight preset to a camera shot.",
            light=light,
        )
    for key, (name, kwargs, *_) in PARTICLES.items():
        fn = getattr(effects, key)
        card = PARTICLE_KEYS.get(key, key)
        model(name, "Effects", fn, fn.__doc__, kwargs={"scale": 1, **kwargs}, key=card)
        items[card]["particle"] = key
    direction_cards(add)
    top = [
        "santa",
        *STORY_CAST,
        "reindeer",
        "sleigh",
        "gift",
        "house",
        "pip",
        "pine",
        "lantern",
        "skier",
        "santa_sleigh",
        "bell",
        "ren",
        "shop",
        "gift_sack",
        "dew",
        "tower",
    ]
    return [items.pop(k) for k in top if k in items] + list(items.values())


def direction_cards(add):
    """Expression, shot and acting cards. Each preview runs the snippet it shows."""
    for name in characters.EXPRESSIONS:
        code = (
            "from engine.characters import pose\nfrom engine.characters.presets import young_woman\n"
            "from engine.core import V\n\ndef animate(m, t):\n"
            f'    pose(m, t, young_woman, V(0, 0, 0), expression="{name}")\n'
            '    # Layer on any face: gaze=(x, y), talk=0..1, blink=0..1, blend=("smile", 0.5)\n\n'
            "# Scene argument: cast=(young_woman,)"
        )
        face = shot_grammar.close_up(
            "face", 0, 2, shot_grammar.actor(presets.young_woman, O, 0), angle=0.2, move=0
        )
        add(
            "face_" + name,
            name.replace("_", " ").title(),
            "Expressions",
            _run(code, "animate"),
            code,
            "Face · Pass the name as expression= to pose or perform, in story.json and in emote cues. "
            "Custom styles blend smoothly. The winter cast maps it to its nearest painted face.",
            stills=[("Face", [face], 0.4, True)],
        )
    for name, (names, setup, call, times, note) in SHOT_CARDS.items():
        code = _STAGE.format(names="Subject, " + names) + setup
        pair = name == "whip_pan"
        code += ("shot, landing = " if pair else "shot = ") + call
        scope = {}
        exec(code, scope)  # noqa: S102 - the snippets are authored in this file
        cut = [scope["shot"], scope["landing"]] if pair else [scope["shot"]]
        labels = ("Start", "End") if len(times) > 1 else ("Frame",)
        add(
            "shot_" + name,
            name.replace("_", " ").title(),
            "Shots",
            shot_stage,
            code,
            note,
            stills=[(label, cut, t, False) for label, t in zip(labels, times)],
        )
    code = (
        "from math import pi\nfrom engine.camera import actor, coverage, validate\n"
        "from engine.characters.presets import father, young_woman\nfrom engine.core import V\n\n"
        "beats = [(0, None), (3, \"hero\", \"calm\"), (6, \"friend\", \"emotional\"), (9, (\"hero\", \"friend\"))]\n"
        "subjects = {\n    \"hero\": actor(young_woman, V(-1.3, 0, 0), pi / 2),\n"
        "    \"friend\": actor(father, V(1.3, 0, 0), -pi / 2),\n}\n"
        "shots = coverage(beats, subjects, 12, pace=3.5, light=\"noon\")\n"
        "assert all(v[\"passed\"] for v in validate(shots, 12).values())\nshot = shots[0]"
    )
    scope = {}
    exec(code, scope)  # noqa: S102
    add(
        "shot_coverage",
        "Coverage",
        "Shots",
        shot_stage,
        code,
        "Plan · A varied, continuous shot list from beat times. Cuts land on beat starts, the camera "
        "keeps one side of the line and consecutive shots never share a framing.",
        stills=[
            (x.framing.replace("_", " ").title(), scope["shots"], x.start + 1.2, False)
            for x in scope["shots"][:4]
        ],
    )
    for name, (topic, call, extra, at, face) in ACTING_CARDS.items():
        helpers = sorted({call.split("(")[0], "idle", "perform"} | ({"attach", "grab_time"} if name == "pick_up" else set()))
        code = f"from engine.animation import {', '.join(helpers)}\n"
        code += "from engine.characters.presets import young_woman\nfrom engine.core import V\n"
        if "hold_prop" in extra:
            prop = "mug" if "mug" in extra else "flower"
            code += f"from engine.props import hold as hold_prop\nfrom engine.props import {prop}\n"
        layers = call if name == "idle" else f"idle(t), {call}"
        code += (
            "\ndef animate(m, t):\n"
            f'    actor = perform(m, t, young_woman, V(0, 0, 0), 0, {layers}, face="{face}")\n'
            + (extra + "\n" if extra else "")
            + "\n# Scene argument: cast=(young_woman,)"
        )
        fn = getattr(__import__("engine.animation", fromlist=[name]), name)
        act = _run(code, "animate")
        add(
            "act_" + name,
            name.replace("_", " ").title(),
            "Acting",
            lambda m, t, act=act, at=at: act(m, at),
            code,
            f"{topic} · {inspect.getdoc(fn).splitlines()[0]} Shown {at:g} s in. Layer actions inside perform.",
            0.5,
            0.12,
        )
    words = [{"beat": "ask", "s": 0.1 + 0.33 * i, "e": 0.36 + 0.33 * i} for i in range(7)]
    code = (
        "from engine.animation import idle, perform, talk_envelope\n"
        "from engine.characters.presets import young_woman\nfrom engine.core import V\n\n"
        f"words = {words!r}\n"
        "said = talk_envelope(words, \"ask\")  # in a film: talk_envelope(clock, \"beat_id\")\n\n"
        "def animate(m, t):\n"
        "    perform(m, t, young_woman, V(0, 0, 0), 0, idle(t), talk=said,\n"
        "            face=[(0, \"neutral\"), (0.8, \"happy\"), (2.0, \"surprised\")])\n\n"
        "# Scene argument: cast=(young_woman,)"
    )
    act = _run(code, "animate")
    add(
        "act_talk_envelope",
        "Talk and emote",
        "Acting",
        lambda m, t: act(m, 1.33),
        code,
        "Face · Mouth and speech gestures from word timings, with expression cues that change on a time. "
        "face= takes a name or [(time, name), ...] and blinks on each change.",
        0.3,
        0.1,
    )


def _run(code, name):
    scope = {}
    exec(code, scope)  # noqa: S102 - the snippets are authored in this file
    return scope[name]


def shot_stage(m, t):
    """Two people facing each other and a walker, the stage every shot card frames."""
    from math import pi

    from engine.animation import walk

    env.ground_plane(m, O, color="#6fae5a", size=70)
    env.treeline_backdrop(m, V(0, 0, -24), width=70)
    for x, z, h in ((-6.5, -7, 6.5), (5.8, -9, 7.2), (9, -3, 5.6), (-10, -2, 6)):
        props.tree(m, V(x, 0, z), height=h)
    props.park_bench(m, V(0, 0, -4.2))
    pose(m, t, presets.young_woman, V(-1.3, 0, 0), yaw=pi / 2, id="hero")
    pose(m, t, presets.father, V(1.3, 0, 0), yaw=-pi / 2, id="friend")
    walk(m, t, presets.young_man, V(-3, 0, 2.2), yaw=pi / 2, stride=1.9 / 2.3, cadence=2.3, id="walker")


def still(renderer, item, shots, at, square):
    """Render one full frame of real shots, as an episode would."""
    scene = renderer.scene
    scene.shots = list(shots)
    scene.animate = item["draw"]
    frame = renderer.draw(round(at * scene.fps), still=True)
    if square:
        top = round(renderer.h * 0.09)
        frame = frame[top : top + renderer.w]
    ok, data = cv2.imencode(".webp", frame, [cv2.IMWRITE_WEBP_QUALITY, 88])
    if not ok:
        raise ValueError("WebP encoding failed")
    return "data:image/webp;base64," + base64.b64encode(data).decode()


def village(m, t):
    x = np.linspace(-50, 50, 24)
    env.terrain(m, x, x, lambda a, b: 0)
    env.house(m, O, w=6, h=5)
    for j in (-1, 1):
        env.pine(m, V(j * 5, 0, 1), 6)
        env.pine(m, V(j * 4, 0, -6), 8)


# Display name, recipe options, aim, eye offset, vertical field of view.
PARTICLES = {
    "snow": ("Snowfall", {"count": 390, "span": 4}, (0, 0, 0), (0, 0, 10), 30),
    "powder": ("Powder burst", {"duration": 1}, (0, 0.25, 0), (-2, 1, 3), 51),
    "smoke": ("Smoke", {"yaw": 0}, (0.32, 1.49, 0), (0, 0, 6), 34),
    "breath": ("Cold breath", {"head_axes": None}, (0, -0.09, 1), (-2.4, 0, 0.22), 32),
    "rain": ("Rain", {"count": 500, "span": 8, "height": 8}, (0, 3.2, 0), (0, 0.4, 10), 44),
    "dust_motes": ("Dust motes", {"span": 5}, (0, 0, 0), (0, 0, 9), 34),
    "sparkles": ("Magic sparkles", {"radius": 1.5}, (0, 0, 0), (0, 0.3, 7), 36),
    "fire": ("Fire", {"light": 0.22}, (0, 1.9, 0), (0, 0.3, 9), 36),
    "confetti": ("Confetti", {"span": 6, "height": 7}, (0, 3.5, 0), (0, 0, 12), 40),
    "falling_leaves": ("Falling leaves", {"span": 7, "height": 7}, (0, 3.5, 0), (0, 0, 12), 40),
    "fireflies": ("Fireflies", {"span": 8}, (0, 2.3, 0), (0, 0.3, 11), 36),
    "speed_lines": ("Speed lines", {"yaw": 1.2}, (0, 0, 0), (0, 0, 10), 40),
    "impact_burst": ("Impact burst", {"duration": 1.5}, (0, 0.5, 0), (0, 1.2, 7), 40),
    "hearts": ("Floating hearts", {"count": 12}, (0, 1.7, 0), (0, 0, 7), 36),
    "light_rays": ("Light rays", {"length": 8}, (-1.2, -3.6, 0.8), (0, 0.5, 13), 44),
    "fog_bank": ("Fog bank", {"span": 12}, (0, 1.4, 0), (0, 0.6, 12), 40),
    "emergency_lights": ("Emergency lights", {"reach": 6}, (0, 1.6, 0), (0, 0.6, 12), 44),
}

# Card key where the builder name is already an audio asset. "rain" is the ambience bed.
PARTICLE_KEYS = {"rain": "rain_effect"}

# The story people, in the order the library lists them.
STORY_CAST = (
    "young_woman",
    "young_man",
    "businesswoman",
    "mother",
    "father",
    "teen_girl",
    "girl",
    "boy",
    "grandmother",
    "grandfather",
)

_STAGE = """from math import pi
from engine.camera import {names}
from engine.core import V

hero = Subject(V(-1.3, 0, 0), facing=pi / 2, name="hero")  # or actor(spec, at, facing)
"""
_FRIEND = 'friend = Subject(V(1.3, 0, 0), facing=-pi / 2, name="friend")\n'
_PAIR = "pair = Subject(V(0, 0, 0), name=\"pair\")  # the midpoint of a group\n"
_WALK = "\n\ndef walker(t):\n    return V(-3 + 1.9 * t, 0, 2.2)\n\n\n"

# story.json shot name: (engine.camera names, extra setup, call, preview times, note).
# A beat's ``shot`` field uses these names. engine.camera.shot_for(name) returns the helper.
SHOT_CARDS = {
    "establishing": ("establishing", _PAIR, 'establishing("arrive", 0, 3, pair)', (1.5,),
                     "Size · Place and people, small in the frame. Open a film or a new location with it."),
    "wide": ("wide", _PAIR, 'wide("geography", 0, 3, pair)', (1.5,),
             "Size · Whole bodies with room around them. Reset after a run of close shots."),
    "full": ("full", "", 'full("entrance", 0, 3, hero, angle=-0.6)', (1.5,),
             "Size · Head to toe. Not a story.json name: use it for body acting between a wide and a medium."),
    "medium": ("medium", "", 'medium("line", 0, 3, hero, angle=-0.6)', (1.5,),
               "Size · Waist up. The default for speech and gestures."),
    "close_up": ("close_up", "", 'close_up("reaction", 0, 3, hero, angle=-0.5)', (1.5,),
                 "Size · Head and shoulders for a reaction or a decision."),
    "extreme_close_up": ("extreme_close_up", "", 'extreme_close_up("eyes", 0, 3, hero, angle=-0.4)', (1.5,),
                         "Size · The face fills the frame. Pass target= for an object insert."),
    "two_shot": ("two_shot", _FRIEND, 'two_shot("deal", 0, 3, hero, friend)', (1.5,),
                 "Pair · Both subjects, square to the line between them. side picks the bank of that line."),
    "over_shoulder": ("over_shoulder", _FRIEND, 'over_shoulder("answer", 0, 3, hero, friend)', (1.5,),
                      "Pair · The first subject seen past the shoulder of the second. Keep side fixed."),
    "low_angle": ("low_angle", "", 'low_angle("power", 0, 3, hero, angle=-0.6)', (1.5,),
                  "Angle · From below. The subject towers."),
    "high_angle": ("high_angle", "", 'high_angle("cornered", 0, 3, hero, angle=-0.6)', (1.5,),
                   "Angle · Looking down. The subject seems small or watched."),
    "top_down": ("top_down", _PAIR, 'top_down("plan", 0, 3, pair)', (1.5,),
                 "Angle · Map view from 80 degrees, never exactly vertical."),
    "dutch": ("dutch", "", 'dutch("unease", 0, 3, hero, degrees=9, angle=-0.6)', (1.5,),
              "Angle · A banked horizon. banked(shot, degrees) tilts any other shot."),
    "push_in": ("push_in", "", 'push_in("realise", 0, 3, hero, amount=0.4, angle=-0.6)', (0.1, 2.9),
                "Move · Travel toward the subject and settle. Also exported as dolly_in."),
    "pull_back": ("pull_back", "", 'pull_back("reveal", 0, 3, hero, angle=-0.6)', (0.1, 2.9),
                  "Move · Start close, then rise and widen to reveal the surroundings."),
    "orbit": ("orbit", "", 'orbit("turning_point", 0, 3, hero, sweep=1.2)', (0.1, 2.9),
              "Move · Arc around the subject by sweep radians. Also exported as arc."),
    "tracking": ("tracking", _WALK, 'tracking("walk", 0, 3, walker, angle=-0.62)', (0.3, 2.7),
                 "Move · Travel with position(t). angle 0 leads, pi / 2 rides alongside, pi follows."),
    "crane": ("crane", _PAIR, 'crane("leave", 0, 3, pair, rise=0.75)', (0.1, 2.9),
              "Move · Rise over the subject. A negative rise starts high and comes down."),
    "rack": ("rack", _FRIEND, 'rack("notice", 0, 3, hero, friend, at=1.5, out=2.2)', (0.3, 2.7),
             "Move · Hold the near subject, then pull aim and focus to the far one at a time."),
    "pov": ("pov", _FRIEND, 'pov("sees", 0, 3, hero, friend)', (1.5,),
            "View · What the first subject sees when looking at the second, or at a world point."),
    "handheld": ("handheld, medium", "", 'handheld(medium("search", 0, 3, hero, angle=-0.6), amount=2)', (1.5,),
                 "Wrapper · Deterministic operator sway on any shot. amount 1 is subtle, 3 is urgent."),
    "whip_pan": ("whip_pan, medium, close_up", _FRIEND,
                 'whip_pan(medium("ask", 0, 3, hero, angle=-0.6), close_up("answer", 3, 6, friend, angle=0.5))', (2.45, 3.7),
                 "Wrapper · Fast pan across a cut. Takes the outgoing and incoming shot and returns both."),
}

# Title, subcategory, action call, extra lines after perform, preview time, face.
ACTING_CARDS = {
    "idle": ("Gesture", "idle(t)", "", 1.0, "smile"),
    "nod_yes": ("Gesture", "nod_yes(t, 0.2)", "", 0.62, "smile"),
    "shake_no": ("Gesture", "shake_no(t, 0.2)", "", 0.5, "worried"),
    "shrug": ("Gesture", "shrug(t, 0.2)", "", 0.85, "confused"),
    "point": ("Gesture", "point(t, 0.2, 2.2, V(4, 3.5, 3))", "", 1.2, "determined"),
    "wave": ("Gesture", "wave(t, 0.2, 2.2)", "", 1.2, "happy"),
    "clap": ("Gesture", "clap(t, 0.2, 1.4)", "", 0.8, "happy"),
    "think": ("Gesture", "think(t, 0.2, 2.4)", "", 1.4, "thinking"),
    "hands_on_hips": ("Gesture", "hands_on_hips(t, 0.2, 2.2)", "", 1.2, "smirk"),
    "look_at": ("Gesture", "look_at(t, 0.2, V(5, 4, 1), 2.2)", "", 1.2, "surprised"),
    "talk_gesture": ("Gesture", "talk_gesture(t, 0.9)", "", 1.0, "talk"),
    "facepalm": ("Reaction", "facepalm(t, 0.2, 2.2)", "", 1.3, "sad"),
    "lean_in": ("Reaction", "lean_in(t, 0.2, 2.2)", "", 1.2, "squint"),
    "recoil": ("Reaction", "recoil(t, 0.2)", "", 0.45, "shocked"),
    "slump": ("Reaction", "slump(t, 0.2, 2.6)", "", 1.5, "sad"),
    "angry": ("Reaction", "angry(t, 0.2, 2.2)", "", 1.2, "angry"),
    "cheer": ("Reaction", "cheer(t, 0.2)", "", 0.75, "laugh"),
    "dance": ("Reaction", "dance(t, 0.2, 2.4)", "", 1.2, "happy"),
    "fall": ("Reaction", "fall(t, 0.2)", "", 1.6, "shocked"),
    "sit": ("Movement", "sit(t, 0.2)", "", 1.6, "smile"),
    "stand": ("Movement", "stand(t, 0.2)", "", 0.55, "neutral"),
    "turn_around": ("Movement", "turn_around(t, 0.2)", "", 0.5, "surprised"),
    "skid": ("Movement", "skid(t, 0.2)", "", 0.5, "scared"),
    "sneak": ("Movement", "sneak(t, 0.2)", "", 1.5, "worried"),
    "push": ("Movement", "push(t, 0.3, 3.5, steps=5)", "", 1.5, "determined"),
    "carry": ("Props", "carry(t, 0.3, 3.5, steps=5)",
              "    m.box(actor.between_hands, (0.5, 0.42, 0.5), 44)", 1.5, "determined"),
    "pick_up": ("Props", "pick_up(t, 0.2, V(0.5, 0.15, 0.9))",
                "    m.box(attach(t, grab_time(0.2), actor.hand(1), V(0.5, 0.15, 0.9)), (0.3, 0.3, 0.3), 44)",
                1.25, "smile"),
    "hold": ("Props", "hold(t, 0, 3)", "    hold_prop(m, mug, actor.hand(1))", 1.0, "smile"),
    "hand_over": ("Props", "hand_over(t, 0.2, V(0.7, 2.0, 0.9))",
                  "    hold_prop(m, flower, actor.hand(1))", 0.9, "love"),
}


def particle_preview(renderer, item):
    """Render real spray over transparent black and encode a two-second WebP."""
    _, _, aim, offset, lens = PARTICLES[item["particle"]]
    eye = V(*aim) + V(*offset)
    shot = Shot("particle", 0, [(t, eye, aim, lens) for t in (0, 2)])
    eye, basis, _, vp, _ = project(shot.spline(0))
    vp[0] *= 9 / 16  # square preview
    scene = renderer.scene
    scene.animate = item["draw"]
    frames = []
    target = renderer.img
    side = 448
    target.use()
    try:
        target.viewport = (0, 0, side, side)
        for i in range(30):
            t = i / 15
            if item["key"] == "powder":
                t = (t + 0.32) % 1
            mesh = scene.geometry(t, eye, shot)
            args = dict(
                eye=eye,
                basis=basis.T,
                vp=vp.T,
                light=unit(V(*SUNS["noon"][0])),
                storm=0.0,
                dawn=0.0,
                **mesh.uniforms,
            )
            target.clear()
            renderer.draw_particles(target, mesh.air.pack(), args, transparent=True)
            data = target.read(viewport=(0, 0, side, side), components=4, dtype="f4")
            rgba = np.frombuffer(data, np.float32).reshape(side, side, 4)[::-1].copy()
            # Export straight alpha so the dashboard can choose its own background.
            rgba[:, :, :3] /= np.maximum(rgba[:, :, 3:], 1e-5)
            frames.append(Image.fromarray(np.clip(rgba * 255, 0, 255).astype("uint8")))
    finally:
        target.viewport = (0, 0, target.width, target.height)
    stream = io.BytesIO()
    frames[0].save(
        stream,
        "WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=67,
        loop=0,
        quality=89,
        method=3,
    )
    return "data:image/webp;base64," + base64.b64encode(stream.getvalue()).decode()


def camera(item, angle):
    if item["group"] == "Lighting":
        return V(-11, 6, 20), V(0, 3.7, 0), 62
    direction = unit(V(np.sin(angle), item["elevation"], np.cos(angle)))
    m = Mesh()
    m.eye = direction * 100
    m.air = Air()
    item["draw"](m, 0.4)
    vertices = m.pack()[0][:, :3]
    center = (vertices.max(0) + vertices.min(0)) * 0.5
    side = unit(np.cross(up, direction))
    projected = (vertices - center) @ np.array(
        [side, np.cross(direction, side), direction]
    ).T
    width, height, depth = np.ptp(projected, axis=0)
    distance = max(width, height, depth) * 2.65
    perspective = projected[:, :2] / (distance - projected[:, 2:])
    lens = max(np.abs(perspective).max(0) / [0.52, 0.9])
    return center + direction * distance, center, degrees(2 * atan(lens))


def preview(renderer, item, angle):
    if item.get("particle"):
        return particle_preview(renderer, item)
    eye, aim, lens = camera(item, angle)
    scene = renderer.scene
    scene.shots = [
        Shot(
            "asset", 0, [(0, eye, aim, lens), (1, eye, aim, lens)], light=item["light"]
        )
    ]
    scene.animate = item["draw"]
    frame = renderer.draw(12, still=True)
    if item["group"] == "Lighting":
        frame = frame[210:750]
    else:
        # Depth separates the mesh from the sky without a color key.
        target = renderer.img
        depth = np.frombuffer(
            target.read(attachment=-1, components=1, dtype="f4"), np.float32
        )
        mask = (depth.reshape(target.height, target.width)[::-1] < 1).astype(
            "uint8"
        ) * 255
        alpha = cv2.resize(mask, (renderer.w, renderer.h), interpolation=cv2.INTER_AREA)
        x, y, w, h = cv2.boundingRect(alpha)
        if (
            not w
            or not h
            or x == 0
            or y == 0
            or x + w == renderer.w
            or y + h == renderer.h
        ):
            raise ValueError(f"Check framing for {item['key']} at {angle}")
        frame = np.dstack((frame, alpha))[y : y + h, x : x + w]
    ok, data = cv2.imencode(".webp", frame, [cv2.IMWRITE_WEBP_QUALITY, 93])
    if not ok:
        raise ValueError("WebP encoding failed")
    return "data:image/webp;base64," + base64.b64encode(data).decode()


def build():
    shot = Shot("asset", 0, [(i, (0, 0, 5), (0, 0, 0), 40) for i in (0, 1)])
    renderer = Renderer(Scene(1, [shot], lambda m: None, None, signs=("", "", "SHOP")))
    assets = catalog()
    for item in assets:
        stills = item.pop("stills", None)
        if stills:
            item["views"] = [still(renderer, item, *rest) for _, *rest in stills]
            item["labels"] = [label for label, *_ in stills]
        else:
            angles = [item["angle"]]
            if item["group"] not in ("Lighting", "Effects"):
                angles += [0, -np.pi / 2, np.pi]
            item["views"] = [preview(renderer, item, a) for a in angles]
        for key in ("draw", "angle", "elevation", "light"):
            del item[key]
    assets = combined(assets)
    for item in assets:
        if "views" not in item:
            item.update(audio_preview(item["key"]))
    html = (ROOT / "templates/library.html.in").read_text(encoding="utf8")
    data = json.dumps(assets, ensure_ascii=False).replace("</", "<\\/")
    if html.count("__CATALOG__") != 1:
        raise ValueError(
            "Expected one __CATALOG__ placeholder in templates/library.html.in"
        )
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        draft = Path(tmp) / LIBRARY.name
        draft.write_text(html.replace("__CATALOG__", data), encoding="utf8")
        draft.replace(LIBRARY)
    print(
        f"Built {len(assets)} assets, {sum(len(a['views']) for a in assets)} views in {LIBRARY}"
    )


if __name__ == "__main__":
    build()
