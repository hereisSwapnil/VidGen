"""The Red Scarf. Times come from the current Kokoro take."""

from math import sin, pi
import numpy as np
from engine.characters import CharacterSpec, pose
from engine.animation import turn, gesture, walk
from engine.camera import Shot
from engine.scene import Scene
from engine.core import V, ease, lerp
from engine.environments import terrain, pine, house, bank

june = CharacterSpec(
    "June",
    "knit",
    skin="#ffbd90",
    hat="#ffbb25",
    body="#136675",
    clothes="#fff0ba",
    ratio=1.07,
    band=(1.03, 1.11),
)
theo = CharacterSpec(
    "Theo",
    "swept",
    skin="#dc905c",
    body="#56489a",
    clothes="#ffc240",
    hair="#321e2c",
    ratio=1.06,
    band=(1.02, 1.10),
)


def world(m):
    x = np.linspace(-45, 45, 64)
    terrain(m, x, x, lambda a, b: 0)
    house(m, V(-2, 0, -11), 6, 5, 0.56)
    for i in range(30):
        side = (-1) ** i
        pine(
            m,
            V(side * (5.65 + 1.25 * sin(i * 2.4) + i * 0.12), 0, 5 - i * 0.88),
            5.8 + 2 * sin(i * 8),
            i,
        )
    for i in range(8):
        bank(m, V((-1) ** i * 2.9, -0.3, 4 - i * 1.52), (1.3, 0.75, 1.3))
    m.box(V(0.22, 1.25, 0.36), V(0.29, 2.6, 0.29), 44)
    m.ball(V(0.22, 2.56, 0.36), (0.23, 0.11, 0.23), 68)


shader = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
 if(k==80) col=vec3(.99,.034,.075)*(.84+.16*nl)+grit*.035;
 if(k==81) col=vec3(.67,.74,.84);
}
"""


def build(clock):
    b = clock.start
    laugh, storm, turning, red, home = map(b, ("laugh", "storm", "turn", "red", "home"))
    tie = clock.word("hook", "scarf") + 0.36
    end = clock.length

    def shot(name, a, z, eye, aim, fov, last, finish, lens, light="dawn"):
        return Shot(
            name,
            a,
            [(a, eye, aim, fov), (z, last, finish, lens)],
            light=light,
            sd=0.26,
            shadow=((0, 0, -4), 21),
        )

    shots = [
        shot(
            "knot",
            0,
            laugh,
            (-0.28, 2.5, 4.81),
            (-0.12, 2.24, 0),
            44,
            (0.44, 2.3, 4.78),
            (-0.14, 2.3, 0),
            43,
            "dusk",
        ),
        shot(
            "tease",
            laugh,
            storm,
            (2.1, 2.8, 5.2),
            (0.95, 2.43, 0),
            42,
            (1.86, 2.47, 3.8),
            (1.21, 2.56, 0),
            40,
            "dusk",
        ),
        shot(
            "snow",
            storm,
            turning,
            (3, 6.4, 9),
            (0, 1, -1),
            52,
            (1, 8, 7),
            (0, 0.8, -1),
            59,
            "night",
        ),
        shot(
            "lost",
            turning,
            red,
            (0.97, 2.9, 1.55),
            (-0.16, 2.61, 5),
            47,
            (-0.58, 2.7, 1.62),
            (0, 2.64, 5),
            44,
            "alpine",
        ),
        shot(
            "color",
            red,
            home,
            (0.7, 2.53, 4.04),
            (0.47, 2.18, 0.3),
            35,
            (0.1, 2.32, 3.52),
            (0.48, 2.21, 0.31),
            39,
        ),
        shot(
            "return",
            home,
            end,
            (1.8, 3.25, 10),
            (-0.82, 1.99, 0),
            49,
            (1.8, 4.8, 8.6),
            (-1, 2.36, -5),
            52,
        ),
    ]

    def animate(m, t):
        night = m.shot == "snow"
        snow = ease(storm, turning - 0.15, t)
        if night or t < storm:
            for i in range(18):
                m.ball(
                    V(-0.76 + 0.17 * (-1) ** i, 0.006 - snow * 0.08, i * 0.61 - 6),
                    (0.105, 0.024, 0.22),
                    81,
                )
        if t < storm:
            u = ease(0.25, tie, t)
            place = lerp(V(-0.48, 1.63, 0.53), V(0.2, 2.23, 0.55), u)
            hand = lerp(place, V(-0.3, 1.47, 0.22), ease(tie + 0.18, laugh, t))
            pose(
                m,
                t,
                june,
                V(-0.67, 0, 0),
                yaw=0.49,
                hands=[None, hand],
                turn=turn(t, tie, laugh, 0.24, 0.85),
                nod=0.14 * (1 - u),
                expression="determined" if t < tie else "smile",
            )
            g = gesture(t, laugh, storm)
            pose(
                m,
                t,
                theo,
                V(1.32, 0, 0),
                yaw=-0.5,
                turn=-0.18 * g,
                nod=g * (0.18 * sin(15 * t) - 0.16),
                hands=[V(0.86, 1.39 + 1.18 * g, 0.4), None],
                expression="squint" if g > 0.52 else "smile",
            )
        elif m.shot == "lost":
            g = gesture(t, turning, red)
            pose(
                m,
                t,
                theo,
                V(0, 0, 5),
                yaw=pi,
                turn=turn(t, turning, red, -0.7, 0.6),
                hands=[None, V(-0.48, 1.46 + 1.5 * g, 4.5)],
                expression="surprised" if t > red - 0.83 else "sad",
            )
        elif m.shot == "return":
            for j, actor in enumerate((theo, june)):
                walk(
                    m,
                    t - home,
                    actor,
                    V(-0.58 - j * 1.14, 0, 2.3 - j * 0.76),
                    yaw=pi + 0.04,
                    cadence=2.25,
                    stride=0.84,
                    turn=-0.23,
                    expression="smile",
                    wave=gesture(t, home + 0.3, end) if j else 0,
                )
        if t >= storm:
            m.air.snow(m.eye, t, count=3800 if night else 570)
            m.ball(V(0.22, 2.55, 0.36), (0.3, 0.09 + 0.13 * snow, 0.28), 68)
        # The moving end follows the mitten until the knot seats on the post.
        knot = place if t < tie else V(0.22, 2.23, 0.55)
        if t >= tie:
            m.box(V(0.22, 2.24, 0.36), V(0.41, 0.25, 0.39), 80)
        m.ball(knot, (0.15, 0.14, 0.12), 80)
        for i in range(2):
            a = knot
            for k in range(1, 16):
                u = k / 15
                wind = 0.56 + 0.17 * sin(t * 4 - 3 * u + i * 0.7)
                q = knot + V(
                    u * (0.22 + wind * u + i * 0.17),
                    -u * (0.98 - i * 0.36) + u * u * 0.22,
                    0.07 * sin(4 * u - t * 3) + 0.04 * i,
                )
                m.rod(a, q, 0.093 - i * 0.018, 80)
                m.ball(q, 0.093 - i * 0.018, 80, n=10, m=7)
                a = q

    return Scene(
        end,
        shots,
        world,
        animate,
        cast=(june, theo),
        shader=shader,
        cues=[
            (tie, "click"),
            (storm + 0.1, "wind"),
            (turning - 0.9, "wind"),
            (clock.word("red", "red"), "chime"),
        ]
        + [(home + i / 2.25, "step") for i in range(6) if home + i / 2.25 < end],
    )
