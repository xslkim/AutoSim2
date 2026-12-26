"""Suzhou Gusu Pingjiang Road procedural architecture, bridges, quays, and willow trees."""

from __future__ import annotations

import math
import random
from typing import Sequence

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en, en_to_bearing
from autosim2.citygen.mesh_builder import MeshBuilder, Vec2, Vec3, _bearing_basis, _local_to_enu


def _add_shed_awning(
    mb: MeshBuilder,
    fx: float,
    fy: float,
    z_wall_top: float,
    length_m: float,
    proj_m: float,
    drop_m: float,
    facing_bearing: float,
    roof_mat: str = "clay_tile_dark",
    soffit_mat: str = "dark_wood",
) -> None:
    """Add a clean outward-sloping single-pitch tiled shed awning (单坡披檐) flush against a facade wall
    with zero back-penetration into the wall."""
    fwd, left = _bearing_basis(facing_bearing)
    hl = length_m * 0.5
    th = 0.09

    def pt(u: float, v: float, w: float) -> Vec3:
        return _local_to_enu(fx, fy, z_wall_top, fwd, left, u, v, w)

    # Flush at u=0.01 (never pokes behind wall!), projecting outward to u=proj_m
    u0, u1 = 0.01, proj_m
    z0, z1 = 0.0, -drop_m
    # Top sloped tile plane (outward normal: +fwd, +up)
    t_bl = pt(u1, -hl, z1 + th)
    t_br = pt(u1, +hl, z1 + th)
    t_tr = pt(u0, +hl, z0 + th)
    t_tl = pt(u0, -hl, z0 + th)
    mb.add_quad(t_bl, t_br, t_tr, t_tl, roof_mat, uv_scale_m=1.2)
    # Bottom timber soffit
    b_bl = pt(u1, -hl, z1)
    b_br = pt(u1, +hl, z1)
    b_tr = pt(u0, +hl, z0)
    b_tl = pt(u0, -hl, z0)
    mb.add_quad(b_br, b_bl, b_tl, b_tr, soffit_mat, uv_scale_m=1.2)
    # Front fascia & side fascia strips
    mb.add_quad(b_bl, b_br, t_br, t_bl, soffit_mat, uv_scale_m=1.2)
    mb.add_quad(b_tl, b_bl, t_bl, t_tl, soffit_mat, uv_scale_m=1.2)
    mb.add_quad(b_br, b_tr, t_tr, t_br, soffit_mat, uv_scale_m=1.2)


def _add_lattice_window(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_bot: float,
    width: float,
    height: float,
    facing_bearing: float,
    frame_mat: str = "dark_wood",
    glass_mat: str = "window_dark_glass",
    cols: int = 3,
    rows: int = 2,
    sill_stone: bool = True,
) -> None:
    """Add a bold recessed Jiangnan dark wooden lattice window (木格花窗) facing `facing_bearing`."""
    fwd, left = _bearing_basis(facing_bearing)
    frame_t = 0.09
    depth = 0.16

    def loc(u: float, v: float, w: float) -> Vec3:
        return _local_to_enu(cx, cy, z_bot, fwd, left, u, v, w)

    # Recessed dark reflective glass backing (cleanly proud of plaster wall by 6cm)
    g_cx, g_cy, _ = loc(0.05, 0.0, 0.0)
    mb.add_box(g_cx, g_cy, z_bot + 0.04, 0.08, width - 0.08, height - 0.08, glass_mat, bearing_deg=facing_bearing)

    # Outer timber surround (top, bottom, left, right rails proud by 16cm for strong shadow relief)
    f_cx, f_cy, _ = loc(depth * 0.52, 0.0, 0.0)
    mb.add_box(f_cx, f_cy, z_bot, depth, width, frame_t, frame_mat, bearing_deg=facing_bearing)
    mb.add_box(f_cx, f_cy, z_bot + height - frame_t, depth, width, frame_t, frame_mat, bearing_deg=facing_bearing)
    for side in (-1.0, 1.0):
        px, py, _ = loc(depth * 0.52, side * (width * 0.5 - frame_t * 0.5), 0.0)
        mb.add_box(px, py, z_bot, depth, frame_t, height, frame_mat, bearing_deg=facing_bearing)

    # Internal vertical muntins
    inner_w = width - 2.0 * frame_t
    for i in range(1, cols):
        v_off = -inner_w * 0.5 + inner_w * (i / cols)
        px, py, _ = loc(depth * 0.56, v_off, 0.0)
        mb.add_box(px, py, z_bot + frame_t, 0.07, 0.05, height - 2.0 * frame_t, frame_mat, bearing_deg=facing_bearing)

    # Internal horizontal muntins
    inner_h = height - 2.0 * frame_t
    for j in range(1, rows):
        z_m = z_bot + frame_t + inner_h * (j / rows)
        px, py, _ = loc(depth * 0.56, 0.0, 0.0)
        mb.add_box(px, py, z_m - 0.025, 0.07, inner_w, 0.05, frame_mat, bearing_deg=facing_bearing)

    # Subtle granite window sill
    if sill_stone:
        sx, sy, _ = loc(depth * 0.68, 0.0, 0.0)
        mb.add_box(sx, sy, z_bot - 0.08, 0.20, width + 0.14, 0.08, "stone_step", bearing_deg=facing_bearing)


def _add_shopfront_doors(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_base: float,
    frontage_span: float,
    door_height: float,
    facing_bearing: float,
    wood_mat: str = "dark_wood",
    glass_mat: str = "window_dark_glass",
) -> None:
    """Add traditional Suzhou folding wooden shopfront doors (排门板 / 长格门)."""
    fwd, left = _bearing_basis(facing_bearing)

    def loc(u: float, v: float) -> tuple[float, float]:
        return (cx + u * fwd[0] + v * left[0], cy + u * fwd[1] + v * left[1])

    # Granite threshold step
    tx, ty = loc(0.18, 0.0)
    mb.add_box(tx, ty, z_base, 0.36, frontage_span + 0.18, 0.12, "stone_step", bearing_deg=facing_bearing)

    # Recessed dark shop interior backing (cleanly proud by 6cm)
    bx, by = loc(0.05, 0.0)
    mb.add_box(bx, by, z_base + 0.12, 0.08, frontage_span - 0.12, door_height - 0.12, glass_mat, bearing_deg=facing_bearing)

    # Heavy carved wooden lintel beam & side columns (proud by 22cm)
    lx, ly = loc(0.12, 0.0)
    mb.add_box(lx, ly, z_base + door_height - 0.22, 0.24, frontage_span + 0.20, 0.24, wood_mat, bearing_deg=facing_bearing)
    for side in (-1.0, 1.0):
        px, py = loc(0.12, side * (frontage_span * 0.5))
        mb.add_box(px, py, z_base + 0.10, 0.22, 0.18, door_height - 0.10, wood_mat, bearing_deg=facing_bearing)

    # Lower wooden kickboard panels (裙板) + vertical folding door stiles (clean 4-leaf rhythm)
    n_leaves = max(3, min(5, int(round(frontage_span / 0.85))))
    for i in range(1, n_leaves):
        v = -frontage_span * 0.5 + frontage_span * (i / n_leaves)
        px, py = loc(0.11, v)
        mb.add_box(px, py, z_base + 0.12, 0.10, 0.07, door_height - 0.30, wood_mat, bearing_deg=facing_bearing)

    # Lower solid wooden kick-panel band (bottom 0.85m of folding doors)
    kx, ky = loc(0.10, 0.0)
    mb.add_box(kx, ky, z_base + 0.12, 0.10, frontage_span - 0.10, 0.82, wood_mat, bearing_deg=facing_bearing)
    # Mid lattice horizontal transom bar
    mb.add_box(kx, ky, z_base + door_height * 0.68, 0.10, frontage_span - 0.10, 0.07, wood_mat, bearing_deg=facing_bearing)


