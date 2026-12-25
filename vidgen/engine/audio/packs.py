"""Original procedural cues, soundscapes and underscores for explainer packs."""

from math import pi, ceil
from zlib import crc32

import numpy as np
from scipy.signal import butter, sosfilt

RATE = 48000

# Recipe, start and end pitch or filter limits (Hz), seconds, repetition count.
CUES = {
    "seatbelt_click": ("latch", 520, 1780, 0.19, 2),
    "airplane_takeoff": ("engine", 55, 325, 4, 1),
    "airplane_landing": ("engine", 246, 54, 3, 1),
    "turbulence_rattle": ("rattle", 230, 2310, 1.56, 19),
    "air_pressure_release": ("air", 450, 7800, 1.51, 1),
    "overhead_bin_click": ("latch", 175, 970, 0.36, 2),
    "tray_table_click": ("latch", 398, 930, 0.19, 3),
    "shopping_cart_wheels": ("rattle", 127, 1430, 2.3, 34),
    "barcode_scanner_beep": ("tone", 2140, 2140, 0.129, 1),
    "checkout_beep": ("tone", 1190, 1260, 0.23, 2),
    "cash_register": ("bell", 1560, 2110, 0.79, 2),
    "product_placed_on_shelf": ("hit", 295, 112, 0.22, 1),
    "shopping_bag_movement": ("rustle", 1200, 9200, 1.25, 27),
    "medical_monitor_beep": ("tone", 944, 944, 0.28, 1),
    "heartbeat_slow": ("heart", 84, 43, 3.6, 3),
    "heartbeat_fast": ("heart", 113, 59, 2.54, 6),
    "breathing": ("breath", 390, 2950, 3.8, 2),
    "deep_breathing": ("breath", 270, 2170, 4.8, 1),
    "blood_flow_pulse": ("breath", 61, 309, 2.15, 3),
    "neural_zap": ("sweep", 2430, 122, 0.23, 1),
    "laboratory_glass_movement": ("bell", 3170, 4530, 0.64, 3),
    "computer_startup": ("bell", 392, 1046, 1.43, 4),
    "keyboard_typing": ("rattle", 381, 3740, 1.48, 14),
    "mouse_click": ("latch", 778, 2431, 0.103, 2),
    "notification": ("bell", 831, 1246, 0.68, 2),
    "phone_vibration": ("buzz", 151, 157, 0.96, 2),
    "data_transmission_pulse": ("sweep", 470, 1760, 0.67, 5),
    "digital_glitch": ("glitch", 148, 3130, 0.51, 13),
    "connection_failure": ("tone", 685, 253, 0.53, 3),
    "connection_restored": ("bell", 510, 1020, 0.72, 3),
    "cybersecurity_alert": ("tone", 1198, 927, 1.25, 5),
    "volcano_rumble": ("air", 28, 176, 3.83, 1),
    "earthquake_rumble": ("air", 35, 321, 3.12, 3),
    "rock_crack": ("rattle", 106, 2310, 0.55, 8),
    "thunder": ("air", 34, 558, 4.13, 1),
    "ash_fall": ("rustle", 600, 4100, 2.3, 36),
    "boat_engine": ("engine", 81, 115, 2.81, 1),
    "alarm_clock": ("bell", 1247, 1867, 2.1, 11),
    "phone_notification": ("bell", 1047, 1397, 0.48, 2),
    "clock_ticking": ("latch", 621, 1090, 2, 2),
    "clock_alarm": ("tone", 982, 982, 1.84, 8),
    "page_turn": ("rustle", 642, 5560, 0.54, 12),
    "pen_writing": ("rustle", 842, 6240, 1.73, 21),
    "sigh": ("voice", 202, 108, 1.64, 1),
    "distraction_sting": ("sweep", 390, 1376, 0.57, 2),
    "achievement_chime": ("bell", 659, 1568, 1.15, 4),
    "insect_buzz": ("buzz", 258, 311, 1.67, 1),
    "water_drop": ("sweep", 384, 1483, 0.155, 1),
    "heat_shimmer": ("sweep", 1656, 1934, 1.05, 3),
    "radiation_pulse": ("glitch", 487, 3800, 1.51, 31),
    "small_creature_movement": ("rustle", 420, 3850, 0.75, 8),
    "swarm_movement": ("buzz", 151, 403, 2.22, 3),
    "footstep_concrete": ("hit", 205, 79, 0.24, 1),
    "footstep_wood": ("hit", 332, 129, 0.32, 1),
    "footstep_tile": ("latch", 451, 1355, 0.28, 1),
    "footstep_carpet": ("air", 91, 1074, 0.21, 1),
    "running_footsteps": ("hit", 239, 71, 1.65, 7),
    "door_open": ("sweep", 321, 479, 0.72, 1),
    "door_close": ("hit", 151, 52, 0.44, 1),
    "mechanical_click": ("latch", 261, 1783, 0.15, 3),
    "plastic_click": ("latch", 579, 837, 0.085, 1),
    "glass_clink": ("bell", 2209, 3412, 0.53, 1),
    "metal_impact": ("bell", 456, 1117, 0.71, 2),
    "paper_movement": ("rustle", 1250, 7200, 0.61, 16),
    "whoosh_transition": ("breath", 143, 3129, 0.64, 1),
    "reveal_sting": ("bell", 293, 1173, 0.93, 4),
    "suspense_hit": ("hit", 191, 38, 1.39, 1),
    "small_gasp": ("voice", 170, 324, 0.38, 1),
    "laugh": ("voice", 275, 184, 1.13, 5),
    "applause": ("rustle", 327, 5130, 2.19, 89),
    "surprise_reaction": ("voice", 149, 277, 0.57, 2),
    "phone_ring": ("bell", 867, 1176, 2.2, 7),
    "servo_movement": ("buzz", 430, 741, 0.66, 1),
    "motor_start": ("engine", 31, 183, 1.19, 1),
    "motor_stop": ("engine", 177, 23, 1.45, 1),
    "generic_impact": ("hit", 212, 68, 0.38, 1),
    "heavy_impact": ("hit", 149, 35, 0.79, 1),
    "soft_impact": ("air", 77, 721, 0.29, 1),
    "object_slide": ("rustle", 199, 1936, 0.85, 19),
    "object_drop": ("hit", 520, 99, 0.63, 3),
    "water_splash": ("rustle", 480, 5840, 0.84, 35),
    "fire_crackle": ("rattle", 450, 7400, 2.48, 47),
    "steam_release": ("air", 1350, 9300, 1.35, 1),
    "smoke_burst": ("air", 151, 1638, 0.56, 1),
}

