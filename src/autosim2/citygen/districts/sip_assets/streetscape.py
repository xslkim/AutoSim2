"""Procedural streetscape, Jinji Lake waterfront, CBD skyline & vegetation for Suzhou SIP.

Includes:
- Surface Xinggang Street (星港街) 6-lane divided boulevard following exact OSM alignment
  (underground tunnels omitted per plan §2.3), plus SuHui Rd & Xingzhou St cross streets.
- Crisp white lane markings, crosswalks, raised landscaped median, wide granite sidewalks,
  curved dual-arm modern LED streetlamps, and Chinese GB-5768 road signs.
- Gate of the Orient East Plaza, Suzhou Center Entrance Plaza, City Plaza (城市广场),
  Jinji Lake West Waterfront Boardwalk with sleek stone embankment & balustrade, and Jinji Lake water.
- Articulated Suzhou Center & SIP CBD surrounding towers at exact OSM positions & heights,
  strictly OUTSIDE View A's central portal sightline cone!
- Sightline-aware landscaped urban trees.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from autosim2.citygen.mesh_builder import MeshBuilder, Vec2
from autosim2.citygen.schema import CustomMeshSpec


def _sample_polyline(pts: list[Vec2], spacing_m: float) -> list[tuple[float, float, float]]:
    """Sample `(e, n, bearing_deg)` evenly along a 2D ENU polyline."""
    out: list[tuple[float, float, float]] = []
    if len(pts) < 2:
        return out
    accum = 0.0
    next_d = spacing_m * 0.5
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        seg_l = math.hypot(dx, dy)
        if seg_l < 1e-4:
            continue
        brg = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        while next_d <= accum + seg_l:
            t = (next_d - accum) / seg_l
            out.append((x0 + dx * t, y0 + dy * t, brg))
            next_d += spacing_m
        accum += seg_l
    return out


def _point_to_segment_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-8:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _in_view_a_portal_corridor(e: float, n: float, margin_m: float = 28.0) -> bool:
    """Return True if point (e, n) lies inside View A's direct foreground sightline to Gate of the Orient."""
    # Ray from Cam A (262.5, 161.9) to Gate center (-25.0, 101.0)
    dist = _point_to_segment_dist(e, n, 262.5, 161.9, -25.0, 101.0)
    return dist < margin_m


