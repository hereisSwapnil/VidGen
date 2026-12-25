from math import cos, pi, sin

import numpy as np

from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    SKY,
    STEEL,
    WHITE,
)
from ..props.explainer import digits

PINK = "#dc828e"


def human_body_mannequin(m, o, *, yaw=0, scale=1, color=STEEL):
    """Medical · Schematic articulated silhouette. Feet on ground."""
    f = Frame(m, o, yaw, scale)
    joint = INK
    f.ball((0, 3.2, 0), (0.33, 0.42, 0.35), color)
    f.capsule((0, 2.72, 0), (0, 2.86, 0), 0.13, color)
    f.rbox((0, 2.25, 0), (1.0, 0.86, 0.5), color, radius=0.24)
    f.rbox((0, 1.72, 0), (0.78, 0.5, 0.44), color, radius=0.2)
    f.rbox((0, 1.42, 0), (0.86, 0.42, 0.46), color, radius=0.2)
    f.ball((0, 1.95, 0), (0.3, 0.12, 0.2), joint)
    for d in (-1, 1):
        for a, b, c, r in [
            ((0.56 * d, 2.52, 0), (0.74 * d, 1.96, 0), (0.86 * d, 1.42, 0.14), 0.115),
            ((0.24 * d, 1.34, 0), (0.27 * d, 0.76, 0.05), (0.29 * d, 0.16, 0), 0.155),
        ]:
            f.capsule(a, b, r, color, r2=r * 0.86)
            f.capsule(b, c, r * 0.86, color, r2=r * 0.7)
            f.ball(a, r * 1.08, joint)
            f.ball(b, r * 0.9, joint)
        f.ball((0.88 * d, 1.28, 0.17), (0.1, 0.15, 0.08), color)
        f.rbox((0.29 * d, 0.08, 0.1), (0.3, 0.16, 0.56), color, radius=0.08)
        f.ball((0.29 * d, 0.2, 0), 0.11, joint)
    return {"head": f.point((0, 3.2, 0)), "chest": f.point((0, 2.3, 0.26)),
            "abdomen": f.point((0, 1.7, 0.23))}


def brain_model(m, o, *, yaw=0, scale=1, color=PINK):
    """Medical · Paired lobes with folded surface and a short stem."""
    f = Frame(m, o, yaw, scale)
    f.line((0, 0, 0), (0, 0.61, 0), 0.16, STEEL)
    for d in (-1, 1):
        f.ball((d * 0.37, 0.89, 0), (0.48, 0.58, 0.82), color)
        for i in range(7):
            a = i * pi / 6
            f.ball(
                (d * 0.39, 0.86 + 0.38 * sin(a), 0.61 * cos(a)),
                (0.41, 0.27, 0.235),
                color,
            )
        for j in range(4):
            f.ball(
                (d * 0.72, 0.82 + 0.12 * (j % 2), -0.42 + j * 0.29),
                (0.22, 0.28, 0.22),
                color,
            )


def heart_model(m, o, *, yaw=0, scale=1, color=RED):
    """Medical · Stylized heart with branching major vessels."""
    f = Frame(m, o, yaw, scale)
    f.ball((0.06, 0.63, 0), (0.53, 0.6, 0.43), color)
    for d in (-1, 1):
        f.ball((0.24 * d, 0.91, 0), (0.35, 0.39, 0.39), color)
        f.path(
            [(0.19 * d, 1, 0), (0.17 * d, 1.46, 0), (0.46 * d, 1.56, 0)],
            0.117,
            BLUE if d < 0 else RED,
        )
    f.path([(-0.14, 1.13, 0.36), (0.04, 0.77, 0.45), (0.24, 0.41, 0.39)], 0.039, BLUE)


def lungs_model(m, o, *, yaw=0, scale=1, color=PINK):
    """Medical · Two lobes with a branching airway."""
    f = Frame(m, o, yaw, scale)
    f.line((0, 1.88, 0), (0, 1.17, 0), 0.09, STEEL)
    for d in (-1, 1):
        f.ball((d * 0.421, 0.74, 0), (0.39, 0.73, 0.38), color)
        f.path(
            [(0, 1.17, 0.04), (0.31 * d, 0.87, 0.38), (0.43 * d, 0.49, 0.37)],
            0.058,
            WHITE,
        )
        f.line((0.31 * d, 0.87, 0.38), (0.59 * d, 0.69, 0.36), 0.033, WHITE)