def _add_hanging_lantern(
    mb: MeshBuilder,
    x: float,
    y: float,
    z_top: float,
    bracket_bearing: float,
) -> None:
    """Add a modest traditional Jiangnan red silk lantern hanging under an eave."""
    fwd, _ = _bearing_basis(bracket_bearing)
    # Short dark timber bracket arm
    mb.add_box(
        x - fwd[0] * 0.18,
        y - fwd[1] * 0.18,
        z_top - 0.03,
        0.42,
        0.04,
        0.04,
        "dark_wood",
        bearing_deg=bracket_bearing,
    )
    # Hanging cord
    mb.add_cylinder(x, y, z_top - 0.22, 0.012, 0.012, 0.20, "dark_wood", segments=6)
    # Top & bottom wooden caps
    mb.add_cylinder(x, y, z_top - 0.26, 0.08, 0.08, 0.04, "dark_wood", segments=8)
    mb.add_cylinder(x, y, z_top - 0.60, 0.08, 0.08, 0.04, "dark_wood", segments=8)
    mb._add_ellipsoid(x,y,z_top-.41,.165,.165,.178,"lantern_red",lat_segs=10,lon_segs=18)
    for h in (-.55,-.27):
        mb.add_cylinder(x,y,z_top+h,.113,.113,.018,"warm_wood",segments=16)
    mb.add_cylinder(x,y,z_top-.69,.008,.008,.11,"dark_wood",segments=6)
    mb.add_cylinder(x,y,z_top-.80,.034,.011,.13,"lantern_red",segments=8)


