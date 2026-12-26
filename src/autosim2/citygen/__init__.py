"""AutoSim2 CityGen core package."""

from autosim2.citygen.coords import (
    ENU_TO_UE_SCALE,
    bearing_right_en,
    bearing_to_ue_yaw,
    bearing_unit_en,
    en_to_bearing,
    enu_to_ue,
    wgs84_to_enu,
)
from autosim2.citygen.schema import (
    ActorSpec,
    CameraSpec,
    CityIRScene,
    CustomMeshSpec,
    LightingSpec,
    MaterialSpec,
    TextureAssetSpec,
)

__all__ = [
    "ENU_TO_UE_SCALE",
    "bearing_right_en",
    "bearing_to_ue_yaw",
    "bearing_unit_en",
    "en_to_bearing",
    "enu_to_ue",
    "wgs84_to_enu",
    "ActorSpec",
    "CameraSpec",
    "CityIRScene",
    "CustomMeshSpec",
    "LightingSpec",
    "MaterialSpec",
    "TextureAssetSpec",
]
