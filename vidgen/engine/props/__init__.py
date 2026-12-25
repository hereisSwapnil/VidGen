"""Portable props. The origin is the center of the supporting surface."""

from ..asset_geometry import hold as hold
from ..asset_geometry import paint, tube
from ..core import V, rot, soften


def gift(m, o, *, yaw=0, size=(0.59, 0.53, 0.54), color="#009889", ribbon="#ffcc3d"):
    """Wrapped box with a raised lid, crossed ribbon and two bow loops."""
    w, h, depth = size
    if min(size) <= 0:
        raise ValueError("Gift dimensions must be positive")
    R = rot(yaw)
    wrap, silk = paint(color), paint(ribbon)
    r = min(w, depth)

    def p(x, y, z):
        return o + R @ V(x, y, z)

    for y, height, extra in [(0.42 * h, 0.84 * h, 0), (0.92 * h, 0.16 * h, 0.04 * r)]:
        a, b = w + extra, depth + extra
        m.box(p(0, y, 0), (a, height, b), *wrap, R)
        m.box(p(0, y, 0), (0.147 * r, height, b + 0.012 * r), *silk, R)
        m.box(p(0, y, 0), (a + 0.012 * r, height, 0.147 * r), *silk, R)
    m.box(p(0, h, 0), (w + 0.04 * r, 0.015 * r, 0.147 * r), *silk, R)
    m.box(p(0, h, 0), (0.147 * r, 0.018 * r, depth + 0.04 * r), *silk, R)
    for d in (-1, 1):
        loop = [
            p(d * x * r, h + y * r, 0)
            for x, y in [(0, 0.05), (0.165, 0.21), (0.32, 0.18), (0.27, 0.078), (0, 0.05)]
        ]
        tube(m, loop, 0.038 * r, silk, R[:, 2], samples=16)
    m.ball(p(0, h + 0.065 * r, 0), (0.091 * r, 0.081 * r, 0.094 * r), *silk, R)


def gift_sack(m, o, *, yaw=0, color="#086653", cord="#ffbf36"):
    """Gathered sack with an asymmetric shoulder and tied neck."""
    R = rot(yaw)
    cloth, tie = paint(color), paint(cord)
    m.shape(
        o,
        *soften(
            [0.005, 0.32, 0.41, 0.44, 0.388, 0.14, 0.114, 0.246, 0.01],
            [0, 0.012, 0.15, 0.405, 0.67, 0.89, 0.95, 1.123, 1.128],
        ),
        *cloth,
        R,
        depth=0.91,
    )
    m.ball(o + R @ V(0.129, 0.439, 0.007), (0.369, 0.386, 0.334), *cloth, R)
    m.ball(o + R @ V(0, 0.916, 0), (0.164, 0.056, 0.151), *tie, R)
    for d in (-1, 1):
        tube(
            m,
            [
                o + R @ V(x * d, y, z)
                for x, y, z in [(0, 0.917, 0.123), (0.132, 0.851, 0.198), (0.161, 0.743, 0.31)]
            ],
            0.021,
            tie,
            R[:, 0],
            samples=8,
        )
from .explainer import table as table
from .explainer import desk as desk
from .explainer import chair as chair
from .explainer import book as book
from .explainer import notebook as notebook
from .explainer import pen as pen
from .explainer import smartphone as smartphone
from .explainer import tablet as tablet
from .explainer import keyboard as keyboard
from .explainer import mouse as mouse
from .explainer import laptop as laptop
from .explainer import monitor as monitor
from .explainer import desktop_computer as desktop_computer
from .explainer import wall_clock as wall_clock
from .explainer import digital_timer as digital_timer
from .explainer import map_board as map_board
from .explainer import globe as globe
from .explainer import clipboard as clipboard
from .explainer import warning_sign as warning_sign
from .explainer import question_mark_sign as question_mark_sign
from .explainer import arrow_pointer as arrow_pointer
from .explainer import chart_graph as chart_graph
from .explainer import timeline as timeline
from .explainer import measurement_ruler as measurement_ruler
from .explainer import magnifying_glass as magnifying_glass

# aviation assets
from .aviation import airplane_seat as airplane_seat
from .aviation import rounded_window_frame as rounded_window_frame
from .aviation import airplane_window as airplane_window
from .aviation import window_pressure_layers as window_pressure_layers
from .aviation import seatbelt as seatbelt
from .aviation import tray_table as tray_table
from .aviation import oxygen_mask as oxygen_mask
from .aviation import overhead_bin as overhead_bin
from .aviation import suitcase as suitcase
from .aviation import passport as passport
from .aviation import boarding_pass as boarding_pass
from .aviation import airport_sign as airport_sign
from .aviation import runway_lights as runway_lights
from .aviation import safety_card as safety_card
from .aviation import cabin_pressure_gauge as cabin_pressure_gauge
# end aviation