def add_jiangnan_house(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_street: float,
    frontage_m: float,
    depth_m: float,
    street_bearing_deg: float,
    eave_height_m: float = 5.4,
    ridge_height_m: float = 2.1,
    face_side: str = "left",  # "left" or "right" relative to street_bearing_deg
    gable_front: bool = False,
    matouqiang_ends: str = "both",  # "both" | "north" | "south" | "none"
    is_shopfront: bool = False,
    is_waterside: bool = False,
    water_z_m: float = 0.10,
    has_wooden_bay: bool = False,
    has_lanterns: bool = False,
    wall_mat: str = "white_plaster",
    shop_sign_mat: str | None = None,
    display_bay: bool = False,
    detail_level: str = "hero",  # "hero" | "mid" | "bg"
    seed: int = 0,
) -> None:
    """Build a detailed, authentic Suzhou Pingjiang Road narrow-frontage vernacular house."""
    rng = random.Random(seed)
    fwd, left = _bearing_basis(street_bearing_deg)
    # Determine outward normal of main street/canal-facing facade
    side_sign = 1.0 if face_side == "left" else -1.0
    face_bearing = (street_bearing_deg - 90.0) % 360.0 if face_side == "left" else (street_bearing_deg + 90.0) % 360.0
    face_nx = left[0] * side_sign
    face_ny = left[1] * side_sign

    # Recess the entire shop body behind an open arcade. Keep the upper storey on the building line.
    inset = 1.65 if display_bay else 0.
    bx, by = cx - face_nx * inset/2, cy - face_ny * inset/2
    # 1. Foundation / Stone Plinth (extends below water on pillow-water houses so zero floating!)
    if is_waterside:
        # Wet stone base from canal bed to wet line
        mb.add_box(cx, cy, water_z_m - 0.42, frontage_m, depth_m, 0.85, "stone_embankment_wet", bearing_deg=street_bearing_deg)
        # Dry stone plinth from wet line up to z_street + 0.55m
        mb.add_box(
            cx,
            cy,
            water_z_m + 0.43,
            frontage_m,
            depth_m,
            (z_street + 0.55) - (water_z_m + 0.43),
            "stone_embankment",
            bearing_deg=street_bearing_deg,
        )
        # Subtle damp plaster transition strip
        mb.add_box(cx, cy, z_street + 0.55, frontage_m, depth_m, 0.32, "plaster_damp_base", bearing_deg=street_bearing_deg)
        wall_z0 = z_street + 0.87
    else:
        mb.add_box(bx, by, z_street - 0.15, frontage_m, depth_m-inset, 0.72, "stone_embankment", bearing_deg=street_bearing_deg)
        wall_z0 = z_street + 0.57

    # 2. Main whitewashed plaster body (粉墙)
    wall_h = max(1.8, (z_street + eave_height_m) - wall_z0)
    mb.add_box(bx, by, wall_z0, frontage_m, depth_m-inset, wall_h, wall_mat, bearing_deg=street_bearing_deg)
    if display_bay:
        x,y=cx+face_nx*(depth_m-inset)/2,cy+face_ny*(depth_m-inset)/2
        mb.add_box(x,y,z_street+2.72,frontage_m,inset,eave_height_m-2.72,wall_mat,bearing_deg=street_bearing_deg,bottom=True)
        for side in [-1,1]:
            off=side*(frontage_m*0.5-0.36)
            mb.add_box(x+fwd[0]*off,y+fwd[1]*off,z_street,0.72,inset,2.74,wall_mat,bearing_deg=street_bearing_deg)
        mb.add_box(x,y,z_street,frontage_m,inset+0.24,0.11,"stone_step",bearing_deg=street_bearing_deg)

    # 3. Double-pitched dark-grey clay tile roof (黛瓦双坡深出檐)
    z_eave = z_street + eave_height_m
    if gable_front:
        # Ridge runs perpendicular to street/canal -> gable wall faces the canal (临水山墙)!
        # Tuck gable_overhang (-0.04m) cleanly INSIDE the stepped horse-head firewall so roof verges NEVER poke through!
        mb.add_pitched_roof(
            cx,
            cy,
            z_eave,
            length=depth_m,
            width=frontage_m,
            ridge_height=ridge_height_m,
            bearing_deg=face_bearing,
            eave_overhang=0.42,
            gable_overhang=-0.04,
            roof_thickness=0.18,
            roof_material="clay_tile_dark",
            gable_material=wall_mat,
            soffit_material="dark_wood",
            ridge_cap=True,
            uv_scale_m=1.6,
        )
        # Stepped horse-head gable (马头墙) crowning the canal-facing gable wall!
        gx = cx + face_nx * (depth_m * 0.5 + 0.04)
        gy = cy + face_ny * (depth_m * 0.5 + 0.04)
        mb.add_matouqiang_gable(
            gx,
            gy,
            z_eave - 0.15,
            width=frontage_m + 0.25,
            base_height=0.85,
            step_height=0.72,
            steps=3,
            wall_thickness=0.34,
            bearing_deg=face_bearing,
            wall_material=wall_mat,
            cap_material="clay_tile_dark",
        )
    else:
        # Classic ridge-parallel-to-street/canal with deep overhanging eaves!
        # When party-wall horse-head gables (马头墙) are present, terminate the tile roof cleanly
        # flush inside the stepped firewall (-0.04m) so dark bargeboards NEVER clip through the white gable!
        has_mq = matouqiang_ends != "none"
        mb.add_pitched_roof(
            cx,
            cy,
            z_eave,
            length=frontage_m,
            width=depth_m,
            ridge_height=ridge_height_m,
            bearing_deg=street_bearing_deg,
            eave_overhang=0.78,
            gable_overhang=-0.04 if has_mq else 0.18,
            roof_thickness=0.18,
            roof_material="clay_tile_dark",
            gable_material=wall_mat,
            soffit_material="dark_wood",
            ridge_cap=True,
            uv_scale_m=1.6,
        )
        # Exposed timber eave purlin/rafter beam along main facade under overhang
        ex = cx + face_nx * (depth_m * 0.5 + 0.18)
        ey = cy + face_ny * (depth_m * 0.5 + 0.18)
        mb.add_box(ex, ey, z_eave - 0.24, frontage_m + 0.30, 0.24, 0.22, "dark_wood", bearing_deg=street_bearing_deg)

        # Stepped horse-head gable fire-walls (马头墙) at party-wall ends
        end_signs: list[float] = []
        if matouqiang_ends == "both":
            end_signs = [-1.0, 1.0]
        elif matouqiang_ends == "north":
            end_signs = [1.0]
        elif matouqiang_ends == "south":
            end_signs = [-1.0]
        for es in end_signs:
            mx = cx + fwd[0] * (es * frontage_m * 0.5)
            my = cy + fwd[1] * (es * frontage_m * 0.5)
            mb.add_matouqiang_gable(
                mx,
                my,
                z_eave - 0.10,
                width=depth_m + 0.65,
                base_height=0.80,
                step_height=0.68,
                steps=3,
                wall_thickness=0.34,
                bearing_deg=street_bearing_deg,
                wall_material=wall_mat,
                cap_material="clay_tile_dark",
            )

    # 4. Facade details on main street/canal-facing wall (skip fine muntins on 2nd-row background houses)
    if detail_level == "bg":
        return

    muntin_cols = 3 if detail_level == "hero" else 2
    muntin_rows = 2
    fx = cx + face_nx * (depth_m * 0.5)
    fy = cy + face_ny * (depth_m * 0.5)

    # Ground floor: shopfront folding doors OR residential lattice windows
    if is_shopfront:
        door_span = min(frontage_m - 0.9, max(2.8, frontage_m * 0.72))
        _add_shopfront_doors(mb, fx-inset*face_nx, fy-inset*face_ny, z_street, door_span, 2.75, face_bearing)
        if display_bay:
            def fixture(u,v,h,depth,width,height,material):
                mb.add_box(fx+face_nx*u+fwd[0]*v, fy+face_ny*u+fwd[1]*v,
                           z_street+h,depth,width,height,material,bearing_deg=face_bearing,bottom=True)
            span=frontage_m/2-0.73
            for side in (-1,1):
                fixture(0,side*span,0.05,0.21,0.19,2.75,"dark_wood")
                for i in range(5):
                    fixture(-0.02,side*(span-0.09*i),0.12,0.065,0.048,2.46,"warm_wood")
                fixture(-0.75,side*0.93,2.47,0.76,0.17,0.08,"demo_amber")
            fixture(-0.02,0,2.32,0.21,2*span,0.37,"dark_wood")
            fixture(-0.04,0,2.69,0.22,2*span,0.065,"warm_wood")
            fixture(-0.03,0,2.12,0.14,2*span,0.07,"warm_wood")
            for i in range(-14,15):
                fixture(-0.02,span*i/15,2.16,0.09,0.03,0.17,"dark_wood")
            # Timber sales counter with glazed jars, open shelves and paper lanterns.
            side=1 if seed%2 else -1
            fixture(-0.49,0.60*side,0.11,0.52,1.72,0.78,"warm_wood")
            fixture(-0.49,0.60*side,0.89,0.65,1.87,0.075,"dark_wood")
            for i in range(7):
                v=(i*0.242-0.11)*side
                fixture(-0.21,v,0.15,0.04,0.02,0.7,"dark_wood")
                for h in [0.965,1.55,1.93]:
                    u=-0.48 if h==0.965 else -1.10
                    xj,yj=fx+face_nx*u+fwd[0]*v,fy+face_ny*u+fwd[1]*v
                    size=0.135+0.05*((i+seed)%3)
                    mb.add_cylinder(xj,yj,z_street+h,0.067,0.09,size,["demo_clay","demo_jade","demo_cream"][(seed+i)%3],segments=10)
                    mb.add_cylinder(xj,yj,z_street+h+size,0.093,0.061,0.048,"dark_wood",segments=10)
            for h in [1.5,1.88]:
                fixture(-1.1,0.60*side,h,0.28,1.82,0.05,"warm_wood")
            for v in [0.60*side-0.88,0.60*side+0.88]:
                fixture(-1.12,v,0.12,0.11,0.06,2.27,"dark_wood")
            mb.add_textured_panel(fx+0.11*face_nx,fy+0.11*face_ny,z_street+2.48,1.20,0.37,face_bearing,
                                  shop_sign_mat or ["sign_shop_books","sign_shop_silk","sign_shop_pingtan"][seed%3])
            if seed%3:
                fixture(.53,span-.23,2.54,1.32,.054,.065,"warm_wood")
                sign_x=fx+face_nx*.91+fwd[0]*(span-.23)
                sign_y=fy+face_ny*.91+fwd[1]*(span-.23)
                mb.add_textured_panel(sign_x,sign_y,z_street+2.06,.41,.89,
                                      street_bearing_deg+180,"demo_sign_"+str(seed%4),"dark_wood",.042)
            if seed%2:
                for pos in [-1.28,-.65,0,.65,1.28]:
                    _add_hanging_lantern(mb, fx+face_nx*.54+fwd[0]*pos,
                                         fy+face_ny*.54+fwd[1]*pos,z_street+2.83,face_bearing)
        # Clean outward-sloping tiled shed awning (单坡门头披檐, flush with wall — zero back-poke!)
        _add_shed_awning(
            mb,
            fx,
            fy,
            z_wall_top=z_street + 3.04,
            length_m=frontage_m - 0.20,
            proj_m=0.82,
            drop_m=0.28,
            facing_bearing=face_bearing,
        )
        # Modest traditional Suzhou wooden shop plaque (匾额) cleanly above awning
        if shop_sign_mat:
            sx = fx + face_nx * 0.16
            sy = fy + face_ny * 0.16
            mb.add_textured_panel(
                sx,
                sy,
                z_street + 3.42,
                width=min(2.1, frontage_m * 0.42),
                height=0.56,
                facing_bearing_deg=face_bearing,
                front_material=shop_sign_mat,
                back_material="dark_wood",
                thickness=0.08,
            )
    else:
        # Ground-floor dark wooden lattice windows on waterside/residential wall
        n_win_g = 2 if frontage_m >= 5.2 else 1
        for i in range(n_win_g):
            u_off = 0.0 if n_win_g == 1 else (-0.24 + 0.48 * i) * frontage_m
            wx = fx + fwd[0] * u_off
            wy = fy + fwd[1] * u_off
            _add_lattice_window(mb, wx, wy, z_street + 1.05, 1.28, 1.38, face_bearing, cols=muntin_cols, rows=muntin_rows)

    # Second floor (when eave_height >= 4.7m)
    if eave_height_m >= 4.7:
        if has_wooden_bay and not gable_front:
            # Iconic overhanging Jiangnan lakeside wooden gallery/balcony (美人靠 / 悬挑木阁)
            bay_len = frontage_m * 0.68
            bay_proj = 0.62
            bx = fx + face_nx * (bay_proj * 0.5)
            by = fy + face_ny * (bay_proj * 0.5)
            z_bay = z_street + 3.05
            # Timber corbel brackets supporting cantilevered bay
            for b_u in (-bay_len * 0.42, 0.0, bay_len * 0.42):
                kx = fx + fwd[0] * b_u + face_nx * 0.26
                ky = fy + fwd[1] * b_u + face_ny * 0.26
                mb.add_box(kx, ky, z_bay - 0.35, 0.14, 0.56, 0.35, "dark_wood", bearing_deg=street_bearing_deg)
            # Wooden gallery body & floor slab
            mb.add_box(bx, by, z_bay, bay_len, bay_proj, 0.18, "dark_wood", bearing_deg=street_bearing_deg)
            mb.add_box(bx, by, z_bay + 0.18, bay_len - 0.10, bay_proj - 0.06, 0.72, "warm_wood", bearing_deg=street_bearing_deg)
            # Continuous ribbon lattice windows along bay front
            bfx = fx + face_nx * bay_proj
            bfy = fy + face_ny * bay_proj
            _add_lattice_window(
                mb,
                bfx,
                bfy,
                z_bay + 0.90,
                bay_len - 0.24,
                min(1.30, eave_height_m - 4.15),
                face_bearing,
                cols=max(4, int(bay_len / 0.65)),
                rows=3,
                sill_stone=False,
            )
        else:
            # Mid-floor narrow outward-sloping tiled waist-eave (单坡腰檐) for rich shadow relief
            if not is_shopfront and not gable_front and rng.random() < 0.55:
                _add_shed_awning(
                    mb,
                    fx,
                    fy,
                    z_wall_top=z_street + 3.16,
                    length_m=frontage_m - 0.16,
                    proj_m=0.56,
                    drop_m=0.18,
                    facing_bearing=face_bearing,
                )
            # Upper-floor dark wooden lattice windows (木格花窗)
            n_win_u = 2 if frontage_m >= 5.0 else 1
            if gable_front:
                n_win_u = 2 if frontage_m >= 4.6 else 1
            win_h = min(1.38, max(0.95, eave_height_m - 3.85))
            for i in range(n_win_u):
                u_off = 0.0 if n_win_u == 1 else (-0.23 + 0.46 * i) * frontage_m
                wx = fx + fwd[0] * u_off
                wy = fy + fwd[1] * u_off
                _add_lattice_window(mb, wx, wy, z_street + 3.38, 1.26, win_h, face_bearing, cols=muntin_cols, rows=muntin_rows)

            # Small upper attic oval/square gable vent window on gable-front waterside houses
            if gable_front:
                _add_lattice_window(mb, fx, fy, z_eave + 0.35, 0.86, 0.78, face_bearing, cols=2, rows=2, sill_stone=False)

    # Subtle hanging lanterns under shopfront eave
    if has_lanterns and not gable_front:
        for lu in (-frontage_m * 0.34, frontage_m * 0.34):
            lx = fx + fwd[0] * lu + face_nx * 0.42
            ly = fy + fwd[1] * lu + face_ny * 0.42
            _add_hanging_lantern(mb, lx, ly, z_street + 2.84 if is_shopfront else z_eave - 0.18, face_bearing)