# Filter band, slow swell rate and optional mechanical fundamental.
SPACES = {
    "airport_terminal_ambience": (146, 1420, 0.22, 88),
    "airplane_cabin_ambience": (72, 526, 0.12, 109),
    "airplane_engine_idle": (48, 238, 0.28, 74),
    "runway_wind": (110, 1840, 0.4, 0),
    "supermarket_ambience": (216, 1940, 0.29, 61),
    "refrigerator_hum": (44, 244, 0.27, 58),
    "crowd_murmur": (221, 1131, 0.57, 0),
    "hospital_ambience": (282, 1460, 0.18, 103),
    "laboratory_ambience": (239, 2210, 0.24, 126),
    "medical_scanner_hum": (92, 371, 1.1, 164),
    "server_room_hum": (112, 984, 0.17, 119),
    "computer_fan": (239, 1663, 0.34, 179),
    "ocean_shore": (136, 3500, 0.16, 0),
    "open_ocean": (59, 1138, 0.12, 0),
    "underwater": (36, 389, 0.27, 0),
    "mountain_wind": (89, 1110, 0.42, 0),
    "cave_ambience": (44, 242, 0.18, 0),
    "rainstorm": (188, 7941, 0.24, 0),
    "focus_ambience": (89, 374, 0.075, 147),
    "microscopic_ambience": (146, 997, 0.32, 296),
    "low_tension_drone": (33, 119, 0.1, 49),
    "machine_hum": (71, 429, 0.35, 97),
    "electrical_buzz": (136, 2564, 0.27, 60),
    "conveyor_movement": (89, 1227, 2.31, 84),
    "rain": (450, 8120, 0.09, 0),
    "city_ambience": (105, 1826, 0.23, 65),
    "underground_ambience": (41, 251, 0.31, 77),
    "space_ambience": (61, 548, 0.087, 165),
}

