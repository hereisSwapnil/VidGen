from math import pi

from .. import props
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
    WOOD,
)
from .explainer import _room
from . import kit


def bedroom(m, o, *, yaw=0, scale=1, color=BLUE):
    """Habits · Bed, bedside alarm and window."""
    f = _room(m, o, yaw, scale, WHITE)
    kit.rug(f, (0, 1.4), (6.4, 3.2), kit.shade(color, 0.45))
    # bed: frame, headboard, mattress, folded duvet and pillows
    f.box((0, 0.51, -0.61), (3.97, 1.02, 5.29), WOOD, finish="wood")
    f.box((0, 1.5, -3.2), (4.3, 3.0, 0.24), WOOD, finish="wood")
    f.box((0, 1.6, -3.06), (3.7, 2.3, 0.1), kit.shade(color, 0.3), finish="fabric")
    f.box((0, 1.11, -0.61), (4, 0.21, 5.31), WHITE, finish="fabric")
    f.box((0, 1.3, 0.05), (4, 0.16, 4.04), color, finish="fabric")
    f.box((0, 1.4, -1.75), (4.04, 0.14, 0.7), kit.shade(color, 0.5), finish="fabric")
    for d in (-1, 1):
        f.ball((d * 0.94, 1.35, -2.56), (0.82, 0.21, 0.51), WHITE, finish="fabric")
    f.place(props.table, (-3.5, 0, -2.26), 0.74)
    f.place(props.alarm_clock, (-3.5, 1.11, -2.26))
    # window with a view, curtains, bedside lamp, wardrobe and a plant
    f.box((2, 3, -3.75), (3, 2.36, 0.13), SKY, finish="lit")
    f.box((2, 2.05, -3.72), (3, 0.5, 0.14), "#7cc47a", finish="lit")
    for x, w, h in ((2, 3.2, 0.12), (2, 0.08, 2.4)):
        f.box((x, 3, -3.66), (w, h, 0.1), WHITE)
    for y in (1.82, 4.18):
        f.box((2, y, -3.64), (3.3, 0.12, 0.16), WHITE)
    for d in (-1, 1):
        f.box((2 + d * 1.75, 2.9, -3.58), (0.5, 2.9, 0.1), kit.shade(color, 0.2), finish="fabric")
    f.box((4.9, 2.0, -3.3), (1.8, 4.0, 1.1), WOOD, finish="wood")
    for d in (-1, 1):
        f.box((4.9 + d * 0.44, 2.0, -2.74), (0.8, 3.7, 0.04), kit.shade(WOOD, 0.12), finish="wood")
        f.ball((4.9 + d * 0.1, 2.0, -2.7), 0.05, GOLD, finish="metal")
    kit.lamp(f, (-5.0, 0, -3.1), 3.3)
    kit.plant(f, (5.2, 0, -1.3), 1.5)


def home_office(m, o, *, yaw=0, scale=1, color=GREEN):
    """Habits · Work desk with laptop, wall calendar and couch."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, WHITE)
    f.place(props.couch, (2.6, 0, -2), color=color)
    f.place(props.desk, (-2.43, 0, -1.68))
    f.place(props.laptop, (-2.63, 1.5, -1.68))
    f.place(props.calendar, (-2.44, 2.56, -3.8))
    f.place(props.chair, (-2.7, 0, -0.2), yaw=pi)


def study_room(m, o, *, yaw=0, scale=1, color=WOOD):
    """Habits · Reading desk with stacked books and task sheet."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, "#f5d9a8")
    f.place(props.desk, (0, 0, -1.3), color=color)
    for i in range(5):
        f.place(
            props.book,
            (0.86, 1.5 + 0.183 * i, -1.3),
            yaw=0.17 * i,
            color=RED if i % 2 else BLUE,
        )
    f.place(props.notebook, (-0.52, 1.5, -1.3))
    f.place(props.todo_list, (0, 2, -3.81))
    f.place(props.chair, (-0.56, 0, 0.3), yaw=pi)


def digital_control_room(m, o, *, yaw=0, scale=1, color=GREEN):
    """Habits · Three task displays on a dark console wall."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, INK)
    for i in (-1, 0, 1):
        f.place(
            props.progress_bar, (3.61 * i, 3, -3.72), value=0.58 + i * 0.23, color=color
        )
        f.place(props.desk, (3.61 * i, 0, -1.81), color=STEEL)
        f.place(props.monitor, (3.61 * i, 1.5, -1.81))


def abstract_brain_room(m, o, *, yaw=0, scale=1, color="#774385"):
    """Habits · Brain model flanked by concentric thought rings."""
    f = Frame(m, o, yaw, scale)
    f = _room(m, o, yaw, scale, color)
    f.place(props.brain_model, (0, 0, -1.9), 2.52)
    for d in (-1, 1):
        for r in (0.49, 0.94, 1.42):
            f.ring((3.77 * d, 2.6, -3.69), r, 0.033, GOLD)


def habit_loop_space(m, o, *, yaw=0, scale=1, color=BLUE):
    """Habits · Three stations around a circular diagram."""
    f = Frame(m, o, yaw, scale)
    f.ring((0, 2.31, 0), 2, 0.083, color)
    f.place(props.alarm_clock, (-1.74, 0.61, 0.1))
    f.place(props.todo_list, (0, 3.49, 0.1))
    f.place(props.reward_badge, (1.74, 0.61, 0.1))
