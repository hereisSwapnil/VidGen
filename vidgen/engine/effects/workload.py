"""Simple, bounded diagrams for competing workloads."""

from math import ceil

from ..asset_geometry import Frame
from ..core import roll, sat


def workload_capacity(m, t, o, *, yaw=0, scale=1, extra=None):
    """Digital · Five capacity slots; striped extra work displaces ordinary work."""
    frame = Frame(m, o, yaw, scale)
    # The default is an illustrative catalog sweep. Episode scenes pass the state.
    extra = t if extra is None else extra
    occupied = ceil(5 * sat(extra))
    frame.box((0, 0.23, 0), (2.98, 0.46, 0.07), "#203335")
    stripe = roll(-0.50)
    for index in range(5):
        x = (index - 2) * 0.56
        is_extra = index >= 5 - occupied
        color = "#e9a45c" if is_extra else "#85cbb2"
        frame.box((x, 0.23, 0.044), (0.48, 0.30, 0.024), color)
        if is_extra:
            for offset in (-0.09, 0.09):
                frame.box(
                    (x + offset, 0.23, 0.064),
                    (0.035, 0.19, 0.012),
                    "#66402d",
                    stripe,
                )
    return {
        "label": frame.point((0, 0.57, 0.08)),
        "work_label": frame.point((-1.38, -0.12, 0.08)),
        "extra_label": frame.point((1.38, -0.12, 0.08)),
    }
