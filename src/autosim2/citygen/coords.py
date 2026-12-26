"""Coordinate conversion utilities for AutoSim2 CityGen.

Conventions (static_city_modeling_plan.md §4.1):
- Local ENU in meters: (east_m, north_m, up_m), Z=0 is base ground datum.
- Compass bearing_deg: clockwise from North (0=N, 90=E, 180=S, 270=W).
- Pitch: positive looking UP.
- UE 5.9 world space (left-handed, Z-up, centimeters):
    X = East_m * 100
    Y = -North_m * 100
    Z = Up_m * 100
    UE yaw = bearing_deg - 90.0
"""

from __future__ import annotations

import math

ENU_TO_UE_SCALE = 100.0
_METERS_PER_DEG_LAT = 111132.954
_METERS_PER_DEG_LON_EQUATOR = 111319.488


def wgs84_to_enu(
    lat: float,
    lon: float,
    origin_lat: float,
    origin_lon: float,
) -> tuple[float, float]:
    """Convert WGS-84 (lat, lon) to local tangent plane (east_m, north_m)."""
    dn = (lat - origin_lat) * _METERS_PER_DEG_LAT
    de = (lon - origin_lon) * _METERS_PER_DEG_LON_EQUATOR * math.cos(math.radians(origin_lat))
    return (de, dn)


def enu_to_ue(east_m: float, north_m: float, up_m: float = 0.0) -> tuple[float, float, float]:
    """Convert local ENU meters to UE centimeters (X=East*100, Y=-North*100, Z=Up*100)."""
    return (
        east_m * ENU_TO_UE_SCALE,
        -north_m * ENU_TO_UE_SCALE,
        up_m * ENU_TO_UE_SCALE,
    )


def bearing_to_ue_yaw(bearing_deg: float) -> float:
    """Convert compass bearing (clockwise from North) to UE yaw (degrees)."""
    return bearing_deg - 90.0


def bearing_unit_en(bearing_deg: float) -> tuple[float, float]:
    """Unit forward vector (de, dn) in ENU plane for a compass bearing."""
    rad = math.radians(bearing_deg)
    return (math.sin(rad), math.cos(rad))


def bearing_right_en(bearing_deg: float) -> tuple[float, float]:
    """Unit right-hand vector (de, dn) in ENU plane for a compass bearing."""
    rad = math.radians(bearing_deg)
    return (math.cos(rad), -math.sin(rad))


def en_to_bearing(de: float, dn: float) -> float:
    """Convert an ENU delta (de, dn) to compass bearing in [0, 360)."""
    return math.degrees(math.atan2(de, dn)) % 360.0
