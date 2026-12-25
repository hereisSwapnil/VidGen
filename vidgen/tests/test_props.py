"""Offline checks for the everyday props, road and water vehicles, and companions."""

import inspect
import unittest

import numpy as np
from engine import props, vehicles
from engine.asset_geometry import Frame, hold
from engine.core import Mesh, V, rot
from engine.details import wheel
from engine.props import creatures, everyday
from engine.vehicles import craft, road
from library import inventory

O = V(0, 0, 0)

# Builder names that shipped before this pack. They must keep working.
LEGACY_PROPS = """gift gift_sack table desk chair book notebook pen smartphone tablet keyboard
mouse laptop monitor desktop_computer wall_clock digital_timer map_board globe clipboard
warning_sign question_mark_sign arrow_pointer chart_graph timeline measurement_ruler
magnifying_glass airplane_seat rounded_window_frame airplane_window window_pressure_layers
seatbelt tray_table oxygen_mask overhead_bin suitcase passport boarding_pass airport_sign
runway_lights safety_card cabin_pressure_gauge grocery_product_set supermarket_shelf
end_cap_display shopping_basket shopping_cart milk_carton price_tag barcode barcode_scanner
checkout_counter cash_register credit_card receipt refrigerator_case shopping_list
promotional_sign sale_sticker aisle_sign delivery_box warehouse_pallet human_body_mannequin
brain_model heart_model lungs_model stomach_model blood_vessel nerve_cell dna_strand
cell_membrane cell_nucleus hormone_molecule oxygen_molecule medical_monitor stethoscope
syringe test_tube beaker microscope x_ray_screen mri_screen server_rack data_center_rack
network_cable wifi_router fiber_optic_cable data_chip usb_drive padlock password_lock
firewall_wall cloud_storage database_cylinder website_window login_screen encryption_key
digital_map compass geological_map rock_sample rock_layer_slice fault_line_model
volcano_model seismograph survey_marker telescope weather_instrument alarm_clock
smartphone_notification todo_list calendar couch remote_control snack_packet game_controller
stopwatch progress_bar decision_buttons reward_badge petri_dish water_droplet
ice_crystal""".split()
LEGACY_VEHICLES = """sleigh santa_sleigh jet_engine passenger_airplane airplane_side_profile
airplane_top_view airplane_cross_section airplane_cockpit helicopter airport_shuttle_bus
research_boat cargo_ship submarine survey_vehicle excavator""".split()

# Anchors each new builder must return.
ANCHORS = {
    "mug": {"grip", "top"}, "water_bottle": {"grip"}, "backpack": {"grip", "back"},
    "ball": {"grip"}, "door_key": {"grip"}, "envelope": {"grip"}, "umbrella": {"grip", "top"},
    "balloon": {"grip", "center"}, "photo_camera": {"grip", "lens"},
    "guitar": {"grip", "body"}, "trophy": {"grip", "top"}, "coin": {"grip"},
    "cash_stack": {"grip"}, "piggy_bank": {"slot", "grip"}, "table_lamp": {"bulb"},
    "bed": {"pillow", "top", "side"}, "door": {"handle", "threshold", "front", "back"},
    "house_window": {"center", "sill"}, "bookshelf": {"levels", "top"},
    "potted_plant": {"top"}, "picture_frame": {"center"}, "tree": {"top", "shade"},
    "bush": {"top"}, "flower": {"grip"}, "park_bench": {"seat", "left", "right"},
    "street_light": {"lamp", "pool"}, "sign_post": {"boards"},
    "traffic_light": {"red", "amber", "green"}, "picket_fence": {"left", "right"},
    "campfire": {"flame", "seat"}, "apple": {"grip"}, "burger": {"grip"},
    "pizza_slice": {"grip", "tip"}, "birthday_cake": {"flames", "top"},
    "ice_cream": {"grip"}, "wrench": {"grip", "jaw"}, "screwdriver": {"grip", "tip"},
    "hammer": {"grip", "head", "claw"}, "crowbar": {"grip", "tip", "heel"},
    "lock_pick": {"grip", "tip"}, "flashlight": {"grip", "lens", "aim"},
    "toolbox": {"grip", "tray", "top"}, "duffel_bag": {"grip", "opening", "left", "right"},
    "boots": {"grip", "left", "right", "top"}, "banknotes": {"grip", "top"},
    "dropped_phone": {"grip", "screen"}, "dog": {"head", "mouth", "back", "collar"},
    "cat": {"head", "mouth", "back", "tail"}, "songbird": {"head", "beak"},
    "car": {"driver", "passenger", "door", "roof"}, "city_bus": {"door", "driver"},
    "auto_rickshaw": {"driver", "passenger", "grips"},
    "scooter": {"seat", "pillion", "grips", "feet"},
    "bicycle": {"seat", "grips", "pedals"}, "sailboat": {"helm", "deck", "bow"},
    "rowboat": {"seat", "grips"}, "rocket": {"nose", "window", "nozzle"},
    "hot_air_balloon": {"basket", "rim"},
}


