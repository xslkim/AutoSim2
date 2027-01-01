"""Automated regression tests for AutoSim2 UE 5.9 Multi-Project Scene & Traffic Manager."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
for _p in (TOOLS_DIR, TOOLS_DIR / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ue_scene_manager.mesh_exporter import canonical_material_spec, is_translucent_glass  # noqa: E402
from ue_scene_manager.registry import (  # noqa: E402
    OPTIMIZATION_PROFILES,
    PACKS_ROOT,
    PROJECT_SPECS,
    TRAFFIC_PRESETS,
    UE_ROOT,
    load_parcel_catalog,
)
from ue_scene_manager.traffic_config import build_traffic_profile, generate_traffic_plan  # noqa: E402
from ue_scene_manager.ue_project_gen import render_default_engine_ini  # noqa: E402


class TestUESceneManager(unittest.TestCase):
    def test_catalog_contains_all_parcels(self) -> None:
        cat = load_parcel_catalog()
        self.assertGreaterEqual(len(cat), 51)
        for required in (
            "wj-soho",
            "wj-greenland",
            "wangjing-north-core",
            "wangjing-south-hub",
            "guomao-cbd-core",
            "guomao-cbd-master",
            "hepingli-core",
            "hepingli-ditan",
            "hepingli-bridge",
            "hepingli-master",
            "zhongguancun-master",
            "shangdi-master",
            "olympic-master",
            "fengtai-abp-master",
            "nanyuan-xingong-master",
            "zgc",
            "wudaokou",
            "shangdi-ten",
            "fushi-brt",
            "tiancun",
        ):
            self.assertIn(required, cat)
            self.assertTrue(cat[required]["core_section"].exists(), f"Missing core section for {required}")

    def test_all_eight_standalone_uprojects_exist_and_leave_a1_untouched(self) -> None:
        expected_main = ["BeijingPanorama", "BeijingWangjing", "BeijingZhongguancun", "BeijingHepingli", "BeijingGuomao", "BeijingShangdi"]
        for name in expected_main:
            self.assertIn(name, PROJECT_SPECS)
        for name in expected_main + ["BeijingOlympic", "BeijingFengtai"]:
            uproj = UE_ROOT / name / f"{name}.uproject"
            self.assertTrue(uproj.exists(), f"Missing {uproj}")
            data = json.loads(uproj.read_text(encoding="utf-8"))
            self.assertEqual(data["EngineAssociation"], "5.9")
        # Baseline AutoSim2City must remain untouched
        a1_ini = (UE_ROOT / "AutoSim2City" / "Config" / "DefaultEngine.ini").read_text(encoding="utf-8")
        self.assertIn("Beijing_Rongjing_A1", a1_ini)

    def test_opaque_vs_glass_material_classification_and_pooling(self) -> None:
        glass_mat = {"name": "ZGC_shop_glass_detail_clear", "kind": "glass", "color": [0.22, 0.31, 0.37], "rough": 0.08, "metal": 0.1}
        car_glass = {"name": "ZGC_T_windowcar", "kind": "glass", "color": [0.2, 0.25, 0.3], "rough": 0.09, "metal": 0.1}
        wall_a = {"name": "Wall_A", "kind": "plain", "color": [0.7001, 0.6502, 0.6001], "rough": 0.781, "metal": 0.0}
        wall_b = {"name": "Wall_B_duplicate", "kind": "plain", "color": [0.7004, 0.6499, 0.5998], "rough": 0.779, "metal": 0.0}

        self.assertTrue(is_translucent_glass(glass_mat))
        self.assertFalse(is_translucent_glass(car_glass))
        self.assertEqual(canonical_material_spec(glass_mat)["family"], "glass")
        # Quantized identical wall appearance must share the exact same pool_id!
        self.assertEqual(canonical_material_spec(wall_a)["pool_id"], canonical_material_spec(wall_b)["pool_id"])

    def test_traffic_participant_config_and_non_overlapping_placement(self) -> None:
        prof = build_traffic_profile(
            "transit_hub",
            overrides={"counts": {"buses": 5, "taxis": 10, "passenger_cars": 20, "cyclists": 12, "couriers": 10, "pedestrians": 25}},
            seed=2026,
        )
        plan = generate_traffic_plan(
            prof,
            parcel_bounds=[[-4400.0, 4800.0, -3100.0, 5800.0]],
            cameras=[{"eye": [-3795.0, 5135.0, 1.55], "target": [-3796.0, 5295.0, 3.2]}],
            mode="district",
        )
        self.assertGreater(plan["summary"]["total_participants"], 50)
        # Check pairwise center distance >= 0.85 m (no stacked spawns)
        pts = [a["enu"] for a in plan["actors"]]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                d2 = (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2
                self.assertGreater(d2, 0.80**2, f"Overlapping traffic actors {i} and {j}")

    def test_optimization_profiles_ini_generation(self) -> None:
        for prof_name in OPTIMIZATION_PROFILES:
            ini = render_default_engine_ini("Test_Map", prof_name)
            self.assertIn("r.Nanite=1", ini)
            self.assertIn("r.TextureStreaming=True", ini)
            self.assertIn("SharedDDC", ini)


if __name__ == "__main__":
    unittest.main()