# Root MIDI number, tempo, bass steps, chord colors and plucked voice pattern.
SCORES = {
    "neutral_documentary": (48, 78, (0, 5, 2, 7), (4, 4, 3, 4), (7, 14, 12, 19)),
    "scientific_curiosity": (50, 106, (0, 3, 7, 5), (3, 4, 3, 4), (12, 19, 24, 14, 22)),
    "technology": (45, 118, (0, 7, 10, 5), (3, 3, 4, 4), (12, 7, 19, 14, 7, 24)),
    "medical_documentary": (53, 70, (0, 7, 9, 5), (4, 4, 3, 4), (19, 16, 12)),
    "mystery": (43, 63, (0, 1, 5, 3), (3, 4, 3, 4), (12, 13, 7, 15)),
    "historical": (46, 82, (0, 5, 10, 3), (3, 3, 4, 4), (7, 12, 15, 10, 7)),
    "adventure": (50, 124, (0, 10, 5, 7), (4, 4, 4, 4), (12, 7, 16, 19, 24, 19)),
    "calm_nature": (48, 60, (0, 5, 9, 7), (4, 4, 3, 4), (19, 14, 12)),
    "suspense_build": (
        38,
        112,
        (0, 1, 0, 6),
        (3, 3, 3, 3),
        (7, 12, 7, 13, 7, 15, 13, 12),
    ),
    "discovery_reveal": (51, 96, (0, 2, 5, 7), (4, 3, 4, 4), (7, 14, 19, 24)),
    "emotional_reflection": (45, 62, (0, 8, 3, 10), (3, 4, 4, 4), (19, 15, 14, 7)),
    "light_comedy": (53, 131, (0, 7, 5, 2), (4, 4, 4, 3), (12, 16, 7, 19, 14)),
    "minimal_rhythmic_pulse": (41, 99, (0, 0, 5, 7), (3, 3, 3, 3), (12, 7, 12, 7)),
    "ambient_digital_pad": (47, 55, (0, 3, 8, 5), (3, 4, 4, 3), ()),
}


def _noise(rng, n, low, high):
    data = sosfilt(
        butter(2, (low, high), fs=RATE, btype="bandpass", output="sos"),
        rng.standard_normal(n),
    )
    return data / max(1e-8, data.std())


def _osc(hz):
    return np.sin(np.cumsum(hz) * 2 * pi / RATE)


def cue_audio(key):
    kind, lo, hi, duration, count = CUES[key]
    rng = np.random.default_rng(crc32(key.encode()))
    n = round(duration * RATE)
    out = np.zeros(n)
    for i in range(count):
        start = round(
            n
            * (
                i
                + rng.uniform(0, 0.56)
                * (i > 0)
                * (kind in ("rattle", "rustle", "glitch"))
            )
            / count
        )
        length = min(
            n - start,
            round(n / count * (2.7 if kind in ("rustle", "bell", "rattle") else 1)),
        )
        t = np.arange(length) / RATE
        u = np.arange(length) / length
        freq = lo + (hi - lo) * i / max(count - 1, 1)
        swell = np.sin(pi * u) ** 1.25
        decay = np.exp(-6 * u) * (1 - np.exp(-t * 2700))
        if kind in ("air", "breath", "rustle", "rattle"):
            env = swell if kind == "breath" else decay
            if kind == "air":
                env = decay * (1 - np.exp(-u * 23))
            wave = _noise(rng, length, lo, hi) * env
            if kind == "rattle":
                wave += 0.62 * np.sin(2 * pi * t * rng.uniform(lo, hi)) * decay
        elif kind in ("hit", "heart"):
            wave = (
                _osc(hi + (lo - hi) * np.exp(-39 * t))
                + 0.28 * _noise(rng, length, 58, lo * 4)
            ) * decay
            if kind == "heart":
                delay = round(0.25 * length)
                wave *= np.exp(-17 * u)
                wave[delay:] += 0.73 * wave[:-delay].copy()
        elif kind == "latch":
            wave = (
                (np.sin(2 * pi * freq * t) + 0.54 * _noise(rng, length, 480, 6200))
                * decay
                * np.exp(-38 * t)
            )
        elif kind == "bell":
            wave = (
                np.sin(2 * pi * freq * t)
                + 0.29 * np.sin(2 * pi * 2.37 * freq * t)
                + 0.18 * np.sin(2 * pi * 3.72 * freq * t)
            ) * decay
        elif kind in ("engine", "buzz"):
            h = lo + (hi - lo) * u + 3 * np.sin(t * 37)
            wave = (
                _osc(h)
                + 0.31 * _osc(2 * h)
                + 0.17 * _osc(4 * h)
                + 0.39 * _noise(rng, length, 49, 1776)
            ) * swell**0.46
        elif kind == "voice":
            wave = (
                0.44 * _osc(lo + (hi - lo) * u) + _noise(rng, length, 452, 1710)
            ) * swell
        elif kind == "glitch":
            wave = np.sign(np.sin(2 * pi * t * rng.uniform(lo, hi))) * decay
        else:
            wave = _osc(
                lo + (hi - lo) * u if kind == "sweep" else np.full(length, freq)
            ) * np.minimum(1, 9 * swell)
        out[start : start + length] += wave
    return 0.125 * out / max(1e-8, np.max(np.abs(out)))


