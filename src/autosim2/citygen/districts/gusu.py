"""Suzhou Gusu Pingjiang Road South Section (`suzhou/gusu_pingjiang_01`) procedural builder.

Grounds the entire district on real OpenStreetMap geometry around origin (31.31250, 120.63080):
- Pingjiang River (narrow canal ~6.8m wide on LEFT of Pingjiang Road, depressed 1.25m below stone quay)
- Pingjiang Road pedestrian granite-flagstone lane (~3.6m wide) + Jianxin Alley + Niujia Alley
- Sipo Bridge (思婆桥): single-span FLAT granite-slab beam bridge with 10 steps each side & solid stone parapets
- Continuous varied narrow-frontage Jiangnan vernacular houses (粉墙黛瓦, 马头墙, 木格花窗, 美人靠, 石埠)
- Ganjiang East Road ("两路夹一河" boulevard), Ganjiang River, Yuan Bridge (苑桥), Zhenda Bridge (真大桥),
  Pingjiang Historic District South Entrance archway & Song-Dynasty Pingjiang Map Stele Pavilion (《平江图》碑亭).
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Any, Sequence

from autosim2.citygen.coords import en_to_bearing
from autosim2.citygen.districts.gusu_assets.architecture import (
    add_camphor_tree,
    add_jiangnan_house,
    add_pingjiang_entrance_landmarks,
    add_sipo_bridge,
    add_stone_water_steps,
    add_weeping_willow,
    add_wupeng_boat,
    add_yuan_bridge,
    add_zhenda_bridge,
)
from autosim2.citygen.districts.gusu_assets.textures import register_gusu_materials_and_textures
from autosim2.citygen.mesh_builder import MeshBuilder, Vec2
from autosim2.citygen.schema import ActorSpec, CityIRScene, CustomMeshSpec


def _polyline_length(pts: Sequence[Vec2]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def _sample_polyline(pts: Sequence[Vec2], dist: float) -> tuple[Vec2, float]:
    """Sample `(east, north)` and compass bearing along a 2D polyline at arc-length `dist`."""
    if len(pts) < 2:
        return (pts[0], 0.0)
    if dist <= 0.0:
        return (pts[0], en_to_bearing(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]))
    acc = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if acc + seg >= dist or i == len(pts) - 2:
            t = 0.0 if seg < 1e-6 else max(0.0, min(1.0, (dist - acc) / seg))
            return ((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), en_to_bearing(x1 - x0, y1 - y0))
        acc += seg
    return (pts[-1], en_to_bearing(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]))


def _offset_polyline(pts: Sequence[Vec2], offset_right_m: float) -> list[Vec2]:
    """Offset a 2D ENU polyline to its right (+) or left (-) by `offset_right_m`."""
    out: list[Vec2] = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            t1x, t1y = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            l1 = max(math.hypot(t1x, t1y), 1e-6)
            t2x, t2y = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            l2 = max(math.hypot(t2x, t2y), 1e-6)
            tx, ty = t1x / l1 + t2x / l2, t1y / l1 + t2y / l2
        tl = max(math.hypot(tx, ty), 1e-6)
        rx, ry = ty / tl, -tx / tl
        out.append((px + rx * offset_right_m, py + ry * offset_right_m))
    return out


def _add_layered_embankment_strip(
    mb: MeshBuilder,
    bank_pts: Sequence[Vec2],
    z_bed: float,
    z_wet_top: float,
    z_top: float,
    thickness_m: float = 0.72,
    offset_right_m: float = 0.0,
) -> None:
    """Build a three-layer Suzhou stone embankment: wet dark waterline masonry + dry stone wall + granite coping."""
    # Submerged & wet waterline stone course (近水深色湿润石岸)
    mb.add_ribbon_strip(
        bank_pts,
        thickness_m + 0.08,
        z_bed,
        z_wet_top,
        material="stone_embankment_wet",
        side_material="stone_embankment_wet",
        uv_scale_m=2.4,
        offset_right_m=offset_right_m,
    )
    # Upper dry granite masonry quay wall (驳岸石墙)
    mb.add_ribbon_strip(
        bank_pts,
        thickness_m,
        z_wet_top,
        z_top - 0.10,
        material="stone_embankment",
        side_material="stone_embankment",
        uv_scale_m=2.4,
        offset_right_m=offset_right_m,
    )
    # Dressed granite coping cap projecting slightly over canal (驳岸压顶条石)
    mb.add_ribbon_strip(
        bank_pts,
        thickness_m + 0.14,
        z_top - 0.10,
        z_top + 0.05,
        material="stone_bridge",
        side_material="stone_bridge",
        uv_scale_m=2.0,
        offset_right_m=offset_right_m,
    )


def _add_ganjiang_balustrade(
    mb: MeshBuilder,
    pts: Sequence[Vec2],
    z_base: float,
    offset_right_m: float = 0.0,
    post_spacing_m: float = 3.2,
    skip_e_range: tuple[float, float] | None = None,
) -> None:
    """Add continuous traditional Suzhou granite riverside balustrade along Ganjiang River."""
    shifted = _offset_polyline(pts, offset_right_m)
    total = _polyline_length(shifted)
    n_steps = max(2, int(total / post_spacing_m))
    prev_p: Vec2 | None = None
    for i in range(n_steps + 1):
        p, brg = _sample_polyline(shifted, total * i / n_steps)
        if skip_e_range and (skip_e_range[0] <= p[0] <= skip_e_range[1]):
            prev_p = None
            continue
        # Carved balustrade post (望柱)
        mb.add_box(p[0], p[1], z_base, 0.26, 0.26, 0.96, "balustrade_stone", bearing_deg=brg)
        mb.add_box(p[0], p[1], z_base + 0.96, 0.32, 0.32, 0.10, "stone_bridge", bearing_deg=brg)
        if prev_p is not None:
            mx, my = 0.5 * (prev_p[0] + p[0]), 0.5 * (prev_p[1] + p[1])
            seg_l = math.hypot(p[0] - prev_p[0], p[1] - prev_p[1])
            seg_b = en_to_bearing(p[0] - prev_p[0], p[1] - prev_p[1])
            # Lower plinth + carved stone railing panel + top coping bar
            mb.add_box(mx, my, z_base, seg_l, 0.24, 0.16, "balustrade_stone", bearing_deg=seg_b)
            mb.add_box(mx, my, z_base + 0.16, seg_l - 0.16, 0.12, 0.62, "balustrade_stone", bearing_deg=seg_b)
            mb.add_box(mx, my, z_base + 0.78, seg_l, 0.22, 0.10, "stone_bridge", bearing_deg=seg_b)
        prev_p = p


def _build_waterways_and_embankments(cfg: dict[str, Any], ir_dir: Path) -> tuple[CustomMeshSpec, CustomMeshSpec]:
    """Build depressed Pingjiang River & Ganjiang River water planes, dark beds,
    three-layer wet/dry stone embankments, and a dedicated compact hero mesh for stone water-steps (石埠)."""
    d = cfg["datum"]
    z_bed = float(d["canal_bed_z_m"])
    z_water = float(d["water_z_m"])
    z_wet = float(d["wet_band_top_z_m"])
    z_street = float(d["street_z_m"])
    z_ganjiang = float(d["ganjiang_z_m"])

    pj_pts = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["pingjiang_river"]["centerline_en_m"]]
    pj_w = float(cfg["waterways"]["pingjiang_river"]["width_m"])
    gj_pts = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["ganjiang_river"]["centerline_en_m"]]
    gj_w = float(cfg["waterways"]["ganjiang_river"]["width_m"])

    mb = MeshBuilder("gusu_waterways")

    # 1. Pingjiang River canal bed & reflective water plane (Z=+0.10m, cleanly above -0.40m skirt!)
    mb.add_ribbon_strip(pj_pts, pj_w + 1.4, z_bed - 0.08, z_bed, material="canal_bed_dark", uv_scale_m=6.0)
    mb.add_ribbon_strip(pj_pts, pj_w + 0.8, z_water - 0.02, z_water, material="water_canal", uv_scale_m=8.0)

    # 2. Ganjiang River canal bed & reflective water plane
    mb.add_ribbon_strip(gj_pts, gj_w + 1.4, z_bed - 0.08, z_bed, material="canal_bed_dark", uv_scale_m=6.0)
    mb.add_ribbon_strip(gj_pts, gj_w + 0.8, z_water - 0.02, z_water, material="water_canal", uv_scale_m=8.0)

    # 3. Pingjiang River East & West layered stone embankments (驳岸)
    # Stop Pingjiang embankments before Ganjiang River junction (~N=-145) so canal confluence stays open!
    pj_north_pts = [p for p in pj_pts if p[1] >= -142.0]
    _add_layered_embankment_strip(mb, pj_north_pts, z_bed, z_wet, z_street, thickness_m=0.72, offset_right_m=+(pj_w * 0.5 + 0.34))
    _add_layered_embankment_strip(mb, pj_north_pts, z_bed, z_wet, z_street, thickness_m=0.72, offset_right_m=-(pj_w * 0.5 + 0.34))

    # 4. Ganjiang River North & South layered stone embankments (leaving open confluence around Pingjiang River E in [-24, -12])
    gj_west = [p for p in gj_pts if p[0] <= -22.0] + [(-22.5, -165.1)]
    gj_east = [(-11.0, -160.3)] + [p for p in gj_pts if p[0] >= -10.0]
    for seg in (gj_west, gj_east):
        _add_layered_embankment_strip(mb, seg, z_bed, z_wet, z_ganjiang - 0.06, thickness_m=0.80, offset_right_m=-(gj_w * 0.5 + 0.38))
    # Continuous south bank of Ganjiang River
    _add_layered_embankment_strip(mb, gj_pts, z_bed, z_wet, z_ganjiang - 0.06, thickness_m=0.80, offset_right_m=+(gj_w * 0.5 + 0.38))

    obj_path = ir_dir / "meshes" / "gusu_waterways.obj"
    mb.export_obj(obj_path)
    water_spec = CustomMeshSpec(
        id="gusu_waterways",
        obj_path="meshes/gusu_waterways.obj",
        category="waterway",
        source="osm",
        materials=mb.materials_used,
    )

    # 5. Authentic stone water-steps quays (沿驳岸顺水石埠) tucked snugly parallel against the stone bank
    #    (<=0.62m projection, open stepped profile without tall side bunker walls choking the canal!)
    smb = MeshBuilder("gusu_water_steps")
    pj_total = _polyline_length(pj_pts)
    water_step_specs = [
        # (target_north, bank_side: "west" | "east", run_along_bank_m)
        (-52.4, "west", 2.8),   # Hero View C waterside steps descending toward Sipo Bridge!
        (-66.5, "east", 2.4),   # Foreground View A east-bank quay steps!
        (-86.5, "west", 2.4),   # Mid-south west-bank quay steps
        (-28.0, "west", 2.5),   # North of Sipo Bridge west-bank steps
        (-16.0, "east", 2.3),   # North of Sipo Bridge east-bank steps
        (18.0, "west", 2.4),
    ]
    for target_n, bank_side, run_m in water_step_specs:
        best_d = 0.0
        best_err = 1e9
        for s_i in range(0, int(pj_total) + 1):
            p, _ = _sample_polyline(pj_pts, float(s_i))
            err = abs(p[1] - target_n)
            if err < best_err:
                best_err = err
                best_d = float(s_i)
        p_c, brg = _sample_polyline(pj_pts, best_d)
        if bank_side == "west":
            bank_dir = (brg - 90.0) % 360.0
            into_water = (brg + 90.0) % 360.0
        else:
            bank_dir = (brg + 90.0) % 360.0
            into_water = (brg - 90.0) % 360.0
        rad_b = math.radians(bank_dir)
        # Anchor flush on the inner canal face of the stone embankment!
        edge_e = p_c[0] + math.sin(rad_b) * (pj_w * 0.5 - 0.02)
        edge_n = p_c[1] + math.cos(rad_b) * (pj_w * 0.5 - 0.02)
        add_stone_water_steps(
            smb,
            (edge_e, edge_n),
            along_bank_bearing_deg=brg,
            into_water_bearing_deg=into_water,
            z_street=z_street,
            z_water=z_water,
            run_along_bank_m=run_m,
            proj_into_water_m=0.62,
            steps=8,
        )

    steps_path = ir_dir / "meshes" / "gusu_water_steps.obj"
    smb.export_obj(steps_path)
    steps_spec = CustomMeshSpec(
        id="gusu_water_steps",
        obj_path="meshes/gusu_water_steps.obj",
        category="waterway",
        source="generated",
        materials=smb.materials_used,
    )
    return water_spec, steps_spec


def _build_roads_and_ground(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build Pingjiang Rd granite flagstone lane, Jianxin/Niujia alleys, Ganjiang East Rd
    boulevard ("两路夹一河"), sidewalks, river balustrades, and canal-cutout ground pads."""
    d = cfg["datum"]
    z_street = float(d["street_z_m"])
    z_gj = float(d["ganjiang_z_m"])

    pj_river = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["pingjiang_river"]["centerline_en_m"]]
    pj_rw = float(cfg["waterways"]["pingjiang_river"]["width_m"])
    gj_river = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["ganjiang_river"]["centerline_en_m"]]
    gj_rw = float(cfg["waterways"]["ganjiang_river"]["width_m"])

    pj_road = [(float(p[0]), float(p[1])) for p in cfg["roads"]["pingjiang_road"]["path_en_m"]]
    pj_road_w = float(cfg["roads"]["pingjiang_road"]["width_m"])
    jianxin = [(float(p[0]), float(p[1])) for p in cfg["roads"]["jianxin_alley"]["path_en_m"]]
    niujia = [(float(p[0]), float(p[1])) for p in cfg["roads"]["niujia_alley"]["path_en_m"]]
    gj_wb = [(float(p[0]), float(p[1])) for p in cfg["roads"]["ganjiang_east_westbound"]["path_en_m"]]
    gj_wb_w = float(cfg["roads"]["ganjiang_east_westbound"]["width_m"])
    gj_eb = [(float(p[0]), float(p[1])) for p in cfg["roads"]["ganjiang_east_eastbound"]["path_en_m"]]
    gj_eb_w = float(cfg["roads"]["ganjiang_east_eastbound"]["width_m"])

    mb = MeshBuilder("gusu_roads_ground")

    # 1. Surrounding ground pads strictly OUTSIDE Pingjiang River & Ganjiang River channels!
    #    Using exact river-bounded polygons so NEITHER Pingjiang River NOR Ganjiang River is ever covered!
    pj_north = [p for p in pj_river if p[1] >= -138.0]
    pj_east_edge = _offset_polyline(pj_north, +(pj_rw * 0.5 + 0.68))
    pj_west_edge = _offset_polyline(pj_north, -(pj_rw * 0.5 + 0.68))

    # North-East ground apron: bounded on west by Pingjiang River east bank, on south by Ganjiang River north bank
    gj_east_nb = _offset_polyline([(-10.5, -160.1)] + [p for p in gj_river if p[0] >= -10.0], -(gj_rw * 0.5 + 0.72))
    ne_poly = list(pj_east_edge) + [(145.0, 125.0), (145.0, gj_east_nb[-1][1])] + list(reversed(gj_east_nb))
    mb.add_extruded_polygon(ne_poly, z_street - 1.5, z_street - 0.04, material="ground_urban", uv_scale_m=10.0)

    # North-West ground apron: bounded on east by Pingjiang River west bank, on south by Ganjiang River north bank
    gj_west_nb = _offset_polyline([p for p in gj_river if p[0] <= -23.0] + [(-23.0, -165.3)], -(gj_rw * 0.5 + 0.72))
    nw_poly = list(reversed(pj_west_edge)) + list(reversed(gj_west_nb)) + [(-220.0, gj_west_nb[0][1]), (-220.0, 125.0)]
    mb.add_extruded_polygon(nw_poly, z_street - 1.5, z_street - 0.04, material="ground_urban", uv_scale_m=10.0)

    # South of Ganjiang River: continuous ground apron under Eastbound carriageway & south urban blocks
    mb.add_ribbon_strip(
        gj_river,
        130.0,
        z_gj - 1.6,
        z_gj - 0.06,
        material="ground_urban",
        offset_right_m=+(gj_rw * 0.5 + 0.78 + 65.0),
        uv_scale_m=10.0,
    )
    # Landscaped green embankment strips tucked strictly between Ganjiang River balustrade and sidewalks
    # (never encroaching onto Ganjiang East Rd westbound asphalt lanes!)
    gj_west_n = [p for p in gj_river if p[0] <= -23.0] + [(-23.0, -165.3)]
    gj_east_n = [(-10.5, -160.1)] + [p for p in gj_river if p[0] >= -10.0]
    for seg in (gj_west_n, gj_east_n):
        mb.add_ribbon_strip(
            seg,
            2.1,
            z_gj - 0.25,
            z_gj - 0.02,
            material="median_grass",
            side_material="curb_granite",
            offset_right_m=-(gj_rw * 0.5 + 1.85),
            uv_scale_m=5.0,
        )
        _add_ganjiang_balustrade(mb, seg, z_gj + 0.02, offset_right_m=-(gj_rw * 0.5 + 0.85), skip_e_range=(-8.0, 0.5))
    mb.add_ribbon_strip(
        gj_river,
        3.2,
        z_gj - 0.25,
        z_gj - 0.02,
        material="median_grass",
        side_material="curb_granite",
        offset_right_m=+(gj_rw * 0.5 + 2.4),
        uv_scale_m=5.0,
    )
    _add_ganjiang_balustrade(mb, gj_river, z_gj + 0.02, offset_right_m=+(gj_rw * 0.5 + 0.85), skip_e_range=(-2.5, 6.5))

    # 2. Pingjiang Road pedestrian lane: transverse granite flagstone paving extending cleanly
    #    all the way from the east stone embankment coping across to the east shopfront thresholds!
    mb.add_ribbon_strip(
        pj_road,
        pj_road_w + 3.4,
        z_street - 0.08,
        z_street,
        material="stone_paving_flagstone",
        side_material="curb_granite",
        uv_scale_m=3.2,
        offset_right_m=-0.85,
    )
    # Low granite stone curb along Pingjiang Rd canal edge (broken cleanly across Sipo & Niujia bridgeheads!)
    for seg_pts in (
        [p for p in pj_north if p[1] <= -46.0] + [(-32.8, -46.8)],
        [(-34.1, -40.2)] + [p for p in pj_north if -40.0 <= p[1] <= 42.0] + [(-47.2, 43.0)],
        [(-48.6, 49.5)] + [p for p in pj_north if p[1] >= 50.0],
    ):
        if len(seg_pts) >= 2:
            mb.add_ribbon_strip(
                seg_pts,
                0.34,
                z_street,
                z_street + 0.14,
                material="curb_granite",
                offset_right_m=+(pj_rw * 0.5 + 0.55),
                uv_scale_m=2.0,
            )

    # 3. Jianxin Alley & Niujia Alley granite flagstone pavement west of bridges
    jx_west = [(-38.8, -45.7)] + jianxin[2:]
    mb.add_ribbon_strip(jx_west, 3.2, z_street - 0.08, z_street, material="stone_paving_flagstone", uv_scale_m=2.8)
    nj_west = [(-53.0, 44.7)] + niujia[2:]
    mb.add_ribbon_strip(nj_west, 3.6, z_street - 0.08, z_street, material="stone_paving_flagstone", uv_scale_m=2.8)

    # 4. Ganjiang East Road Westbound (split around Yuan Bridge so Pingjiang River stays open under bridge!)
    gj_wb_east = [p for p in gj_wb if p[0] >= -9.8]
    gj_wb_west = [p for p in gj_wb if p[0] <= -24.7]
    for seg in (gj_wb_east, gj_wb_west):
        mb.add_ribbon_strip(seg, gj_wb_w, z_gj - 0.14, z_gj, material="asphalt_road", side_material="curb_granite", uv_scale_m=6.0)
        # Lane markings (dashed/solid white dividers + bike lane separator)
        mb.add_ribbon_strip(seg, 0.16, z_gj, z_gj + 0.025, material="road_marking_white", offset_right_m=-2.1)
        mb.add_ribbon_strip(seg, 0.16, z_gj, z_gj + 0.025, material="road_marking_white", offset_right_m=+1.8)
        mb.add_ribbon_strip(seg, 0.18, z_gj, z_gj + 0.025, material="road_marking_yellow", offset_right_m=-gj_wb_w * 0.5 + 0.45)
        # North granite pedestrian sidewalk (right side of westbound heading!)
        mb.add_ribbon_strip(
            seg,
            5.2,
            z_gj - 0.02,
            z_gj + 0.16,
            material="sidewalk_paver",
            side_material="curb_granite",
            offset_right_m=+(gj_wb_w * 0.5 + 2.6),
            uv_scale_m=4.0,
        )
        # South narrow riverside sidewalk bordering Ganjiang River promenade
        mb.add_ribbon_strip(
            seg,
            2.4,
            z_gj - 0.02,
            z_gj + 0.15,
            material="sidewalk_paver",
            side_material="curb_granite",
            offset_right_m=-(gj_wb_w * 0.5 + 1.2),
            uv_scale_m=4.0,
        )

    # Pingjiang Road South Entrance granite plaza apron strictly NORTH of Ganjiang East Rd curb!
    mb.add_box(-3.2, -127.8, z_street - 0.12, 16.0, 18.0, 0.26, "plaza_granite_light", bearing_deg=340.0, uv_scale_m=3.5)

    # 5. Ganjiang East Road Eastbound (south of Ganjiang River)
    mb.add_ribbon_strip(gj_eb, gj_eb_w, z_gj - 0.14, z_gj, material="asphalt_road", side_material="curb_granite", uv_scale_m=6.0)
    mb.add_ribbon_strip(gj_eb, 0.16, z_gj, z_gj + 0.025, material="road_marking_white", offset_right_m=0.0)
    mb.add_ribbon_strip(
        gj_eb,
        4.6,
        z_gj - 0.02,
        z_gj + 0.16,
        material="sidewalk_paver",
        side_material="curb_granite",
        offset_right_m=+(gj_eb_w * 0.5 + 2.3),
        uv_scale_m=4.0,
    )

    obj_path = ir_dir / "meshes" / "gusu_roads_ground.obj"
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="gusu_roads_ground",
        obj_path="meshes/gusu_roads_ground.obj",
        category="road",
        source="osm",
        materials=mb.materials_used,
    )


