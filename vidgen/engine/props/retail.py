from math import pi

import numpy as np

from .. import props
from ..asset_geometry import Frame
from ..core import roll, tilt
from ..details import BLUE, GOLD, GREEN, INK, RED, SKY, STEEL, WHITE, WOOD, panel, wheel
from ..props.explainer import digits


def _goods(f, x, y, z, i, c):
    if i % 3 == 0:
        f.cylinder((x, y, z), 0.151, 0.45, c)
        f.cylinder((x, y + 0.45, z), 0.15, 0.03, STEEL)
    else:
        f.box((x, y + 0.28, z), (0.32, 0.56, 0.31), c)
    f.box((x, y + 0.26, z + 0.154), (0.226, 0.145, 0.014), WHITE)
    f.box((x, y + 0.26, z + 0.165), (0.14, 0.042, 0.01), INK)


def grocery_product_set(m, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Three cartons and cans. Place on a shelf."""
    f = Frame(m, o, yaw, scale)
    for i, c in enumerate((color, RED, GOLD)):
        _goods(f, (i - 1) * 0.39, 0, 0, i, c)


def supermarket_shelf(m, o, *, yaw=0, scale=1, color=BLUE, stocked=True):
    """Retail · Four levels of stock. Disable stocked for custom products."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 1.55, -0.37), (3.9, 3.1, 0.1), color)
    for i in range(4):
        y = i * 0.76 + 0.14
        f.box((0, y, 0), (4, 0.13, 0.95), WHITE)
        f.box((0, y, 0.48), (4, 0.1, 0.03), color)
        for j in range(9):
            if stocked:
                _goods(
                    f,
                    (j - 4) * 0.418,
                    y + 0.065,
                    0.19,
                    i + j,
                    (GOLD, RED, BLUE, GREEN)[(i + j // 3) % 4],
                )
            if j % 3 == 1:
                f.box(((j - 4) * 0.418, y, 0.5), (0.32, 0.085, 0.02), GOLD)
    return {"levels": [f.point((0, 0.205 + 0.76 * i, 0)) for i in range(4)]}


def end_cap_display(m, o, *, yaw=0, scale=1, color=RED):
    """Retail · Feature gondola with overhead sale banner."""
    f = Frame(m, o, yaw, scale)
    f.place(supermarket_shelf, (0, 0, 0), 0.75, color=color)
    f.place(promotional_sign, (0, 2.32, -0.24), 1.33, color=color)


def shopping_basket(m, o, *, yaw=0, scale=1, color=RED):
    """Retail · Slotted handbasket. Grip at raised handle."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.04, 0), (1.29, 0.08, 0.83), color)
    for d in (-1, 1):
        f.box((0, 0.63, d * 0.4), (1.34, 0.08, 0.062), color)
        f.box((d * 0.63, 0.34, 0), (0.08, 0.62, 0.83), color)
        for x in np.linspace(-0.57, 0.57, 10):
            f.box((x, 0.34, d * 0.4), (0.062, 0.56, 0.044), color)
    f.path(
        [(-0.62, 0.61, 0), (-0.52, 1.06, 0), (0.52, 1.06, 0), (0.62, 0.61, 0)],
        0.044,
        INK,
    )
    return {"grip": f.point((0, 1.06, 0))}


def shopping_cart(m, o, *, yaw=0, scale=1, color=RED):
    """Retail · Rolling wire trolley with rear handle and basket anchor."""
    f = Frame(m, o, yaw, scale)
    for d in (-1, 1):
        for z in (-0.67, 0.67):
            wheel(f, d * 0.48, 0.15, z, 0.15)
        f.path(
            [(d * 0.48, 0.24, 0.67), (d * 0.48, 0.24, -0.67), (d * 0.48, 1.6, -0.94)],
            0.05,
            INK,
        )
        for z in np.linspace(-0.66, 0.66, 9):
            f.line((d * 0.5, 0.75, z), (d * 0.5, 1.51, z), 0.022, STEEL)
        for y in (0.77, 1.15, 1.51):
            f.line((d * 0.5, y, -0.7), (d * 0.5, y, 0.7), 0.033, STEEL)
            f.line((-0.5, y, d * 0.7), (0.5, y, d * 0.7), 0.033, STEEL)
    f.box((0, 0.76, 0), (1, 0.08, 1.4), STEEL)
    f.line((-0.55, 1.6, -0.94), (0.55, 1.6, -0.94), 0.062, color)
    return {"handle": f.point((0, 1.6, -0.94)), "basket": f.point((0, 0.8, 0))}


def milk_carton(m, o, *, yaw=0, scale=1, color=BLUE):
    """Retail · Gable-top milk carton with cap."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.36, 0), (0.42, 0.72, 0.42), WHITE)
    f.box((0, 0.31, 0), (0.43, 0.37, 0.43), color)
    for d in (-1, 1):
        f.box((0, 0.81, 0.1 * d), (0.42, 0.038, 0.29), color, tilt(0.76 * d))
    f.box((0, 0.94, 0), (0.42, 0.08, 0.028), WHITE)
    f.ball((0, 0.31, 0.217), (0.11, 0.136, 0.012), WHITE)
    f.ball((0.09, 0.84, 0.127), 0.064, RED)


def price_tag(m, o, *, yaw=0, scale=1, color=GOLD, price=49):
    """Retail · Shelf label with adjustable whole-unit price."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.32, 0), (1.3, 0.64, 0.04), color)
    digits(f, str(price), 0.32, 0.41, INK, 0.04)


def barcode(m, o, *, yaw=0, scale=1, color=INK):
    """Retail · Illustrative bars with quiet margins. Decorative only."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.33, 0), (1.41, 0.66, 0.034), WHITE)
    for i in range(26):
        f.box(
            ((i - 12.5) * 0.049, 0.33, 0.024),
            (0.014 + 0.008 * (i * i % 5), 0.51 + 0.06 * (i % 3 == 0), 0.017),
            color,
        )


def barcode_scanner(m, o, *, yaw=0, scale=1, color=RED):
    """Retail · Handheld scan gun. Beam exits front aperture."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.34, 0), (0.23, 0.67, 0.23), INK, tilt(-0.19))
    f.box((0, 0.73, 0.11), (0.47, 0.34, 0.58), color)
    f.box((0, 0.73, 0.408), (0.4, 0.23, 0.035), INK)
    f.box((0, 0.73, 0.43), (0.33, 0.046, 0.022), RED)
    return {"grip": f.point((0, 0.31, 0)), "beam": f.point((0, 0.73, 0.45))}


def checkout_counter(m, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Counter with inset conveyor. Top anchor on belt."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.73, 0), (4.4, 1.46, 1.5), color)
    f.box((0, 1.5, 0), (4.51, 0.08, 1.6), STEEL)
    f.box((-0.56, 1.56, 0), (3.18, 0.04, 1.4), INK)
    f.place(cash_register, (1.54, 1.54, 0), 0.81)
    return {"belt": f.point((-0.56, 1.58, 0))}


def cash_register(m, o, *, yaw=0, scale=1, color=INK):
    """Retail · Till with keypad and customer display."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.19, 0), (1.21, 0.38, 0.91), color)
    f.box((0, 0.2, 0.46), (0.96, 0.16, 0.04), STEEL)
    f.place(props.keyboard, (0, 0.38, 0.19))
    f.box((0, 0.61, -0.28), (0.1, 0.55, 0.1), STEEL)
    panel(f, 0, 0.93, -0.28, 1.07, 0.61, GREEN)


def credit_card(m, o, *, yaw=0, scale=1, color=BLUE):
    """Retail · Unbranded card with chip and masked number."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.29, 0), (0.94, 0.58, 0.04), color)
    f.box((-0.27, 0.35, 0.03), (0.16, 0.12, 0.016), GOLD)
    for i in range(4):
        f.box(((i - 1.5) * 0.2, 0.17, 0.03), (0.15, 0.04, 0.017), WHITE)


def receipt(m, o, *, yaw=0, scale=1, color=WHITE):
    """Retail · Itemized till slip with subtotal rule."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.64, 0), (0.65, 1.28, 0.022), color)
    for i in range(8):
        f.box(
            (-0.12, 1.12 - i * 0.106, 0.016), (0.31 - 0.04 * (i % 3), 0.027, 0.011), INK
        )
        f.box((0.21, 1.12 - i * 0.106, 0.016), (0.1, 0.027, 0.011), INK)
    f.box((0, 0.23, 0.016), (0.55, 0.055, 0.011), INK)


def refrigerator_case(m, o, *, yaw=0, scale=1, color=SKY):
    """Retail · Chilled display with four rows of milk."""
    f = Frame(m, o, yaw, scale)
    f.place(supermarket_shelf, (0, 0, 0), color=color, stocked=False)
    for i in range(4):
        for j in range(7):
            f.place(
                milk_carton, ((j - 3) * 0.52, 0.205 + i * 0.76, 0.14), 0.72, color=color
            )
    for d in (-1, 1):
        f.box((d * 2, 1.65, 0), (0.11, 3.3, 1), STEEL)
    f.box((0, 3.26, 0), (4, 0.14, 1), WHITE)


def shopping_list(m, o, *, yaw=0, scale=1, color=GREEN):
    """Retail · Grocery checklist with a clipped pencil."""
    f = Frame(m, o, yaw, scale)
    f.place(props.clipboard, (0, 0, 0), color=color)
    f.box((0.38, 0.48, 0.064), (0.046, 0.8, 0.052), GOLD)


def promotional_sign(m, o, *, yaw=0, scale=1, color=RED, percent=25):
    """Retail · Bold discount panel. Use percent for sale amount."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.44, 0), (2.2, 0.88, 0.082), color)
    digits(f, str(percent), 0.44, 0.54, WHITE, 0.06)
    f.line((0.54, 0.21, 0.07), (0.82, 0.65, 0.07), 0.026, GOLD)
    for d in (-1, 1):
        f.ring((0.68 + 0.12 * d, 0.44 - 0.15 * d, 0.07), 0.052, 0.014, GOLD)


def sale_sticker(m, o, *, yaw=0, scale=1, color=RED):
    """Retail · Round sale decal with a raised star."""
    f = Frame(m, o, yaw, scale)
    f.ball((0, 0.48, 0), (0.48, 0.48, 0.036), color)
    for i in range(4):
        f.box((0, 0.48, 0.043), (0.1, 0.65, 0.02), GOLD, roll(i * pi / 4))


def aisle_sign(m, o, *, yaw=0, scale=1, color=GREEN, aisle=4):
    """Retail · Suspended aisle number."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.54, 0), (1.42, 1.08, 0.09), color)
    digits(f, str(aisle), 0.54, 0.73, WHITE, 0.065)
    for d in (-1, 1):
        f.line((d * 0.55, 1.07, 0), (d * 0.55, 1.55, 0), 0.019, INK)


def delivery_box(m, o, *, yaw=0, scale=1, color=WOOD):
    """Retail · Taped shipping carton with barcode label."""
    f = Frame(m, o, yaw, scale)
    f.box((0, 0.49, 0), (1.31, 0.98, 0.97), color)
    f.box((0, 0.49, 0), (0.2, 0.99, 0.98), "#e9c893")
    f.place(barcode, (0.32, 0.49, 0.49), 0.32)
    return {"top": f.point((0, 0.985, 0))}


def warehouse_pallet(m, o, *, yaw=0, scale=1, color=WOOD):
    """Retail · Slatted pallet with forklift channels."""
    f = Frame(m, o, yaw, scale)
    for x in (-1.31, 0, 1.31):
        f.box((x, 0.15, 0), (0.23, 0.3, 2.28), color)
    for z in np.linspace(-1, 1, 7):
        f.box((0, 0.34, z), (3.14, 0.08, 0.28), color)
    return {"deck": f.point((0, 0.38, 0))}