def add_sipo_bridge(
    mb: MeshBuilder,
    east_en: Vec2,
    west_en: Vec2,
    z_street: float,
    z_water: float,
    z_bed: float,
    deck_width_m: float = 3.0,
    clear_span_m: float = 4.8,
    deck_top_z_m: float = 2.82,
    parapet_height_m: float = 0.42,
    steps_per_side: int = 10,
    sign_mat: str | None = "sign_sipo_bridge",
) -> None:
    """Build authentic Sipo Bridge (思婆桥) — single-span FLAT granite-slab beam bridge
    with stepped approaches on both ends, Wukang-stone pile abutments & carved tie-beams,
    solid granite slab parapets, and open canal water passage underneath."""
    dx = west_en[0] - east_en[0]
    dy = west_en[1] - east_en[1]
    total_len = math.hypot(dx, dy)
    bearing_ew = en_to_bearing(dx, dy)  # pointing from East end -> West end (~257°)
    fwd, left = _bearing_basis(bearing_ew)  # left points roughly South (~167°, facing View A!)
    cx = 0.5 * (east_en[0] + west_en[0])
    cy = 0.5 * (east_en[1] + west_en[1])

    def pt(u: float, v: float, z: float) -> Vec3:
        return _local_to_enu(cx, cy, z, fwd, left, u, v, 0.0)

    slab_thick = 0.36
    z_soffit = deck_top_z_m - slab_thick  # ~2.46m -> 2.36m clear headroom above water!
    half_span = clear_span_m * 0.5
    half_total = total_len * 0.5
    ramp_len = max(2.2, half_total - half_span - 0.45)

    # 1. Wukang-stone pile abutments (宋代武康石排柱桥台) at +/- half_span
    abut_thick = 0.95
    for end_s in (-1.0, 1.0):
        u_abut = end_s * (half_span + abut_thick * 0.45)
        ax, ay, _ = pt(u_abut, 0.0, 0.0)
        # Wet submerged lower masonry footing
        mb.add_box(ax, ay, z_bed, abut_thick, deck_width_m + 0.36, (z_water + 0.42) - z_bed, "stone_embankment_wet", bearing_deg=bearing_ew)
        # Purple-brown Wukang stone main abutment wall & 4 vertical stone pile columns
        mb.add_box(ax, ay, z_water + 0.42, abut_thick, deck_width_m + 0.22, z_soffit - (z_water + 0.42), "wukang_stone", bearing_deg=bearing_ew)
        for col_i in range(4):
            v_col = -deck_width_m * 0.42 + deck_width_m * 0.84 * (col_i / 3.0)
            px, py, _ = pt(end_s * (half_span + 0.06), v_col, 0.0)
            mb.add_box(px, py, z_water + 0.35, 0.34, 0.32, z_soffit - (z_water + 0.35), "wukang_stone", bearing_deg=bearing_ew)
        # Historic Song-Dynasty carved Wukang-stone horizontal tie-beam (长系石) overhanging slightly
        tx, ty, _ = pt(end_s * (half_span + 0.14), 0.0, 0.0)
        mb.add_box(tx, ty, z_soffit - 0.32, 0.46, deck_width_m + 0.62, 0.32, "wukang_stone", bearing_deg=bearing_ew)

    # 2. Four parallel dressed granite beam slabs (四条并列花岗石梁桥面) spanning OPEN water!
    beam_len = clear_span_m + 1.10
    n_beams = 4
    beam_w = (deck_width_m - 0.08) / n_beams
    for b in range(n_beams):
        v_b = -deck_width_m * 0.5 + 0.04 + (b + 0.5) * beam_w
        bx, by, _ = pt(0.0, v_b, 0.0)
        mb.add_box(
            bx,
            by,
            z_soffit,
            beam_len,
            beam_w - 0.025,
            slab_thick,
            "stone_bridge",
            bearing_deg=bearing_ew,
            bottom=True,
            uv_scale_m=1.4,
        )

    # 3. East (-u) and West (+u) stepped stone approaches (东西各10级花岗石台阶 + 实心石砌桥坡)
    step_rise_total = deck_top_z_m - z_street
    for end_s in (-1.0, 1.0):
        # Approach runs from u_outer (street level) inward toward u_inner (deck edge)
        u_inner = end_s * (half_span + 0.48)
        u_outer = end_s * (half_span + 0.48 + ramp_len)
        # Solid masonry sub-base under the approach steps down to canal bed so zero gaps ever show
        u_mid = 0.5 * (u_inner + u_outer)
        mx, my, _ = pt(u_mid, 0.0, 0.0)
        mb.add_box(mx, my, z_bed, ramp_len + 0.10, deck_width_m + 0.14, z_street - z_bed, "stone_embankment", bearing_deg=bearing_ew)

        # Individual solid granite steps ascending from outer street edge up to deck_top_z_m
        step_len = ramp_len / steps_per_side
        step_h = step_rise_total / steps_per_side
        for i in range(steps_per_side):
            frac_mid = (i + 0.5) / steps_per_side
            # i=0 is lowest step at u_outer; i=steps-1 is highest step meeting deck at u_inner
            u_step = u_outer + (u_inner - u_outer) * frac_mid
            sx, sy, _ = pt(u_step, 0.0, 0.0)
            mb.add_box(
                sx,
                sy,
                z_street - 0.05,
                step_len + 0.03,
                deck_width_m - 0.04,
                (i + 1) * step_h + 0.05,
                "stone_step",
                bearing_deg=bearing_ew,
                uv_scale_m=1.2,
            )

    # 4. Solid dressed granite slab parapets (高约42cm实心花岗岩长条石栏) + sloped stair cheeks
    parapet_t = 0.20
    for side in (-1.0, 1.0):
        v_p = side * (deck_width_m * 0.5 - parapet_t * 0.5 + 0.02)
        # Flat horizontal parapet slabs over the main span
        px, py, _ = pt(0.0, v_p, 0.0)
        mb.add_box(
            px,
            py,
            deck_top_z_m - 0.02,
            clear_span_m + 1.04,
            parapet_t,
            parapet_height_m + 0.02,
            "stone_bridge",
            bearing_deg=bearing_ew,
            uv_scale_m=1.4,
        )
        # Sloped solid stone parapet cheeks descending both stair approaches cleanly via loft
        for end_s in (-1.0, 1.0):
            u_in = end_s * (half_span + 0.50)
            u_out = end_s * (half_span + 0.48 + ramp_len)
            z_in_bot = deck_top_z_m - 0.38
            z_out_bot = z_street - 0.05
            ht = parapet_t * 0.52
            r_in = [
                pt(u_in, v_p - ht, z_in_bot),
                pt(u_in, v_p + ht, z_in_bot),
                pt(u_in, v_p + ht, deck_top_z_m + parapet_height_m),
                pt(u_in, v_p - ht, deck_top_z_m + parapet_height_m),
            ]
            r_out = [
                pt(u_out, v_p - ht, z_out_bot),
                pt(u_out, v_p + ht, z_out_bot),
                pt(u_out, v_p + ht, z_street + parapet_height_m + 0.05),
                pt(u_out, v_p - ht, z_street + parapet_height_m + 0.05),
            ]
            # Ensure outward normals regardless of end_s direction
            rings = [r_out, r_in] if end_s < 0 else [r_in, r_out]
            mb.add_loft(rings, "stone_bridge", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=1.4)

            # Sturdy terminal bridgehead stone pillar/bollard (桥头石柱)
            bx, by, _ = pt(u_out + end_s * 0.14, v_p, 0.0)
            mb.add_box(
                bx,
                by,
                z_street - 0.05,
                0.34,
                0.32,
                parapet_height_m + 0.28,
                "stone_bridge",
                bearing_deg=bearing_ew,
            )

    # 5. Carved bridge name stone tablet ("思婆桥") on South face (left side) facing View A & View C
    if sign_mat:
        # Left of bearing_ew (~257°) is ~167° (SSE, directly facing View A & View C!)
        south_bearing = (bearing_ew - 90.0) % 360.0
        sx, sy, _ = pt(0.0, deck_width_m * 0.5 + 0.08, 0.0)
        mb.add_textured_panel(
            sx,
            sy,
            deck_top_z_m + 0.14,
            width=1.18,
            height=0.46,
            facing_bearing_deg=south_bearing,
            front_material=sign_mat,
            back_material="stone_bridge",
            thickness=0.06,
        )