def build_roads_and_plazas_mesh(cfg: dict[str, Any], ir_dir: Path) -> tuple[CustomMeshSpec, CustomMeshSpec]:
    """Build (1) road network + plazas + boardwalk mesh and (2) Jinji Lake water surface mesh."""
    rmb = MeshBuilder("sip_roads_and_plazas")

    # 1. Urban paved plazas & City Plaza waterfront parkland (z=0.04..0.55m, cleanly above -0.40m horizon skirt)
    # Gate of the Orient East Grand Plaza & Pedestrian Apron (between Gate and Xinggang St)
    rmb.add_box(22.0, 96.0, -0.15, 145.0, 220.0, 0.23, "plaza_granite_light", bearing_deg=90.0, uv_scale_m=8.0)
    # Decorative darker granite stone axial walkway bands leading straight into the Gate of the Orient portal!
    for v_off in (-28.0, 0.0, +28.0):
        rmb.add_box(
            32.0,
            101.0 + v_off,
            0.08,
            125.0,
            6.0 if v_off == 0.0 else 3.2,
            0.03,
            "sip_plaza_granite_dark",
            bearing_deg=78.5,
            uv_scale_m=6.0,
        )

    # Suzhou Center West & South-West Entrance Plaza (View C foreground!)
    rmb.add_box(-132.0, 24.0, -0.15, 130.0, 290.0, 0.25, "plaza_granite_light", bearing_deg=90.0, uv_scale_m=8.0)
    for n_stripe in range(-105, 135, 18):
        rmb.add_box(-132.0, float(n_stripe), 0.10, 92.0, 2.2, 0.02, "sip_plaza_granite_dark", bearing_deg=90.0, uv_scale_m=6.0)

    # Jinji Lake West Parkland / City Plaza (城市广场, east of Xinggang St, E ~ 125..272m)
    rmb.add_box(196.0, 95.0, -0.15, 148.0, 320.0, 0.28, "median_grass", bearing_deg=90.0, uv_scale_m=12.0)
    # Paved City Plaza central promenade connecting Xinggang St directly to the lakeside boardwalk & View A
    rmb.add_box(198.0, 142.0, 0.12, 144.0, 92.0, 0.14, "plaza_granite_light", bearing_deg=78.0, uv_scale_m=8.0)
    # Architectural perspective dark-granite paving strips & low flanking seating curbs leading View A toward Gate
    for v_band in (-22.0, -10.0, +10.0, +22.0):
        rmb.add_box(
            200.0,
            148.5 + v_band,
            0.26,
            118.0,
            2.2 if abs(v_band) < 15.0 else 3.4,
            0.03,
            "sip_plaza_granite_dark",
            bearing_deg=78.0,
            uv_scale_m=6.0,
        )
    # Flanking low modern granite planter/seating walls on the boardwalk/City Plaza left & right foreground
    # with lush inset manicured planting beds (adds natural color/scale in View A foreground!)
    for px, py in [(238.0, 134.0), (218.0, 130.0), (190.0, 124.0), (242.0, 180.0), (222.0, 176.0), (194.0, 170.0)]:
        rmb.add_box(px, py, 0.26, 12.0, 2.2, 0.52, "sip_podium_stone", bearing_deg=78.0, top_material="curb_granite")
        rmb.add_box(px, py, 0.78, 10.6, 1.3, 0.14, "median_grass", bearing_deg=78.0)
    # Raised waterfront boardwalk / granite embankment along Jinji Lake west shore (E=252..274m, z=0.55m -> Cam A stands here!)
    boardwalk_path: list[Vec2] = [
        (295.0, -340.0),
        (285.0, -180.0),
        (280.0, -75.0),
        (274.0, 30.0),
        (268.0, 118.0),
        (262.0, 168.0),
        (254.0, 230.0),
        (238.0, 330.0),
        (215.0, 440.0),
    ]
    rmb.add_ribbon_strip(
        boardwalk_path,
        width=22.0,
        z0=-0.35,
        z1=0.55,
        material="plaza_granite_light",
        side_material="stone_embankment",
        uv_scale_m=6.0,
    )
    # Dark wet stone quay footing right at waterline along eastern edge of boardwalk
    rmb.add_ribbon_strip(
        boardwalk_path,
        width=1.4,
        z0=-0.38,
        z1=0.12,
        material="stone_embankment_wet",
        side_material="stone_embankment_wet",
        offset_right_m=11.2,
    )
    # Granite coping curb along boardwalk water edge
    rmb.add_ribbon_strip(
        boardwalk_path,
        width=0.9,
        z0=0.55,
        z1=0.72,
        material="curb_granite",
        side_material="curb_granite",
        offset_right_m=10.5,
    )

    # Low stepped granite edge descending from boardwalk (0.55m) into City Plaza (0.26m) on west side
    rmb.add_ribbon_strip(
        boardwalk_path,
        width=2.2,
        z0=0.22,
        z1=0.40,
        material="curb_granite",
        side_material="curb_granite",
        offset_right_m=-11.8,
    )

    # 2. Road Network (Xinggang Street divided boulevard + SuHui Rd + Xingzhou St)
    for rd in cfg.get("roads", []):
        pts = [(float(p[0]), float(p[1])) for p in rd["path_en_m"]]
        width = float(rd.get("width_m", 24.0))
        profile = rd.get("profile", "urban_arterial")
        # Asphalt carriageway (slightly above urban ground so zero z-fighting)
        rmb.add_ribbon_strip(pts, width, -0.04, 0.05, material="asphalt_road", side_material="curb_granite", uv_scale_m=8.0)

        # Wide granite sidewalks on both sides
        sw_w = 5.2 if profile == "divided_boulevard" else 3.8
        sw_off = width * 0.5 + sw_w * 0.5
        rmb.add_ribbon_strip(pts, sw_w, 0.0, 0.22, material="sidewalk_paver", side_material="curb_granite", offset_right_m=sw_off, uv_scale_m=4.0)
        rmb.add_ribbon_strip(pts, sw_w, 0.0, 0.22, material="sidewalk_paver", side_material="curb_granite", offset_right_m=-sw_off, uv_scale_m=4.0)

        if profile == "divided_boulevard":
            med_w = float(rd.get("median_width_m", 4.2))
            # Lush curbed landscaped central median
            rmb.add_ribbon_strip(pts, med_w, 0.05, 0.30, material="median_grass", side_material="curb_granite", uv_scale_m=6.0)
            # Crisp solid white inner/outer carriageway edge lines
            for side in (-1.0, 1.0):
                inner_e = side * (med_w * 0.5 + 0.45)
                outer_e = side * (width * 0.5 - 0.55)
                rmb.add_ribbon_strip(pts, 0.18, 0.05, 0.07, material="road_marking_white", offset_right_m=inner_e)
                rmb.add_ribbon_strip(pts, 0.18, 0.05, 0.07, material="road_marking_white", offset_right_m=outer_e)

            # Dashed lane dividers along 3+3 lanes
            samples = _sample_polyline(pts, spacing_m=12.0)
            for se, sn, brg in samples:
                rad = math.radians(brg)
                rx, ry = math.cos(rad), -math.sin(rad)
                for side in (-1.0, 1.0):
                    for lane_frac in (0.33, 0.67):
                        off = side * (med_w * 0.5 + 0.45 + lane_frac * (width * 0.5 - med_w * 0.5 - 1.0))
                        rmb.add_box(se + rx * off, sn + ry * off, 0.05, 5.2, 0.16, 0.02, "road_marking_white", bearing_deg=brg)

            # Zebra crosswalk stripes near Xingzhou St, ahead of Cam B (N=-36m), AND across Xinggang St at City Plaza/Gate axis (N=122m, View A note #21!)
            for cw_e, cw_n, cw_b in [(100.0, -178.0, 6.0), (107.0, -36.0, 2.0), (93.5, 122.0, 350.0)]:
                for off_x in (-11.0, -9.2, -7.4, -5.6, -3.8, 3.8, 5.6, 7.4, 9.2, 11.0):
                    rmb.add_box(cw_e + off_x, cw_n, 0.05, 4.2, 0.65, 0.022, "road_marking_white", bearing_deg=cw_b)
        else:
            # Center double yellow line on cross streets
            rmb.add_ribbon_strip(pts, 0.16, 0.05, 0.07, material="road_marking_yellow", offset_right_m=0.18)
            rmb.add_ribbon_strip(pts, 0.16, 0.05, 0.07, material="road_marking_yellow", offset_right_m=-0.18)

    roads_obj = ir_dir / "meshes" / "sip_roads_and_plazas.obj"
    rmb.export_obj(roads_obj)
    roads_spec = CustomMeshSpec(
        id="sip_roads_and_plazas",
        obj_path="meshes/sip_roads_and_plazas.obj",
        category="road",
        source="osm/way/539348179+541284143",
        materials=rmb.materials_used,
    )

    # --- 3. Jinji Lake Water Plane + South Scenic Cove (way/522117919) ---
    wmb = MeshBuilder("jinji_lake_water")
    # Main eastern Jinji Lake basin (z=-0.25m, cleanly above -0.40m horizon skirt and below +0.55m boardwalk!)
    wmb.add_box(660.0, 60.0, -0.35, 840.0, 1400.0, 0.12, "water_lake", bearing_deg=90.0, uv_scale_m=24.0)
    # Scenic lakeside cove/channel curving slightly west along south edge of City Plaza (OSM way/522117919)
    cove_pts: list[Vec2] = [
        (360.0, -88.0),
        (285.0, -64.0),
        (245.0, -48.0),
        (215.0, -18.0),
        (178.0, -12.0),
        (140.0, -24.0),
    ]
    wmb.add_ribbon_strip(cove_pts, width=28.0, z0=-0.36, z1=-0.22, material="water_lake", uv_scale_m=12.0)

    water_obj = ir_dir / "meshes" / "jinji_lake_water.obj"
    wmb.export_obj(water_obj)
    water_spec = CustomMeshSpec(
        id="jinji_lake_water",
        obj_path="meshes/jinji_lake_water.obj",
        category="waterway",
        source="osm/way/522117919",
        materials=wmb.materials_used,
    )
    return roads_spec, water_spec


