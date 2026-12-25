from math import sin

from .. import props
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    RED,
    WHITE,
    trail,
)


def customer_path_lines(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Overhead route marker with a turn through an aisle."""
    f = Frame(m, o, yaw, scale)
    return {
        "cursor": trail(
            f,
            [
                (-2, 0.1, -1),
                (-1, 0.1, -1),
                (-1, 0.1, 1),
                (1, 0.1, 1),
                (1, 0.1, -1),
                (2, 0.1, -1),
            ],
            t / 3,
            color,
            0.055,
        )
    }


def product_attention(m, t, o, *, yaw=0, scale=1, color=GOLD, product=True):
    """Retail · Pulsing shelf selection. Set product=False for an empty halo."""
    f = Frame(m, o, yaw, scale)
    if product:
        f.place(props.milk_carton, (0, 0.14, 0))
    f.ring((0, 0.65, 0.12), 0.61 + 0.066 * sin(t * 6), 0.032, color, glow=True)


def price_comparison(m, t, o, *, yaw=0, scale=1, color=GREEN, left=80, right=49):
    """Retail · Two adjustable price labels with a moving comparison arrow."""
    f = Frame(m, o, yaw, scale)
    for d, n in ((-1, left), (1, right)):
        f.place(props.price_tag, (d, 0, 0), price=n, color=RED if d < 0 else color)
    f.place(props.arrow_pointer, (-0.29 + 0.05 * sin(t * 5), 0.18, 0), 0.41, color=INK)


def sales_counter(m, t, o, *, yaw=0, scale=1, color=GREEN, end=384):
    """Retail · Register total climbing over two seconds."""
    f = Frame(m, o, yaw, scale)
    from .explainer import number_counter

    return f.moving(number_counter, t, (0, 0, 0), end=end, duration=2, color=color)


def store_layout(m, o, *, yaw=0, scale=1, color=BLUE):
    """Retail · Plan view with perimeter departments and checkout islands."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.035, 0), (6, 0.07, 4), WHITE)
    for x in (-2, -1, 0, 1, 2):
        f.box((x, 0.25, -0.39), (0.44, 0.43, 2.2), color)
    for x in (-1, 0, 1):
        f.box((x, 0.21, 1.44), (0.74, 0.35, 0.42), GOLD)


def eye_tracking_path(m, t, o, *, yaw=0, scale=1, color=RED):
    """Retail · Moving gaze marker across three products."""
    f = Frame(m, o, yaw, scale)
    f.place(props.grocery_product_set, (0, 0, 0), 2)
    trail(
        f,
        [
            (-0.76, 0.41, 0.48),
            (0.75, 0.9, 0.48),
            (0.1, 0.57, 0.48),
            (-0.76, 0.41, 0.48),
        ],
        t * 0.41,
        color,
        0.024,
    )


def decision_tree(m, t, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Binary decision branches. Follow the highlighted path."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        f.line((0, 2, 0), (d, 1.16, 0), 0.034, INK)
        for k in (-1, 1):
            f.line((d, 1.16, 0), (d + 0.45 * k, 0.28, 0), 0.034, INK)
        for x, y in ((0, 2), (d, 1.16), (d - 0.45, 0.28), (d + 0.45, 0.28)):
            f.ball((x, y, 0), 0.15, color)
    trail(f, [(0, 2, 0.1), (1, 1.16, 0.1), (0.55, 0.28, 0.1)], t * 0.6, GOLD)