def add_stone_water_steps(
    mb: MeshBuilder,
    center_en: Vec2,
    along_bank_bearing_deg: float,
    into_water_bearing_deg: float,
    z_street: float,
    z_water: float,
    run_along_bank_m: float = 2.6,
    proj_into_water_m: float = 0.62,
    steps: int = 8,
) -> None:
    """Add authentic Suzhou stone water-steps (沿驳岸顺水石埠) tucked parallel against the
    stone embankment (<=0.62m projection, open stepped profile with NO chunky bunker side walls)."""
    fwd_bank, _ = _bearing_basis(along_bank_bearing_deg)
    fwd_water, _ = _bearing_basis(into_water_bearing_deg)
    step_l = run_along_bank_m / steps
    z_bot_step = z_water - 0.14  # Bottom step dips cleanly beneath waterline!
    total_drop = z_street - z_bot_step
    step_h = total_drop / steps

    # Small recessed top landing flush with quay edge
    for i in range(steps):
        # Descend smoothly along `along_bank_bearing_deg` from -run/2 to +run/2
        u_along = -run_along_bank_m * 0.5 + (i + 0.5) * step_l
        # Tuck snugly against embankment face (center of 0.62m tread is 0.31m from quay wall)
        u_water = proj_into_water_m * 0.5
        z_top = z_street - 0.04 - i * step_h
        mat = "stone_embankment_wet" if z_top <= z_water + 0.42 else "stone_step"
        px = center_en[0] + fwd_bank[0] * u_along + fwd_water[0] * u_water
        py = center_en[1] + fwd_bank[1] * u_along + fwd_water[1] * u_water
        mb.add_box(
            px,
            py,
            z_water - 0.38,
            step_l + 0.03,
            proj_into_water_m,
            max(0.18, z_top - (z_water - 0.38)),
            mat,
            bearing_deg=along_bank_bearing_deg,
            uv_scale_m=1.1,
        )
    # Compact wet granite bottom washing platform (洗衣石板) joined cleanly to bottom step at waterline
    u_end = run_along_bank_m * 0.5 + 0.30
    px = center_en[0] + fwd_bank[0] * u_end + fwd_water[0] * (proj_into_water_m * 0.5 + 0.04)
    py = center_en[1] + fwd_bank[1] * u_end + fwd_water[1] * (proj_into_water_m * 0.5 + 0.04)
    mb.add_box(
        px,
        py,
        z_water - 0.38,
        0.74,
        proj_into_water_m + 0.08,
        (z_water + 0.14) - (z_water - 0.38),
        "stone_embankment_wet",
        bearing_deg=along_bank_bearing_deg,
        uv_scale_m=1.1,
    )


