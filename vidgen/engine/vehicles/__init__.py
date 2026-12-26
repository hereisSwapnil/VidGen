"""Vehicles and ready-to-stage assemblies."""

from .sleigh import santa_sleigh, sleigh

__all__ = ["santa_sleigh", "sleigh"]

# aviation assets
from .aviation import jet_engine as jet_engine
from .aviation import passenger_airplane as passenger_airplane
from .aviation import airplane_side_profile as airplane_side_profile
from .aviation import airplane_top_view as airplane_top_view
from .aviation import airplane_cross_section as airplane_cross_section
from .aviation import airplane_cockpit as airplane_cockpit
from .aviation import helicopter as helicopter
from .aviation import airport_shuttle_bus as airport_shuttle_bus

__all__ += [
    "jet_engine",
    "passenger_airplane",
    "airplane_side_profile",
    "airplane_top_view",
    "airplane_cross_section",
    "airplane_cockpit",
    "helicopter",
    "airport_shuttle_bus",
]
# end aviation

# nature assets
from .nature import research_boat as research_boat
from .nature import cargo_ship as cargo_ship
from .nature import submarine as submarine
from .nature import survey_vehicle as survey_vehicle
from .nature import excavator as excavator

__all__ += ["research_boat", "cargo_ship", "submarine", "survey_vehicle", "excavator"]
# end nature

# everyday vehicles
from .road import car as car
from .road import city_bus as city_bus
from .road import auto_rickshaw as auto_rickshaw
from .road import scooter as scooter
from .road import bicycle as bicycle
from .craft import sailboat as sailboat
from .craft import rowboat as rowboat
from .craft import rocket as rocket
from .craft import hot_air_balloon as hot_air_balloon

__all__ += [
    "car",
    "city_bus",
    "auto_rickshaw",
    "scooter",
    "bicycle",
    "sailboat",
    "rowboat",
    "rocket",
    "hot_air_balloon",
]
# end everyday
