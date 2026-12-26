"""Story particles: weather, light, magic, celebration and impact.

Every builder takes ``(m, t, o)`` plus yaw, scale and opacity, places its particles
in that frame and adds them to ``m.air``. Motion is a pure function of ``t`` with
fixed seeds, so shutter samples and seeking agree. Looping effects repeat forever.
One-shot effects take seconds since the event and emit nothing once they finish.
"""

import numpy as np

from ..core import V, rot, unit
from .particles import _place


def _particles(fn):
    # Particle-only builders have no mesh to frame, so the catalog lists them through
    # library.PARTICLES (title, arguments and camera) instead of automatic discovery.
    fn.__module__ = __package__
    return fn


def _air():
    from . import Air

    return Air()


def _rng(seed, *shape):
    return np.random.default_rng(seed).random(shape)


def _check(**values):
    for name, value in values.items():
        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"Expected positive finite {name}")


def _field(m, o, axes, scale, span, follow_camera):
    """Local center for a wrapping volume, optionally riding with the camera."""
    if follow_camera and getattr(m, "eye", None) is not None:
        return axes.T @ (m.eye - o) / scale
    return V(0, span * 0.0, 0)


@_particles
def rain(m, t, o, *, yaw=0, scale=1, opacity=1, count=700, span=18, height=14, slant=0.16, color="#cfe3ff", splashes=True, follow_camera=False):
    """Weather · Slanted rain streaks with ground splashes at o. Use follow_camera for a moving shot."""
    _check(span=span, height=height)
    air = _air()
    axes = rot(yaw)
    a, b, c, d = _rng(301, 4, int(count))
    center = _field(m, o, axes, scale, span, follow_camera)
    speed = 15.0 + 6.0 * d
    fall = (b * height - t * speed) % height
    direction = unit(V(slant, -1, 0.3 * slant))
    x = (a * span + direction[0] / -direction[1] * (height - fall) - center[0]) % span - span / 2 + center[0]
    z = (c * span + direction[2] / -direction[1] * (height - fall) - center[2]) % span - span / 2 + center[2]
    length = 0.22 + 0.2 * d
    air.emit(np.stack((x, fall, z), 1), 0.014 + 0.01 * d, 0.42 + 0.3 * d, 4, d, axis=-direction * length[:, None], color=color)
    if splashes:
        n = max(1, int(count) // 6)
        e, f, g = _rng(302, 3, n)
        age = (g + t * 2.6) % 1
        px = (e * span - center[0]) % span - span / 2 + center[0]
        pz = (f * span - center[2]) % span - span / 2 + center[2]
        air.emit(np.stack((px, 0.03 + 0.05 * age, pz), 1), 0.05 + 0.2 * age, 0.4 * (1 - age) ** 2, 13, g, color=color)
    _place(m, air, o, axes, scale, opacity)


@_particles
def dust_motes(m, t, o, *, yaw=0, scale=1, opacity=1, count=150, span=8, color="#fff1cf"):
    """Atmosphere · Slow glowing dust in a sunbeam or old room. Fills a cube centered on o."""
    _check(span=span)
    air = _air()
    a, b, c, d, e = _rng(311, 5, int(count))
    p = np.stack(
        (
            (a - 0.5) * span + 0.3 * np.sin(0.31 * t + 6.3 * d),
            ((b + 0.012 * t * (0.4 + e)) % 1 - 0.5) * span + 0.2 * np.sin(0.4 * t + 6.3 * e),
            (c - 0.5) * span + 0.3 * np.cos(0.27 * t + 6.3 * a),
        ),
        1,
    )
    edge = np.clip(1 - np.abs(p / (span * 0.5)), 0, 1).min(1)
    air.emit(p, 0.035 + 0.05 * d**2, (0.4 + 0.6 * e) * (0.6 + 0.4 * np.sin(1.3 * t + 40 * d)) * np.minimum(1, 5 * edge), 5, d, color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def sparkles(m, t, o, *, yaw=0, scale=1, opacity=1, count=60, radius=1.5, rise=0.9, swirl=1.0, color="#ffe9a8"):
    """Magic · Twinkling stars that spiral up around o. Wrap around a wand, gift or transformation."""
    _check(radius=radius)
    air = _air()
    a, b, c, d = _rng(321, 4, int(count))
    life = (a + t * (0.25 + 0.3 * b)) % 1
    angle = 6.283 * c + swirl * (2.2 * t + 4 * life)
    r = radius * (0.25 + 0.75 * np.sqrt(d)) * (0.55 + 0.45 * np.sin(np.pi * life))
    p = np.stack((r * np.cos(angle), radius * (life * 2 - 1) * rise + radius * 0.3 * (b - 0.5), r * np.sin(angle)), 1)
    tones = [color, "#ffffff", color, "#bfe8ff"]
    air.emit(p, radius * (0.07 + 0.11 * d), np.sin(np.pi * life) ** 0.7, 6, c, color=[tones[i % 4] for i in range(int(count))])
    air.emit(p[::3], radius * 0.035, 0.7 * np.sin(np.pi * life[::3]), 5, c[::3], color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def fire(m, t, o, *, yaw=0, scale=1, opacity=1, color="#ff8a2a", light=0.22, smoke=True, embers=True):
    """Atmosphere · Flickering flames with embers and smoke above o. light warms nearby surfaces."""
    air = _air()
    a, b, c = _rng(331, 3, 46)
    age = (a + t * (0.85 + 0.5 * b)) % 1
    sway = 0.13 * np.sin(5.3 * t + 9 * b) * age
    p = np.stack(
        (
            (c - 0.5) * 0.62 * (1 - 0.8 * age) + sway,
            0.14 + 1.75 * age**1.25,
            (b - 0.5) * 0.62 * (1 - 0.8 * age) + 0.5 * sway,
        ),
        1,
    )
    air.emit(p, 0.46 * (1 - 0.62 * age) * (0.75 + 0.5 * c), 0.92 * (1 - age) ** 0.8 * np.minimum(1, 9 * age), 7, age, color=color)
    if embers:
        d, e, f = _rng(332, 3, 18)
        rise = (d + t * (0.32 + 0.3 * e)) % 1
        q = np.stack(
            (0.5 * (e - 0.5) + 0.34 * np.sin(3 * t + 20 * f) * rise, 0.5 + 3.4 * rise, 0.5 * (f - 0.5) + 0.34 * np.cos(2.6 * t + 17 * e) * rise),
            1,
        )
        air.emit(q, 0.03 + 0.03 * f, (1 - rise) ** 1.5, 5, f, color="#ffb347")
    if smoke:
        g, h = _rng(333, 2, 14)
        up = (g + t * 0.3) % 1
        q = np.stack((0.5 * up + 0.22 * np.sin(4 * up + t + 6 * h), 1.7 + 3.1 * up, 0.18 * np.sin(7 * up + 5 * h)), 1)
        air.emit(q, 0.34 + 0.82 * up, 0.2 * (1 - up) * np.minimum(1, 6 * up), 3, g)
    _place(m, air, o, rot(yaw), scale, opacity)
    uniforms = getattr(m, "uniforms", None)
    if light > 0 and uniforms is not None:
        flicker = 0.82 + 0.1 * np.sin(11.0 * t) + 0.08 * np.sin(23.7 * t + 1.3)
        level = float(light * opacity * flicker * min(1.6, scale))
        if level > uniforms.get("flash", 0.0):
            uniforms["flash"] = level
            uniforms["burst"] = tuple(o + V(0, 0.9 * scale, 0))


@_particles
def confetti(m, t, o, *, yaw=0, scale=1, opacity=1, count=150, span=7, height=8, burst=None, colors=("#ff5c8a", "#ffd23f", "#3ec1d3", "#7bd389", "#b388ff", "#ff8c42")):
    """Celebration · Tumbling paper falling through a box above o. Pass burst seconds for a cannon pop."""
    _check(span=span, height=height)
    air = _air()
    n = int(count)
    a, b, c, d, e = _rng(341, 5, n)
    tint = [colors[i % len(colors)] for i in range(n)]
    if burst is None:
        fall = (b - t * (0.1 + 0.07 * d)) % 1
        p = np.stack(
            ((a - 0.5) * span + 0.4 * np.sin(1.9 * t + 30 * d), fall * height, (c - 0.5) * span + 0.4 * np.cos(1.6 * t + 25 * e)),
            1,
        )
        alpha = np.minimum(1, 8 * fall) * np.minimum(1, 8 * (1 - fall))
    else:
        if burst < 0:
            return
        u = burst
        angle = 6.283 * a
        out = (0.5 + 2.6 * np.sqrt(c)) * (1 - np.exp(-1.7 * u)) * span / 7
        rise = (5.5 + 5 * b) * (1 - np.exp(-2.1 * u)) / 2.1 * height / 8 - (0.9 + 0.5 * d) * np.clip(u - 0.3, 0, None) ** 1.35
        p = np.stack((out * np.cos(angle) + 0.25 * np.sin(2 * u + 30 * d), np.maximum(rise, 0.03), out * np.sin(angle)), 1)
        alpha = np.clip(4.5 - 0.9 * u, 0, 1) * np.ones(n)
    air.emit(p, 0.075 + 0.05 * e, alpha, 8, d, color=tint)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def falling_leaves(m, t, o, *, yaw=0, scale=1, opacity=1, count=44, span=11, height=8, colors=("#e07a2f", "#d9a441", "#c8553d", "#a3b547")):
    """Nature · Leaves or petals drifting down in wide lazy swings. Recolor for blossom or autumn."""
    _check(span=span, height=height)
    air = _air()
    n = int(count)
    a, b, c, d, e = _rng(351, 5, n)
    fall = (b - t * (0.055 + 0.04 * d)) % 1
    swing = np.sin(1.3 * t * (0.6 + e) + 30 * d)
    p = np.stack(
        ((a - 0.5) * span + 0.9 * swing, fall * height + 0.12 * np.abs(swing), (c - 0.5) * span + 0.6 * np.cos(0.9 * t + 20 * e)),
        1,
    )
    alpha = np.minimum(1, 10 * fall) * np.minimum(1, 6 * (1 - fall))
    air.emit(p, 0.13 + 0.09 * e, alpha, 9, d * 0.5, color=[colors[i % len(colors)] for i in range(n)])
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def fireflies(m, t, o, *, yaw=0, scale=1, opacity=1, count=34, span=11, height=3.6, color="#d9ff7a"):
    """Nature · Wandering, blinking lights over grass at dusk. o is the ground under the swarm."""
    _check(span=span, height=height)
    air = _air()
    a, b, c, d, e = _rng(361, 5, int(count))
    p = np.stack(
        (
            (a - 0.5) * span + 0.9 * np.sin(0.5 * t + 40 * d) + 0.4 * np.sin(1.3 * t + 17 * e),
            0.5 + b * height + 0.4 * np.sin(0.8 * t + 23 * a),
            (c - 0.5) * span + 0.9 * np.cos(0.43 * t + 31 * e) + 0.4 * np.sin(1.1 * t + 11 * d),
        ),
        1,
    )
    blink = np.clip(np.sin(1.7 * t * (0.6 + 0.8 * d) + 50 * e) * 1.6 + 0.35, 0, 1)
    air.emit(p, 0.13 + 0.05 * d, blink, 5, d, color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def speed_lines(m, t, o, *, yaw=0, scale=1, opacity=1, count=54, length=3.2, span=5.5, speed=26, color="#ffffff"):
    """Motion · Streaks rushing along local +Z around o, clear in the middle. Yaw to match the action."""
    _check(length=length, span=span)
    air = _air()
    a, b, c, d = _rng(371, 4, int(count))
    angle = 6.283 * a
    r = span * (0.2 + 0.3 * np.sqrt(b))
    reach = 4 * length
    z = ((c * reach + t * speed * (0.7 + 0.6 * d)) % reach) - reach / 2
    p = np.stack((r * np.cos(angle), r * np.sin(angle) * 0.75, z), 1)
    half = length * (0.25 + 0.4 * d)
    fade = np.clip(1 - np.abs(z) / (reach / 2), 0, 1)
    air.emit(p, 0.02 + 0.035 * d, np.minimum(1, 3 * fade) * (0.5 + 0.5 * d), 4, d, axis=np.stack((0 * half, 0 * half, -half), 1), color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def impact_burst(m, t, o, *, yaw=0, scale=1, opacity=1, duration=0.6, color="#fff0b8", dust=True):
    """Impact · Pass seconds since contact. A shock ring, flying sparks, a flash and dust, then nothing."""
    _check(duration=duration)
    u = t / duration
    if not 0 <= u < 1:
        return
    air = _air()
    out = 1 - (1 - u) ** 3
    air.emit(V(0, 0, 0), 0.25 + 1.5 * out, (1 - u) ** 1.5, 13, 0.3, color=color)
    air.emit(V(0, 0, 0), 0.9 * (1 - u) + 0.1, (1 - u) ** 3, 6, 0.1, color="#ffffff")
    a, b, c = _rng(381, 3, 22)
    direction = unit(np.stack((np.cos(6.283 * a), 0.25 + 1.1 * b, np.sin(6.283 * a)), 1))
    travel = (0.5 + 1.6 * c[:, None]) * out
    p = direction * travel - np.array([0, 1.4 * u * u, 0])
    air.emit(p, 0.035 + 0.02 * c, (1 - u) ** 1.2, 4, c, axis=direction * (0.3 * (1 - u) + 0.04), color=color)
    if dust:
        d, e = _rng(382, 2, 16)
        q = np.stack((np.cos(6.283 * d), 0.12 + 0.5 * e * out, np.sin(6.283 * d)), 1) * np.array([1.2 * out + 0.2, 1, 1.2 * out + 0.2])
        air.emit(q, 0.22 + 0.5 * out * (0.5 + e), 0.42 * (1 - u), 1, d)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def hearts(m, t, o, *, yaw=0, scale=1, opacity=1, count=12, span=1.5, rise=3.2, color="#ff5c8a"):
    """Emotion · Hearts floating up from o, swelling and fading. Place above a head or between two actors."""
    _check(span=span, rise=rise)
    air = _air()
    a, b, c, d = _rng(391, 4, int(count))
    life = (a + t * (0.26 + 0.16 * b)) % 1
    p = np.stack(
        ((c - 0.5) * span + 0.22 * np.sin(3 * t + 20 * d) * life, life * rise, (d - 0.5) * span * 0.5),
        1,
    )
    grow = np.minimum(1, 5 * life)
    air.emit(p, (0.16 + 0.14 * b) * (0.4 + 0.6 * grow), np.minimum(1, 6 * life) * (1 - life) ** 0.7, 10, d, color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def light_rays(m, t, o, *, yaw=0, scale=1, opacity=1, count=7, length=10, spread=5, direction=(-0.35, -1, 0.25), color="#fff0c2"):
    """Light · Soft shafts falling from o, as through a window, canopy or cloud break."""
    _check(length=length, spread=spread)
    air = _air()
    a, b, c = _rng(401, 3, int(count))
    aim = unit(V(*direction))
    across = unit(np.cross(aim, V(0, 0, 1) if abs(aim[2]) < 0.9 else V(1, 0, 0)))
    start = ((np.arange(int(count)) + 0.5) / int(count) - 0.5 + 0.12 * (a - 0.5))[:, None] * spread * across
    start = start + (b - 0.5)[:, None] * 0.4 * spread * np.cross(aim, across)
    half = length * (0.4 + 0.2 * c) / 2
    breathe = 0.7 + 0.3 * np.sin(0.5 * t + 6.3 * a)
    air.emit(start + aim * half[:, None], 0.45 + 0.6 * b, 0.5 * breathe, 11, a, axis=aim * half[:, None], color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def fog_bank(m, t, o, *, yaw=0, scale=1, opacity=1, count=30, span=16, depth=7, height=1.3, color="#dfe8f2"):
    """Atmosphere · Low drifting mist over the ground at o. Layer two for a thick morning or graveyard."""
    _check(span=span, depth=depth, height=height)
    air = _air()
    a, b, c, d = _rng(411, 4, int(count))
    x = ((a + 0.012 * t * (0.5 + d)) % 1 - 0.5) * span
    p = np.stack((x, height * (0.35 + 0.65 * b) + 0.1 * np.sin(0.4 * t + 9 * d), (c - 0.5) * depth), 1)
    edge = np.clip(1 - np.abs(x) / (span / 2), 0, 1)
    air.emit(p, height * (1.3 + 1.4 * d), 0.34 * np.minimum(1, 4 * edge), 12, d, color=color)
    _place(m, air, o, rot(yaw), scale, opacity)


@_particles
def emergency_lights(m, t, o, *, yaw=0, scale=1, opacity=1, count=6, reach=7, rate=1.15, colors=("#3f7dff", "#ff4a3d")):
    """Light · Alternating blue and red flash sweeping from a patrol car or ambulance at o. Decorative, without relighting."""
    _check(reach=reach, rate=rate)
    air = _air()
    n = int(count)
    seed = _rng(421, n)
    for j, color in enumerate(colors):
        beat = np.cos(2 * np.pi * rate * t + np.pi * j)
        level = max(0.0, beat) ** 0.6
        if level <= 0.01:
            continue
        side = V(0.45 * (2 * j - 1), 0, 0) if len(colors) > 1 else V(0, 0, 0)
        turn = 2 * np.pi * (np.arange(n) / n + 0.35 * rate * t * (1 if j % 2 else -1))
        aim = unit(np.stack((np.cos(turn), 0.38 + 0.3 * seed, np.sin(turn)), 1))
        half = reach * (0.34 + 0.16 * seed)[:, None] * aim
        air.emit(side + half, 0.34 + 0.3 * seed, 0.5 * level, 11, seed, axis=half, color=color)
        air.emit(side + V(0, 0.1, 0), 0.22 * reach, 0.5 * level, 5, 0.3 + 0.1 * j, color=color)
        air.emit(side + V(0, 0.1, 0), 0.05 * reach, 0.95 * level, 5, 0.6 + 0.1 * j, color="#ffffff")
    _place(m, air, o, rot(yaw), scale, opacity)