def add_yuan_bridge(
    mb: MeshBuilder,
    east_en: Vec2,
    west_en: Vec2,
    z_deck: float,
    z_water: float,
    z_bed: float,
    width_m: float = 16.5,
    sign_mat: str = "sign_yuan_bridge",
) -> None:
    """Build Yuan Bridge (苑桥) carrying Ganjiang East Rd westbound across Pingjiang River."""
    dx = west_en[0] - east_en[0]
    dy = west_en[1] - east_en[1]
    span_len = math.hypot(dx, dy)
    bearing = en_to_bearing(dx, dy)  # ~248° WSW
    fwd, left = _bearing_basis(bearing)
    cx = 0.5 * (east_en[0] + west_en[0])
    cy = 0.5 * (east_en[1] + west_en[1])

    # Clear canal opening underneath (7.2m wide) flanked by stone abutments
    clear_span = 7.4
    abut_len = max(2.2, (span_len - clear_span) * 0.5)
    z_soffit = z_deck - 0.52

    for end_s in (-1.0, 1.0):
        u_a = end_s * (clear_span * 0.5 + abut_len * 0.5)
        ax = cx + fwd[0] * u_a
        ay = cy + fwd[1] * u_a
        mb.add_box(ax, ay, z_bed, abut_len, width_m + 0.4, (z_water + 0.42) - z_bed, "stone_embankment_wet", bearing_deg=bearing)
        mb.add_box(ax, ay, z_water + 0.42, abut_len, width_m + 0.2, z_soffit - (z_water + 0.42), "stone_embankment", bearing_deg=bearing)

    # Bridge structural deck slab + asphalt roadway + side pedestrian walkways
    mb.add_box(cx, cy, z_soffit, span_len + 0.4, width_m, z_deck - z_soffit, "stone_bridge", bearing_deg=bearing, bottom=True)
    mb.add_box(cx, cy, z_deck, span_len + 0.5, width_m - 4.2, 0.06, "asphalt_road", bearing_deg=bearing)
    # Raised stone-paved pedestrian bridge decks on north & south flanks
    for side in (-1.0, 1.0):
        sx = cx + left[0] * (side * (width_m * 0.5 - 1.1))
        sy = cy + left[1] * (side * (width_m * 0.5 - 1.1))
        mb.add_box(sx, sy, z_deck, span_len + 0.5, 2.2, 0.20, "sidewalk_paver", bearing_deg=bearing)

        # Traditional Suzhou carved granite bridge balustrade (栏板 + 望柱)
        v_rail = side * (width_m * 0.5 - 0.22)
        rx = cx + left[0] * v_rail
        ry = cy + left[1] * v_rail
        # Base curb + solid carved stone panels + top handrail
        mb.add_box(rx, ry, z_deck + 0.20, span_len + 0.4, 0.34, 0.18, "balustrade_stone", bearing_deg=bearing)
        mb.add_box(rx, ry, z_deck + 0.38, span_len, 0.16, 0.68, "balustrade_stone", bearing_deg=bearing)
        mb.add_box(rx, ry, z_deck + 1.06, span_len + 0.5, 0.32, 0.14, "stone_bridge", bearing_deg=bearing)
        # Rhythmic carved stone balustrade posts (望柱) with prominent Suzhou bridgehead piers
        n_posts = 7
        for i in range(n_posts):
            u_p = -span_len * 0.5 + span_len * (i / (n_posts - 1))
            px = cx + fwd[0] * u_p + left[0] * v_rail
            py = cy + fwd[1] * u_p + left[1] * v_rail
            is_end = i in (0, n_posts - 1)
            pw = 0.62 if is_end else 0.34
            ph = 1.85 if is_end else 1.28
            mb.add_box(px, py, z_deck + 0.18, pw, pw, ph, "balustrade_stone", bearing_deg=bearing)
            mb.add_box(px, py, z_deck + 0.18 + ph, pw + 0.12, pw + 0.12, 0.14, "stone_bridge", bearing_deg=bearing)
            if is_end:
                mb._add_ellipsoid(px, py, z_deck + 0.18 + ph + 0.28, 0.22, 0.22, 0.22, "balustrade_stone", lat_segs=4, lon_segs=8)

    # Bridge nameplate ("苑桥") on East-facing bridgehead pillar facing approaching View B traffic!
    east_facing = (bearing + 180.0) % 360.0
    # South-east & North-east bridgehead piers
    px = cx - fwd[0] * (span_len * 0.5 + 0.28) - left[0] * (width_m * 0.5 - 0.22)
    py = cy - fwd[1] * (span_len * 0.5 + 0.28) - left[1] * (width_m * 0.5 - 0.22)
    mb.add_textured_panel(
        px,
        py,
        z_deck + 1.15,
        width=1.25,
        height=0.52,
        facing_bearing_deg=east_facing,
        front_material=sign_mat,
        back_material="stone_bridge",
        thickness=0.06,
    )


def add_zhenda_bridge(
    mb: MeshBuilder,
    north_en: Vec2,
    south_en: Vec2,
    z_road: float,
    z_deck: float,
    z_water: float,
    z_bed: float,
    width_m: float = 5.6,
) -> None:
    """Build Zhenda Bridge (真大桥) spanning Ganjiang River south of Pingjiang Rd entrance."""
    dx = south_en[0] - north_en[0]
    dy = south_en[1] - north_en[1]
    span_len = math.hypot(dx, dy)
    bearing = en_to_bearing(dx, dy)
    fwd, left = _bearing_basis(bearing)
    cx = 0.5 * (north_en[0] + south_en[0])
    cy = 0.5 * (north_en[1] + south_en[1])

    clear_span = 9.4
    abut_len = max(2.2, (span_len - clear_span) * 0.5)
    z_soffit = z_deck - 0.42

    for end_s in (-1.0, 1.0):
        u_a = end_s * (clear_span * 0.5 + abut_len * 0.5)
        ax = cx + fwd[0] * u_a
        ay = cy + fwd[1] * u_a
        mb.add_box(ax, ay, z_bed, abut_len, width_m + 0.3, z_soffit - z_bed, "stone_embankment", bearing_deg=bearing)

    # Slightly raised pedestrian stone bridge deck with approach ramps
    mb.add_box(cx, cy, z_soffit, span_len, width_m, z_deck - z_soffit, "stone_bridge", bearing_deg=bearing, bottom=True)
    for side in (-1.0, 1.0):
        v_r = side * (width_m * 0.5 - 0.18)
        rx = cx + left[0] * v_r
        ry = cy + left[1] * v_r
        mb.add_box(rx, ry, z_deck, span_len, 0.24, 0.92, "balustrade_stone", bearing_deg=bearing)
        mb.add_box(rx, ry, z_deck + 0.92, span_len + 0.2, 0.32, 0.12, "stone_bridge", bearing_deg=bearing)
        for i in range(6):
            u_p = -span_len * 0.5 + span_len * (i / 5.0)
            px = cx + fwd[0] * u_p + left[0] * v_r
            py = cy + fwd[1] * u_p + left[1] * v_r
            mb.add_box(px, py, z_deck, 0.34, 0.34, 1.15, "balustrade_stone", bearing_deg=bearing)


