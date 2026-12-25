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
        key, name, group, draw, code, note, angle=-0.54, elevation=0.32, light="noon"
    ):
        if key in items:
            raise ValueError(f"Duplicate library key: {key}")
        items[key] = {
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
    model(
        "CRT workstation",
        "Props",
        props.crt_workstation,
        "Digital · Late-1980s desktop. Use screen_detail=False and the screen anchor for an insert.",
        angle=-0.38,
        elevation=0.24,
    )
    model(
        "Retro computer lab",
        "Environments",
        env.retro_computer_lab,
        "Digital · Open-front period set with a clear aisle. Use the desk anchors to stage your own workstations.",
        kwargs={"furnished": True},
        angle=-0.41,
        elevation=0.37,
    )
    model(
        "Workload and capacity",
        "Effects",
        effects.workload_capacity,
        "Digital · Striped extra work takes up fixed slots. Set extra from 0 to 1 and label the slots in the shot.",
        angle=0,
        elevation=0.01,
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
        model(name, "Effects", fn, fn.__doc__, kwargs={"scale": 1, **kwargs})
    top = [
        "santa",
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
}


def particle_preview(renderer, item):
    """Render real spray over transparent black and encode a two-second WebP."""
    _, _, aim, offset, lens = PARTICLES[item["key"]]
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
    return animated_webp(frames, 67)


def animated_webp(frames, duration):
    stream = io.BytesIO()
    frames[0].save(
        stream,
        "WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=duration,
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
    if item["key"] in PARTICLES:
        return particle_preview(renderer, item)
    eye, aim, lens = camera(item, angle)
    scene = renderer.scene
    scene.shots = [
        Shot(
            "asset", 0, [(0, eye, aim, lens), (1, eye, aim, lens)], light=item["light"]
        )
    ]
    scene.animate = item["draw"]
    if item["key"] == "workload_capacity":
        # Five discrete steps plus holds at both ends. Use the same camera and crop
        # for each step so the viewer can compare states without any reframing.
        frames = [transparent_frame(renderer, f) for f in (0, 3, 9, 15, 21, 30)]
        x, y, w, h = asset_crop(renderer, item, angle, frames[0][:, :, 3])
        images = [
            Image.fromarray(cv2.cvtColor(frame[y : y + h, x : x + w], cv2.COLOR_BGRA2RGBA))
            for frame in frames
        ]
        return animated_webp(images, [650, 260, 260, 260, 260, 900])
    if item["group"] == "Lighting":
        frame = renderer.draw(12, still=True)[210:750]
    else:
        frame = transparent_frame(renderer, 12)
        x, y, w, h = asset_crop(renderer, item, angle, frame[:, :, 3])
        frame = frame[y : y + h, x : x + w]
    ok, data = cv2.imencode(".webp", frame, [cv2.IMWRITE_WEBP_QUALITY, 93])
    if not ok:
        raise ValueError("WebP encoding failed")
    return "data:image/webp;base64," + base64.b64encode(data).decode()


def transparent_frame(renderer, index):
    frame = renderer.draw(index, still=True)
    # Depth separates the mesh from the sky without a color key.
    target = renderer.img
    depth = np.frombuffer(
        target.read(attachment=-1, components=1, dtype="f4"), np.float32
    )
    mask = (depth.reshape(target.height, target.width)[::-1] < 1).astype("uint8") * 255
    alpha = cv2.resize(mask, (renderer.w, renderer.h), interpolation=cv2.INTER_AREA)
    return np.dstack((frame, alpha))


def asset_crop(renderer, item, angle, alpha):
    x, y, w, h = cv2.boundingRect(alpha)
    if not w or not h or x == 0 or y == 0 or x + w == renderer.w or y + h == renderer.h:
        raise ValueError(f"Check framing for {item['key']} at {angle}")
    return x, y, w, h


def build():
    shot = Shot("asset", 0, [(i, (0, 0, 5), (0, 0, 0), 40) for i in (0, 1)])
    renderer = Renderer(Scene(1, [shot], lambda m: None, None, signs=("", "", "SHOP")))
    assets = catalog()
    for item in assets:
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
