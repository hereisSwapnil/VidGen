from functools import lru_cache
from math import pi, sin

import numpy as np

from ..core import lerp


# Particle kinds understood by the spray shader.
KINDS = {
    "flake": 0,
    "powder": 1,
    "steam": 2,
    "smoke": 3,
    "streak": 4,
    "glow": 5,
    "sparkle": 6,
    "flame": 7,
    "confetti": 8,
    "leaf": 9,
    "heart": 10,
    "beam": 11,
    "fog": 12,
    "ring": 13,
}


def _tint(color):
    """Pack hex colors (one or a sequence) into exact float32 integers."""
    from ..asset_geometry import paint

    if isinstance(color, str):
        return float(paint(color)[1])
    return np.array([paint(c)[1] for c in color], dtype=float)


class Air:
    def __init__(self):
        self.rows = []

    def emit(self, p, r, a, k, i, axis=None, color=None):
        """Add particles: center, radius, opacity, kind and seed, each broadcastable.

        Kinds 0-3 are flakes, powder, steam and smoke. Kinds 4 and up (see KINDS) take
        a hex ``color``. ``axis`` is a world half-length vector that stretches a
        particle into a streak or beam. Rows hold eleven floats. The first seven
        are the original layout.
        """
        p = np.atleast_2d(p)
        axis = np.zeros(3) if axis is None else np.atleast_2d(axis)
        tint = 0.0 if color is None else _tint(color)
        self.rows.append(np.array(np.broadcast_arrays(*p.T, r, a, k, i, *axis.T, tint), dtype=float).T)

    def breath(self, h, H, t):
        u = (np.arange(19) / 19 + t * 1.67) % 1
        self.emit(
            h + (H @ np.array([0.032 * np.cos(9 * u), -0.228 + u * 0.284, 0.57 + 0.88 * u])).T,
            0.046 + 0.155 * u,
            0.132 * (1 - u) * (0.64 + 0.36 * sin(7 * t)),
            2,
            u,
        )

    def smoke(self, o, t, r=1):
        a = np.arange(35) / 35
        u = (a + t * 0.51) % 1
        self.emit(
            o + r * np.stack((0.71 * u + 0.072 * np.cos(9 * u + t * 4), u * 2.9, 0.13 * np.sin(10 * u)), 1),
            r * (0.18 + 0.58 * u),
            (0.78 if r > 3 else 0.38) * (1 - u),
            3,
            a,
        )

    def snow(self, eye, t, count=620, span=16):
        a, b, c, d, e = np.random.default_rng(128).random((5, count))
        pos = np.stack((a * span + t * 0.53, b * span - t * 1.6, c * span + t * 0.13), 1)
        self.emit(eye + (pos - eye) % span - span * 0.5, 0.009 + 0.028 * d**3, 0.5 + 0.48 * e, 0, e)

    def powder(self, o, age, size=1):
        if not 0 <= age < 1:
            return
        a, b, c, d = np.random.default_rng(268).random((4, 90))
        pos = np.stack((a * 2 - 1, 2 * b - age, c * 2 - 1), 1)
        self.emit(o + size * age * pos, size * (0.045 + 0.32 * age) * (0.5 + d), 0.55 * (1 - age), 1, a)

    def pack(self):
        if self.rows:
            return np.vstack(self.rows).astype("f4")


@lru_cache(None)
def chunks():
    rng = np.random.default_rng(42)
    pieces = []
    for j in range(129):
        r = rng.uniform
        # Irregular fractured footprint, short bevels and a planar cap.
        a = np.arange(6) * pi / 3 + r(-0.2, 0.2, 6)
        corner = np.stack((np.sin(a), np.zeros(6), np.cos(a)), 1) * r(0.78, 1.22, (6, 1))
        ring = np.stack([lerp(corner, np.roll(corner, -d, axis=0), 0.087) for d in (-1, 1)], 1).reshape(-1, 3)
        p = ring[None] * np.array([0, 0.81, 0.94, 1, 0.946, 0.83, 0])[:, None, None]
        p[:, :, 1] = np.array([-0.97, -0.97, -0.79, 0.72, 0.93, 1.0, 1.0])[:, None]
        p[2:4] += r(-0.057, 0.057, p[2:4].shape)
        p = np.concatenate((p, p[:, :1]), axis=1)
        pieces.append(p)
    return pieces


def slab(m, i, center, size, R):
    q = chunks()[i] * size
    m.add(q @ R.T + center, 43, sin(71 * i), uv=q)