def add_pingjiang_entrance_landmarks(
    mb: MeshBuilder,
    arch_center: Vec2,
    arch_bearing: float,
    pavilion_center: Vec2,
    pavilion_bearing: float,
    z_ground: float,
) -> None:
    """Build the Pingjiang Road South Entrance gateway (平江历史街区牌坊) and
    the Pingjiang Map Stele Pavilion (《平江图》碑亭) at Ganjiang East Rd."""
    # --- 1. Pingjiang Historic District South Entrance Gateway ---
    fwd, left = _bearing_basis(arch_bearing)  # fwd points north into Pingjiang Rd (~339°)
    south_face = (arch_bearing + 180.0) % 360.0
    span_w = 5.4
    col_h = 4.9

    for side in (-1.0, 1.0):
        px = arch_center[0] + left[0] * (side * span_w * 0.5)
        py = arch_center[1] + left[1] * (side * span_w * 0.5)
        # Carved granite drum plinth (柱础)
        mb.add_box(px, py, z_ground, 0.95, 0.95, 0.95, "balustrade_stone", bearing_deg=arch_bearing)
        # Main dark-timber / grey-brick pier
        mb.add_box(px, py, z_ground + 0.95, 0.62, 0.62, col_h - 0.95, "dark_wood", bearing_deg=arch_bearing)
        # Short flanking Suzhou white-plaster wing screen walls (照壁耳墙)
        wx = arch_center[0] + left[0] * (side * (span_w * 0.5 + 1.35))
        wy = arch_center[1] + left[1] * (side * (span_w * 0.5 + 1.35))
        mb.add_box(wx, wy, z_ground, 0.42, 2.2, 0.55, "stone_embankment", bearing_deg=arch_bearing)
        mb.add_box(wx, wy, z_ground + 0.55, 0.36, 2.1, 2.45, "white_plaster", bearing_deg=arch_bearing)
        mb.add_box(wx, wy, z_ground + 3.00, 0.62, 2.35, 0.16, "clay_tile_dark", bearing_deg=arch_bearing)

    # Cross lintel beams spanning Pingjiang Road entrance
    mb.add_box(arch_center[0], arch_center[1], z_ground + col_h - 0.95, 0.58, span_w + 0.8, 0.38, "dark_wood", bearing_deg=arch_bearing)
    mb.add_box(arch_center[0], arch_center[1], z_ground + col_h - 0.18, 0.68, span_w + 1.2, 0.34, "dark_wood", bearing_deg=arch_bearing)
    # Pitched dark-tile archway roof (牌坊屋顶) — ridge runs perpendicular to Pingjiang Rd!
    ridge_bearing = (arch_bearing + 90.0) % 360.0
    mb.add_pitched_roof(
        arch_center[0],
        arch_center[1],
        z_ground + col_h + 0.12,
        length=span_w + 1.5,
        width=1.45,
        ridge_height=1.15,
        bearing_deg=ridge_bearing,
        eave_overhang=0.45,
        gable_overhang=0.55,
        roof_thickness=0.16,
        roof_material="clay_tile_dark",
        gable_material="dark_wood",
        soffit_material="dark_wood",
        ridge_cap=True,
    )
    # Crisp gold-on-dark-wood signboard ("平江历史街区") facing Ganjiang East Rd & View B!
    sx = arch_center[0] - fwd[0] * 0.36
    sy = arch_center[1] - fwd[1] * 0.36
    mb.add_textured_panel(
        sx,
        sy,
        z_ground + col_h - 0.36,
        width=3.6,
        height=0.96,
        facing_bearing_deg=south_face,
        front_material="sign_pingjiang_arch",
        back_material="dark_wood",
        thickness=0.10,
    )
    # Also add an East-angled street plaque facing View B directly
    mb.add_textured_panel(
        arch_center[0] - left[0] * (span_w * 0.5 + 1.2),
        arch_center[1] - left[1] * (span_w * 0.5 + 1.2),
        z_ground + 2.25,
        width=1.55,
        height=0.60,
        facing_bearing_deg=72.0,
        front_material="sign_pingjiang_rd",
        back_material="metal_dark",
        thickness=0.06,
    )

    # --- 2. Song-Dynasty Pingjiang Map Stele Pavilion (《平江图》碑亭) ---
    pfwd, pleft = _bearing_basis(pavilion_bearing)
    px, py = pavilion_center
    # Raised two-step granite plinth
    mb.add_box(px, py, z_ground, 4.8, 4.8, 0.24, "stone_step", bearing_deg=pavilion_bearing)
    mb.add_box(px, py, z_ground + 0.24, 4.2, 4.2, 0.22, "balustrade_stone", bearing_deg=pavilion_bearing)
    z_pav = z_ground + 0.46
    # Four traditional dark timber corner columns
    for cu in (-1.55, 1.55):
        for cv in (-1.55, 1.55):
            cx_c = px + pfwd[0] * cu + pleft[0] * cv
            cy_c = py + pfwd[1] * cu + pleft[1] * cv
            mb.add_cylinder(cx_c, cy_c, z_pav, 0.19, 0.19, 0.26, "balustrade_stone", segments=10)
            mb.add_cylinder(cx_c, cy_c, z_pav + 0.26, 0.14, 0.13, 3.05, "dark_wood", segments=10)
    # Perimeter eave tie-beams
    mb.add_box(px, py, z_pav + 3.15, 3.55, 3.55, 0.28, "dark_wood", bearing_deg=pavilion_bearing)
    # Pyramidal dark clay-tile pavilion roof (攒尖亭顶) via 3-tier loft!
    tier_specs = [
        (2.75, z_pav + 3.32),
        (1.65, z_pav + 4.28),
        (0.42, z_pav + 5.25),
        (0.08, z_pav + 5.75),
    ]
    rings: list[list[Vec3]] = []
    for half_w, z_t in tier_specs:
        ring = [
            _local_to_enu(px, py, z_t, pfwd, pleft, -half_w, -half_w, 0.0),
            _local_to_enu(px, py, z_t, pfwd, pleft, +half_w, -half_w, 0.0),
            _local_to_enu(px, py, z_t, pfwd, pleft, +half_w, +half_w, 0.0),
            _local_to_enu(px, py, z_t, pfwd, pleft, -half_w, +half_w, 0.0),
        ]
        rings.append(ring)
    mb.add_loft(rings, "clay_tile_dark", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=1.4)
    # Finial (宝顶)
    mb.add_cylinder(px, py, z_pav + 5.72, 0.14, 0.03, 0.45, "stone_bridge", segments=8)

    # Central engraved Pingjiang Map Stone Stele (平江图石碑)
    mb.add_box(px, py, z_pav, 0.72, 1.55, 0.48, "balustrade_stone", bearing_deg=pavilion_bearing)
    mb.add_textured_panel(
        px,
        py,
        z_pav + 1.52,
        width=1.22,
        height=2.05,
        facing_bearing_deg=(pavilion_bearing + 90.0) % 360.0,
        front_material="gusu_stele_stone",
        back_material="gusu_stele_stone",
        thickness=0.26,
    )


def add_weeping_willow(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_base: float,
    lean_bearing_deg: float,
    height_m: float = 6.2,
    canopy_radius_m: float = 2.4,
    seed: int = 0,
) -> None:
    """Build an authentic Suzhou riverside weeping willow (垂柳) leaning gently over the canal
    with cascading slender hanging foliage drapes."""
    rng = random.Random(seed)
    fwd, left = _bearing_basis(lean_bearing_deg)

    # Slightly leaning sturdy gnarled trunk grounded in a stone planter curb
    trunk_h = height_m * 0.50
    n_seg = 4
    r_bot = 0.24
    mb.add_cylinder(cx, cy, z_base - 0.05, 0.48, 0.44, 0.34, "stone_embankment", segments=8)
    px, py, pz = cx, cy, z_base + 0.20
    for s in range(n_seg):
        frac = (s + 1) / n_seg
        nx = cx + fwd[0] * (1.15 * (frac ** 1.35)) + left[0] * rng.uniform(-0.08, 0.08)
        ny = cy + fwd[1] * (1.15 * (frac ** 1.35)) + left[1] * rng.uniform(-0.08, 0.08)
        nz = z_base + trunk_h * frac
        r0 = r_bot * (1.0 - 0.13 * s)
        r1 = r_bot * (1.0 - 0.13 * (s + 1))
        ring0: list[Vec3] = []
        ring1: list[Vec3] = []
        for k in range(8):
            ang = 2.0 * math.pi * k / 8.0
            ca, sa = math.cos(ang), math.sin(ang)
            ring0.append((px + r0 * ca, py + r0 * sa, pz))
            ring1.append((nx + r1 * ca, ny + r1 * sa, nz))
        mb.add_loft([ring0, ring1], "tree_bark", closed_v=True, cap_start=(s == 0), cap_end=(s == n_seg - 1))
        px, py, pz = nx, ny, nz

    # Graceful airy upper willow crown built from 9 overlapping smooth organic canopy puffs (7x14)
    crown_z = z_base + height_m * 0.68
    lobes = [
        (0.00,  0.00, 0.44, canopy_radius_m * 0.68, height_m * 0.17, "foliage_willow"),
        (0.46,  0.20, 0.18, canopy_radius_m * 0.52, height_m * 0.15, "foliage_willow"),
        (-0.34, 0.34, 0.24, canopy_radius_m * 0.48, height_m * 0.15, "foliage_green"),
        (0.18, -0.44, 0.20, canopy_radius_m * 0.50, height_m * 0.15, "foliage_willow"),
        (-0.22,-0.24, 0.58, canopy_radius_m * 0.46, height_m * 0.14, "foliage_willow"),
        (0.32, -0.18, 0.52, canopy_radius_m * 0.42, height_m * 0.14, "foliage_green"),
        (-0.44, 0.02, 0.12, canopy_radius_m * 0.44, height_m * 0.14, "foliage_willow"),
        (0.58, -0.12, 0.04, canopy_radius_m * 0.42, height_m * 0.14, "foliage_willow"),
        (0.04,  0.48, 0.12, canopy_radius_m * 0.42, height_m * 0.13, "foliage_green"),
    ]
    for lu, lv, lz, rx, rz, fmat in lobes:
        lx = px + fwd[0] * (lu * canopy_radius_m) + left[0] * (lv * canopy_radius_m)
        ly = py + fwd[1] * (lu * canopy_radius_m) + left[1] * (lv * canopy_radius_m)
        mb._add_ellipsoid(lx, ly, crown_z + lz, rx, rx, rz, fmat, lat_segs=7, lon_segs=14, jitter=0.05, rng=rng)

    # Delicate cascading weeping willow fronds (slender tapering wisps)
    n_drapes = 20
    for d in range(n_drapes):
        ang = (2.0 * math.pi * d / n_drapes) + rng.uniform(-0.16, 0.16)
        rad = canopy_radius_m * rng.uniform(0.42, 0.88)
        dx = px + math.cos(ang) * rad + fwd[0] * 0.32
        dy = py + math.sin(ang) * rad + fwd[1] * 0.32
        drape_len = rng.uniform(1.4, 2.5)
        top_z = crown_z + rng.uniform(-0.10, 0.28)
        bot_z = max(z_base - 0.50, top_z - drape_len)
        mat = "foliage_willow" if d % 3 != 0 else "foliage_green"
        mb.add_cylinder(
            dx,
            dy,
            bot_z,
            radius_bottom=rng.uniform(0.020, 0.038),
            radius_top=rng.uniform(0.058, 0.095),
            height=max(0.5, top_z - bot_z),
            material=mat,
            segments=6,
            cap_top=True,
            cap_bottom=True,
        )


