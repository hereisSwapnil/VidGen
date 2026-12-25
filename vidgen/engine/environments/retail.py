from math import pi

from .. import props
from ..asset_geometry import Frame
from ..details import (
    BLUE,
    GOLD,
    GREEN,
    INK,
    SKY,
    STEEL,
    WHITE,
    WOOD,
)
from .explainer import _room


def supermarket_entrance(m, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Open entry doors with cart bay."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, color)
    for d in (-1, 1):
        f.box((d * 3.9, 2, -3.72), (3.9, 4, 0.16), SKY)
        f.box((d * 1.94, 2, -3.42), (0.12, 4, 0.16), INK)
        f.place(props.shopping_cart, (d * 3.2, 0, 0), color=color)
    f.box((0, 2, -3.77), (3.8, 4, 0.12), INK)
    f.place(props.promotional_sign, (0, 4, -3.52), 1.29)


def supermarket_aisle(m, o, *, yaw=0, scale=1, color=BLUE):
    """Retail · Two parallel shelves leave the central lane free."""
    f = Frame(m, o, yaw, scale)
    f.box((0, -0.07, 0), (7, 0.14, 8), STEEL)
    for d in (-1, 1):
        for z in (-2, 2):
            f.place(
                props.supermarket_shelf, (d * 2.78, 0, z), yaw=-d * pi / 2, color=color
            )
    f.place(props.aisle_sign, (0, 3, -2), color=color)


def dairy_aisle(m, o, *, yaw=0, scale=1, color=SKY):
    """Retail · Refrigerated wall with shelf tags."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, WHITE)
    for x in (-4, 0, 4):
        f.place(props.refrigerator_case, (x, 0, -2.8), 0.97, color=color)
    f.place(props.shopping_basket, (1, 0, 1))


def checkout_area(m, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Two staffed positions with space for queues."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, WHITE)
    for x in (-4, 0, 4):
        f.place(
            props.promotional_sign, (x, 2.44, -3.78), 1.06, percent=int(25 + 2.5 * x)
        )
    for i, x in enumerate((-2.7, 2.7)):
        f.place(props.shopping_basket, (x + 0.4, 0, 1.62), 0.88, color=color)
        f.place(props.barcode_scanner, (x + 0.76, 1.58, 0.28), 0.66)
        f.place(props.checkout_counter, (x, 0, 0), color=color)
        f.place(props.aisle_sign, (x, 3, 0), color=color, aisle=i + 1)
        f.place(props.grocery_product_set, (x - 0.7, 1.58, 0))


def warehouse_stockroom(m, o, *, yaw=0, scale=1, color=WOOD):
    """Retail · Pallet stacks at the rear with open picking space."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, STEEL)
    for i, x in enumerate((-3.6, 0, 3.6)):
        f.place(props.warehouse_pallet, (x, 0, -2))
        for j in range(i + 1):
            for d in (-1, 1):
                f.place(
                    props.delivery_box,
                    (x + d * 0.68, 0.38 + 0.985 * j, -2),
                    color=color,
                )


def grocery_loading_dock(m, o, *, yaw=0, scale=1, color=GOLD):
    """Retail · Raised loading platform and shutter. Floor anchor at truck level."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, INK)
    f.box((0, 0.52, -1.8), (12, 1.04, 4.1), STEEL)
    for y in range(10):
        f.box((0, 1.26 + 0.38 * y, -3.71), (6, 0.35, 0.12), WHITE)
    for d in (-1, 1):
        f.box((d * 3.23, 2.97, -3.7), (0.34, 3.86, 0.16), color)
        f.place(props.delivery_box, (d * 3, 1.04, -0.8))