def stomach_model(m, o, *, yaw=0, scale=1, color=PINK):
    """Medical · Curved digestive sac with inlet and exit."""
    f = Frame(m, o, yaw, scale)
    f.ball((0.2, 0.75, 0), (0.54, 0.69, 0.35), color)
    f.ball((-0.17, 0.42, 0), (0.51, 0.33, 0.27), color)
    f.path([(0.17, 1.1, 0), (-0.14, 1.46, 0), (-0.14, 1.83, 0)], 0.139, color)
    f.path([(-0.51, 0.44, 0), (-0.75, 0.33, 0), (-0.79, 0.05, 0)], 0.131, GOLD)


def blood_vessel(m, o, *, yaw=0, scale=1, color=RED):
    """Medical · Open hollow tube along local X."""
    f = Frame(m, o, yaw, scale)
    f.line((-1.55, 0.64, 0), (1.55, 0.64, 0), 0.63, color)
    f.line((-1.55, 0.64, 0), (1.55, 0.64, 0), 0.51, "#762640")
    for x in (-1.55, 1.55):
        pts = [
            (x, 0.64 + 0.568 * sin(a), 0.568 * cos(a))
            for a in np.linspace(0, 2 * pi, 29)
        ]
        f.path(pts, 0.066, color)


def nerve_cell(m, o, *, yaw=0, scale=1, color=GOLD):
    """Medical · Branched soma and segmented axon."""
    f = Frame(m, o, yaw, scale)
    f.ball((-1.04, 0.9, 0), 0.35, color)
    for i in range(7):
        a = i * 0.66 + 0.98
        p = (-1.04 + 0.61 * cos(a), 0.9 + 0.61 * sin(a), 0)
        f.line((-1.04, 0.9, 0), p, 0.052, color)
        for d in (-1, 1):
            f.line(
                p,
                (p[0] + 0.28 * cos(a + d * 0.5), p[1] + 0.28 * sin(a + d * 0.5), 0),
                0.027,
                color,
            )
    f.line((-1, 0.9, 0), (1.82, 0.9, 0), 0.038, color)
    for j in range(6):
        f.ball((-0.46 + j * 0.39, 0.9, 0), (0.16, 0.091, 0.095), WHITE)
    for d in (-1, 1):
        f.line((1.82, 0.9, 0), (2.11, 0.9 + 0.29 * d, 0), 0.04, color)


def dna_strand(m, o, *, yaw=0, scale=1, color=BLUE):
    """Medical · Double helix with alternating rungs."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        pts = [
            (0.47 * d * sin(a), a * 0.25, 0.47 * d * cos(a))
            for a in np.linspace(0, 4 * pi, 61)
        ]
        f.path(pts, 0.058, color if d == 1 else RED)
    for a in np.linspace(0, 4 * pi, 21):
        f.line(
            (0.47 * sin(a), a * 0.25, 0.47 * cos(a)),
            (-0.47 * sin(a), a * 0.25, -0.47 * cos(a)),
            0.033,
            GOLD,
        )


def cell_membrane(m, o, *, yaw=0, scale=1, color=BLUE):
    """Medical · Two rows of lipid heads and paired tails."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        for i in range(10):
            x = (i - 4.5) * 0.27
            f.ball((x, 0.5 + d * 0.38, 0), 0.124, color)
            for k in (-1, 1):
                f.line(
                    (x + 0.045 * k, 0.5 + d * 0.33, 0),
                    (x + 0.057 * k, 0.5 + d * 0.03, 0.04),
                    0.022,
                    GOLD,
                )


def cell_nucleus(m, o, *, yaw=0, scale=1, color="#854aa5"):
    """Medical · Nucleus with a nucleolus and shell pores."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.66, 0), 0.64, color)
    f.ball((0.09, 0.68, 0.47), 0.26, PINK)
    for a in np.linspace(0, 2 * pi, 13, endpoint=False):
        f.ball((0.52 * cos(a), 0.66 + 0.52 * sin(a), 0.36), 0.052, WHITE)


def hormone_molecule(m, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Connected molecular schematic."""
    f = Frame(m, o, yaw, scale)
    pts = [
        (0.45 * sin(a), 0.64 + 0.45 * cos(a), 0.17 * sin(2 * a))
        for a in np.linspace(0, 2 * pi, 7)
    ]
    f.path(pts, 0.054, STEEL)
    for i, p in enumerate(pts[:-1]):
        f.ball(p, 0.17, color if i % 2 else GOLD)