def add_camphor_tree(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_base: float,
    height_m: float = 7.8,
    canopy_radius_m: float = 2.6,
    primary_foliage: str = "foliage_green",
    seed: int = 0,
) -> None:
    """Build a lush, smoothly rounded Suzhou evergreen camphor street tree (香樟) with
    forked bark branches and 10 overlapping high-segment organic foliage clusters."""
    rng = random.Random(seed)
    trunk_h = height_m * 0.42
    trunk_r = max(0.15, min(0.26, height_m * 0.026))
    mb.add_cylinder(cx, cy, z_base, trunk_r * 1.25, trunk_r * 0.78, trunk_h, "tree_bark", segments=10)
    # 3 forked primary limbs
    for b in range(3):
        ang = (2.0 * math.pi * b / 3.0) + rng.uniform(-0.25, 0.25)
        bx = cx + math.cos(ang) * canopy_radius_m * 0.24
        by = cy + math.sin(ang) * canopy_radius_m * 0.24
        mb.add_cylinder(bx, by, z_base + trunk_h * 0.76, trunk_r * 0.48, trunk_r * 0.24, height_m * 0.22, "tree_bark", segments=7)

    crown_z = z_base + trunk_h * 0.90
    ch = height_m - trunk_h * 0.80
    alt_fol = "foliage_dark" if primary_foliage == "foliage_green" else "foliage_green"
    clusters = [
        ( 0.00,  0.00, 0.52, 0.72, 0.42, primary_foliage),
        ( 0.42,  0.18, 0.36, 0.56, 0.34, primary_foliage),
        (-0.40,  0.22, 0.38, 0.54, 0.33, alt_fol),
        ( 0.14, -0.44, 0.34, 0.56, 0.34, primary_foliage),
        (-0.24, -0.36, 0.40, 0.52, 0.32, alt_fol),
        ( 0.26,  0.42, 0.42, 0.50, 0.32, primary_foliage),
        (-0.16,  0.12, 0.74, 0.50, 0.30, primary_foliage),
        ( 0.22, -0.14, 0.70, 0.46, 0.28, alt_fol),
        (-0.48, -0.06, 0.28, 0.44, 0.28, primary_foliage),
        ( 0.44, -0.22, 0.28, 0.44, 0.28, alt_fol),
    ]
    for ox, oy, oz, r_fac, h_fac, mat in clusters:
        jx = cx + ox * canopy_radius_m + rng.uniform(-0.14, 0.14)
        jy = cy + oy * canopy_radius_m + rng.uniform(-0.14, 0.14)
        jz = crown_z + oz * ch
        mb._add_ellipsoid(
            jx,
            jy,
            jz,
            canopy_radius_m * r_fac,
            canopy_radius_m * r_fac,
            ch * h_fac,
            mat,
            lat_segs=7,
            lon_segs=14,
            jitter=0.05,
            rng=rng,
        )


def add_wupeng_boat(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    z_water: float,
    bearing_deg: float,
    length_m: float = 5.4,
    beam_m: float = 1.45,
) -> None:
    """Add a traditional Suzhou black-canopy wooden canal boat (乌篷船 / 摇橹船) moored on the canal."""
    fwd, left = _bearing_basis(bearing_deg)
    hl = length_m * 0.5
    hb = beam_m * 0.5

    def pt(u: float, v: float, w: float) -> Vec3:
        return _local_to_enu(cx, cy, z_water, fwd, left, u, v, w)

    # Tapered wooden hull loft (bow -> mid -> stern)
    stations = [
        (-hl, 0.12, 0.36, 0.14),
        (-hl * 0.55, hb * 0.86, 0.30, -0.06),
        (0.0, hb, 0.28, -0.08),
        (+hl * 0.55, hb * 0.86, 0.30, -0.06),
        (+hl, 0.12, 0.38, 0.16),
    ]
    hull_rings: list[list[Vec3]] = []
    for u, hw, z_gun, z_keel in stations:
        ring = [
            pt(u, -hw * 0.65, z_keel),
            pt(u, +hw * 0.65, z_keel),
            pt(u, +hw, z_gun),
            pt(u, -hw, z_gun),
        ]
        hull_rings.append(ring)
    mb.add_loft(hull_rings, "boat_hull_wood", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=1.5)

    # Arched black woven-bamboo canopy (乌篷) over central cabin
    c_rings: list[list[Vec3]] = []
    for u in (-hl * 0.36, 0.0, +hl * 0.36):
        arc: list[Vec3] = []
        for k in range(17):
            ang = math.pi * k / 16.0  # 0 (right) -> pi (left)
            v = -hb * 0.94 * math.cos(ang)
            w = 0.28 + 0.72 * math.sin(ang)
            arc.append(pt(u, v, w))
        c_rings.append(arc)
    # Along this arc the tangent points to port at the peak. Reverse winding for the outside.
    mb.add_loft(c_rings, "boat_canopy_bamboo", closed_v=False, flip=True, uv_scale_m=1.2)
    for rib in range(5):
        along = hl * (rib - 2) * 0.18
        rings = []
        for du in [-0.024, 0.024]:
            rings.append([pt(along + du, -hb * .963 * math.cos(k * math.pi / 16),
                             .28 + .736 * math.sin(k * math.pi / 16)) for k in range(17)])
        mb.add_loft(rings, "warm_wood", closed_v=False, flip=True)
    for side in [-1, 1]:
        for (u0, w0, z0, _), (u1, w1, z1, _) in zip(stations, stations[1:]):
            mid = pt((u0 + u1) / 2, side * (w0 + w1) / 2, (z0 + z1) / 2)
            yaw = bearing_deg - math.degrees(math.atan2(side * (w1 - w0), u1 - u0))
            mb.add_box(*mid, math.hypot(u1-u0,w1-w0), .054, .045, "warm_wood", bearing_deg=yaw)
    # Two dark-wood arch ribs framing the bamboo canopy ends
    for u in (-hl * 0.36, +hl * 0.36):
        mb.add_box(cx + fwd[0] * u, cy + fwd[1] * u, z_water + 0.28, 0.08, beam_m * 0.96, 0.10, "warm_wood", bearing_deg=bearing_deg)
