"""An open-front campus computing room for period scenes."""

from .. import props
from ..asset_geometry import Frame


def retro_computer_lab(
    m, o, *, yaw=0, scale=1, color="#425762", furnished=False
):
    """Digital · Quiet period lab with two desks and a clear aisle."""
    f = Frame(m, o, yaw, scale)
    edging = "#293b43"
    f.box((0, -0.085, 0.38), (8.4, 0.17, 6.55), "#6e7e79")
    f.box((0, 1.84, -2.81), (8.4, 3.68, 0.22), color)
    f.box((0, 0.11, -2.668), (8.4, 0.22, 0.083), edging)
    f.box((0, 1.16, -2.665), (8.35, 0.082, 0.075), edging)

    # Two dark panes and an inset sill add location cues away from the main subject.
    f.box((-1.85, 2.48, -2.65), (2.38, 1.16, 0.10), edging)
    for x in (-2.425, -1.275):
        f.box((x, 2.48, -2.587), (1.074, 1.002, 0.038), "#283c54")
        f.box((x, 2.66, -2.564), (1.054, 0.012, 0.018), "#526874")
    f.box((-1.85, 1.887, -2.55), (2.56, 0.10, 0.31), "#90908a")
    f.box((2.67, 2.22, -2.645), (1.44, 1.12, 0.085), "#917e60")
    f.box((2.46, 2.26, -2.59), (0.5, 0.67, 0.025), "#cbbba0")
    f.box((2.95, 2.08, -2.59), (0.33, 0.40, 0.025), "#a3aba0")

    main = (0, 1.0, 0)
    side = (-2.68, 1.0, -0.44)
    _bench(f, main[0], main[2], 2.55)
    _bench(f, side[0], side[2], 1.95)
    if furnished:
        f.place(props.crt_workstation, main)
        f.place(props.crt_workstation, side, 0.85, color="#a99e87")
    return {"desk": f.point(main), "side_desk": f.point(side)}


def _bench(f, x, z, width):
    f.box((x, 0.935, z + 0.08), (width, 0.13, 1.76), "#796447", finish="wood")
    f.box((x, 0.841, z + 0.08), (width - 0.16, 0.14, 1.58), "#394345", finish="metal")
    for end in (-1, 1):
        for depth in (-0.63, 0.66):
            f.box((x + end * (width / 2 - 0.16), 0.43, z + depth),
                  (0.105, 0.86, 0.105), "#394345", finish="metal")