def _add_articulated_skyscraper(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    length: float,
    width: float,
    height: float,
    bearing_deg: float,
    glass_mat: str = "curtain_wall_blue",
    trim_mat: str = "metal_silver_clad",
    podium_h: float = 16.0,
) -> None:
    """Build an articulated modern SIP skyscraper (podium + curtain-wall shaft + horizontal spandrels + crown)."""
    # 1. Ground commercial podium base
    mb.add_box(
        cx,
        cy,
        0.0,
        length + 6.0,
        width + 6.0,
        podium_h,
        "sip_podium_stone",
        bearing_deg=bearing_deg,
        uv_scale_m=8.0,
    )
    # 2. Main curtain-wall shaft
    shaft_h = max(12.0, height - podium_h - 8.0)
    mb.add_box(
        cx,
        cy,
        podium_h,
        length,
        width,
        shaft_h,
        glass_mat,
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
        uv_scale_m=16.0,
    )
    # 3. Horizontal refuge/mechanical spandrel bands for real skyscraper scale
    z_band = podium_h + 24.0
    while z_band < podium_h + shaft_h - 6.0:
        mb.add_box(
            cx,
            cy,
            z_band,
            length + 0.65,
            width + 0.65,
            2.2,
            trim_mat,
            bearing_deg=bearing_deg,
            uv_scale_m=8.0,
        )
        z_band += 28.0

    # 4. Corner vertical fins
    rad = math.radians(bearing_deg)
    fwd = (math.sin(rad), math.cos(rad))
    right = (math.cos(rad), -math.sin(rad))
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            fx = cx + fwd[0] * su * (length * 0.5) + right[0] * sv * (width * 0.5)
            fy = cy + fwd[1] * su * (length * 0.5) + right[1] * sv * (width * 0.5)
            mb.add_box(fx, fy, podium_h, 1.6, 1.6, shaft_h + 3.5, trim_mat, bearing_deg=bearing_deg)

    # 5. Stepped mechanical roof crown
    crown_z = podium_h + shaft_h
    mb.add_box(
        cx,
        cy,
        crown_z,
        length * 0.84,
        width * 0.84,
        6.5,
        trim_mat,
        bearing_deg=bearing_deg,
        top_material="concrete_dark",
        uv_scale_m=8.0,
    )
    mb.add_box(
        cx,
        cy,
        crown_z + 6.5,
        length * 0.55,
        width * 0.55,
        3.5,
        "sip_gate_spandrel",
        bearing_deg=bearing_deg,
    )


