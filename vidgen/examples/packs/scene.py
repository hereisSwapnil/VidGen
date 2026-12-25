"""Seven standalone demonstrations. Pass the chosen key to build(clock, key)."""

from math import sin, pi

from engine import characters as cast, props, effects, environments as sets
from engine.core import V, ease
from engine.camera import Shot
from engine.asset_geometry import Frame
from engine.scene import Scene


def airplane_window(m, t, u):
    gap = 0.07 + 0.63 * ease(0.08, 0.75, u)
    props.window_pressure_layers(m, V(0, 0.42, 0), gap=gap)
    effects.air_pressure_arrows(m, t, V(0, 0.68, 0), yaw=-pi / 2, scale=0.73)
    props.cabin_pressure_gauge(m, V(0, -0.54, 0.1), scale=0.57, level=0.36 + 0.34 * u)


def supermarket(m, t, u):
    props.supermarket_shelf(m, V(0, 0, -1.1), scale=0.91)
    props.promotional_sign(m, V(0, 2.9, -1.26), scale=0.82)
    x = 1.1 - 2 * ease(0.1, 0.84, u)
    cart = props.shopping_cart(m, V(x, 0, 0.88), yaw=-pi / 2, scale=0.86)
    pos = V(-0.72, 2.04, -0.38) * (1 - ease(0.28, 0.74, u)) + cart["basket"] * ease(
        0.28, 0.74, u
    )
    pos[1] += 0.81 * sin(pi * ease(0.28, 0.74, u))
    props.milk_carton(m, pos, scale=0.81)
    if u < 0.46:
        effects.product_attention(
            m, t, V(-0.72, 1.98, -0.36), scale=0.76, product=False
        )


def fear_response(m, t, u):
    props.brain_model(m, V(0, 2.48, 0), scale=0.78)
    effects.nerve_impulse(m, t, V(0.48, 2.07, 0), scale=0.48, yaw=0)
    effects.heartbeat_pulse(m, t * (1 + u), V(0, 0.35, 0), scale=0.82)
    Frame(m, V(0, 0, 0), 0, 1).line(
        (0, 2.54, -0.18), (0, 1.54, -0.18), 0.035, "#ffc960"
    )
    effects.medical_scan_overlay(m, t, V(0, 0.05, -0.38), scale=1.35)


def password_travel(m, t, u):
    props.login_screen(m, V(0, 3.2, 0), scale=0.65)
    props.server_rack(m, V(0, 0, 0), scale=0.61, units=5)
    Frame(m, V(0, 0, 0), 0, 1).line((0, 3.2, 0), (0, 1.21, 0), 0.035, "#69dce2")
    y = 3.18 - 1.94 * ease(0.19, 0.79, u)
    cast.data_packet(m, t, V(0, y, 0.45), scale=0.55)
    effects.password_lock_animation(m, u * 3, V(0, y + 0.38, 0.51), scale=0.32)


def moving_island(m, t, u):
    sets.ocean(m, V(0, -0.01, 0), scale=1.56)
    effects.island_movement(m, 3 * u, V(0, 0, 0), scale=0.6, distance=3)
    props.survey_marker(m, V(-2, 0, 0.63), scale=0.6)
    for i in range(9):
        x = 2.6 * sin(i * 4)
        Frame(m, V(0, 0, 0), 0, 1).ball(
            (x, 0.015, 2.12 + 0.33 * sin(t + i)), (0.36, 0.017, 0.066), "#80dff2"
        )


def procrastination(m, t, u):
    props.desk(m, V(0, 0, 0))
    props.todo_list(m, V(-0.72, 1.5, 0), scale=0.76, completed=int(u > 0.87))
    if u >= 0.72:
        props.smartphone_notification(m, V(0.68, 1.5, 0.1), scale=1.044)
    effects.time_lapse_clock(m, t, V(0, 3.12, -0.23), scale=1.2)
    if u < 0.72:
        effects.distraction_particles(m, t, V(0.68, 1.268, 0.1), scale=0.58)
    effects.progress_animation(
        m, max(0, u - 0.69), V(0, 0.72, 0.89), scale=0.86, duration=1
    )


def tardigrade(m, t, u):
    sets.moss_surface(m, V(0, 0, 0), scale=1.2)
    curl = ease(0.17, 0.53, u) - ease(0.67, 0.96, u)
    cast.tardigrade(m, t, V(0.36 - 0.7 * u, 0.01, 0), yaw=-0.91, scale=1.06, curl=curl)
    for d in (-1, 1):
        props.water_droplet(
            m,
            V(d * (0.99 + 0.45 * curl), 0.68 + 0.78 * curl, 0.06),
            scale=0.36 - 0.31 * curl,
        )


# Target, camera distance, elevation, initial and final azimuth, cue.
DEMOS = {
    "airplane_window": (
        airplane_window,
        1.01,
        5.17,
        0.14,
        -0.32,
        -0.91,
        "air_pressure_release",
    ),
    "supermarket": (supermarket, 1.75, 7.1, 0.23, -0.28, 0.16, "shopping_cart_wheels"),
    "fear_response": (fear_response, 2, 6.83, 0.04, -0.15, 0.17, "heartbeat_fast"),
    "password_travel": (
        password_travel,
        2.16,
        5.62,
        0.025,
        -0.22,
        0.23,
        "data_transmission_pulse",
    ),
    "moving_island": (moving_island, 0.42, 10.52, 0.33, -0.16, 0.19, "boat_engine"),
    "procrastination": (
        procrastination,
        2.18,
        6.53,
        0.12,
        -0.25,
        0.19,
        "clock_ticking",
    ),
    "tardigrade": (tardigrade, 0.7, 5.71, 0.22, -0.18, 0.33, "small_creature_movement"),
}


def build(clock, key="airplane_window"):
    from math import cos

    draw, y, d, e, a, b, cue = DEMOS[key]
    end = clock.length

    def camera(t, angle):
        return (t, (d * sin(angle), y + e * d, d * cos(angle)), (0, y, 0), 59)

    shot = Shot(key, 0, [camera(0, a), camera(end, b)])

    def world(m):
        f = Frame(m, V(0, 0, 0), 0, 1)
        if key == "moving_island":
            f.box((0, -0.25, 0), (100, 0.44, 100), "#187eae")
        elif key == "tardigrade":
            f.box((0, -0.32, 0), (60, 0.6, 60), "#728a3d")
        else:
            f.box((0, 2, -5), (48, 32, 0.16), "#203451")
            f.box(
                (0, -0.69 if key == "airplane_window" else -0.09, 0),
                (32, 0.18, 24),
                "#426684",
            )

    def animate(m, t):
        draw(m, t, t / end)

    return Scene(end, [shot], world, animate, cues=[(end * 0.24, cue)], music=0)