def ambience(key, n):
    lo, hi, hz, base = SPACES[key]
    rng = np.random.default_rng(crc32(key.encode()))
    t = np.arange(n) / RATE
    out = np.zeros((n, 2))
    for ch in range(2):
        swell = (
            0.83
            + 0.31 * np.sin(2 * pi * hz * t + ch * 0.57)
            + 0.14 * np.sin(8.7 * hz * t)
        )
        out[:, ch] = _noise(rng, n, lo, hi) * swell
        if base:
            phase = 2 * pi * base * t + 0.35 * np.sin(2.5 * t + ch)
            out[:, ch] += 0.73 * np.sin(phase) + 0.28 * np.sin(phase * 3)
        if key in (
            "supermarket_ambience",
            "airport_terminal_ambience",
            "crowd_murmur",
            "city_ambience",
        ):
            for i in range(6):
                pitch = rng.uniform(98, 226) + 12 * np.sin(t * (i + 2))
                out[:, ch] += (
                    0.27 * _osc(pitch) * np.sin(t * rng.uniform(3, 7) + i) ** 4
                )
        if key in (
            "rain",
            "rainstorm",
            "cave_ambience",
            "underwater",
            "microscopic_ambience",
        ):
            for j in range(int(n / RATE * (28 if key.startswith("rain") else 1.7))):
                start = rng.integers(n)
                x = t[: min(n - start, 5300)]
                out[start : start + len(x), ch] += (
                    3 * _osc((1 + x * 9) * rng.uniform(340, 1680)) * np.exp(-41 * x)
                )
    return out * 0.012


def score(key, n):
    root, bpm, steps, thirds, pattern = SCORES[key]
    beat = 60 / bpm
    out = np.zeros((n, 2))

    def voice(at, midi, decay, volume, pan, attack):
        start = round(at * RATE)
        if start >= n:
            return
        t = np.arange(min(n - start, round(6 * decay * RATE))) / RATE
        phase = 2 * pi * 440 * 2 ** ((midi - 69) / 12) * t
        wave = np.sin(phase) + 0.19 * np.sin(2.002 * phase) + 0.07 * np.sin(3 * phase)
        wave *= volume * np.exp(-t / decay) * (1 - np.exp(-t / attack))
        out[start : start + len(t)] += wave[:, None] * [1 - pan, 1 + pan]

    for bar in range(ceil(n / RATE / (4 * beat))):
        time = bar * 4 * beat
        b = bar % 4
        base = root + steps[b]
        gain = 0.42 + 0.16 * b if key == "suspense_build" else 1
        for j, v in enumerate((-12, 0, thirds[b], 7)):
            voice(
                time, base + v, beat * 2.2, 0.019 * gain, 0.14 * (j - 1.5), beat * 0.39
            )
        for j, v in enumerate(pattern):
            voice(
                time + beat * 4 * j / len(pattern),
                base + v,
                beat * 0.38,
                0.032 * gain,
                (-1) ** j * 0.24,
                0.009,
            )
    return out
