"""Period computing props."""

from ..asset_geometry import Frame
from ..core import tilt


def crt_workstation(
    m, o, *, yaw=0, scale=1, color="#cbbba0", screen_color="#17362b", screen_detail=True
):
    """Digital · Desktop CRT, floppy drive and keyboard. Screen faces +Z."""
    f = Frame(m, o, yaw, scale)
    shadow = "#625a4b"
    trim = "#a6987d"
    keys = "#e6dcc6"

    # Separate low-profile chassis and deep monitor housing.
    f.box((0, 0.035, -0.02), (0.87, 0.07, 0.69), shadow)
    f.box((0, 0.142, -0.015), (1.08, 0.23, 0.83), color)
    f.box((0, 0.143, 0.388), (1.01, 0.165, 0.058), trim)
    f.box((0.233, 0.159, 0.417), (0.375, 0.091, 0.015), shadow)
    f.box((0.233, 0.166, 0.426), (0.292, 0.015, 0.008), "#242621")
    f.box((0.352, 0.135, 0.426), (0.045, 0.022, 0.011), keys)
    f.box((-0.376, 0.151, 0.423), (0.035, 0.016, 0.013), "#79c479")
    f.box((-0.286, 0.151, 0.421), (0.082, 0.037, 0.021), keys)

    f.box((0, 0.278, -0.012), (0.78, 0.075, 0.61), trim)
    f.box((0, 0.654, -0.224), (0.84, 0.61, 0.66), color)
    f.box((0, 0.654, 0.079), (0.97, 0.72, 0.55), color)
    f.box((0, 0.655, 0.337), (0.931, 0.668, 0.124), color)
    f.box((0, 0.67, 0.38), (0.791, 0.527, 0.045), shadow)
    f.box((0, 0.67, 0.381), (0.726, 0.474, 0.046), screen_color)
    for i in range(7):
        x = (i - 3) * 0.064
        f.box((x, 0.964, -0.285), (0.029, 0.009, 0.185), trim)
    f.box((0, 0.552, -0.557), (0.4, 0.182, 0.012), trim)
    for x in (-0.12, 0.12):
        f.box((x, 0.553, -0.565), (0.112, 0.072, 0.013), shadow)
    if screen_detail:
        _screen_preview(f)

    # A detached, slightly sloped keyboard, with molded key groups.
    f.box((0, 0.036, 0.659), (1.04, 0.072, 0.391), trim, tilt(-0.08))
    for row in range(4):
        z = 0.52 + row * 0.062
        for column in range(12):
            x = -0.415 + column * 0.056
            f.box((x, 0.085 - row * 0.005, z), (0.047, 0.021, 0.048), keys)
        for x in (0.309, 0.372, 0.435):
            f.box((x, 0.085 - row * 0.005, z), (0.051, 0.021, 0.048), color)
    f.box((-0.101, 0.066, 0.77), (0.319, 0.021, 0.044), keys)
    return {
        "screen": f.point((0, 0.67, 0.408)),
        "keyboard": f.point((0, 0.095, 0.64)),
    }


def _screen_preview(f):
    """An abstract monochrome prompt for library stills and background props."""
    color = "#81c99a"
    for y, count in ((0.818, 10), (0.748, 7), (0.708, 12), (0.668, 8)):
        for i in range(count):
            f.box((-0.285 + i * 0.037, y, 0.406), (0.023, 0.011, 0.003), color)
    f.box((-0.21, 0.568, 0.406), (0.025, 0.034, 0.003), color)
    f.box((-0.276, 0.568, 0.406), (0.036, 0.009, 0.003), color)