# retail assets
from .retail import grocery_product_set as grocery_product_set
from .retail import supermarket_shelf as supermarket_shelf
from .retail import end_cap_display as end_cap_display
from .retail import shopping_basket as shopping_basket
from .retail import shopping_cart as shopping_cart
from .retail import milk_carton as milk_carton
from .retail import price_tag as price_tag
from .retail import barcode as barcode
from .retail import barcode_scanner as barcode_scanner
from .retail import checkout_counter as checkout_counter
from .retail import cash_register as cash_register
from .retail import credit_card as credit_card
from .retail import receipt as receipt
from .retail import refrigerator_case as refrigerator_case
from .retail import shopping_list as shopping_list
from .retail import promotional_sign as promotional_sign
from .retail import sale_sticker as sale_sticker
from .retail import aisle_sign as aisle_sign
from .retail import delivery_box as delivery_box
from .retail import warehouse_pallet as warehouse_pallet
# end retail

# medical assets
from .medical import human_body_mannequin as human_body_mannequin
from .medical import brain_model as brain_model
from .medical import heart_model as heart_model
from .medical import lungs_model as lungs_model
from .medical import stomach_model as stomach_model
from .medical import blood_vessel as blood_vessel
from .medical import nerve_cell as nerve_cell
from .medical import dna_strand as dna_strand
from .medical import cell_membrane as cell_membrane
from .medical import cell_nucleus as cell_nucleus
from .medical import hormone_molecule as hormone_molecule
from .medical import oxygen_molecule as oxygen_molecule
from .medical import medical_monitor as medical_monitor
from .medical import stethoscope as stethoscope
from .medical import syringe as syringe
from .medical import test_tube as test_tube
from .medical import beaker as beaker
from .medical import microscope as microscope
from .medical import x_ray_screen as x_ray_screen
from .medical import mri_screen as mri_screen
# end medical

# digital assets
from .digital import server_rack as server_rack
from .digital import data_center_rack as data_center_rack
from .digital import network_cable as network_cable
from .digital import wifi_router as wifi_router
from .digital import fiber_optic_cable as fiber_optic_cable
from .digital import data_chip as data_chip
from .digital import usb_drive as usb_drive
from .digital import padlock as padlock
from .digital import password_lock as password_lock
from .digital import firewall_wall as firewall_wall
from .digital import cloud_storage as cloud_storage
from .digital import database_cylinder as database_cylinder
from .digital import website_window as website_window
from .digital import login_screen as login_screen
from .digital import encryption_key as encryption_key
from .digital import digital_map as digital_map
# end digital

# nature assets
from .nature import compass as compass
from .nature import geological_map as geological_map
from .nature import rock_sample as rock_sample
from .nature import rock_layer_slice as rock_layer_slice
from .nature import fault_line_model as fault_line_model
from .nature import volcano_model as volcano_model
from .nature import seismograph as seismograph
from .nature import survey_marker as survey_marker
from .nature import telescope as telescope
from .nature import weather_instrument as weather_instrument
# end nature

# habits assets
from .habits import alarm_clock as alarm_clock
from .habits import smartphone_notification as smartphone_notification
from .habits import todo_list as todo_list
from .habits import calendar as calendar
from .habits import couch as couch
from .habits import remote_control as remote_control
from .habits import snack_packet as snack_packet
from .habits import game_controller as game_controller
from .habits import stopwatch as stopwatch
from .habits import progress_bar as progress_bar
from .habits import decision_buttons as decision_buttons
from .habits import reward_badge as reward_badge
# end habits

# micro assets
from .micro import petri_dish as petri_dish
from .micro import water_droplet as water_droplet
from .micro import ice_crystal as ice_crystal
# end micro

# everyday assets
from .everyday import mug as mug
from .everyday import water_bottle as water_bottle
from .everyday import backpack as backpack
from .everyday import ball as ball
from .everyday import door_key as door_key
from .everyday import envelope as envelope
from .everyday import umbrella as umbrella
from .everyday import balloon as balloon
from .everyday import photo_camera as photo_camera
from .everyday import guitar as guitar
from .everyday import trophy as trophy
from .everyday import coin as coin
from .everyday import cash_stack as cash_stack
from .everyday import piggy_bank as piggy_bank
from .everyday import table_lamp as table_lamp
from .everyday import bed as bed
from .everyday import door as door
from .everyday import house_window as house_window
from .everyday import bookshelf as bookshelf
from .everyday import potted_plant as potted_plant
from .everyday import picture_frame as picture_frame
from .everyday import tree as tree
from .everyday import bush as bush
from .everyday import flower as flower
from .everyday import park_bench as park_bench
from .everyday import street_light as street_light
from .everyday import sign_post as sign_post
from .everyday import traffic_light as traffic_light
from .everyday import picket_fence as picket_fence
from .everyday import campfire as campfire
from .everyday import apple as apple
from .everyday import burger as burger
from .everyday import pizza_slice as pizza_slice
from .everyday import birthday_cake as birthday_cake
from .everyday import ice_cream as ice_cream
from .everyday import wrench as wrench
from .everyday import screwdriver as screwdriver
from .everyday import hammer as hammer
from .everyday import crowbar as crowbar
from .everyday import lock_pick as lock_pick
from .everyday import flashlight as flashlight
from .everyday import toolbox as toolbox
from .everyday import duffel_bag as duffel_bag
from .everyday import boots as boots
from .everyday import banknotes as banknotes
from .everyday import dropped_phone as dropped_phone
# end everyday

# animal companions
from .creatures import dog as dog
from .creatures import cat as cat
from .creatures import songbird as songbird
# end animals