def oxygen_molecule(m, o, *, yaw=0, scale=1, color=RED):
    """Medical · Two linked oxygen atoms."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.ball((d * 0.29, 0.39, 0), 0.38, color)


def medical_monitor(m, o, *, yaw=0, scale=1, color=GREEN):
    """Medical · Display with stylized repeating pulse."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.68, 0), (1.84, 1.32, 0.41), INK)
    f.path(
        [
            (x, 0.76 + y, 0.23)
            for x, y in [
                (-0.8, 0),
                (-0.46, 0),
                (-0.31, 0.17),
                (-0.22, -0.27),
                (-0.13, 0.41),
                (0, -0.11),
                (0.12, 0),
                (0.74, 0),
            ]
        ],
        0.019,
        color,
        glow=True,
    )
    digits(f, "72", 0.31, 0.24, WHITE, 0.23)


def stethoscope(m, o, *, yaw=0, scale=1, color=BLUE):
    """Medical · Hanging tubing and chest piece."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.tube(
            [(d * 0.2, 1.64, 0.04), (d * 0.36, 1.6, 0), (d * 0.42, 1.36, 0),
             (d * 0.26, 1.05, 0), (0, 0.84, 0)],
            [0.03, 0.03, 0.032, 0.036, 0.04],
            STEEL,
            samples=24,
            finish="metal",
        )
        f.ball((d * 0.19, 1.64, 0.05), (0.06, 0.06, 0.075), INK)
    f.ball((0, 0.84, 0), 0.06, color)
    f.tube([(0, 0.84, 0), (0, 0.4, 0), (0.1, 0.12, 0), (0.34, 0.14, 0), (0.52, 0.42, 0)],
           0.045, color, samples=28)
    f.drum((0.53, 0.47, 0), 0.17, 0.09, STEEL, axis=(0, 0, 1), finish="metal", n=28)
    f.drum((0.53, 0.47, 0.05), 0.14, 0.02, WHITE, axis=(0, 0, 1), n=24)
    f.torus((0.53, 0.47, 0.05), 0.155, 0.02, INK)
    return {"chest": f.point((0.53, 0.47, 0.07)), "grip": f.point((0, 0.6, 0)),
            "ears": [f.point((-0.19, 1.64, 0.05)), f.point((0.19, 1.64, 0.05))]}


def syringe(m, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Illustrative graduated barrel with plunger."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0.46, 0), 0.15, 0.95, color)
    f.cylinder((0, 1.41, 0), 0.073, 0.39, STEEL)
    for y in (1.4, 1.8):
        f.box((0, y, 0), (0.52, 0.053, 0.15), WHITE)
    f.line((0, 0.01, 0), (0, 0.46, 0), 0.012, STEEL)
    for i in range(7):
        f.box((0, 0.58 + i * 0.1, 0.149), (0.135, 0.017, 0.017), INK)


def test_tube(m, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Stoppered sample vial."""
    f = Frame(m, o, yaw, scale)
    f.cylinder((0, 0.18, 0), 0.169, 1, color)
    f.ball((0, 0.18, 0), 0.169, color)
    f.cylinder((0, 1.14, 0), 0.19, 0.16, RED)
    f.box((0, 0.69, 0.17), (0.2, 0.39, 0.021), WHITE)