def new_builders():
    for module in (everyday, creatures, road, craft):
        for name, fn in inspect.getmembers(module, inspect.isfunction):
            if fn.__module__ == module.__name__ and not name.startswith("_") and name != "hull":
                yield name, fn


def build(fn, t=0.3, o=O, **options):
    mesh = Mesh()
    moving = list(inspect.signature(fn).parameters)[1] == "t"
    out = fn(mesh, *([t] if moving else []), o, **options)
    v, i = mesh.pack()
    assert np.isfinite(v).all(), fn.__name__
    assert i.min() >= 0 and i.max() < len(v), fn.__name__
    assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=2e-3), fn.__name__
    return v, out, mesh


class EverydayPack(unittest.TestCase):
    def test_new_builders(self):
        names = dict(new_builders())
        self.assertEqual(set(names), set(ANCHORS))
        entries = {a["key"]: a for a in inventory()}
        for name, fn in names.items():
            with self.subTest(key=name):
                exported = getattr(vehicles if fn.__module__.startswith("engine.vehicles") else props, name)
                self.assertIs(exported, fn)
                self.assertTrue(entries[name]["subcategory"])
                a, anchors, _ = build(fn)
                self.assertTrue(ANCHORS[name] <= set(anchors))
                offset = V(2, 1, -3)
                b, moved, _ = build(fn, o=offset, yaw=0.7, scale=1.6)
                np.testing.assert_allclose(
                    b[:, :3], offset + 1.6 * a[:, :3] @ rot(0.7).T, atol=3e-5
                )
                for key in ANCHORS[name]:
                    p, q = anchors[key], moved[key]
                    if isinstance(p, list):
                        p, q = np.array(p), np.array(q)
                    np.testing.assert_allclose(q, offset + 1.6 * p @ rot(0.7).T, atol=1e-9)
                c, _, _ = build(fn, color="#12ab34")
                self.assertFalse(np.array_equal(a[:, 10], c[:, 10]), "color unused")
                np.testing.assert_array_equal(a, build(fn)[0])

    def test_legacy_names_and_anchors(self):
        for name in LEGACY_PROPS:
            self.assertTrue(callable(getattr(props, name)), name)
        for name in LEGACY_VEHICLES:
            self.assertTrue(callable(getattr(vehicles, name)), name)
            self.assertIn(name, vehicles.__all__)
        m = Mesh()
        self.assertEqual(props.table(m, O)["top"][1], 1.5)
        self.assertEqual(props.chair(m, O)["seat"][1], 1)
        for fn, key in [(props.smartphone, "screen"), (props.tablet, "screen"),
                        (props.laptop, "screen"), (props.monitor, "screen"),
                        (props.pen, "grip"), (props.magnifying_glass, "grip"),
                        (props.microscope, "stage"), (props.smartphone, "grip"),
                        (props.book, "grip")]:
            self.assertEqual(fn(m, O)[key].shape, (3,), fn.__name__)
        self.assertIn("bucket", vehicles.excavator(m, 0, O))
        self.assertIn("nose", vehicles.passenger_airplane(m, O))
        self.assertTrue(np.isfinite(m.pack()[0]).all())

    def test_hold_puts_grip_on_hand(self):
        hand = V(0.7, 1.4, 0.3)
        for fn in (props.mug, props.umbrella, props.balloon, props.smartphone, props.flower,
                   props.backpack, props.ice_cream):
            m = Mesh()
            out = hold(m, fn, hand, yaw=1.1, scale=0.8)
            np.testing.assert_allclose(out["grip"], hand, atol=1e-9)
            self.assertGreater(m.count, 0)
        m = Mesh()
        out = hold(m, props.birthday_cake, hand, 0.4)
        np.testing.assert_allclose(out["grip"], hand, atol=1e-9)
        self.assertIs(props.hold, hold)
        with self.assertRaises(ValueError):
            hold(Mesh(), props.bush, hand)

    def test_companions_move_on_time(self):
        for fn in (props.dog, props.cat):
            for pose in creatures.POSES:
                with self.subTest(key=fn.__name__, pose=pose):
                    a, _, mesh = build(fn, 0.2, pose=pose, id="pet")
                    b, _, _ = build(fn, 0.55, pose=pose)
                    self.assertEqual(a.shape, b.shape)
                    self.assertFalse(np.array_equal(a, b))
                    self.assertGreaterEqual(a[:, 1].min(), -1e-6)
                    still = pose in ("stand", "sit")
                    self.assertEqual(len(mesh.contacts), 4 if still else 0)
                    self.assertTrue(mesh.soles)
            with self.assertRaises(ValueError):
                fn(Mesh(), 0, O, pose="fly")
        perched, _, mesh = build(props.songbird, 0.0)
        self.assertEqual(len(mesh.soles), 2)
        flying, _, mesh = build(props.songbird, 0.1, flying=True)
        self.assertFalse(mesh.soles)
        self.assertFalse(np.array_equal(flying, build(props.songbird, 0.17, flying=True)[0]))
        head = props.dog(Mesh(), 0, O, look=0.6)
        self.assertEqual(head["axes"].shape, (3, 3))

    def test_options(self):
        closed = build(props.door)[1]["handle"]
        opened = build(props.door, open=1.2)[1]["handle"]
        self.assertGreater(opened[2], closed[2] + 0.5)
        plain = build(props.door)
        self.assertGreater(len(build(props.door, number="9")[0]), len(plain[0]))
        self.assertGreater(len(build(props.door, number="12")[0]), len(build(props.door, number="1")[0]))
        self.assertGreater(len(build(props.door, key=0.4)[0]), len(plain[0]))
        self.assertTrue({"lock", "number"} <= set(plain[1]))
        with self.assertRaises(ValueError):
            props.door(Mesh(), O, number="9A")
        shut = build(props.toolbox)
        lifted = build(props.toolbox, open=1)
        self.assertLess(lifted[1]["grip"][2], shut[1]["grip"][2] - 0.3)
        self.assertGreater(len(lifted[0]), len(build(props.toolbox, open=1, tools=False)[0]))
        with self.assertRaises(ValueError):
            props.toolbox(Mesh(), O, open=2)
        self.assertGreater(len(build(props.duffel_bag, open=1)[0]), len(build(props.duffel_bag)[0]))
        self.assertLess(len(build(props.boots, pair=False)[0]), len(build(props.boots)[0]))
        self.assertEqual(len(build(props.banknotes, count=5)[0]) * 3, len(build(props.banknotes)[0]) * 5)
        phone = len(build(props.dropped_phone)[0])
        self.assertLess(len(build(props.dropped_phone, lit=False)[0]), phone)
        self.assertNotEqual(len(build(props.dropped_phone, face_down=True)[0]), phone)
        self.assertNotEqual(len(build(props.flashlight, lit=False)[0]), 0)
        self.assertLess(build(props.umbrella, open=False)[0][:, 0].max(), 0.3)
        self.assertEqual(len(build(props.sign_post, boards=3)[1]["boards"]), 3)
        self.assertEqual(len(build(props.birthday_cake, candles=3)[1]["flames"]), 3)
        self.assertEqual(len(build(props.bookshelf, shelves=2)[1]["levels"]), 2)
        with self.assertRaises(ValueError):
            props.traffic_light(Mesh(), O, state="blue")
        red = build(props.traffic_light, state="red")[0]
        self.assertFalse(np.array_equal(red, build(props.traffic_light, state="green")[0]))
        idle = build(vehicles.rocket, 0.2)[0]
        burn = build(vehicles.rocket, 0.2, thrust=1)[0]
        self.assertLess(burn[:, 1].min(), idle[:, 1].min() - 1)
        open_car = build(vehicles.car, roof=False)[1]
        self.assertLess(open_car["roof"][1], build(vehicles.car)[1]["roof"][1])
        self.assertFalse(np.array_equal(build(vehicles.bicycle)[0],
                                        build(vehicles.bicycle, spin=0.7)[0]))
        self.assertFalse(np.array_equal(build(vehicles.sailboat, 0.1)[0],
                                        build(vehicles.sailboat, 0.9)[0]))

    def test_frame_toolkit(self):
        m = Mesh()
        f = Frame(m, V(1, 2, 3), 0.4, 2)
        f.rbox((0, 0, 0), (1, 0.6, 0.4), "#336699", radius=0.2)
        v = m.pack()[0]
        local = (v[:, :3] - V(1, 2, 3)) @ rot(0.4) / 2
        np.testing.assert_allclose(np.abs(local).max(0), (0.5, 0.3, 0.2), atol=1e-6)
        f.drum((0, 0, 0), 0.3, 0.2, "#336699", axis=(0, 1, 0))
        f.capsule((0, 0, 0), (0, 1, 0), 0.1, "#336699", r2=0.05)
        f.capsule((0, 0, 0), (0, 0, 0), 0.1, "#336699")
        f.tube([(0, 0, 0), (0, 1, 0), (1, 1, 0)], [0.05, 0.04, 0.03], "#336699")
        f.torus((0, 0, 0), 0.4, 0.05, "#336699", axis=(1, 0, 0), start=0.5, fraction=0.5)
        f.turned((0, 0, 0), [0.001, 0.2, 0.001], [0, 0.1, 0.4], "#336699", crisp=True)
        f.slab([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 0.1, "#336699", finish="wood")
        f.surface(np.zeros((3, 3, 3)) + np.arange(3)[:, None, None] * V(1, 0, 0)
                  + np.arange(3)[None, :, None] * V(0, 0, 1), "#336699", two_sided=True)
        f.cone((0, 0, 0), 0.2, 0.5, "#336699")
        f.ball((0, 0, 0), 0.2, "#336699", rot(0.3), finish="glass")
        self.assertEqual(set(f.anchors(a=(0, 1, 0))), {"a"})
        wheel(f, 0, 0.5, 0, 0.5)
        wheel(f, 0, 0.5, 0, 0.5, width=0.3, spin=0.4)
        v, i = m.pack()
        self.assertTrue(np.isfinite(v).all())
        self.assertLess(i.max(), len(v))


if __name__ == "__main__":
    unittest.main()
