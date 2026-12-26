"""District builder plugin registry.

Each district module registers a builder function with signature:
    def build_district(cfg: dict, scene: CityIRScene, ir_dir: Path) -> None
"""

from __future__ import annotations

import importlib
from pathlib import Path
from typing import Any, Callable

from autosim2.citygen.schema import CityIRScene

DistrictBuilderFn = Callable[[dict[str, Any], CityIRScene, Path], None]

_DISTRICT_MODULES: dict[str, str] = {
    "beijing/yizhuang_ronghua_01": "autosim2.citygen.districts.beijing",
    "suzhou/gusu_pingjiang_01": "autosim2.citygen.districts.gusu",
}


def get_district_builder(scene_key: str) -> DistrictBuilderFn:
    """Import and return `build_district` for the requested `city_id/tile_id`."""
    mod_name = _DISTRICT_MODULES.get(scene_key)
    if not mod_name:
        raise KeyError(
            f"No district builder registered for {scene_key!r}. "
            f"Registered: {sorted(_DISTRICT_MODULES.keys())}"
        )
    mod = importlib.import_module(mod_name)
    fn = getattr(mod, "build_district", None)
    if fn is None or not callable(fn):
        raise AttributeError(f"District module {mod_name!r} must export callable `build_district(cfg, scene, ir_dir)`")
    return fn