def beaker(m, o, *, yaw=0, scale=1, color=SKY, fill=0.6):
    """Medical · Graduated glass beaker holding a colored sample."""
    f = Frame(m, o, yaw, scale)
    h = 0.82 * min(max(fill, 0.05), 0.95)
    f.turned((0, 0, 0), [0.001, 0.44, 0.45, 0.45, 0.001], [0.02, 0.02, 0.06, h, h], color,
             n=32, crisp=True)
    f.turned((0, 0, 0), [0.001, 0.45, 0.47, 0.47, 0.5], [0, 0, 0.04, 0.84, 0.88], "#dff3fa",
             n=32, finish="glass")
    f.torus((0, 0.88, 0), 0.5, 0.022, WHITE, axis=(0, 1, 0))
    f.torus((0, 0.01, 0), 0.45, 0.018, WHITE, axis=(0, 1, 0))
    f.ball((0.52, 0.875, 0), (0.07, 0.02, 0.07), WHITE)
    for i in range(5):
        f.box(
            (0, 0.17 + 0.127 * i, 0.474), (0.24 if i % 2 else 0.15, 0.022, 0.014), WHITE
        )
    return {"surface": f.point((0, h, 0)), "grip": f.point((0, 0.45, 0.47)),
            "top": f.point((0, 0.9, 0))}


def microscope(m, o, *, yaw=0, scale=1, color=WHITE):
    """Medical · Bench microscope with sample stage and eyepiece."""
    f = Frame(m, o, yaw, scale)
    f.rbox((0, 0.11, 0), (1.29, 0.22, 1.58), INK, radius=0.09)
    f.tube([(0, 0.2, -0.5), (0, 1.0, -0.62), (0, 1.75, -0.5), (0, 1.98, 0.02)],
           [0.2, 0.17, 0.17, 0.19], color, axis=(1, 0, 0), samples=24, sides=14)
    f.rbox((0, 0.84, 0.05), (1.14, 0.09, 1.0), INK, radius=0.04)
    for d in (-1, 1):
        f.rbox((d * 0.3, 0.895, 0.05), (0.08, 0.02, 0.5), STEEL, radius=0.01, finish="metal")
        f.drum((d * 0.26, 1.2, -0.56), 0.15, 0.1, BLUE, n=20)
        f.drum((d * 0.33, 1.2, -0.56), 0.08, 0.08, INK, n=16)
    f.rbox((0, 0.89, 0.05), (0.5, 0.012, 0.22), SKY, radius=0.006)
    f.drum((0, 0.4, 0.1), 0.16, 0.2, INK, axis=(0, 1, 0), n=20)
    f.ball((0, 0.5, 0.1), (0.11, 0.03, 0.11), "#fff3c4", finish="glow")
    f.drum((0, 1.72, 0.21), 0.2, 0.12, INK, axis=(0, 1, 0), n=24)
    for a, r in ((0, 0.09), (2.1, 0.07), (4.2, 0.055)):
        x, z = 0.11 * sin(a), 0.21 + 0.11 * cos(a)
        f.drum((x, 1.42 + 0.08 * (a > 0), z), r, 0.46 - 0.16 * (a > 0), STEEL,
               axis=(0, 1, 0), finish="metal", n=16)
    f.capsule((0, 1.78, 0.21), (0, 2.38, 0.63), 0.15, INK)
    f.drum((0, 2.44, 0.67), 0.11, 0.14, STEEL, axis=(0, 0.82, 0.57), finish="metal", n=18)
    return {"stage": f.point((0, 0.885, 0)), "eyepiece": f.point((0, 2.5, 0.71))}


def x_ray_screen(m, o, *, yaw=0, scale=1, color=SKY):
    """Medical · Illustrative rib outlines on a film panel."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1.16, 0), (1.9, 2.32, 0.12), INK)
    f.box((0, 1.2, 0.08), (0.09, 1.85, 0.035), WHITE)
    for i in range(7):
        for d in (-1, 1):
            f.path(
                [
                    (0, 1.98 - 0.213 * i, 0.1),
                    (d * 0.62, 1.9 - 0.213 * i, 0.1),
                    (d * 0.7, 1.75 - 0.213 * i, 0.1),
                    (d * 0.31, 1.66 - 0.213 * i, 0.1),
                ],
                0.028,
                color,
            )


def mri_screen(m, o, *, yaw=0, scale=1, color=STEEL):
    """Medical · Four illustrative axial slices. No patient data."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1.2, 0), (2.4, 2.4, 0.08), INK)
    for x in (-0.57, 0.57):
        for y in (0.62, 1.78):
            f.ring((x, y, 0.08), 0.49, 0.021, WHITE)
            for d in (-1, 1):
                f.ball((x + d * 0.176, y, 0.09), (0.19, 0.39, 0.054), color)