from .explainer import highlight_glow as highlight_glow
from .explainer import spotlight as spotlight
from .explainer import outline_reveal as outline_reveal
from .explainer import transparent_cutaway as transparent_cutaway
from .explainer import x_ray_view as x_ray_view
from .explainer import grid_overlay as grid_overlay
from .explainer import blueprint_overlay as blueprint_overlay
from .explainer import measurement_lines as measurement_lines
from .explainer import animated_arrows as animated_arrows
from .explainer import number_counter as number_counter
from .explainer import percentage_counter as percentage_counter
from .explainer import timeline_animation as timeline_animation
from .explainer import before_after_transition as before_after_transition
from .explainer import split_screen_comparison as split_screen_comparison

from .particles import snow as snow, powder as powder, smoke as smoke, breath as breath

# Story particles: weather, magic, celebration and impact. Cataloged through
# library.PARTICLES like the four above.
from .story import rain as rain
from .story import dust_motes as dust_motes
from .story import sparkles as sparkles
from .story import fire as fire
from .story import confetti as confetti
from .story import falling_leaves as falling_leaves
from .story import fireflies as fireflies
from .story import speed_lines as speed_lines
from .story import impact_burst as impact_burst
from .story import hearts as hearts
from .story import light_rays as light_rays
from .story import fog_bank as fog_bank
from .story import emergency_lights as emergency_lights

# aviation assets
from .aviation import air_pressure_arrows as air_pressure_arrows
from .aviation import airflow_lines as airflow_lines
from .aviation import cabin_pressure as cabin_pressure
from .aviation import turbulence as turbulence
from .aviation import jet_exhaust as jet_exhaust
from .aviation import cloud_movement as cloud_movement
from .aviation import window_vibration as window_vibration
from .aviation import altitude_scale as altitude_scale
# end aviation

# retail assets
from .retail import customer_path_lines as customer_path_lines
from .retail import product_attention as product_attention
from .retail import price_comparison as price_comparison
from .retail import sales_counter as sales_counter
from .retail import store_layout as store_layout
from .retail import eye_tracking_path as eye_tracking_path
from .retail import decision_tree as decision_tree
# end retail

# medical assets
from .medical import heartbeat_pulse as heartbeat_pulse
from .medical import blood_flow as blood_flow
from .medical import nerve_impulse as nerve_impulse
from .medical import brain_signal as brain_signal
from .medical import hormone_release as hormone_release
from .medical import cell_division as cell_division
from .medical import germ_spread as germ_spread
from .medical import immune_response as immune_response
from .medical import x_ray_cutaway as x_ray_cutaway
from .medical import transparent_body_cutaway as transparent_body_cutaway
from .medical import medical_scan_overlay as medical_scan_overlay
# end medical

# digital assets
from .digital import data_packets_travelling as data_packets_travelling
from .digital import wifi_waves as wifi_waves
from .digital import fiber_light_pulse as fiber_light_pulse
from .digital import network_connections as network_connections
from .digital import server_processing_glow as server_processing_glow
from .digital import encryption_transformation as encryption_transformation
from .digital import password_lock_animation as password_lock_animation
from .digital import signal_loss as signal_loss
from .digital import connection_restore as connection_restore
from .digital import screen_glitch as screen_glitch
from .digital import digital_particles as digital_particles
from .digital import firewall_block as firewall_block
from .digital import upload_download as upload_download
# end digital

# nature assets
from .nature import ocean_waves as ocean_waves
from .nature import tides as tides
from .nature import island_movement as island_movement
from .nature import tectonic_plate_movement as tectonic_plate_movement
from .nature import earthquake_vibration as earthquake_vibration
from .nature import rock_fracture as rock_fracture
from .nature import lava_flow as lava_flow
from .nature import smoke_plume as smoke_plume
from .nature import ash_cloud as ash_cloud
from .nature import erosion as erosion
from .nature import rainfall as rainfall
from .nature import storm as storm
from .nature import fog as fog
# end nature

# habits assets
from .habits import thought_bubbles as thought_bubbles
from .habits import attention_beam as attention_beam
from .habits import distraction_particles as distraction_particles
from .habits import time_lapse_clock as time_lapse_clock
from .habits import habit_loop_arrows as habit_loop_arrows
from .habits import stress_pulse as stress_pulse
from .habits import motivation_glow as motivation_glow
from .habits import memory_flashback as memory_flashback
from .habits import choice_split as choice_split
from .habits import progress_animation as progress_animation
# end habits

# micro assets
from .micro import radiation_beam as radiation_beam
from .micro import heat_wave as heat_wave
from .micro import dehydration as dehydration
from .micro import regeneration as regeneration
from .micro import scale_comparison as scale_comparison
from .micro import microscope_zoom as microscope_zoom
# end micro