def build_skyline_and_pavilions_mesh(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build articulated surrounding Suzhou Center / SIP CBD towers & low lakeside pavilions.

    All tall towers sit strictly outside View A's central portal sightline cone (real OSM locations!).
    """
    bmb = MeshBuilder("sip_cbd_skyline")

    # Real OSM Suzhou Center towers (South & North flanks — 100% outside View A's portal opening!)
    towers = [
        # (cx, cy, length, width, height, bearing_deg, glass_mat, trim_mat)
        # South Suzhou Center Cluster (visible on left edge of View A & framing View B left!)
        (-158.9, -189.1, 46.0, 44.0, 218.0, 12.0, "curtain_wall_blue", "metal_silver_clad"),      # Suzhou Center T1
        (-76.1, -218.4, 45.0, 44.0, 192.0, 14.0, "curtain_wall_silver", "sip_gate_mullion"),      # Suzhou Center T2
        (16.5, -249.6, 48.0, 44.0, 168.0, 10.0, "office_facade_warm", "metal_silver_clad"),       # Suzhou Center T3 / W Hotel
        (34.1, -131.8, 36.0, 48.0, 106.0, 8.0, "curtain_wall_blue", "sip_podium_stone"),          # Suzhou Center T7
        # North Suzhou Center Cluster (visible on right edge of View A & distant horizon of View B!)
        (-214.6, 348.4, 52.0, 50.0, 160.0, 348.0, "curtain_wall_silver", "metal_silver_clad"),    # Suzhou Center T4
        (-62.2, 324.9, 46.0, 52.0, 108.0, 350.0, "curtain_wall_blue", "sip_gate_mullion"),        # Suzhou Center T6
        (-140.0, 372.0, 54.0, 46.0, 136.0, 348.0, "office_facade_light", "metal_silver_clad"),    # Suzhou Center North Office
        # Far West/South-West & North-West CBD skyline backdrop (strictly N < -135m or N > +275m to keep portal 100% open!)
        (-345.0, -155.0, 54.0, 48.0, 118.0, 8.0, "office_facade_dark", "metal_silver_clad"),      # Bank of Comm Tower
        (-385.0, -240.0, 58.0, 46.0, 145.0, 10.0, "curtain_wall_blue", "sip_podium_stone"),
        (-330.0, 315.0, 56.0, 48.0, 132.0, 350.0, "curtain_wall_silver", "metal_silver_clad"),
        (185.0, -295.0, 46.0, 42.0, 42.0, 6.0, "curtain_wall_silver", "sip_podium_stone"),        # South-East lakeside commercial
    ]
    for cx, cy, l, w, h, brg, gmat, tmat in towers:
        podium_h = min(16.0, h * 0.35)
        _add_articulated_skyscraper(bmb, cx, cy, l, w, h, brg, glass_mat=gmat, trim_mat=tmat, podium_h=podium_h)

    # Articulated modern lakeside pavilions (East side of Xinggang St — visible in View B right & View A flanks!)
    pavilions = [
        (165.0, -158.0, 28.0, 34.0, 12.5, 8.0),   # West Visitor Center (OSM way/731944716) — glazed curtain wall + cornice!
        (178.0, -64.0, 38.0, 20.0, 9.2, 92.0),    # Lakeside Tea/Culture Pavilion (View B right midground)
        (205.0, 36.0, 34.0, 18.0, 7.2, 82.0),
        (248.0, 24.0, 32.0, 16.0, 6.8, 72.0),
    ]
    for cx, cy, l, w, h, brg in pavilions:
        # Recessed dark glazed storefront core
        bmb.add_box(cx, cy, 0.12, l - 1.2, w - 1.2, h - 1.1, "window_dark_glass", bearing_deg=brg, uv_scale_m=6.0)
        # Mid-height horizontal aluminum fascia band (for 2-story pavilions)
        if h > 8.5:
            bmb.add_box(cx, cy, h * 0.48, l + 0.8, w + 0.8, 0.75, "steel_rib_light", bearing_deg=brg)
        # Overhanging light stone/metal roof canopy slab
        bmb.add_box(cx, cy, h - 1.0, l + 2.8, w + 2.8, 1.05, "sip_podium_stone", bearing_deg=brg, top_material="concrete_light")
        # Vertical mullion fins around perimeter
        rad = math.radians(brg)
        fx, fy = math.sin(rad), math.cos(rad)
        n_bays = max(4, int(l / 6.5))
        for k in range(n_bays + 1):
            u = -l * 0.5 + (l * k / n_bays)
            bmb.add_box(cx + fx * u, cy + fy * u, 0.12, 0.42, w + 0.35, h - 1.0, "metal_silver_clad", bearing_deg=brg)

    # Distant low-rise western horizon urban blocks behind Suzhou Center (strictly <= 26m so View A portal stays pure sky!)
    for cx, cy, l, w, h, mat in [
        (-395.0, 78.0, 42.0, 56.0, 24.0, "office_facade_light"),
        (-410.0, -18.0, 44.0, 58.0, 26.0, "office_facade_warm"),
        (-400.0, 175.0, 48.0, 54.0, 26.0, "office_facade_light"),
    ]:
        bmb.add_box(cx, cy, 0.0, l, w, h, mat, bearing_deg=8.0)

    obj_path = ir_dir / "meshes" / "sip_cbd_skyline.obj"
    bmb.export_obj(obj_path)
    return CustomMeshSpec(
        id="sip_cbd_skyline",
        obj_path="meshes/sip_cbd_skyline.obj",
        category="building",
        source="osm",
        materials=bmb.materials_used,
    )


def build_props_and_vegetation_meshes(cfg: dict[str, Any], ir_dir: Path) -> tuple[CustomMeshSpec, CustomMeshSpec]:
    """Build (1) street furniture, lamps, boardwalk railings & Chinese signs, and (2) sightline-aware trees."""
    # --- 1. Street Furniture, Lamps, Boardwalk Balustrade & Road Signs ---
    fmb = MeshBuilder("sip_street_furniture")

    xinggang_pts = [(float(p[0]), float(p[1])) for p in cfg["roads"][0]["path_en_m"]]
    lamp_samples = _sample_polyline(xinggang_pts, spacing_m=34.0)
    for idx, (le, ln, brg) in enumerate(lamp_samples):
        # Skip lamps directly blocking Cam B lens (113, -102) or dead-center of Cam A's foreground
        if math.hypot(le - 113.0, ln - (-102.0)) < 20.0:
            continue
        rad = math.radians(brg)
        rx, ry = math.cos(rad), -math.sin(rad)
        # Sleek tall dual-arm modern LED lamp in central median
        fmb.add_cylinder(le, ln, 0.30, 0.16, 0.10, 9.8, "metal_dark", segments=8)
        # Dual horizontal luminaire arms
        fmb.add_box(le, ln, 9.95, 0.16, 4.4, 0.16, "metal_dark", bearing_deg=brg)
        for s_arm in (-1.0, 1.0):
            fmb.add_box(le + rx * s_arm * 2.1, ln + ry * s_arm * 2.1, 9.85, 0.45, 0.85, 0.14, "steel_rib_light", bearing_deg=brg)

    # Modern pedestrian bollard lights & glass-metal lakeside railing along Jinji Lake boardwalk
    boardwalk_pts: list[Vec2] = [
        (280.0, -75.0),
        (274.0, 30.0),
        (268.0, 118.0),
        (262.0, 168.0),
        (254.0, 230.0),
    ]
    rail_samples = _sample_polyline(boardwalk_pts, spacing_m=4.0)
    for re, rn, brg in rail_samples:
        rad = math.radians(brg)
        rx, ry = math.cos(rad), -math.sin(rad)
        # Place railing along eastern waterfront edge (offset_right = +10.4m)
        pe, pn = re + rx * 10.4, rn + ry * 10.4
        fmb.add_box(pe, pn, 0.72, 0.10, 0.10, 1.05, "metal_dark", bearing_deg=brg)
    fmb.add_ribbon_strip(boardwalk_pts, width=0.12, z0=1.70, z1=1.78, material="metal_silver_clad", offset_right_m=10.4)
    fmb.add_ribbon_strip(boardwalk_pts, width=0.06, z0=1.22, z1=1.27, material="metal_silver_clad", offset_right_m=10.4)

    # Overhead Chinese GB-5768 Directional Sign Gantry on Xinggang Street northbound (~52m ahead of Cam B at (113, -102)!)
    gantry_e, gantry_n, gantry_b = 107.0, -48.0, 2.0
    grad = math.radians(gantry_b)
    grx, gry = math.cos(grad), -math.sin(grad)
    # Right sidewalk upright post + cantilever truss spanning over northbound lanes
    post_e = gantry_e + grx * 16.5
    post_n = gantry_n + gry * 16.5
    fmb.add_cylinder(post_e, post_n, 0.22, 0.24, 0.20, 7.2, "metal_silver_clad", segments=10)
    # Horizontal cantilevered truss beam spanning left over northbound lanes
    beam_e = gantry_e + grx * 9.8
    beam_n = gantry_n + gry * 9.8
    fmb.add_box(beam_e, beam_n, 6.45, 0.34, 13.8, 0.36, "metal_silver_clad", bearing_deg=gantry_b)
    fmb.add_box(beam_e, beam_n, 7.15, 0.26, 13.8, 0.26, "metal_silver_clad", bearing_deg=gantry_b)
    # Large crisp blue Chinese overhead directional sign offset -0.32m SOUTH cleanly IN FRONT of steel crossbars!
    sign_e = gantry_e + grx * 8.6
    sign_n = gantry_n + gry * 8.6 - 0.32
    fmb.add_textured_panel(
        sign_e,
        sign_n,
        6.85,
        8.6,
        2.6,
        facing_bearing_deg=182.0,
        front_material="sign_xinggang_gantry_mat",
        back_material="metal_silver_clad",
        thickness=0.14,
    )

    # Roadside street name plaque (`星港街 XINGGANG ST`) on right sidewalk ~20m ahead of Cam B (100% clear of trees!)
    st_e, st_n = 121.8, -81.0
    fmb.add_cylinder(st_e, st_n, 0.22, 0.07, 0.06, 3.1, "metal_dark", segments=8)
    fmb.add_textured_panel(
        st_e,
        st_n - 0.09,
        3.25,
        2.4,
        0.85,
        facing_bearing_deg=182.0,
        front_material="sign_xinggang_street_mat",
        back_material="metal_dark",
        thickness=0.06,
    )

    # Modern sleek plaza lamp poles in Suzhou Center Entrance Plaza (View C — clear of signboard & canopy sightline!)
    for px, py in [(-118.0, -48.0), (-78.0, -24.0), (-118.0, 22.0), (-80.0, 28.0), (-112.0, 62.0)]:
        fmb.add_cylinder(px, py, 0.12, 0.10, 0.07, 5.4, "metal_dark", segments=8)
        fmb.add_box(px, py, 5.45, 0.55, 0.28, 0.14, "steel_rib_light", bearing_deg=352.0)

    # Low sleek waterfront bollard lights flanking City Plaza central walkway (View A foreground detail!)
    for bx, by in [(248.0, 146.0), (228.0, 142.0), (206.0, 138.0), (250.0, 170.0), (230.0, 166.0), (208.0, 162.0)]:
        fmb.add_cylinder(bx, by, 0.26, 0.11, 0.11, 0.85, "metal_dark", segments=8)
        fmb.add_cylinder(bx, by, 1.11, 0.10, 0.10, 0.14, "steel_rib_light", segments=8)

    furn_obj = ir_dir / "meshes" / "sip_street_furniture.obj"
    fmb.export_obj(furn_obj)
    furn_spec = CustomMeshSpec(
        id="sip_street_furniture",
        obj_path="meshes/sip_street_furniture.obj",
        category="prop",
        source="generated",
        materials=fmb.materials_used,
    )

    # --- 2. Sightline-Aware Landscaped Urban Trees (silky-smooth multi-tone organic crowns!) ---
    tmb = MeshBuilder("sip_trees")
    seed_i = 500

    def _add_smooth_sip_tree(px: float, py: float, z0: float, height: float, rad_c: float, mat_main: str, seed: int) -> None:
        """Build a lush, natural multi-cluster urban camphor/ginkgo tree with asymmetric dappled foliage."""
        import random

        rng = random.Random(seed)
        trunk_h = height * 0.42
        trunk_r = max(0.14, min(0.28, height * 0.025))
        tmb.add_cylinder(px, py, z0, trunk_r * 1.28, trunk_r * 0.70, trunk_h, "tree_bark", segments=10)
        for b in range(4):
            ang = 2.0 * math.pi * b / 4.0 + rng.uniform(-0.35, 0.35)
            bx = px + math.cos(ang) * rad_c * 0.30
            by = py + math.sin(ang) * rad_c * 0.30
            tmb.add_cylinder(bx, by, z0 + trunk_h * 0.72, trunk_r * 0.42, trunk_r * 0.20, height * 0.25, "tree_bark", segments=6)

        base_z = z0 + trunk_h * 0.82
        ch = height - trunk_h * 0.76
        mat_hi = "foliage_willow" if mat_main == "foliage_green" else "foliage_green"
        mat_sh = "foliage_dark"
        # 11 irregular spreading sub-clusters for realistic natural leafy silhouette (not a single balloon!)
        lobes = [
            (0.0, 0.0, ch * 0.46, rad_c * 0.68, ch * 0.38, mat_sh),
            (0.54, 0.14, ch * 0.30, rad_c * 0.56, ch * 0.30, mat_main),
            (-0.52, 0.22, ch * 0.34, rad_c * 0.54, ch * 0.30, mat_main),
            (0.18, -0.54, ch * 0.28, rad_c * 0.55, ch * 0.28, mat_main),
            (-0.22, -0.46, ch * 0.38, rad_c * 0.50, ch * 0.28, mat_sh),
            (0.36, 0.44, ch * 0.42, rad_c * 0.52, ch * 0.30, mat_main),
            (-0.38, 0.46, ch * 0.48, rad_c * 0.48, ch * 0.28, mat_hi),
            (0.30, -0.18, ch * 0.58, rad_c * 0.48, ch * 0.28, mat_hi),
            (-0.26, 0.14, ch * 0.64, rad_c * 0.46, ch * 0.28, mat_hi),
            (0.06, 0.28, ch * 0.74, rad_c * 0.42, ch * 0.25, mat_hi),
            (-0.10, -0.18, ch * 0.78, rad_c * 0.38, ch * 0.24, mat_hi),
        ]
        for ox, oy, oz, rx, rz, fmat in lobes:
            tmb._add_ellipsoid(
                px + ox * rad_c + rng.uniform(-0.18, 0.18),
                py + oy * rad_c + rng.uniform(-0.18, 0.18),
                base_z + oz + rng.uniform(-0.12, 0.12),
                rx * rng.uniform(0.90, 1.12),
                rx * rng.uniform(0.90, 1.12),
                rz * rng.uniform(0.88, 1.10),
                fmat,
                lat_segs=6,
                lon_segs=10,
                jitter=0.09,
                rng=rng,
            )

    # Low manicured boxwood/azalea hedge clusters along Xinggang St central median (rich greenery in View B!)
    median_shrub_samples = _sample_polyline(xinggang_pts, spacing_m=7.5)
    for idx, (se, sn, brg) in enumerate(median_shrub_samples):
        if -115.0 <= sn <= 55.0 and not _in_view_a_portal_corridor(se, sn, margin_m=28.0):
            # Pair of trimmed organic shrub mounds along median edges
            mat_s = "foliage_dark" if (idx % 3 == 0) else ("foliage_green" if idx % 3 == 1 else "foliage_willow")
            tmb._add_ellipsoid(se, sn, 0.58, 1.25, 2.4, 0.48, mat_s, lat_segs=5, lon_segs=8)

    # A) Xinggang Street boulevard sidewalk & median trees (rich modern landscaped urban avenue for View B!)
    road_tree_samples = _sample_polyline(xinggang_pts, spacing_m=22.0)
    for idx, (te, tn, brg) in enumerate(road_tree_samples):
        rad = math.radians(brg)
        rx, ry = math.cos(rad), -math.sin(rad)
        for side in (-1.0, 1.0):
            px = te + rx * side * 17.8
            py = tn + ry * side * 17.8
            # Keep View A central sightline corridor to Gate of the Orient completely clear!
            if _in_view_a_portal_corridor(px, py, margin_m=34.0):
                continue
            # Keep immediate Cam B lens & right-side `星港街` street sign clear
            if math.hypot(px - 113.0, py - (-102.0)) < 24.0:
                continue
            if math.hypot(px - 121.8, py - (-81.0)) < 10.0:
                continue
            mat_f = "foliage_green" if (idx % 3 != 0) else "foliage_dark"
            h_tree = 7.4 + (idx % 3) * 0.9
            _add_smooth_sip_tree(px, py, 0.20, h_tree, 2.8, mat_f, seed_i)
            seed_i += 1

        # Lower ornamental shrubs/trees in central median (keeping Cam B lens & Gate sightline clean!)
        if tn < 60.0 and idx % 2 == 0 and math.hypot(te - 113.0, tn - (-102.0)) > 26.0 and not _in_view_a_portal_corridor(te, tn, margin_m=30.0):
            _add_smooth_sip_tree(te, tn, 0.30, 4.4, 1.6, "foliage_green", seed_i)
            seed_i += 1

    # B) Jinji Lake Waterfront Parkland Groves (framing View A lower-left & lower-right for human scale!)
    park_groves = [
        # South-of-sightline lakeside grove (lower-left of View A)
        (232.0, 96.0, 7.6, 3.0), (214.0, 82.0, 8.2, 3.2), (192.0, 72.0, 7.4, 2.8),
        (170.0, 62.0, 8.0, 3.1), (225.0, 58.0, 7.8, 3.0), (160.0, 12.0, 8.4, 3.2),
        (185.0, -18.0, 7.8, 3.0), (155.0, -85.0, 8.2, 3.1), (145.0, -145.0, 7.6, 2.9),
        (138.0, -210.0, 8.0, 3.0), (132.0, -265.0, 7.5, 2.8),
        # North-of-sightline lakeside grove (lower-right of View A)
        (228.0, 198.0, 7.8, 3.0), (204.0, 210.0, 8.4, 3.2), (176.0, 206.0, 7.6, 2.9),
        (148.0, 214.0, 8.2, 3.1), (218.0, 232.0, 7.4, 2.8), (186.0, 240.0, 8.0, 3.0),
        # Gate East Plaza flanking ornamental trees (outside portal opening!)
        (46.0, 38.0, 7.2, 2.7), (64.0, 24.0, 7.6, 2.8), (22.0, 178.0, 7.4, 2.8),
        (44.0, 192.0, 7.8, 2.9),
    ]
    for px, py, ht, rad in park_groves:
        if _in_view_a_portal_corridor(px, py, margin_m=32.0):
            continue
        mat_f = "foliage_green" if (seed_i % 2 == 0) else "foliage_dark"
        _add_smooth_sip_tree(px, py, 0.14, ht, rad, mat_f, seed_i)
        seed_i += 1

    # C) Suzhou Center Entrance Plaza ornamental trees (framing View C edges cleanly without blocking canopy or Gate!)
    plaza_trees = [
        (-130.0, -40.0, 6.4, 2.3),
        (-74.0, -34.0, 6.8, 2.4),
        (-76.0, 12.0, 7.0, 2.5),
        (-122.0, 68.0, 7.2, 2.6),
        (-92.0, 76.0, 6.8, 2.4),
    ]
    for px, py, ht, rad in plaza_trees:
        _add_smooth_sip_tree(px, py, 0.12, ht, rad, "foliage_green", seed_i)
        seed_i += 1

    trees_obj = ir_dir / "meshes" / "sip_trees.obj"
    tmb.export_obj(trees_obj)
    trees_spec = CustomMeshSpec(
        id="sip_trees",
        obj_path="meshes/sip_trees.obj",
        category="vegetation",
        source="generated",
        materials=tmb.materials_used,
    )
    return furn_spec, trees_spec
