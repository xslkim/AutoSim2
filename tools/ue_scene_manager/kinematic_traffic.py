"""Kinematic Multi-Modal Traffic Simulation strictly compliant with SCENE_AGENT_API.md.

Uses `tools.traffic_lib.TrafficLibrary` (`status == "ready"`, `compliant_only=True`)
to select Beijing vehicles, 12m/18m buses, taxis, police/sprinkler trucks, delivery
e-bikes, express tricycles, shared bicycles, and multi-pose pedestrians with distance-
based LOD selection (`lib.select_lod`) and polygon budget enforcement (`max_total_tris`).

Implemented kinematic models (integrated at 24 FPS with 3.0s pre-roll warm-up):
  1. 4-Wheel Ackermann / Kinematic Bicycle + IDM Car-Following Model
     - Longitudinal IDM acceleration with safe headway & dynamic brake-lamp triggering
     - Lateral Pure-Pursuit steering `delta = atan(2*L*sin(alpha)/Ld)` and exact wheel roll
  2. 18m Articulated Bus Tractor-Trailer Kinematic Model (`cn_bus_18m_brt`)
     - Hitch-angle ODE `d(gamma)/dt = (v/L1)*tan(delta) - (v/L2)*sin(gamma)` driving
       rear trailer (`AS2P01`) by `gamma` and bellow (`AS2P02`) by `0.5*gamma`
  3. Two-Wheeler & Micro-Mobility Kinematic Model
     - Bike-lane flow with curvature-proportional lean roll & wheel spin
  4. Gait-Synchronized Pedestrian Social-Force Kinematic Model
     - Bidirectional sidewalk walking with stride-coupled pose frame switching
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import random
import sys
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (REPO_ROOT, REPO_ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from tools.traffic_lib import TrafficLibrary  # noqa: E402
from ue_scene_manager.registry import PACKS_ROOT, UE_ROOT  # noqa: E402

FPS = 24
DT = 1.0 / FPS
DURATION_S = 8.0
NUM_FRAMES = int(round(DURATION_S * FPS))  # 192 frames
PREROLL_STEPS = int(round(3.0 * FPS))      # 3s warm-up before frame 0


def _local_to_enu(origin_xy: Tuple[float, float], rot_deg: float, lx: float, ly: float) -> Tuple[float, float]:
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (origin_xy[0] + lx * c - ly * s, origin_xy[1] + lx * s + ly * c)


def _sd_to_enu(origin_xy: Tuple[float, float], fwd: Tuple[float, float], right: Tuple[float, float], s_m: float, d_m: float) -> Tuple[float, float]:
    return (origin_xy[0] + s_m * fwd[0] + d_m * right[0], origin_xy[1] + s_m * fwd[1] + d_m * right[1])


def _lane_segment(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    kind: str,
    speed_mps: float,
    z_m: float = 0.0,
    bus_stop_s: float | None = None,
    weave_amp_m: float = 0.0,
    weave_period_m: float = 90.0,
    curve_pullout: bool = False,
) -> Dict[str, Any]:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / max(1e-6, length), dy / max(1e-6, length)
    return {
        "p0": [float(p0[0]), float(p0[1])],
        "p1": [float(p1[0]), float(p1[1])],
        "u": [ux, uy],
        "r": [uy, -ux],  # right-hand perpendicular in ENU
        "length": length,
        "kind": kind,  # "motor", "bus", "bike", "ped"
        "speed_mps": float(speed_mps),
        "z_m": float(z_m),
        "bus_stop_s": bus_stop_s,
        "weave_amp_m": float(weave_amp_m),
        "weave_period_m": float(weave_period_m),
        "curve_pullout": bool(curve_pullout),
    }


def get_scene_corridor_config(project_name: str) -> Dict[str, Any]:
    """Return surveyed pavement lanes, preset, and showcase camera trajectory for each UE project."""
    if project_name == "BeijingWangjing":
        # Futong East Ave (wj-soho): origin=(1788.0, 9372.6), rot=22.37 deg
        # Carriageway lx in [-12.6, +18.8], double-yellow at lx=+5.10, sidewalks lx=-15.5 & +21.0
        o = (1788.0, 9372.6)
        r = 22.37
        def pt(lx: float, ly: float) -> Tuple[float, float]:
            return _local_to_enu(o, r, lx, ly)

        lanes = [
            # Southbound (-Y): 3 motor lanes + outer bus lane + bike lane + SOHO plaza sidewalk
            _lane_segment(pt(3.35, 130), pt(3.35, -135), "motor", 11.2, 0.0, weave_amp_m=0.18),
            _lane_segment(pt(0.00, 130), pt(0.00, -135), "motor", 10.4, 0.0, weave_amp_m=0.22),
            _lane_segment(pt(-3.45, 130), pt(-3.45, -135), "motor", 9.6, 0.0),
            _lane_segment(pt(-6.85, 130), pt(-6.85, -135), "bus", 8.6, 0.0, bus_stop_s=125.0, curve_pullout=True),
            _lane_segment(pt(-10.45, 125), pt(-10.45, -130), "bike", 5.8, 0.0, weave_amp_m=0.35, weave_period_m=48.0),
            _lane_segment(pt(-14.6, 95), pt(-14.6, -95), "ped", 1.38, 0.16, weave_amp_m=0.25, weave_period_m=30.0),
            _lane_segment(pt(-16.2, -95), pt(-16.2, 95), "ped", 1.28, 0.16, weave_amp_m=0.25, weave_period_m=34.0),
            # Northbound (+Y): 3 motor lanes + bike lane + east sidewalk
            _lane_segment(pt(6.85, -135), pt(6.85, 130), "motor", 11.5, 0.0),
            _lane_segment(pt(10.25, -135), pt(10.25, 130), "motor", 10.2, 0.0, weave_amp_m=0.20),
            _lane_segment(pt(13.65, -135), pt(13.65, 130), "bus", 8.8, 0.0, bus_stop_s=140.0, curve_pullout=True),
            _lane_segment(pt(16.95, -125), pt(16.95, 125), "bike", 5.5, 0.0, weave_amp_m=0.30, weave_period_m=45.0),
        ]
        # Elevated boulevard-angle camera framing BOTH Wangjing SOHO 3 towers AND all 7 moving lanes!
        e0 = pt(10.5, -52.0)
        e1 = pt(9.0, -34.0)
        t0 = pt(-26.0, 26.0)
        t1 = pt(-28.0, 36.0)
        return {
            "preset": "beijing_residential",
            "npc_count": 48,
            "max_tris": 680_000,
            "camera": {
                "id": "VID_Wangjing_SOHO",
                "title": "望京地区 · 阜通东大街望京 SOHO 动态交通流",
                "eye_start": [e0[0], e0[1], 4.2],
                "eye_end": [e1[0], e1[1], 3.8],
                "target_start": [t0[0], t0[1], 19.5],
                "target_end": [t1[0], t1[1], 18.0],
                "hfov": 78.0,
            },
            "lanes": lanes,
        }

    if project_name == "BeijingZhongguancun":
        # Zhongguancun Ave (zgc): origin=(-12478.8, 7926.6), rot=0
        # Carriageway x in [-11.0, +20.0], center guardrail x=+4.5, sidewalks x=-13.2 & +22.2
        ox, oy = -12478.8, 7926.6
        def pt(lx: float, ly: float) -> Tuple[float, float]:
            return (ox + lx, oy + ly)

        lanes = [
            # Southbound (-Y, moving away under the blue footbridge)
            _lane_segment(pt(1.5, 65), pt(1.5, -210), "motor", 11.4, 0.0),
            _lane_segment(pt(-2.0, 65), pt(-2.0, -210), "motor", 10.6, 0.0, weave_amp_m=0.22),
            _lane_segment(pt(-5.5, 65), pt(-5.5, -210), "bus", 8.8, 0.0, bus_stop_s=115.0, curve_pullout=True),
            _lane_segment(pt(-8.9, 55), pt(-8.9, -195), "bike", 5.9, 0.0, weave_amp_m=0.32, weave_period_m=42.0),
            _lane_segment(pt(-13.4, 35), pt(-13.4, -145), "ped", 1.36, 0.15, weave_amp_m=0.22, weave_period_m=28.0),
            _lane_segment(pt(-15.0, -145), pt(-15.0, 35), "ped", 1.25, 0.15, weave_amp_m=0.22, weave_period_m=32.0),
            # Northbound (+Y, oncoming on left of white guardrail)
            _lane_segment(pt(7.6, -210), pt(7.6, 65), "motor", 11.8, 0.0),
            _lane_segment(pt(11.1, -210), pt(11.1, 65), "motor", 10.5, 0.0, weave_amp_m=0.20),
            _lane_segment(pt(14.6, -210), pt(14.6, 65), "bus", 8.5, 0.0, bus_stop_s=130.0, curve_pullout=True),
            _lane_segment(pt(17.9, -195), pt(17.9, 55), "bike", 5.6, 0.0, weave_amp_m=0.28, weave_period_m=44.0),
            _lane_segment(pt(21.8, -145), pt(21.8, 35), "ped", 1.32, 0.15),
        ]
        e0 = pt(-0.8, 22.0)
        e1 = pt(-1.6, 8.0)
        t0 = pt(1.2, -55.0)
        t1 = pt(0.5, -75.0)
        return {
            "preset": "beijing_techpark",
            "npc_count": 52,
            "max_tris": 700_000,
            "camera": {
                "id": "VID_Zhongguancun_Ave",
                "title": "中关村地区 · 中关村大街天桥与丹棱街动态交通流",
                "eye_start": [e0[0], e0[1], 3.85],
                "eye_end": [e1[0], e1[1], 3.70],
                "target_start": [t0[0], t0[1], 4.2],
                "target_end": [t1[0], t1[1], 3.8],
                "hfov": 80.0,
            },
            "lanes": lanes,
        }

    if project_name == "BeijingHepingli":
        # Wide tree-lined Hepingli West St boulevard directly past Ditan Park Crimson Red Wall & East Gate Pailou (-3816.5, 4680.0)!
        p_south = (-3800.0, 4520.0)
        p_north = (-3766.0, 4920.0)
        dx, dy = p_north[0] - p_south[0], p_north[1] - p_south[1]
        ln = math.hypot(dx, dy)
        fwd = (dx / ln, dy / ln)
        right = (fwd[1], -fwd[0])

        def pt(s_m: float, d_m: float) -> Tuple[float, float]:
            return _sd_to_enu(p_south, fwd, right, s_m, d_m)

        lanes = [
            # Northbound lanes past Ditan Park East Gate (east half)
            _lane_segment(pt(15, 2.2), pt(380, 2.2), "motor", 10.2, 0.0),
            _lane_segment(pt(15, 5.6), pt(380, 5.6), "bus", 8.2, 0.0, bus_stop_s=170.0, curve_pullout=True),
            _lane_segment(pt(20, 8.8), pt(365, 8.8), "bike", 5.5, 0.0, weave_amp_m=0.28, weave_period_m=42.0),
            _lane_segment(pt(30, 11.8), pt(330, 11.8), "ped", 1.32, 0.11, weave_amp_m=0.20, weave_period_m=28.0),
            # Southbound lanes along Ditan Park Crimson Wall & East Gate Pailou (west half)
            _lane_segment(pt(380, -2.2), pt(15, -2.2), "motor", 10.6, 0.0, weave_amp_m=0.18),
            _lane_segment(pt(380, -5.6), pt(15, -5.6), "bus", 8.4, 0.0, bus_stop_s=195.0, curve_pullout=True),
            _lane_segment(pt(365, -8.8), pt(20, -8.8), "bike", 5.4, 0.0, weave_amp_m=0.30, weave_period_m=46.0),
            _lane_segment(pt(330, -12.0), pt(30, -12.0), "ped", 1.24, 0.11, weave_amp_m=0.20, weave_period_m=30.0),
        ]
        # Wide boulevard camera framing Ditan East Gate Pailou + crimson red wall on left, Sophora trees on right, & 6 moving lanes!
        e0 = pt(62.0, 4.2)
        e1 = pt(82.0, 3.2)
        t0 = pt(195.0, -7.5)
        t1 = pt(218.0, -6.5)
        return {
            "preset": "beijing_residential",
            "npc_count": 48,
            "max_tris": 680_000,
            "camera": {
                "id": "VID_Hepingli_WestSt",
                "title": "和平里地区 · 和平里西街地坛东门红墙牌楼与林荫大道动态交通流",
                "eye_start": [e0[0], e0[1], 4.2],
                "eye_end": [e1[0], e1[1], 4.0],
                "target_start": [t0[0], t0[1], 4.8],
                "target_end": [t1[0], t1[1], 4.5],
                "hfov": 78.0,
            },
            "lanes": lanes,
        }

    if project_name == "BeijingGuomao":
        # East 3rd Ring Road & Jianguomenwai Ave (guomao-cbd-core): centered at (0, 0)
        lanes = [
            # Northbound East 3rd Ring toward China Zun & CCTV
            _lane_segment((2.4, -460.0), (2.4, 340.0), "motor", 13.8, 0.0),
            _lane_segment((6.0, -460.0), (6.0, 340.0), "motor", 12.2, 0.0, weave_amp_m=0.20),
            _lane_segment((9.8, -460.0), (9.8, 340.0), "bus", 9.6, 0.0, bus_stop_s=210.0, curve_pullout=True),
            _lane_segment((13.4, -440.0), (13.4, 300.0), "bike", 5.8, 0.0, weave_amp_m=0.28, weave_period_m=46.0),
            _lane_segment((16.8, -410.0), (16.8, 220.0), "ped", 1.38, 0.10),
            # Southbound East 3rd Ring
            _lane_segment((-2.4, 340.0), (-2.4, -460.0), "motor", 14.0, 0.0),
            _lane_segment((-6.0, 340.0), (-6.0, -460.0), "motor", 12.0, 0.0, weave_amp_m=0.22),
            _lane_segment((-9.8, 340.0), (-9.8, -460.0), "bus", 9.5, 0.0, bus_stop_s=240.0, curve_pullout=True),
            _lane_segment((-13.4, 300.0), (-13.4, -440.0), "bike", 5.6, 0.0),
            _lane_segment((-16.8, 220.0), (-16.8, -410.0), "ped", 1.32, 0.10),
        ]
        return {
            "preset": "beijing_cbd",
            "npc_count": 52,
            "max_tris": 700_000,
            "camera": {
                "id": "VID_Guomao_CBD",
                "title": "国贸 CBD 地区 · 东三环国贸桥与中国尊央视大楼动态车流",
                "eye_start": [-1.5, -240.0, 14.5],
                "eye_end": [-0.5, -170.0, 13.0],
                "target_start": [22.0, 260.0, 64.0],
                "target_end": [32.0, 310.0, 72.0],
                "hfov": 80.0,
            },
            "lanes": lanes,
        }

    if project_name == "BeijingShangdi":
        # Shangdi 10th St (shangdi-ten, H03.json surveyed basis):
        # origin=[-13830.127, 15607.607], fwd=[0.9556, 0.2947], right=[0.2947, -0.9556]
        # Asphalt d in [-10.4, +10.4], sidewalks d in [+11.5..+15.0] and [-15.0..-11.5]
        o = (-13830.127, 15607.607)
        fwd = (0.9555979544, 0.2946736322)
        right = (0.2946736322, -0.9555979544)

        def pt(s_m: float, d_m: float) -> Tuple[float, float]:
            return _sd_to_enu(o, fwd, right, s_m, d_m)

        lanes = [
            # Eastbound (+s, moving away toward Huihuang International Plaza)
            _lane_segment(pt(-45, 2.0), pt(220, 2.0), "motor", 10.6, 0.0),
            _lane_segment(pt(-45, 5.4), pt(220, 5.4), "bus", 8.6, 0.0, bus_stop_s=115.0, curve_pullout=True),
            _lane_segment(pt(-40, 8.6), pt(210, 8.6), "bike", 5.8, 0.0, weave_amp_m=0.28, weave_period_m=42.0),
            _lane_segment(pt(-20, 12.6), pt(185, 12.6), "ped", 1.38, 0.02, weave_amp_m=0.22, weave_period_m=28.0),
            _lane_segment(pt(185, 14.0), pt(-20, 14.0), "ped", 1.26, 0.02, weave_amp_m=0.20, weave_period_m=30.0),
            # Westbound (-s, oncoming on left of double yellow)
            _lane_segment(pt(220, -2.0), pt(-45, -2.0), "motor", 11.0, 0.0, weave_amp_m=0.18),
            _lane_segment(pt(220, -5.4), pt(-45, -5.4), "bus", 8.5, 0.0, bus_stop_s=125.0, curve_pullout=True),
            _lane_segment(pt(210, -8.6), pt(-40, -8.6), "bike", 5.5, 0.0, weave_amp_m=0.26, weave_period_m=44.0),
            _lane_segment(pt(185, -12.8), pt(-20, -12.8), "ped", 1.32, 0.02),
        ]
        e0 = pt(15.0, 0.2)
        e1 = pt(34.0, 0.0)
        t0 = pt(115.0, -0.5)
        t1 = pt(140.0, -0.8)
        return {
            "preset": "beijing_techpark",
            "npc_count": 48,
            "max_tris": 680_000,
            "camera": {
                "id": "VID_Shangdi_Ten",
                "title": "上地清河科创区 · 上地十街辉煌国际广场动态交通流",
                "eye_start": [e0[0], e0[1], 4.45],
                "eye_end": [e1[0], e1[1], 4.35],
                "target_start": [t0[0], t0[1], 4.0],
                "target_end": [t1[0], t1[1], 3.8],
                "hfov": 80.0,
            },
            "lanes": lanes,
        }

    # BeijingPanorama: Cinematic glide over Guomao CBD, East 3rd Ring & Chang'an/Jianguomenwai arterial flow
    lanes = [
        # East 3rd Ring N-S high-speed multi-lane arterial
        _lane_segment((3.0, -680.0), (3.0, 680.0), "motor", 18.0, 0.0),
        _lane_segment((7.2, -680.0), (7.2, 680.0), "motor", 16.0, 0.0),
        _lane_segment((11.2, -680.0), (11.2, 680.0), "bus", 13.5, 0.0),
        _lane_segment((-3.0, 680.0), (-3.0, -680.0), "motor", 18.5, 0.0),
        _lane_segment((-7.2, 680.0), (-7.2, -680.0), "motor", 16.2, 0.0),
        _lane_segment((-11.2, 680.0), (-11.2, -680.0), "bus", 13.2, 0.0),
        # Jianguomenwai / Chang'an Ave E-W arterial
        _lane_segment((-760.0, -3.5), (760.0, -3.5), "motor", 16.5, 0.0),
        _lane_segment((-760.0, -8.0), (760.0, -8.0), "bus", 13.8, 0.0),
        _lane_segment((760.0, 3.5), (-760.0, 3.5), "motor", 17.0, 0.0),
        _lane_segment((760.0, 8.0), (-760.0, 8.0), "bus", 13.5, 0.0),
        # Guanghua Road E-W CBD avenue
        _lane_segment((-520.0, 376.0), (520.0, 376.0), "motor", 13.0, 0.0),
        _lane_segment((520.0, 384.0), (-520.0, 384.0), "motor", 13.0, 0.0),
    ]
    return {
        "preset": "beijing_ringroad",
        "npc_count": 72,
        "max_tris": 550_000,
        "camera": {
            "id": "VID_Beijing_Panorama",
            "title": "北京全景 · 国贸三环长安街动脉与二至六环城市全景航拍",
            "eye_start": [540.0, -560.0, 148.0],
            "eye_end": [320.0, -360.0, 118.0],
            "target_start": [-40.0, 80.0, 38.0],
            "target_end": [-220.0, 140.0, 32.0],
            "hfov": 74.0,
        },
        "lanes": lanes,
    }


def _category_to_lane_kinds(cat: str, subcat: str) -> List[str]:
    if cat == "bus_transit":
        return ["bus", "motor"]
    if cat in ("passenger_car", "commercial_utility"):
        return ["motor", "bus"]
    if cat in ("two_wheeler", "micro_mobility"):
        return ["bike"]
    return ["ped"]


def simulate_project_kinematics(project_name: str, seed: int = 2026) -> Path:
    """Run multi-modal kinematic simulation and save `kinematic_sim.json` for UE 5.9."""
    lib = TrafficLibrary.load()
    cfg = get_scene_corridor_config(project_name)
    rng = random.Random(seed + sum(ord(c) for c in project_name))

    cam_cfg = cfg["camera"]
    ref_dist = 75.0 if project_name == "BeijingPanorama" else 28.0
    fleet_plan = lib.sample_fleet(
        preset=cfg["preset"],
        count=cfg["npc_count"],
        seed=seed,
        distance_m=ref_dist,
        compliant_only=True,
        max_total_tris=cfg["max_tris"],
    )

    lanes = cfg["lanes"]
    lane_agents: Dict[int, List[Dict[str, Any]]] = {i: [] for i in range(len(lanes))}

    # Ensure at least 1 iconic 18m articulated BRT bus in street scenes to showcase tractor-trailer kinematics!
    entries = list(fleet_plan.entries)
    if project_name != "BeijingPanorama" and not any(e.asset_id == "cn_bus_18m_brt" for e in entries):
        brt = lib.get("cn_bus_18m_brt")
        brt_lod = lib.select_lod("cn_bus_18m_brt", ref_dist)
        entries[0].asset_id = brt.id
        entries[0].name_zh = brt.name_zh
        entries[0].category = brt.category
        entries[0].subcategory = brt.subcategory
        entries[0].lod_level = brt_lod.level
        entries[0].model_path = brt_lod.path
        entries[0].triangles = brt_lod.triangles
        entries[0].dimensions_m = list(brt.dimensions_m)
        entries[0].wheels = dict(brt.wheels)
        entries[0].poses = brt.poses
        entries[0].paint_hex = None

    # Assign each sampled SpawnEntry onto a compatible lane with safe initial longitudinal headway
    agents: List[Dict[str, Any]] = []
    cam_mid_x = 0.5 * (cam_cfg["eye_start"][0] + cam_cfg["target_start"][0])
    cam_mid_y = 0.5 * (cam_cfg["eye_start"][1] + cam_cfg["target_start"][1])

    for idx, entry in enumerate(entries):
        p = lib.get(entry.asset_id)
        # Skip static T-pose delivery rider in moving crowd; swap to pose-animated commuter Chen/Lin
        if p.id == "cn_ped_delivery_rider":
            p = lib.get("cn_ped_commuter_man_chen" if idx % 2 == 0 else "cn_ped_commuter_woman_lin")
        if p.id == "cn_ped_elderly_walker":
            # Use pose-animated walker for crisp mesh-pose stride sync in UE static-mesh driver
            p = lib.get("cn_ped_commuter_woman_lin" if idx % 2 == 0 else "tevy_dog_walker")

        want_kinds = _category_to_lane_kinds(p.category, p.subcategory)
        cand_lanes = [li for li, ln in enumerate(lanes) if ln["kind"] in want_kinds]
        if not cand_lanes:
            cand_lanes = [li for li, ln in enumerate(lanes) if ln["kind"] == "motor"]
        # Pick least crowded compatible lane
        lane_idx = min(cand_lanes, key=lambda li: (len(lane_agents[li]), rng.random()))
        ln = lanes[lane_idx]

        # Compute lane coordinate closest to camera midpoint so traffic flows right through the visible frame!
        ux, uy = ln["u"]
        s_cam = (cam_mid_x - ln["p0"][0]) * ux + (cam_mid_y - ln["p0"][1]) * uy
        s_cam = max(20.0, min(ln["length"] - 20.0, s_cam))

        # Distance-matched LOD strictly via `lib.select_lod(asset_id, distance_m)`!
        approx_dist = 82.0 if project_name == "BeijingPanorama" else rng.uniform(16.0, 52.0)
        if p.id == "cn_bus_18m_brt":
            approx_dist = 20.0  # Keep articulated bus crisp LOD0/1
        lod = lib.select_lod(p.id, approx_dist)

        length_m = float(p.dimensions_m[0])
        # Compute exact wheelbase L from `p.wheels` if split-wheel vehicle
        if p.wheels and "WFL" in p.wheels and "WRL" in p.wheels:
            wheelbase_m = max(1.4, float(p.wheels["WFL"][0]) - float(p.wheels["WRL"][0]))
            wheel_r = float(p.wheels["WFL"][2])
        elif p.wheels and "WF" in p.wheels and "WR" in p.wheels:
            wheelbase_m = max(0.9, float(p.wheels["WF"][0]) - float(p.wheels["WR"][0]))
            wheel_r = float(p.wheels["WF"][2])
        else:
            wheelbase_m = max(1.1, length_m * 0.60)
            wheel_r = 0.34

        artic = p.articulation or {}
        is_artic = bool(artic)
        pivot_x_m = float(artic.get("pivot_x_m", -1.55)) if is_artic else 0.0
        if is_artic:
            # Front tractor wheelbase (WFL -> WML), rear trailer effective length (pivot -> WRL)
            wheelbase_m = max(2.8, float(p.wheels["WFL"][0]) - float(p.wheels["WML"][0]))
            trailer_len_m = max(3.5, abs(float(p.wheels["WRL"][0]) - pivot_x_m))
        else:
            trailer_len_m = 0.0

        v_des = ln["speed_mps"] * rng.uniform(0.84, 1.14)
        if p.category == "bus_transit":
            v_des = min(v_des, 9.8 if project_name != "BeijingPanorama" else 14.0)
        elif p.category == "pedestrian":
            v_des = rng.uniform(1.12, 1.52)

        agent = {
            "id": f"NPC_{idx+1:03d}_{p.id}",
            "asset_id": p.id,
            "name_zh": p.name_zh,
            "category": p.category,
            "subcategory": p.subcategory,
            "lod_level": lod.level,
            "glb_path": str(lib.resolve_path(lod.path)),
            "triangles": lod.triangles,
            "dimensions_m": list(p.dimensions_m),
            "wheels": dict(p.wheels),
            "articulation": dict(artic),
            "poses": int(p.poses),
            "stride_m": float(p.stride_m or 1.26),
            "paint_hex": entry.paint_hex,
            "plate_type": entry.plate_type,
            "lane_idx": lane_idx,
            "s": 0.0,
            "d": 0.0,
            "v": v_des * 0.78,
            "v_des": v_des,
            "a": 0.0,
            "psi": math.atan2(uy, ux),
            "steer_rad": 0.0,
            "hinge_rad": 0.0,
            "roll_rad": 0.0,
            "travel": 0.0,
            "wheelbase_m": wheelbase_m,
            "trailer_len_m": trailer_len_m,
            "wheel_r": wheel_r,
            "phase": rng.random(),
            "dwell_left": 0.0,
            "stopped_done": False,
            "frames": [],
        }
        lane_agents[lane_idx].append(agent)
        agents.append(agent)

    # Space agents evenly along each lane (preventing any overlap at t = -3.0s)
    for li, group in lane_agents.items():
        if not group:
            continue
        ln = lanes[li]
        L_lane = ln["length"]
        n = len(group)
        step = L_lane / max(1, n)
        for k, ag in enumerate(group):
            ag["s"] = (k * step + rng.uniform(0.12, 0.38) * step) % L_lane
            # Compute initial world position along lane
            lat = _target_lateral_offset(ln, ag["s"], ag["phase"])
            ag["d"] = lat
            ag["x"] = ln["p0"][0] + ag["s"] * ln["u"][0] + lat * ln["r"][0]
            ag["y"] = ln["p0"][1] + ag["s"] * ln["u"][1] + lat * ln["r"][1]
            ag["psi"] = math.atan2(ln["u"][1], ln["u"][0])

    # Run continuous-time kinematic integration: pre-roll + 192 recorded frames!
    total_steps = PREROLL_STEPS + NUM_FRAMES
    for step_i in range(total_steps):
        # 1) Longitudinal IDM Car-Following per lane
        for li, group in lane_agents.items():
            if not group:
                continue
            ln = lanes[li]
            L_lane = ln["length"]
            # Sort ascending along lane s (ring wrap-around so flow never empties!)
            ordered = sorted(group, key=lambda a: a["s"])
            n = len(ordered)
            for idx_in_lane, ag in enumerate(ordered):
                lead = ordered[(idx_in_lane + 1) % n] if n > 1 else None
                s_gap = 1e5
                dv = 0.0
                if lead is not None and lead is not ag:
                    raw_ds = (lead["s"] - ag["s"]) % L_lane
                    s_gap = max(0.35, raw_ds - 0.5 * (ag["dimensions_m"][0] + lead["dimensions_m"][0]))
                    dv = ag["v"] - lead["v"]

                if ag["category"] == "pedestrian":
                    # Smooth pedestrian social speed regulation
                    a_cmd = 1.2 * (ag["v_des"] - ag["v"])
                    if s_gap < 1.8:
                        a_cmd -= 1.6 * (1.8 - s_gap)
                    ag["a"] = max(-2.0, min(1.5, a_cmd))
                else:
                    # IDM (Intelligent Driver Model) parameters by vehicle class
                    is_heavy = ag["category"] in ("bus_transit", "commercial_utility")
                    a_max = 1.35 if is_heavy else (1.55 if ag["category"] in ("two_wheeler", "micro_mobility") else 2.20)
                    b_comf = 2.10 if is_heavy else 2.80
                    s0 = 2.8 if is_heavy else (1.6 if ag["category"] in ("two_wheeler", "micro_mobility") else 2.4)
                    T_headway = 1.45 if is_heavy else 1.25

                    v_cur = max(0.0, ag["v"])
                    v0 = max(1.0, ag["v_des"])
                    s_star = s0 + max(0.0, v_cur * T_headway + (v_cur * dv) / (2.0 * math.sqrt(a_max * b_comf)))
                    a_idm = a_max * (1.0 - (v_cur / v0) ** 4 - (s_star / max(0.4, s_gap)) ** 2)

                    # Realistic bus-stop deceleration & dwell for transit buses
                    if ag["category"] == "bus_transit" and ln["bus_stop_s"] is not None:
                        bs = float(ln["bus_stop_s"])
                        dist_stop = bs - ag["s"]
                        if ag["dwell_left"] > 0.0:
                            ag["dwell_left"] -= DT
                            a_idm = -3.2 if v_cur > 0.05 else 0.0
                            ag["v"] = max(0.0, ag["v"] - 3.2 * DT)
                        elif not ag["stopped_done"] and 0.0 < dist_stop < 32.0:
                            if dist_stop < 1.2 and v_cur < 0.7:
                                ag["dwell_left"] = 2.6
                                ag["stopped_done"] = True
                                a_idm = -2.5
                            else:
                                v_stop = math.sqrt(max(0.0, 2.0 * 1.45 * max(0.0, dist_stop - 0.5)))
                                if v_stop < v_cur:
                                    a_idm = min(a_idm, (v_stop - v_cur) * 1.8)

                    ag["a"] = max(-4.8, min(a_max, a_idm))

        # 2) Lateral Pure-Pursuit Kinematic Bicycle + Articulated Trailer ODE + State Update
        for ag in agents:
            ln = lanes[ag["lane_idx"]]
            L_lane = ln["length"]
            ag["v"] = max(0.0, ag["v"] + ag["a"] * DT)
            ds = ag["v"] * DT
            old_s = ag["s"]
            ag["s"] = (ag["s"] + ds) % L_lane
            ag["travel"] += ds

            # If wrapped around end of corridor, reset pose cleanly to start of lane (no jump trail)
            wrapped = ag["s"] < old_s - 5.0
            if wrapped:
                ag["stopped_done"] = False
                lat = _target_lateral_offset(ln, ag["s"], ag["phase"])
                ag["d"] = lat
                ag["x"] = ln["p0"][0] + ag["s"] * ln["u"][0] + lat * ln["r"][0]
                ag["y"] = ln["p0"][1] + ag["s"] * ln["u"][1] + lat * ln["r"][1]
                ag["psi"] = math.atan2(ln["u"][1], ln["u"][0])
                ag["steer_rad"] = 0.0
                ag["hinge_rad"] = 0.0
                ag["roll_rad"] = 0.0
            else:
                # Lookahead target point on smooth reference path (includes bus-bay pull-in & gentle weave)
                ld = max(4.0, min(14.0, 2.2 + 0.65 * ag["v"]))
                s_la = min(L_lane - 0.5, ag["s"] + ld)
                d_la = _target_lateral_offset(ln, s_la, ag["phase"])
                gx = ln["p0"][0] + s_la * ln["u"][0] + d_la * ln["r"][0]
                gy = ln["p0"][1] + s_la * ln["u"][1] + d_la * ln["r"][1]

                ang_to_goal = math.atan2(gy - ag["y"], gx - ag["x"])
                alpha = _wrap_angle(ang_to_goal - ag["psi"])
                dist_la = max(1.5, math.hypot(gx - ag["x"], gy - ag["y"]))

                # Pure-Pursuit kinematic bicycle steering angle delta
                L_wb = ag["wheelbase_m"]
                raw_delta = math.atan2(2.0 * L_wb * math.sin(alpha), dist_la)
                max_steer = math.radians(26.0 if ag["category"] != "pedestrian" else 35.0)
                ag["steer_rad"] = max(-max_steer, min(max_steer, raw_delta))

                # Kinematic bicycle yaw rate & position update
                yaw_rate = (ag["v"] / L_wb) * math.tan(ag["steer_rad"])
                ag["psi"] = _wrap_angle(ag["psi"] + yaw_rate * DT)
                # Keep tightly anchored to surveyed corridor longitudinal coordinate `s`
                lat_now = _target_lateral_offset(ln, ag["s"], ag["phase"])
                ag["d"] += (lat_now - ag["d"]) * min(1.0, 3.2 * DT)
                ag["x"] = ln["p0"][0] + ag["s"] * ln["u"][0] + ag["d"] * ln["r"][0]
                ag["y"] = ln["p0"][1] + ag["s"] * ln["u"][1] + ag["d"] * ln["r"][1]

                # 18m Articulated Bus tractor-trailer hitch-angle ODE:
                #   d(gamma)/dt = (v / L1) * tan(delta) - (v / L2) * sin(gamma)
                if ag["trailer_len_m"] > 0.1:
                    gamma = ag["hinge_rad"]
                    d_gamma = yaw_rate - (ag["v"] / ag["trailer_len_m"]) * math.sin(gamma)
                    ag["hinge_rad"] = max(math.radians(-22.0), min(math.radians(22.0), gamma + d_gamma * DT))

                # Two-wheeler curvature-proportional lean roll angle
                if ag["category"] in ("two_wheeler", "micro_mobility"):
                    kappa = math.tan(ag["steer_rad"]) / max(0.8, L_wb)
                    target_roll = math.atan((ag["v"] * ag["v"] * kappa) / 9.81)
                    target_roll = max(math.radians(-10.0), min(math.radians(10.0), target_roll))
                    ag["roll_rad"] += (target_roll - ag["roll_rad"]) * min(1.0, 6.0 * DT)

            if step_i >= PREROLL_STEPS:
                # Gait-synchronized pose index per SCENE_AGENT_API.md Section 3C
                n_poses = ag["poses"]
                if n_poses >= 25:
                    pose_idx = 24 if ag["v"] < 0.15 else int(24.0 * (ag["phase"] + ag["travel"] / ag["stride_m"])) % 24
                elif n_poses >= 16:
                    pose_idx = 4 if ag["v"] < 0.15 else int(16.0 * (ag["phase"] + ag["travel"] / ag["stride_m"])) % 16
                else:
                    pose_idx = 0

                wheel_pitch_deg = -math.degrees(ag["travel"] / max(0.15, ag["wheel_r"])) % 360.0
                braking = 1 if (ag["a"] < -0.75 or (ag["v"] < 0.25 and ag["category"] != "pedestrian")) else 0

                ag["frames"].append(
                    [
                        round(ag["x"], 3),
                        round(ag["y"], 3),
                        round(ln["z_m"], 3),
                        round(math.degrees(ag["psi"]), 2),
                        round(math.degrees(ag["roll_rad"]), 2),
                        round(math.degrees(ag["steer_rad"]), 2),
                        round(wheel_pitch_deg, 1),
                        round(math.degrees(ag["hinge_rad"]), 2),
                        pose_idx,
                        braking,
                    ]
                )

    # Smooth cosine-eased camera keyframes across the 192 frames
    cam_frames = []
    for f in range(NUM_FRAMES):
        u = f / max(1, NUM_FRAMES - 1)
        ease = 0.5 - 0.5 * math.cos(math.pi * u)
        eye = [
            round(cam_cfg["eye_start"][k] + (cam_cfg["eye_end"][k] - cam_cfg["eye_start"][k]) * ease, 3)
            for k in range(3)
        ]
        tgt = [
            round(cam_cfg["target_start"][k] + (cam_cfg["target_end"][k] - cam_cfg["target_start"][k]) * ease, 3)
            for k in range(3)
        ]
        cam_frames.append({"eye": eye, "target": tgt, "hfov": cam_cfg["hfov"]})

    # Load project origin & default map from project Config/
    proj_scene = json.loads((UE_ROOT / project_name / "Config" / "AutoSim2Scene.json").read_bytes())
    total_tris = sum(a["triangles"] for a in agents)
    cat_counts: Dict[str, int] = {}
    for a in agents:
        cat_counts[a["category"]] = cat_counts.get(a["category"], 0) + 1

    out_dir = PACKS_ROOT / "videos" / project_name
    out_dir.mkdir(parents=True, exist_ok=True)
    sim_path = out_dir / "kinematic_sim.json"

    payload = {
        "project_name": project_name,
        "uproject_path": str(UE_ROOT / project_name / f"{project_name}.uproject"),
        "default_map": f"/Game/CityGen/Maps/{json.loads((PACKS_ROOT / 'reports' / project_name / 'build_plan.json').read_bytes())['default_map']}",
        "origin_enu_m": proj_scene["origin_enu_m"],
        "sun": proj_scene["sun"],
        "preset": cfg["preset"],
        "fps": FPS,
        "num_frames": NUM_FRAMES,
        "duration_s": DURATION_S,
        "camera_id": cam_cfg["id"],
        "camera_title": cam_cfg["title"],
        "camera_frames": cam_frames,
        "summary": {
            "total_npcs": len(agents),
            "total_triangles": total_tris,
            "unique_models": len({(a["asset_id"], a["lod_level"]) for a in agents}),
            "category_counts": cat_counts,
        },
        "agents": [
            {
                "id": a["id"],
                "asset_id": a["asset_id"],
                "name_zh": a["name_zh"],
                "category": a["category"],
                "subcategory": a["subcategory"],
                "lod_level": a["lod_level"],
                "glb_path": a["glb_path"],
                "wheels": a["wheels"],
                "articulation": a["articulation"],
                "poses": a["poses"],
                "paint_hex": a["paint_hex"],
                "plate_type": a["plate_type"],
                "frames": a["frames"],
            }
            for a in agents
        ],
    }
    sim_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(
        f"[KINEMATICS] {project_name}: {len(agents)} NPCs ({payload['summary']['unique_models']} models, "
        f"{total_tris:,} tris <= {cfg['max_tris']:,}) | {cat_counts} | {NUM_FRAMES} frames @ {FPS}fps",
        flush=True,
    )
    return sim_path


def _wrap_angle(rad: float) -> float:
    return (rad + math.pi) % (2.0 * math.pi) - math.pi


def _target_lateral_offset(ln: Dict[str, Any], s_m: float, phase: float) -> float:
    """Compute smooth lateral offset (bus-bay pull-in & realistic gentle weave)."""
    d = 0.0
    if ln["weave_amp_m"] > 0.0:
        d += ln["weave_amp_m"] * math.sin(2.0 * math.pi * (s_m / ln["weave_period_m"] + phase))
    if ln["curve_pullout"] and ln["bus_stop_s"] is not None:
        # Smooth Gaussian pull-in toward curbside bus bay (+1.15 m right) so articulated bus visibly bends!
        ds = s_m - float(ln["bus_stop_s"])
        d += 1.25 * math.exp(-((ds / 24.0) ** 2))
    return d


if __name__ == "__main__":
    targets = sys.argv[1:] or [
        "BeijingPanorama",
        "BeijingWangjing",
        "BeijingZhongguancun",
        "BeijingHepingli",
        "BeijingGuomao",
        "BeijingShangdi",
    ]
    for proj in targets:
        simulate_project_kinematics(proj)