def _build_landmarks(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build Sipo Bridge, Niujia Bridge, Yuan Bridge, Zhenda Bridge, and Pingjiang South Entrance."""
    d = cfg["datum"]
    z_bed = float(d["canal_bed_z_m"])
    z_water = float(d["water_z_m"])
    z_street = float(d["street_z_m"])
    z_gj = float(d["ganjiang_z_m"])
    lm = cfg["landmarks"]

    mb = MeshBuilder("gusu_landmarks")

    # 1. Hero Landmark: Sipo Bridge (思婆桥) — single-span FLAT granite slab bridge with 10 steps each side!
    sp = lm["sipo_bridge"]
    add_sipo_bridge(
        mb,
        east_en=(float(sp["east_en_m"][0]), float(sp["east_en_m"][1])),
        west_en=(float(sp["west_en_m"][0]), float(sp["west_en_m"][1])),
        z_street=z_street,
        z_water=z_water,
        z_bed=z_bed,
        deck_width_m=float(sp["deck_width_m"]),
        clear_span_m=float(sp["clear_span_m"]),
        deck_top_z_m=float(sp["deck_top_z_m"]),
        parapet_height_m=float(sp["parapet_height_m"]),
        steps_per_side=int(sp["steps_per_side"]),
        sign_mat="sign_sipo_bridge",
    )

    # 2. Secondary Canal Bridge in View A deep background: Niujia Alley Bridge (寿安桥 / 钮家巷桥)
    nj = lm["niujia_bridge"]
    add_sipo_bridge(
        mb,
        east_en=(float(nj["east_en_m"][0]), float(nj["east_en_m"][1])),
        west_en=(float(nj["west_en_m"][0]), float(nj["west_en_m"][1])),
        z_street=z_street,
        z_water=z_water,
        z_bed=z_bed,
        deck_width_m=float(nj["deck_width_m"]),
        clear_span_m=float(nj["clear_span_m"]),
        deck_top_z_m=float(nj["deck_top_z_m"]),
        parapet_height_m=float(nj["parapet_height_m"]),
        steps_per_side=int(nj["steps_per_side"]),
        sign_mat=None,
    )

    # 3. Yuan Bridge (苑桥) on Ganjiang East Rd westbound
    yb = lm["yuan_bridge"]
    add_yuan_bridge(
        mb,
        east_en=(float(yb["east_en_m"][0]), float(yb["east_en_m"][1])),
        west_en=(float(yb["west_en_m"][0]), float(yb["west_en_m"][1])),
        z_deck=float(yb["deck_top_z_m"]),
        z_water=z_water,
        z_bed=z_bed,
        width_m=float(yb["width_m"]),
        sign_mat="sign_yuan_bridge",
    )

    # 4. Zhenda Bridge (真大桥) spanning Ganjiang River south of Pingjiang Rd entrance
    zb = lm["zhenda_bridge"]
    add_zhenda_bridge(
        mb,
        north_en=(float(zb["north_en_m"][0]), float(zb["north_en_m"][1])),
        south_en=(float(zb["south_en_m"][0]), float(zb["south_en_m"][1])),
        z_road=z_gj,
        z_deck=float(zb["deck_top_z_m"]),
        z_water=z_water,
        z_bed=z_bed,
        width_m=float(zb["width_m"]),
    )

    # 5. Pingjiang Historic District South Entrance Archway & Stele Pavilion (《平江图》碑亭)
    pe = lm["pingjiang_entrance"]
    add_pingjiang_entrance_landmarks(
        mb,
        arch_center=(float(pe["arch_center_en_m"][0]), float(pe["arch_center_en_m"][1])),
        arch_bearing=float(pe["arch_bearing_deg"]),
        pavilion_center=(float(pe["pavilion_center_en_m"][0]), float(pe["pavilion_center_en_m"][1])),
        pavilion_bearing=float(pe["pavilion_bearing_deg"]),
        z_ground=z_street + 0.08,
    )

    obj_path = ir_dir / "meshes" / "gusu_landmarks.obj"
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="gusu_landmarks",
        obj_path="meshes/gusu_landmarks.obj",
        category="landmark",
        source="osm",
        materials=mb.materials_used,
    )


def _build_vernacular_buildings(cfg: dict[str, Any], ir_dir: Path) -> list[CustomMeshSpec]:
    """Build continuous, richly varied Jiangnan narrow-frontage houses split into compact
    locally-bounded StaticMeshes (<5k tris each) so every wooden lattice window, shopfront door,
    overhanging eave, and horse-head gable renders at full fidelity with zero Nanite LOD collapse."""
    d = cfg["datum"]
    z_street = float(d["street_z_m"])
    z_water = float(d["water_z_m"])
    z_gj = float(d["ganjiang_z_m"])
    seed = int(cfg.get("seed", 108))
    rng = random.Random(seed)

    pj_river = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["pingjiang_river"]["centerline_en_m"]]
    pj_rw = float(cfg["waterways"]["pingjiang_river"]["width_m"])
    pj_road = [(float(p[0]), float(p[1])) for p in cfg["roads"]["pingjiang_road"]["path_en_m"]]
    pj_road_w = float(cfg["roads"]["pingjiang_road"]["width_m"])
    jianxin = [(float(p[0]), float(p[1])) for p in cfg["roads"]["jianxin_alley"]["path_en_m"]]
    gj_wb = [(float(p[0]), float(p[1])) for p in cfg["roads"]["ganjiang_east_westbound"]["path_en_m"]]
    gj_eb = [(float(p[0]), float(p[1])) for p in cfg["roads"]["ganjiang_east_eastbound"]["path_en_m"]]

    # Compact mesh buckets to keep every StaticMesh under ~6k tris & crisp in SceneCapture2D!
    mb_west_hero = MeshBuilder("gusu_bldg_west_hero")
    mb_east_hero = MeshBuilder("gusu_bldg_east_hero")
    mb_north = MeshBuilder("gusu_bldg_north")
    mb_ganjiang = MeshBuilder("gusu_bldg_ganjiang")
    mb_bg = MeshBuilder("gusu_bldg_bg")

    shop_signs = ["sign_shop_tea", "sign_shop_pingtan", "sign_shop_books", "sign_shop_silk"]

    # --- 1. West-Bank Pillow-Water Houses (西岸枕水民居) directly lining Pingjiang River ---
    pj_total = _polyline_length(pj_river)
    dist = 18.0
    idx = 0
    while dist < pj_total - 8.0:
        p_c, brg = _sample_polyline(pj_river, dist)
        frontage = rng.uniform(5.2, 7.2)
        depth = rng.uniform(6.6, 8.4)

        # Skip alley mouth openings so Jianxin Alley & Niujia Alley stay visibly open!
        if -48.6 <= p_c[1] <= -42.4 or 42.0 <= p_c[1] <= 48.5:
            dist += 2.2
            continue

        is_view_c_hero = -56.5 <= p_c[1] <= -49.5
        # Create an authentic small riverside willow pocket setback around N=-20 so a west willow stands grounded!
        is_willow_pocket = -23.0 <= p_c[1] <= -16.5
        if is_view_c_hero:
            frontage = 5.8
            depth = 7.6
            eave_h = 5.65
            ridge_h = 2.35
            gable_front = True
            has_bay = False
            wall_mat = "white_plaster_aged"
        else:
            eave_h = rng.choice([3.7, 4.9, 5.4, 5.9, 6.4])
            ridge_h = rng.uniform(1.75, 2.35)
            # Keep twin gable-fronts from repeating right beside the View C hero gable!
            gable_front = (idx % 5 == 2) and (eave_h >= 4.8) and not (-64.0 <= p_c[1] <= -56.5)
            has_bay = (not gable_front) and (eave_h >= 5.2) and ((idx % 3 == 1) or (-64.0 <= p_c[1] <= -56.5))
            wall_mat = "white_plaster" if idx % 3 != 0 else "white_plaster_aged"

        rad_left = math.radians((brg - 90.0) % 360.0)
        setback = 2.4 if is_willow_pocket else (0.05 if is_view_c_hero else rng.uniform(-0.08, 0.32))
        off_m = pj_rw * 0.5 + 0.48 + setback + depth * 0.5
        hx = p_c[0] + math.sin(rad_left) * off_m
        hy = p_c[1] + math.cos(rad_left) * off_m

        target_mb = mb_west_hero if (-95.0 <= p_c[1] <= 5.0) else (mb_north if p_c[1] > 5.0 else mb_ganjiang)
        add_jiangnan_house(
            target_mb,
            hx,
            hy,
            z_street=z_street,
            frontage_m=frontage,
            depth_m=depth,
            street_bearing_deg=brg,
            eave_height_m=eave_h,
            ridge_height_m=ridge_h,
            face_side="right",
            gable_front=gable_front,
            matouqiang_ends="both" if idx % 2 == 0 else "north",
            is_shopfront=False,
            is_waterside=(not is_willow_pocket),
            water_z_m=z_water,
            has_wooden_bay=has_bay,
            has_lanterns=(idx % 4 == 0 and eave_h >= 4.9),
            wall_mat=wall_mat,
            detail_level="hero" if (-95.0 <= p_c[1] <= 5.0) else "mid",
            seed=seed + 100 + idx,
        )

        # Second-row background courtyard houses behind west-bank houses for skyline depth
        if idx % 2 == 0 and not (-56.0 <= p_c[1] <= -36.0):
            off_bg = off_m + depth * 0.5 + rng.uniform(3.2, 5.5) + 4.0
            bx = p_c[0] + math.sin(rad_left) * off_bg
            by = p_c[1] + math.cos(rad_left) * off_bg
            add_jiangnan_house(
                mb_bg,
                bx,
                by,
                z_street=z_street,
                frontage_m=frontage + 1.8,
                depth_m=7.4,
                street_bearing_deg=brg,
                eave_height_m=rng.choice([5.2, 6.1, 6.8]),
                ridge_height_m=2.2,
                face_side="right",
                gable_front=False,
                matouqiang_ends="north",
                is_shopfront=False,
                is_waterside=False,
                wall_mat="white_plaster_aged",
                detail_level="bg",
                seed=seed + 300 + idx,
            )

        dist += frontage + rng.uniform(0.15, 0.45)
        idx += 1

    # --- 2. Jianxin Alley (建新巷) receding white-walled houses behind Sipo Bridge ---
    jx_len = _polyline_length(jianxin)
    for step_i, d_jx in enumerate((17.0, 24.5, 32.5, 41.0, 50.0)):
        if d_jx >= jx_len - 5.0:
            break
        p_j, brg_j = _sample_polyline(jianxin, d_jx)
        rad_l = math.radians((brg_j - 90.0) % 360.0)
        rad_r = math.radians((brg_j + 90.0) % 360.0)
        for side_rad, face_s, off_s in ((rad_l, "right", 0), (rad_r, "left", 1)):
            depth_j = 6.2
            hx = p_j[0] + math.sin(side_rad) * (2.1 + depth_j * 0.5)
            hy = p_j[1] + math.cos(side_rad) * (2.1 + depth_j * 0.5)
            add_jiangnan_house(
                mb_north,
                hx,
                hy,
                z_street=z_street,
                frontage_m=6.6,
                depth_m=depth_j,
                street_bearing_deg=brg_j,
                eave_height_m=rng.choice([4.6, 5.4, 6.0]),
                ridge_height_m=1.9,
                face_side=face_s,
                matouqiang_ends="north",
                is_shopfront=False,
                is_waterside=False,
                wall_mat="white_plaster" if (step_i + off_s) % 2 == 0 else "white_plaster_aged",
                detail_level="mid",
                seed=seed + 500 + step_i * 2 + off_s,
            )

    # --- 3. East Side of Pingjiang Road: Continuous Narrow-Frontage Vernacular Shopfronts ---
    road_total = _polyline_length(pj_road)
    dist_r = 24.0  # Starts cleanly north of Pingjiang South Entrance archway & stele pavilion plaza!
    e_idx = 0
    while dist_r < road_total - 6.0:
        p_r, brg_r = _sample_polyline(pj_road, dist_r)
        frontage = rng.uniform(5.2, 7.0)
        depth = rng.uniform(7.2, 8.8)
        eave_h = rng.choice([4.0, 5.0, 5.5, 6.0, 6.5])
        ridge_h = rng.uniform(1.85, 2.35)

        rad_right = math.radians((brg_r + 90.0) % 360.0)
        setback = rng.uniform(0.35, 0.80)
        off_m = pj_road_w * 0.5 + setback + depth * 0.5
        hx = p_r[0] + math.sin(rad_right) * off_m
        hy = p_r[1] + math.cos(rad_right) * off_m

        is_shop = (e_idx % 4 != 2)
        sign_m = shop_signs[(e_idx // 4) % len(shop_signs)] if (is_shop and e_idx % 2 == 0) else None
        target_mb = mb_east_hero if (-95.0 <= p_r[1] <= 5.0) else (mb_north if p_r[1] > 5.0 else mb_ganjiang)
        add_jiangnan_house(
            target_mb,
            hx,
            hy,
            z_street=z_street,
            frontage_m=frontage,
            depth_m=depth,
            street_bearing_deg=brg_r,
            eave_height_m=eave_h,
            ridge_height_m=ridge_h,
            face_side="left",
            gable_front=False,
            matouqiang_ends="both" if e_idx % 2 == 1 else "south",
            is_shopfront=is_shop,
            is_waterside=False,
            has_lanterns=(is_shop and e_idx % 2 == 0),
            wall_mat="white_plaster" if e_idx % 3 != 1 else "white_plaster_aged",
            shop_sign_mat=sign_m,
            display_bay=bool(cfg.get("display_bays")) and is_shop and -96 < p_r[1] < -16,
            detail_level="hero" if (-95.0 <= p_r[1] <= 5.0) else "mid",
            seed=seed + 700 + e_idx,
        )

        # Second-row background courtyard houses east of Pingjiang Rd
        if e_idx % 2 == 1:
            off_bg = off_m + depth * 0.5 + 3.8 + 4.2
            bx = p_r[0] + math.sin(rad_right) * off_bg
            by = p_r[1] + math.cos(rad_right) * off_bg
            add_jiangnan_house(
                mb_bg,
                bx,
                by,
                z_street=z_street,
                frontage_m=frontage + 2.4,
                depth_m=8.0,
                street_bearing_deg=brg_r,
                eave_height_m=rng.choice([5.6, 6.4, 7.2]),
                ridge_height_m=2.3,
                face_side="left",
                matouqiang_ends="south",
                wall_mat="white_plaster_aged",
                detail_level="bg",
                seed=seed + 900 + e_idx,
            )

        dist_r += frontage + rng.uniform(0.10, 0.38)
        e_idx += 1

    # --- 4. Ganjiang East Road North & South Urban Suzhou Facades (for View B enclosure & context!) ---
    gj_wb_len = _polyline_length(gj_wb)
    d_g = 12.0
    g_idx = 0
    while d_g < gj_wb_len - 12.0:
        p_g, brg_g = _sample_polyline(gj_wb, d_g)
        if -27.5 <= p_g[0] <= 10.0:
            d_g += 6.0
            continue
        frontage = rng.uniform(9.5, 13.5)
        depth = 10.5
        rad_n = math.radians((brg_g + 90.0) % 360.0)
        off_n = 6.1 + 5.6 + depth * 0.5
        hx = p_g[0] + math.sin(rad_n) * off_n
        hy = p_g[1] + math.cos(rad_n) * off_n
        add_jiangnan_house(
            mb_ganjiang,
            hx,
            hy,
            z_street=z_gj + 0.14,
            frontage_m=frontage,
            depth_m=depth,
            street_bearing_deg=brg_g,
            eave_height_m=rng.choice([6.8, 7.6, 8.4]),
            ridge_height_m=2.4,
            face_side="left",
            matouqiang_ends="both",
            is_shopfront=True,
            is_waterside=False,
            has_lanterns=False,
            wall_mat="white_plaster" if g_idx % 2 == 0 else "white_plaster_aged",
            shop_sign_mat=shop_signs[g_idx % len(shop_signs)] if g_idx % 3 == 0 else None,
            detail_level="mid",
            seed=seed + 1100 + g_idx,
        )
        d_g += frontage + 1.2
        g_idx += 1

    gj_eb_len = _polyline_length(gj_eb)
    d_s = 12.0
    s_idx = 0
    while d_s < gj_eb_len - 12.0:
        p_s, brg_s = _sample_polyline(gj_eb, d_s)
        frontage = rng.uniform(11.0, 15.0)
        depth = 11.0
        rad_s = math.radians((brg_s + 90.0) % 360.0)
        off_s = 5.7 + 5.2 + depth * 0.5
        hx = p_s[0] + math.sin(rad_s) * off_s
        hy = p_s[1] + math.cos(rad_s) * off_s
        add_jiangnan_house(
            mb_ganjiang,
            hx,
            hy,
            z_street=z_gj + 0.14,
            frontage_m=frontage,
            depth_m=depth,
            street_bearing_deg=brg_s,
            eave_height_m=rng.choice([7.2, 8.2, 9.2]),
            ridge_height_m=2.5,
            face_side="left",
            matouqiang_ends="both",
            is_shopfront=(s_idx % 2 == 0),
            wall_mat="white_plaster_aged" if s_idx % 2 == 0 else "white_plaster",
            detail_level="mid",
            seed=seed + 1300 + s_idx,
        )
        d_s += frontage + 1.6
        s_idx += 1

    specs: list[CustomMeshSpec] = []
    for builder in (mb_west_hero, mb_east_hero, mb_north, mb_ganjiang, mb_bg):
        obj_path = ir_dir / "meshes" / f"{builder.name}.obj"
        builder.export_obj(obj_path)
        specs.append(
            CustomMeshSpec(
                id=builder.name,
                obj_path=f"meshes/{builder.name}.obj",
                category="building",
                source="generated",
                materials=builder.materials_used,
            )
        )
    return specs


def _build_props_and_vegetation(cfg: dict[str, Any], ir_dir: Path) -> tuple[CustomMeshSpec, list[CustomMeshSpec]]:
    """Build Pingjiang Road & Ganjiang East Rd street furniture, signs, weeping willows, and camphor trees."""
    d = cfg["datum"]
    z_street = float(d["street_z_m"])
    z_gj = float(d["ganjiang_z_m"])
    seed = int(cfg.get("seed", 108))

    pj_river = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["pingjiang_river"]["centerline_en_m"]]
    pj_rw = float(cfg["waterways"]["pingjiang_river"]["width_m"])
    gj_river = [(float(p[0]), float(p[1])) for p in cfg["waterways"]["ganjiang_river"]["centerline_en_m"]]
    gj_rw = float(cfg["waterways"]["ganjiang_river"]["width_m"])
    gj_wb = [(float(p[0]), float(p[1])) for p in cfg["roads"]["ganjiang_east_westbound"]["path_en_m"]]

    # --- 1. Street Furniture & Crisp Signage Props ---
    pmb = MeshBuilder("gusu_props")

    # Low stone mooring bollards (系船石) along east quay (never obstruct bridge view!)
    pj_total = _polyline_length(pj_river)
    for b_idx, target_n in enumerate((-116.0, -96.0, -70.0, -59.0, -34.0, -18.0, 2.0, 22.0, 38.0)):
        best_p, best_b = pj_river[0], 350.0
        best_err = 1e9
        for s_i in range(0, int(pj_total) + 1):
            p, brg = _sample_polyline(pj_river, float(s_i))
            if abs(p[1] - target_n) < best_err:
                best_err = abs(p[1] - target_n)
                best_p, best_b = p, brg
        rad_e = math.radians((best_b + 90.0) % 360.0)
        bx = best_p[0] + math.sin(rad_e) * (pj_rw * 0.5 + 0.65)
        by = best_p[1] + math.cos(rad_e) * (pj_rw * 0.5 + 0.65)
        pmb.add_cylinder(bx, by, z_street, 0.14, 0.12, 0.56, "stone_bridge", segments=8)
        pmb.add_cylinder(bx, by, z_street + 0.56, 0.16, 0.10, 0.08, "balustrade_stone", segments=8)

        # Traditional lamp posts strictly OUTSIDE View A->Sipo Bridge sightline (no pole in N=[-85, -36]!)
        if target_n in (-116.0, -96.0, -18.0, 22.0):
            lx = best_p[0] + math.sin(rad_e) * (pj_rw * 0.5 + 1.05)
            ly = best_p[1] + math.cos(rad_e) * (pj_rw * 0.5 + 1.05)
            pmb.add_box(lx, ly, z_street, 0.24, 0.24, 0.45, "stone_bridge", bearing_deg=best_b)
            pmb.add_cylinder(lx, ly, z_street + 0.45, 0.06, 0.045, 3.15, "metal_dark", segments=8)
            pmb.add_box(lx, ly, z_street + 3.60, 0.36, 0.36, 0.42, "lantern_red", bearing_deg=best_b)
            pmb.add_pitched_roof(
                lx, ly, z_street + 4.00, 0.56, 0.56, 0.22,
                bearing_deg=best_b, eave_overhang=0.10, gable_overhang=0.10,
                roof_thickness=0.05, roof_material="clay_tile_dark", gable_material="metal_dark",
                soffit_material="metal_dark", ridge_cap=False,
            )

    # Traditional wooden bench + stone flower planter near east quay (foreground of View A, clear of camera!)
    for bench_n in (-64.0, -25.0):
        best_p, best_b = pj_river[0], 350.0
        best_err = 1e9
        for s_i in range(0, int(pj_total) + 1):
            p, brg = _sample_polyline(pj_river, float(s_i))
            if abs(p[1] - bench_n) < best_err:
                best_err = abs(p[1] - bench_n)
                best_p, best_b = p, brg
        rad_e = math.radians((best_b + 90.0) % 360.0)
        bx = best_p[0] + math.sin(rad_e) * (pj_rw * 0.5 + 0.92)
        by = best_p[1] + math.cos(rad_e) * (pj_rw * 0.5 + 0.92)
        pmb.add_box(bx, by, z_street + 0.38, 1.65, 0.48, 0.08, "warm_wood", bearing_deg=best_b)
        for lu in (-0.62, 0.62):
            pmb.add_box(
                bx + math.sin(math.radians(best_b)) * lu,
                by + math.cos(math.radians(best_b)) * lu,
                z_street,
                0.12,
                0.42,
                0.38,
                "stone_bridge",
                bearing_deg=best_b,
            )

    # Crisp Suzhou blue alley nameplate ("建新巷") mounted cleanly IN FRONT of its grounded post (+0.07m offset!)
    jx_sx, jx_sy = -38.1, -48.3
    jx_rad = math.radians(136.0)
    pmb.add_cylinder(jx_sx, jx_sy, z_street, 0.045, 0.045, 2.55, "metal_dark", segments=8)
    pmb.add_textured_panel(
        jx_sx + math.sin(jx_rad) * 0.075,
        jx_sy + math.cos(jx_rad) * 0.075,
        z_street + 2.38,
        width=1.02,
        height=0.40,
        facing_bearing_deg=136.0,  # Faces SE toward View A & View C!
        front_material="sign_jianxin_alley",
        back_material="metal_dark",
        thickness=0.05,
    )

    # Ganjiang East Rd blue street sign cleanly IN FRONT of its pole (+0.11m offset so pole never pierces text!)
    sx_g, sy_g = 19.0, -124.2
    g_rad = math.radians(72.0)
    pmb.add_cylinder(sx_g, sy_g, z_gj + 0.16, 0.09, 0.08, 3.8, "metal_silver_clad", segments=8)
    pmb.add_textured_panel(
        sx_g + math.sin(g_rad) * 0.12,
        sy_g + math.cos(g_rad) * 0.12,
        z_gj + 3.45,
        width=2.6,
        height=0.82,
        facing_bearing_deg=72.0,  # Faces East directly toward westbound View B!
        front_material="sign_ganjiang_rd",
        back_material="metal_dark",
        thickness=0.08,
    )

    # Traditional Suzhou potted street greenery tucked neatly beside east shopfront thresholds (neighborhood warmth!)
    pj_road = [(float(p[0]), float(p[1])) for p in cfg["roads"]["pingjiang_road"]["path_en_m"]]
    pj_r_tot = _polyline_length(pj_road)
    for pot_i, target_n in enumerate((-71.0, -58.5, -47.0, -30.5, -12.0)):
        best_p, best_b = pj_road[0], 351.0
        best_err = 1e9
        for s_i in range(0, int(pj_r_tot) + 1):
            p, brg = _sample_polyline(pj_road, float(s_i))
            if abs(p[1] - target_n) < best_err:
                best_err = abs(p[1] - target_n)
                best_p, best_b = p, brg
        rad_e = math.radians((best_b + 90.0) % 360.0)
        px_p = best_p[0] + math.sin(rad_e) * 1.95
        py_p = best_p[1] + math.cos(rad_e) * 1.95
        pmb.add_cylinder(px_p, py_p, z_street, 0.24, 0.28, 0.44, "stone_embankment", segments=10)
        pmb._add_ellipsoid(px_p, py_p, z_street + 0.66, 0.34, 0.34, 0.32, "foliage_green", lat_segs=4, lon_segs=8)

    # Two authentic Suzhou black-canopy wooden canal boats (乌篷船) moored north of Sipo Bridge!
    z_water = float(d["water_z_m"])
    for boat_n, bank_off in ((-24.5, -1.65), (14.0, +1.55)):
        best_p, best_b = pj_river[0], 350.0
        best_err = 1e9
        for s_i in range(0, int(pj_total) + 1):
            p, brg = _sample_polyline(pj_river, float(s_i))
            if abs(p[1] - boat_n) < best_err:
                best_err = abs(p[1] - boat_n)
                best_p, best_b = p, brg
        rad_e = math.radians((best_b + 90.0) % 360.0)
        bx = best_p[0] + math.sin(rad_e) * bank_off
        by = best_p[1] + math.cos(rad_e) * bank_off
        add_wupeng_boat(pmb, bx, by, z_water, bearing_deg=best_b, length_m=5.4, beam_m=1.42)

    # Modern Suzhou-style boulevard street lamps along Ganjiang East Rd westbound
    gj_len = _polyline_length(gj_wb)
    for d_l in range(18, int(gj_len) - 18, 28):
        p_l, brg_l = _sample_polyline(gj_wb, float(d_l))
        if -26.0 <= p_l[0] <= -8.0:
            continue
        rad_n = math.radians((brg_l + 90.0) % 360.0)
        lx = p_l[0] + math.sin(rad_n) * 7.0
        ly = p_l[1] + math.cos(rad_n) * 7.0
        pmb.add_cylinder(lx, ly, z_gj + 0.16, 0.10, 0.06, 7.6, "metal_dark", segments=8)
        # Cantilevered lamp arm extending over road
        rad_s = math.radians((brg_l - 90.0) % 360.0)
        ax = lx + math.sin(rad_s) * 1.15
        ay = ly + math.cos(rad_s) * 1.15
        pmb.add_box(ax, ay, z_gj + 7.55, 2.3, 0.12, 0.12, "metal_dark", bearing_deg=(brg_l - 90.0) % 360.0)

    props_obj = ir_dir / "meshes" / "gusu_props.obj"
    pmb.export_obj(props_obj)
    props_spec = CustomMeshSpec(
        id="gusu_props",
        obj_path="meshes/gusu_props.obj",
        category="prop",
        source="generated",
        materials=pmb.materials_used,
    )

    # --- 2. Gusu Vegetation split into compact meshes (hero Pingjiang willows vs Ganjiang trees) ---
    wmb = MeshBuilder("gusu_willows_hero")

    # Carefully grounded Pingjiang River weeping willows:
    # - East quay willows stand cleanly on the wide riverside promenade (never embedded in houses!)
    # - West pocket willow at N=-19.5 stands in the dedicated 2.4m setback courtyard pocket!
    willow_specs = [
        # (target_north, bank_side: "east"|"west", height_m, radius_m)
        (-95.0, "east", 5.8, 2.2),   # Behind View A
        (-32.5, "east", 6.2, 2.2),   # Just north of Sipo Bridge framing the bridge backdrop!
        (-19.5, "west", 6.0, 2.1),   # Grounded cleanly in west-bank willow courtyard pocket!
        (12.0, "east", 6.2, 2.3),    # Mid-north canal depth
        (36.0, "east", 5.9, 2.2),    # Near Niujia Alley bridge
        (64.0, "east", 6.1, 2.2),    # Far north canal depth
    ]
    for w_i, (target_n, side, h_m, rad_m) in enumerate(willow_specs):
        best_p, best_b = pj_river[0], 350.0
        best_err = 1e9
        for s_i in range(0, int(pj_total) + 1):
            p, brg = _sample_polyline(pj_river, float(s_i))
            if abs(p[1] - target_n) < best_err:
                best_err = abs(p[1] - target_n)
                best_p, best_b = p, brg
        if side == "east":
            bank_dir = (best_b + 90.0) % 360.0
            lean_dir = (best_b - 90.0) % 360.0
            bank_off = pj_rw * 0.5 + 0.72
        else:
            bank_dir = (best_b - 90.0) % 360.0
            lean_dir = (best_b + 90.0) % 360.0
            bank_off = pj_rw * 0.5 + 1.05
        rad_b = math.radians(bank_dir)
        wx = best_p[0] + math.sin(rad_b) * bank_off
        wy = best_p[1] + math.cos(rad_b) * bank_off
        add_weeping_willow(wmb, wx, wy, z_street, lean_dir, height_m=h_m, canopy_radius_m=rad_m, seed=seed + 2000 + w_i)

    w_obj = ir_dir / "meshes" / "gusu_willows_hero.obj"
    wmb.export_obj(w_obj)
    willow_spec = CustomMeshSpec(
        id="gusu_willows_hero",
        obj_path="meshes/gusu_willows_hero.obj",
        category="vegetation",
        source="generated",
        materials=wmb.materials_used,
    )

    # Ganjiang River lakeside willows & Ganjiang East Rd camphor trees (grounded strictly on
    # the green river embankment strip behind the balustrade — clear of bike lanes & View B!)
    vmb = MeshBuilder("gusu_trees_ganjiang")
    gj_r_len = _polyline_length(gj_river)
    for t_i, d_t in enumerate(range(24, int(gj_r_len) - 18, 28)):
        p_t, brg_t = _sample_polyline(gj_river, float(d_t))
        # Skip right in front of Pingjiang entrance / Yuan Bridge / Zhenda Bridge
        if -30.0 <= p_t[0] <= 12.0:
            continue
        # North bank tree tucked cleanly inside the green strip right beside the stone balustrade
        rad_n = math.radians((brg_t - 90.0) % 360.0)
        wx = p_t[0] + math.sin(rad_n) * (gj_rw * 0.5 + 1.35)
        wy = p_t[1] + math.cos(rad_n) * (gj_rw * 0.5 + 1.35)
        if t_i % 2 == 0:
            # Lean strictly SOUTH over Ganjiang River (away from Ganjiang East Rd bike lane!)
            add_weeping_willow(
                vmb, wx, wy, z_gj, (brg_t + 90.0) % 360.0, height_m=6.2, canopy_radius_m=2.3, seed=seed + 2100 + t_i
            )
        else:
            add_camphor_tree(vmb, wx, wy, z_gj, height_m=7.6, canopy_radius_m=2.4, primary_foliage="foliage_green", seed=seed + 2200 + t_i)
        # South bank camphor tree across Ganjiang River
        rad_s = math.radians((brg_t + 90.0) % 360.0)
        sx = p_t[0] + math.sin(rad_s) * (gj_rw * 0.5 + 2.4)
        sy = p_t[1] + math.cos(rad_s) * (gj_rw * 0.5 + 2.4)
        add_camphor_tree(vmb, sx, sy, z_gj, height_m=8.2, canopy_radius_m=2.7, primary_foliage="foliage_dark", seed=seed + 2300 + t_i)

    for t_i, d_t in enumerate((26.0, 52.0, 108.0, 198.0, 226.0, 254.0)):
        if d_t >= gj_len - 10.0:
            continue
        p_t, brg_t = _sample_polyline(gj_wb, d_t)
        if -28.0 <= p_t[0] <= 24.0:
            continue
        rad_n = math.radians((brg_t + 90.0) % 360.0)
        tx = p_t[0] + math.sin(rad_n) * 8.4
        ty = p_t[1] + math.cos(rad_n) * 8.4
        add_camphor_tree(vmb, tx, ty, z_gj + 0.16, height_m=7.6, canopy_radius_m=2.5, primary_foliage="foliage_green", seed=seed + 2400 + t_i)

    veg_obj = ir_dir / "meshes" / "gusu_trees_ganjiang.obj"
    vmb.export_obj(veg_obj)
    veg_spec = CustomMeshSpec(
        id="gusu_trees_ganjiang",
        obj_path="meshes/gusu_trees_ganjiang.obj",
        category="vegetation",
        source="generated",
        materials=vmb.materials_used,
    )
    return props_spec, [willow_spec, veg_spec]


def build_district(cfg: dict[str, Any], scene: CityIRScene, ir_dir: Path) -> None:
    """Populate CityIR for Suzhou Gusu Pingjiang Road (`suzhou/gusu_pingjiang_01`)."""
    register_gusu_materials_and_textures(scene, ir_dir)

    water_mesh, water_steps_mesh = _build_waterways_and_embankments(cfg, ir_dir)
    roads_mesh = _build_roads_and_ground(cfg, ir_dir)
    landmarks_mesh = _build_landmarks(cfg, ir_dir)
    building_meshes = _build_vernacular_buildings(cfg, ir_dir)
    props_mesh, veg_meshes = _build_props_and_vegetation(cfg, ir_dir)

    scene.custom_meshes.extend(
        [water_mesh, water_steps_mesh, roads_mesh, landmarks_mesh, *building_meshes, props_mesh, *veg_meshes]
    )

    scene.waterways.append(
        ActorSpec(
            id="pingjiang_ganjiang_waterways",
            category="waterways",
            kind="mesh",
            mesh_id=water_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
        )
    )
    scene.waterways.append(
        ActorSpec(
            id="pingjiang_water_steps_quays",
            category="waterways",
            kind="mesh",
            mesh_id=water_steps_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
        )
    )
    scene.roads.append(
        ActorSpec(
            id="pingjiang_ganjiang_roads",
            category="roads",
            kind="mesh",
            mesh_id=roads_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
        )
    )
    scene.landmarks.append(
        ActorSpec(
            id="gusu_bridges_and_entrance",
            category="landmarks",
            kind="mesh",
            mesh_id=landmarks_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
        )
    )
    for bm in building_meshes:
        scene.buildings.append(
            ActorSpec(
                id=bm.id,
                category="buildings",
                kind="mesh",
                mesh_id=bm.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="generated",
            )
        )
    scene.props.append(
        ActorSpec(
            id="gusu_street_props_signs",
            category="props",
            kind="mesh",
            mesh_id=props_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
        )
    )
    for vm in veg_meshes:
        scene.vegetation.append(
            ActorSpec(
                id=vm.id,
                category="vegetation",
                kind="mesh",
                mesh_id=vm.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="generated",
            )
        )

    scene.notes.extend(
        [
            "Elevation datum shifted +1.35m (water at Z=+0.10m, street at Z=+1.35m) so depressed Pingjiang & Ganjiang canals sit cleanly above UE horizon skirt (Z=-0.40m).",
            "Sipo Bridge modeled as authentic single-span flat granite-slab beam bridge with Wukang-stone abutments, 10 steps per side, solid stone parapets, and open water clearance underneath.",
            "Camera A positioned at [-23.0, -77.5, 1.35] (~24m north of reference start along Pingjiang Rd riverside promenade, bearing 345 deg, hfov 68 deg) so Sipo Bridge, side steps, left canal, and right shopfronts read clearly.",
            "Camera B positioned on Ganjiang East Rd westbound at [46.0, -122.8, 1.45] (bearing 251.5 deg, hfov 78 deg) framing Yuan Bridge, Ganjiang River median, and Pingjiang Rd south entrance.",
            "Camera C positioned at east-bank quay [-25.0, -57.5, 1.35] (bearing 306 deg, pitch -2.5 deg, hfov 74 deg) framing west-bank stepped gable wall, dark lattice windows, stone water-steps entering water, and Sipo Bridge side elevation.",
        ]
    )
