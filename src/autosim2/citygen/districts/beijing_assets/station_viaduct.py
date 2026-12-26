"""Photo-accurate procedural geometry for Yizhuang Line elevated viaduct & Rongjingdongjie Station (荣京东街站).

Grounded directly against Wikimedia Commons & Mapillary reference photos in `refs/BJ/`:
- `bj_92237740.jpg`, `bj_92237742.jpg`: Full-height terracotta-red vertical-louver monolith reaching down to a
  5-step granite plinth, sculpted lower-mid outward-canted louver fold, rhythmic recessed grey-framed windows,
  square open viaduct portals topped by 3D royal-blue channel letters `荣京东街`, cream 3-groove precast viaduct parapets.
- `bj_125656430.jpg`, `bj_125656556.jpg`: Ground-level under-viaduct recessed entrances (Exit A1 at NW end, Exit B1 at SE end)
  directly beneath the chamfered concrete box-girder soffit, with 8-panel grey-green frosted glass transom, dark metal
  portal frame, deep warm-lit interior foyer, hanging dark-blue `(D) 荣京东街站` lightbox sign, translucent PVC wind-curtain
  strips, interior column & faregates, plus freestanding `A1` vertical totem & safety/map notice boards on the landing.
- `beijing.md` §3 BJ-02 #1 Hybrid Louver LOD: True 3D vertical louver blades (`station_louver_red`) on the near NW portal
  facade & NW-SW corner bastion (`ST(u) <= -48.5m`, sized above Nyquist pixel spacing over warm terracotta backing),
  transitioning cleanly to sculpted 3D faceted/canted surfaces mapped with mip-filtered `station_louver_red_far` + 3D
  recessed window bays & architectural bay ribs along the grazing oblique mid/SE flanks (eliminating spatial Moiré rings).
- Per `docs/parallel/beijing.md` §2, train cars and full platform interiors are excluded in this round.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from autosim2.citygen.mesh_builder import MeshBuilder, Vec3
from autosim2.citygen.schema import CustomMeshSpec
from autosim2.citygen.texture_gen import load_cjk_font


def _pt_local(
    cx: float,
    cy: float,
    fwd: tuple[float, float],
    right: tuple[float, float],
    u: float,
    r: float,
    z: float,
) -> Vec3:
    """Convert local (along_axis u, right_of_axis r, up z) to ENU Vec3."""
    return (cx + u * fwd[0] + r * right[0], cy + u * fwd[1] + r * right[1], z)


def _add_local_box(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    bearing: float,
    fwd: tuple[float, float],
    right: tuple[float, float],
    u_center: float,
    r_center: float,
    z0: float,
    len_u: float,
    wid_r: float,
    height: float,
    material: str,
    **kwargs: Any,
) -> None:
    """Place an axis-aligned local box centered at `(u_center, r_center)` with base `z0`."""
    e = cx + u_center * fwd[0] + r_center * right[0]
    n = cy + u_center * fwd[1] + r_center * right[1]
    mb.add_box(e, n, z0, len_u, wid_r, height, material, bearing_deg=bearing, **kwargs)


def _add_3d_channel_text(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    cz: float,
    facing_bearing_deg: float,
    text: str = "荣京东街",
    total_width: float = 7.00,
    total_height: float = 1.54,
    depth: float = 0.24,
    letter_material: str = "sign_channel_blue",
    side_return_material: str = "metal_silver_clad",
    rail_material: str = "portal_metal_dark",
) -> None:
    """Rasterize Chinese characters into merged 2D stroke rectangles and extrude as genuine 3D channel letters
    with dark backing rails & per-character shadow halo plates so `荣京东街` reads crisply in both gray and daylight."""
    fwd = bearing_unit_en(facing_bearing_deg)
    v_right = (-fwd[1], fwd[0])
    rail_brg = (facing_bearing_deg - 90.0) % 360.0

    # Two thin dark horizontal mounting rails ONLY (no solid black backing board — red vertical louvers show through
    # directly behind and between the 3D royal-blue characters `荣 京 东 街`, matching `bj_92237740.jpg`!)
    for rz_off in (-total_height * 0.27, +total_height * 0.27):
        re = cx + fwd[0] * 0.04
        rn = cy + fwd[1] * 0.04
        mb.add_box(re, rn, cz + rz_off - 0.028, total_width * 0.94, 0.06, 0.055, rail_material, bearing_deg=rail_brg)

    grid_w, grid_h = 144, 34
    img = Image.new("L", (grid_w, grid_h), 0)
    draw = ImageDraw.Draw(img)
    spaced = " ".join(list(text))
    font = load_cjk_font(26, style="sans_bold")
    bb = draw.textbbox((0, 0), spaced, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text(((grid_w - tw) // 2 - bb[0], (grid_h - th) // 2 - bb[1]), spaced, fill=255, font=font)
    mask = np.array(img) > 115

    visited = np.zeros_like(mask, dtype=bool)
    px_w = total_width / grid_w
    px_h = total_height / grid_h

    for r0 in range(grid_h):
        for c0 in range(grid_w):
            if not mask[r0, c0] or visited[r0, c0]:
                continue
            c1 = c0 + 1
            while c1 < grid_w and mask[r0, c1] and not visited[r0, c1]:
                c1 += 1
            r1 = r0 + 1
            while r1 < grid_h and np.all(mask[r1, c0:c1]) and not np.any(visited[r1, c0:c1]):
                r1 += 1
            visited[r0:r1, c0:c1] = True

            u_mid = ((c0 + c1) * 0.5 / grid_w - 0.5) * total_width
            z_bot = cz + (0.5 - r1 / grid_h) * total_height
            box_w = (c1 - c0) * px_w * 1.03
            box_h = (r1 - r0) * px_h * 1.03
            be = cx + v_right[0] * u_mid + fwd[0] * (0.085 + depth * 0.5)
            bn = cy + v_right[1] * u_mid + fwd[1] * (0.085 + depth * 0.5)
            # Note: with bearing=rail_brg (along v_right), +left of rail_brg is +fwd (outward front face!)
            # Wait: let's verify add_box face assignment for bearing_deg = rail_brg = facing - 90°!
            # fwd(facing - 90°) = -right(facing) = v_right!
            # left(facing - 90°) = (-cos(facing-90), sin(facing-90)) = (-sin(facing), -cos(facing)) = -fwd(facing)!
            # So in add_box, `side_material` applies to both +left (-fwd) and -left (+fwd = front face!).
            # Therefore `material=letter_material` with `top_material=side_return_material`, `front_material=side_return_material`,
            # `back_material=side_return_material` puts `sign_channel_blue` on the outward face AND crisp silver-white metallic
            # trim on the top/left/right 3D return edges!
            mb.add_box(
                be,
                bn,
                z_bot,
                box_w,
                depth,
                box_h,
                letter_material,
                bearing_deg=rail_brg,
                top_material=side_return_material,
                front_material=side_return_material,
                back_material=side_return_material,
                bottom=True,
            )


def _add_chamfered_girder_and_parapets(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    bearing: float,
    fwd: tuple[float, float],
    right: tuple[float, float],
    u0: float,
    u1: float,
    z_bot: float,
    deck_w: float,
) -> None:
    """Build photo-accurate rounded-chamfer concrete box girder (`Z=6.35..7.85m`, `bj_125656430.jpg`, `yizhuang_C_*`)
    topped by 3-groove precast cream acoustic parapets (`Z=7.71..9.33m`, `viaduct_parapet_cream`, `bj_92237740.jpg`)."""
    z_deck = z_bot + 1.50
    hw_top = deck_w * 0.49
    hw_web_top = deck_w * 0.35
    hw_bot_outer = deck_w * 0.25
    hw_bot_flat = deck_w * 0.20
    z_bevel = z_bot + 0.22
    z_haunch = z_bot + 1.08
    z_slab_bot = z_deck - 0.24

    def girder_ring(u: float) -> list[Vec3]:
        return [
            _pt_local(cx, cy, fwd, right, u, +hw_bot_flat, z_bot),
            _pt_local(cx, cy, fwd, right, u, -hw_bot_flat, z_bot),
            _pt_local(cx, cy, fwd, right, u, -hw_bot_outer, z_bevel),
            _pt_local(cx, cy, fwd, right, u, -hw_web_top, z_haunch),
            _pt_local(cx, cy, fwd, right, u, -hw_top, z_slab_bot),
            _pt_local(cx, cy, fwd, right, u, -hw_top, z_deck),
            _pt_local(cx, cy, fwd, right, u, +hw_top, z_deck),
            _pt_local(cx, cy, fwd, right, u, +hw_top, z_slab_bot),
            _pt_local(cx, cy, fwd, right, u, +hw_web_top, z_haunch),
            _pt_local(cx, cy, fwd, right, u, +hw_bot_outer, z_bevel),
        ]

    seg_len = abs(u1 - u0)
    steps = max(2, int(round(seg_len / 16.0)))
    rings = [girder_ring(u0 + (u1 - u0) * i / steps) for i in range(steps + 1)]
    mb.add_loft(rings, "concrete_medium", closed_v=True, cap_start=True, cap_end=True, uv_scale_m=4.0)

    pa = (cx + fwd[0] * u0, cy + fwd[1] * u0)
    pb = (cx + fwd[0] * u1, cy + fwd[1] * u1)
    mb.add_ribbon_strip([pa, pb], deck_w - 1.1, z_deck, z_deck + 0.12, material="concrete_dark", uv_scale_m=6.0)
    for track_off in (-2.05, +2.05):
        for rail_off in (-0.72, +0.72):
            mb.add_ribbon_strip(
                [pa, pb],
                0.11,
                z_deck + 0.12,
                z_deck + 0.26,
                material="metal_dark",
                offset_right_m=track_off + rail_off,
            )

    par_bot = z_deck - 0.14
    par_top = z_deck + 1.48
    for side in (-1.0, 1.0):
        r_inner = side * (hw_top - 0.32)
        r_outer = side * (hw_top + 0.06)
        r_rib = side * (hw_top + 0.14)

        mb.add_ribbon_strip(
            [pa, pb],
            0.38,
            par_bot,
            par_top,
            material="viaduct_parapet_cream",
            side_material="viaduct_parapet_cream",
            offset_right_m=(r_inner + r_outer) * 0.5,
            uv_scale_m=3.2,
        )
        for band_z0, band_z1 in (
            (par_bot + 0.02, par_bot + 0.34),
            (par_bot + 0.44, par_bot + 0.76),
            (par_bot + 0.86, par_bot + 1.18),
            (par_bot + 1.28, par_top + 0.05),
        ):
            mb.add_ribbon_strip(
                [pa, pb],
                0.16,
                band_z0,
                band_z1,
                material="viaduct_parapet_cream",
                side_material="viaduct_parapet_cream",
                offset_right_m=r_rib - side * 0.04,
                uv_scale_m=3.2,
            )

        u = u0 + 4.2
        idx = 0
        while u < u1 - 2.0:
            _add_local_box(
                mb,
                cx,
                cy,
                bearing,
                fwd,
                right,
                u,
                side * (hw_top + 0.05),
                par_bot,
                0.08,
                0.18,
                (par_top - par_bot) + 0.07,
                "concrete_medium",
            )
            if idx % 6 == 2 and side > 0:
                me, mn = _pt_local(cx, cy, fwd, right, u, side * (hw_top - 0.16), 0.0)[:2]
                mb.add_cylinder(me, mn, par_top, 0.065, 0.048, 3.5, "metal_silver_clad", segments=8)
                _add_local_box(mb, cx, cy, bearing, fwd, right, u, side * (hw_top - 0.36), par_top + 3.36, 0.26, 0.46, 0.11, "metal_dark")
            u += 4.2
            idx += 1


def _add_flared_viaduct_pier(
    mb: MeshBuilder,
    pe: float,
    pn: float,
    bearing: float,
    z_girder_bot: float,
    deck_w: float,
) -> None:
    """Add a sleek modern V/Y-flared monolithic concrete viaduct pier (`bj_92237741.jpg`, `bj_92237742.jpg`)."""
    fwd = bearing_unit_en(bearing)
    right = bearing_right_en(bearing)

    mb.add_box(pe, pn, -0.10, 2.35, 3.10, 0.42, "concrete_dark", bearing_deg=bearing, top_material="concrete_medium")

    def pier_ring(z: float, hl: float, hr: float, cham: float) -> list[Vec3]:
        return [
            _pt_local(pe, pn, fwd, right, -hl + cham, +hr, z),
            _pt_local(pe, pn, fwd, right, +hl - cham, +hr, z),
            _pt_local(pe, pn, fwd, right, +hl, +hr - cham, z),
            _pt_local(pe, pn, fwd, right, +hl, -hr + cham, z),
            _pt_local(pe, pn, fwd, right, +hl - cham, -hr, z),
            _pt_local(pe, pn, fwd, right, -hl + cham, -hr, z),
            _pt_local(pe, pn, fwd, right, -hl, -hr + cham, z),
            _pt_local(pe, pn, fwd, right, -hl, +hr - cham, z),
        ]

    z1 = 0.32
    z2 = z_girder_bot * 0.48
    z3 = z_girder_bot * 0.78
    z4 = z_girder_bot - 0.14
    mb.add_loft(
        [
            pier_ring(z1, 0.98, 1.32, 0.24),
            pier_ring(z2, 0.95, 1.48, 0.24),
            pier_ring(z3, 1.08, 2.35, 0.28),
            pier_ring(z4, 1.20, deck_w * 0.31, 0.28),
        ],
        "concrete_medium",
        closed_v=True,
        cap_start=False,
        cap_end=True,
        uv_scale_m=3.0,
    )

    for side in (-1.0, 1.0):
        be = pe + right[0] * (side * deck_w * 0.16)
        bn = pn + right[1] * (side * deck_w * 0.16)
        mb.add_box(be, bn, z4, 1.10, 1.05, z_girder_bot - z4 + 0.05, "concrete_dark", bearing_deg=bearing)
    for p_off in (-0.55, +0.55):
        de = pe + fwd[0] * 1.04 + right[0] * p_off
        dn = pn + fwd[1] * 1.04 + right[1] * p_off
        mb.add_cylinder(de, dn, 0.25, 0.065, 0.065, z_girder_bot - 0.20, "concrete_light", segments=8)


def _add_under_viaduct_entrance(
    mb: MeshBuilder,
    st_e: float,
    st_n: float,
    st_bearing: float,
    st_fwd: tuple[float, float],
    st_right: tuple[float, float],
    end_sign: float,
    st_hl: float,
    z_plinth: float,
    z_girder_bot: float,
    is_a1: bool = True,
    refine: bool = False,
) -> None:
    """Build the photo-accurate ground-level under-viaduct recessed entrance (`bj_125656430.jpg` Exit A1 at NW end
    `end_sign=-1`, and `bj_125656556.jpg` Exit B1 at SE end `end_sign=+1`)."""
    out_brg = (st_bearing + (180.0 if end_sign < 0 else 0.0)) % 360.0
    u_face = end_sign * (st_hl - 0.40)

    def u_in(depth: float) -> float:
        return u_face - end_sign * depth

    # A1 fit is local. B1 and the historic camera control keep the old layout.
    z_portal_top = 4.31 if refine else 4.12
    z_transom_top = z_girder_bot - 0.05
    transom_span = 9.36 if refine else 10.60
    portal_w = 8.60 if refine else 7.20
    if refine and not is_a1:
        # Infill between the narrower clerestory and the existing facade wings (B1 fallback).
        for side in (-1.0, 1.0):
            _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right,
                           u_in(0.19), side * 5.07, z_plinth, .24, .80,
                           z_transom_top - z_plinth, "window_dark_glass")

    # 1. Upper 8-panel grey-green frosted glass transom + dark mullions (`portal_metal_dark` outer anchors preserved!)
    if is_a1 and refine:
        # Separated 3-layer IGU construction across all 8 transom panes + 2 flanking upper sidelight panes:
        # (a) Outer dark aluminum mullions & transoms (`portal_metal_dark` at exact R01 `d=-0.06, -0.05` positions)
        # (b) 3D inner metallic silver-grey glazing pressure beads / IGU spacer rims (`igu_spacer_silver`)
        # (c) Outer smooth tempered glass coat (`arch_glass_transom_coat`, per-pane [0..1] pillow wave normal + real Lumen reflections)
        # (d) Behind-glass frosted translucent diffuser plenum + recessed internal shadow bracing (`玻璃后空间`, uniform across all panes!)
        pane_bounds: list[tuple[float, float]] = []
        for p_idx in range(8):
            ra = -transom_span * 0.5 + transom_span * (p_idx / 8.0) + 0.058
            rb = -transom_span * 0.5 + transom_span * ((p_idx + 1) / 8.0) - 0.058
            pane_bounds.append((ra, rb))
        # Flanking narrow upper sidelight panes (`|r| = 4.735 .. 5.14m`, between transom end mullion and red louver wing!)
        pane_bounds.append((-5.14, -transom_span * 0.5 - 0.058))
        pane_bounds.append((+transom_span * 0.5 + 0.058, +5.14))

        z_gl_lo = z_portal_top + 0.090
        z_gl_hi = z_transom_top - 0.100
        gl_h = z_gl_hi - z_gl_lo
        for ra, rb in pane_bounds:
            pw = rb - ra
            rm = 0.5 * (ra + rb)
            # 3D recessed aluminum IGU spacer / pressure bead rim (`金属压条`, proud of glass face by 1.2cm inside mullion reveal)
            for z_sp in (z_gl_lo + 0.011, z_gl_hi - 0.011):
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(0.024), rm, z_sp - 0.011, 0.03, pw, 0.022,
                    "igu_spacer_silver",
                )
            for r_sp in (ra + 0.011, rb - 0.011):
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(0.024), r_sp, z_gl_lo + 0.022, 0.03, 0.022, gl_h - 0.044,
                    "igu_spacer_silver",
                )
            # Full-GBuffer Lumen-reflective coated frosted glass pane (`玻璃表面`, [0..1] per-pane UV for authentic gentle float-glass wave)
            p_bl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.042), ra, z_gl_lo)
            p_br = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.042), rb, z_gl_lo)
            p_tr = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.042), rb, z_gl_hi)
            p_tl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.042), ra, z_gl_hi)
            mb.add_quad(
                p_bl, p_br, p_tr, p_tl,
                "arch_glass_transom_coat",
                uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
            )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.36), rm, z_gl_lo - 0.02, 0.06, pw + 0.02, gl_h + 0.04,
                "glass_frosted_plenum_transom",
            )
        # Outer border mullions at `|r| = 5.19m` cleanly framing the upper sidelights before the red grille wings
        for side in (-1.0, 1.0):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.10), side * 5.19, z_plinth, 0.24, 0.10, z_transom_top - z_plinth,
                "portal_metal_dark",
            )
            for z_bar, bh in ((z_portal_top - 0.09, 0.18), (z_transom_top - 0.10, 0.18)):
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(0.10), side * 4.94, z_bar, 0.24, 0.50, bh,
                    "portal_metal_dark",
                )
    else:
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(0.12), 0.0, z_portal_top, 0.20, transom_span, z_transom_top - z_portal_top,
            "transom_glass_frosted",
        )
    for z_bar, bh in ((z_portal_top - 0.09, 0.18), (z_transom_top - 0.10, 0.18)):
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(0.08), 0.0, z_bar, 0.28, transom_span + 0.12, bh,
            "portal_metal_dark",
        )
    # Dark portal bulkhead collar wings above the 8-panel transom lintel (`Z = 6.20..7.45m`) behind the beveled box-girder
    # haunches (`|r| in [2.10..5.35m]`), sealing any sky sliver at the top-left/top-right corners of `C-near` (`bj_125656430.jpg`)!
    for side in (-1.0, 1.0):
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(0.32), side * 3.72, z_transom_top - 0.10, 0.34, 3.26, 1.25,
            "portal_metal_dark",
        )
    for k in range(9):
        rk = -transom_span * 0.5 + transom_span * (k / 8.0)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(0.08), rk, z_portal_top, 0.26, 0.11, z_transom_top - z_portal_top,
            "portal_metal_dark",
        )

    # 2. Flanking ground-floor glazed sidelight bays (`|r| = 4.30..5.14m` in A1 refine, zero overlap!)
    if is_a1 and refine:
        for side in (-1.0, 1.0):
            ra_s = min(side * 4.32, side * 5.13)
            rb_s = max(side * 4.32, side * 5.13)
            rm_s = 0.5 * (ra_s + rb_s)
            pw_s = rb_s - ra_s
            # Intermediate horizontal aluminum mullion (`z = z_plinth + 1.84m`) & silver inner glazing beads
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.11), rm_s, z_plinth + 1.84, 0.16, pw_s, 0.07,
                "portal_metal_dark",
            )
            for z_sl_a, z_sl_b in ((z_plinth + 0.04, z_plinth + 1.83), (z_plinth + 1.92, z_portal_top - 0.10)):
                p_bl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.12), ra_s, z_sl_a)
                p_br = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.12), rb_s, z_sl_a)
                p_tr = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.12), rb_s, z_sl_b)
                p_tl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(0.12), ra_s, z_sl_b)
                mb.add_quad(
                    p_bl, p_br, p_tr, p_tl,
                    "arch_glass_clear",
                    uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),
                )
                for r_sp in (ra_s + 0.015, rb_s - 0.015):
                    _add_local_box(
                        mb, st_e, st_n, st_bearing, st_fwd, st_right,
                        u_in(0.17), r_sp, z_sl_a, 0.08, 0.025, z_sl_b - z_sl_a,
                        "igu_spacer_silver",
                    )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.11), rm_s, z_plinth, 0.18, pw_s, 0.045,
                "portal_metal_dark",
            )
    else:
        sidelight_w = (transom_span - portal_w) * 0.5
        for side in (-1.0, 1.0):
            r_mid = side * (portal_w * 0.5 + sidelight_w * 0.5)
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.16), r_mid, z_plinth, 0.22, sidelight_w, z_portal_top - z_plinth,
                "window_dark_glass",
            )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(0.12), side * (portal_w * 0.5 + sidelight_w - 0.06), z_plinth, 0.28, 0.12, z_portal_top - z_plinth,
                "portal_metal_dark",
            )

    # 3. Deeply Recessed Dark Charcoal Metal Portal Frame (`portal_metal_dark`, 1.85m deep reveal + panel seam joints!)
    reveal_d = 1.85
    jamb_t = 0.28
    for side in (-1.0, 1.0):
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d * 0.5), side * (portal_w * 0.5 - jamb_t * 0.5), z_plinth,
            reveal_d + 0.16, jamb_t, z_portal_top - z_plinth,
            "portal_metal_dark",
        )
        # Subtle panel joint trims on jamb faces (`bj_125656430.jpg` right jamb)
        for z_seam in (z_plinth + 1.12, z_plinth + 2.24):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d * 0.5), side * (portal_w * 0.5 - jamb_t * 0.5), z_seam,
                reveal_d + 0.18, jamb_t + 0.02, 0.025,
                "concrete_dark",
            )
    _add_local_box(
        mb, st_e, st_n, st_bearing, st_fwd, st_right,
        u_in(reveal_d * 0.5), 0.0, z_portal_top - 0.22,
        reveal_d + 0.16, portal_w, 0.24,
        "portal_metal_dark",
        bottom=True,
    )

    # Stainless bollard post standing just inside right portal jamb (`bj_125656430.jpg` lower-right of doorway!)
    r_viewer_right = +1.0 if end_sign < 0 else -1.0
    bol_e, bol_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(1.42), r_viewer_right * (portal_w * 0.5 - 0.56), 0.0)
    mb.add_cylinder(bol_e, bol_n, z_plinth, 0.055, 0.055, 0.92, "metal_silver_clad", segments=10)

    if is_a1 and refine:
        # =====================================================================
        # EXIT A1 TWO-LAYER CONCOURSE FOYER (R02 Batch 1: `01-foyer`)
        # Note: Depth beyond threshold (`5.5m..15.8m`) is a visual estimate grounded
        # in single-image occlusion & station width (`22m`), pending oblique inside shot.
        # =====================================================================
        u_thresh = u_in(reveal_d)

        # 4A. Portal Casing Thickness, Recessed Jamb Base Plinths & Threshold Guide Channel (`门套厚度与柱脚`)
        for side in (-1.0, 1.0):
            r_inner_jamb = side * (portal_w * 0.5 - jamb_t)
            # Inner stainless/dark door-frame casing return lip (`0.14m` deep x `0.09m` proud)
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d - 0.06), r_inner_jamb - side * 0.035, z_plinth,
                0.14, 0.07, z_portal_top - 0.22 - z_plinth,
                "foyer_gunmetal_dark",
            )
            # Recessed dark metallic kickplate at jamb base (`柱脚踢脚`)
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d * 0.5 + 0.04), r_inner_jamb - side * 0.008, z_plinth,
                reveal_d - 0.04, 0.018, 0.11,
                "foyer_plinth_kickplate",
            )
            # Vertical panel joint seam at mid-reveal (`bj_125656430.jpg` right reveal)
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d * 0.52), r_inner_jamb - side * 0.006, z_plinth,
                0.022, 0.014, z_portal_top - 0.22 - z_plinth,
                "foyer_plinth_kickplate",
            )
        # Flush dark stone/stainless threshold track strip across doorway floor
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 0.04), 0.0, z_plinth - 0.01,
            0.22, portal_w - jamb_t * 2.0, 0.022,
            "foyer_gunmetal_dark",
        )

        # 4B. Threshold Upper Stainless Security Bar Grille (`Z = 3.18..4.07m`, preserving `d=1.81, z=3.24` anchor)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_thresh, 0.0, 3.24, 0.08, portal_w - 0.5, 0.07,
            "metal_silver_clad",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 0.03), 0.0, 3.17, 0.10, portal_w - jamb_t * 2.0, 0.07,
            "foyer_stainless_gate",
            bottom=True,
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 0.03), 0.0, z_portal_top - 0.28, 0.09, portal_w - jamb_t * 2.0, 0.06,
            "foyer_stainless_gate",
            bottom=True,
        )
        # 5 bay divider uprights + fine vertical security bars
        for r_post in (-3.92, -2.35, -0.78, +0.78, +2.35, +3.92):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d + 0.02), r_post, 3.22, 0.07, 0.065, 0.80,
                "foyer_stainless_gate",
            )
        r_bar = -(portal_w * 0.5 - 0.45)
        while r_bar <= (portal_w * 0.5 - 0.45) + 0.01:
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_thresh, r_bar, 3.28, 0.05, 0.034, 0.72,
                "metal_silver_clad",
            )
            r_bar += 0.18

        # 4C. Pleated Stainless-Steel Accordion Folding Gates (`不锈钢折叠拉闸门`, left & right jamb stacks)
        for side, n_pleats, bundle_w in ((-1.0, 11, 0.62), (+1.0, 13, 0.76)):
            r_start = side * (portal_w * 0.5 - jamb_t - 0.04)
            step_r = -side * (bundle_w / n_pleats)
            # Dark shadow recess core behind folded gate pleats
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d + 0.08), r_start + step_r * (n_pleats * 0.5), z_plinth + 0.01,
                0.09, bundle_w - 0.02, 3.15 - z_plinth,
                "foyer_plinth_kickplate",
            )
            for p_idx in range(n_pleats):
                rp = r_start + step_r * (p_idx + 0.5)
                du_p = 0.025 if (p_idx % 2 == 0) else 0.115
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(reveal_d + du_p), rp, z_plinth + 0.015,
                    0.045, abs(step_r) * 0.76, 3.15 - z_plinth,
                    "foyer_stainless_gate",
                )

        # 4D. Concourse Shell (`depth = 1.85..15.80m`, `r = -5.80..+5.75m`, strictly inside 22m station envelope)
        hall_d = 14.00
        u_hall_mid = u_in(reveal_d + hall_d * 0.5)
        u_hall_back = u_in(reveal_d + hall_d)

        # Honed dark-shaded interior granite floor
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_hall_mid, -0.05, z_plinth - 0.05,
            hall_d + 0.4, 11.70, 0.05,
            "foyer_floor_granite_shaded",
        )
        # Dark suspended acoustic grid ceiling + subtle ceiling grid ribs
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 4.80), -0.05, z_portal_top - 0.16,
            9.60, 11.70, 0.22,
            "foyer_ceiling_grid_dark",
            bottom=True,
        )
        for du_grid in (0.85, 1.70, 2.55, 3.40, 4.40, 5.40, 6.60, 7.80):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d + du_grid), -0.40, z_portal_top - 0.21,
                0.06, 9.80, 0.05,
                "foyer_gunmetal_dark",
                bottom=True,
            )
        # SINGLE front-left recessed LED ceiling light panel visible through upper-left security grille (`01_foyer_detail.png`)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 0.92), -2.42, z_portal_top - 0.20,
            0.88, 1.18, 0.04,
            "foyer_ceiling_warm",
            bottom=True,
        )

        # Deep outer left & rear shadow enclosure walls
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_hall_mid, -5.75, z_plinth,
            hall_d, 0.35, 4.60,
            "foyer_wall_shadow_dark",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_hall_back, -0.05, z_plinth,
            0.40, 11.80, 5.20,
            "foyer_wall_shadow_dark",
        )
        # Front cheek return walls behind portal jambs (`u = u_in(1.85)`, keeping wing rooms `|r| > 5.2m` open behind glass!)
        for r_ret, w_ret in ((-4.65, 1.15), (+4.65, 1.15)):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d - 0.12), r_ret, z_plinth,
                0.30, w_ret, z_portal_top - z_plinth,
                "foyer_wall_shadow_dark",
            )

        # 4E. Right-Side Beige Stone Hall, Twin Recessed Dark Staff Doors & Side Wall Notice Board (`右侧过厅与双暗门`)
        r_right_wall = +5.62
        u_right_back = u_in(7.48)
        # Right return wall (`depth = 1.85..7.55m, r = +5.62m`) + dark floor kickplate
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(4.70), r_right_wall, z_plinth + 0.12,
            5.75, 0.28, z_portal_top - z_plinth - 0.26,
            "foyer_column_beige_shaded",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(4.70), r_right_wall - 0.02, z_plinth,
            5.75, 0.28, 0.12,
            "foyer_plinth_kickplate",
        )
        # Silver-framed passenger notice board mounted on right return wall (`depth = 5.75m`)
        rwb_e, rwb_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(5.75), r_right_wall - 0.17, 0.0)
        mb.add_textured_panel(
            rwb_e, rwb_n, z_plinth + 1.38,
            width=1.08, height=1.10,
            facing_bearing_deg=(st_bearing - 90.0) % 360.0,
            front_material="bj_sign_passenger_rules",
            back_material="foyer_stainless_interior",
            thickness=0.05,
        )
        # Stacked stone corner detail at right wall foot (`01_foyer_detail.png` lower-right interior corner)
        for st_idx in range(4):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(6.95), r_right_wall - 0.34, z_plinth + st_idx * 0.07,
                0.52, 0.36, 0.055,
                "foyer_column_beige_shaded" if st_idx % 2 == 0 else "foyer_gunmetal_dark",
            )

        # Right rear partition wall (`u = u_in(7.48)`, `r = +2.02..+5.72m`) punctured by TWO recessed dark doors!
        for r_pa, r_pb in ((+2.02, +3.55), (+4.27, +4.47), (+5.19, +5.72)):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_right_back, (r_pa + r_pb) * 0.5, z_plinth + 0.12,
                0.24, r_pb - r_pa, z_portal_top - z_plinth - 0.26,
                "foyer_column_beige_shaded",
            )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_right_back - 0.01, (r_pa + r_pb) * 0.5, z_plinth,
                0.24, r_pb - r_pa, 0.12,
                "foyer_plinth_kickplate",
            )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_right_back, (+2.02 + 5.72) * 0.5, 2.94,
            0.24, 5.72 - 2.02, z_portal_top - 0.14 - 2.94,
            "foyer_column_beige_shaded",
        )
        # Angled inner corridor baffle from `(7.48, +2.04)` to `(11.80, +0.64)` sealing any C-near view past column right
        # while staying hidden behind the central column (`x >= 491`) in `fit64`!
        p_cb0 = _pt_local(st_e, st_n, st_fwd, st_right, u_in(7.48), +2.04, 0.0)[:2]
        p_cb1 = _pt_local(st_e, st_n, st_fwd, st_right, u_in(11.80), +0.64, 0.0)[:2]
        mb.add_ribbon_strip([p_cb0, p_cb1], 0.22, z_plinth, 4.30, material="foyer_wall_shadow_dark")
        # Two deeply recessed (`+0.16m` deeper) dark metal doors + jamb frames + small red/white door plaques
        for r_dc in (+3.91, +4.83):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(7.64), r_dc, z_plinth,
                0.12, 0.74, 2.18,
                "foyer_door_recess_dark",
            )
            for s_df in (-1.0, 1.0):
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(7.54), r_dc + s_df * 0.35, z_plinth,
                    0.18, 0.04, 2.18,
                    "foyer_plinth_kickplate",
                )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(7.57), r_dc + 0.04, z_plinth + 1.18,
                0.02, 0.16, 0.11,
                "bj_sign_notice_board",
            )

        # 4F. Central Structural Column + Dark Recessed Base Plinth + Authentic Signage (`中柱与柱脚`)
        u_col = u_in(4.32)
        r_col = +0.87
        col_w = 0.76
        # Recessed dark metallic base plinth (`柱脚`, `0.13m` high)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_col, r_col, z_plinth,
            col_w - 0.03, col_w - 0.03, 0.13,
            "foyer_plinth_kickplate",
        )
        # Main column shaft in shaded warm-beige cladding + horizontal panel seam grooves
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_col, r_col, z_plinth + 0.13,
            col_w, col_w, z_portal_top - z_plinth - 0.38,
            "foyer_column_beige_shaded",
        )
        for z_cj in (z_plinth + 1.12, z_plinth + 2.18):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_col, r_col, z_cj,
                col_w + 0.012, col_w + 0.012, 0.018,
                "foyer_plinth_kickplate",
            )
        # Structural dark beam collar above column
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_col, r_col + 0.35, z_portal_top - 0.32,
            1.10, 2.20, 0.18,
            "foyer_gunmetal_dark",
            bottom=True,
        )
        # Front dark-navy `自助售票 / 自助充值 / 自助查询 / →` sign + lower plaques + low green `安全出口` badge
        cs_e, cs_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_col - col_w * 0.5 - 0.02, r_col + 0.04, 0.0)
        mb.add_textured_panel(
            cs_e, cs_n, z_plinth + 1.88,
            width=0.46, height=0.72,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_column_service",
            back_material="foyer_gunmetal_dark",
            thickness=0.03,
        )
        ns_e, ns_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_col - col_w * 0.5 - 0.015, r_col + 0.04, 0.0)
        mb.add_textured_panel(
            ns_e, ns_n, z_plinth + 1.24,
            width=0.22, height=0.28,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_notice_board",
            back_material="foyer_gunmetal_dark",
            thickness=0.02,
        )
        qr_e, qr_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_col - col_w * 0.5 - 0.015, r_col + 0.04, 0.0)
        mb.add_textured_panel(
            qr_e, qr_n, z_plinth + 0.84,
            width=0.28, height=0.34,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_passenger_rules",
            back_material="foyer_gunmetal_dark",
            thickness=0.02,
        )
        ex_e, ex_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_col - col_w * 0.5 - 0.018, r_col - 0.22, 0.0)
        mb.add_textured_panel(
            ex_e, ex_n, z_plinth + 0.34,
            width=0.18, height=0.09,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_exit_green",
            back_material="foyer_gunmetal_dark",
            thickness=0.02,
        )
        # Left-face notice frame on central column (`01_foyer_detail.png`)
        cl_e, cl_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_col, r_col - col_w * 0.5 - 0.02, 0.0)
        mb.add_textured_panel(
            cl_e, cl_n, z_plinth + 1.56,
            width=0.52, height=0.68,
            facing_bearing_deg=(st_bearing - 90.0) % 360.0,
            front_material="bj_sign_passenger_rules",
            back_material="foyer_gunmetal_dark",
            thickness=0.03,
        )

        # 4G. Foreground Left Sculpted Faregates (`闸机壳`) + Stainless Barrier + Illuminated Black Wayfinding Signs
        gate_rs = (-3.10, -2.32, -1.54, -0.76)
        u_gate_mid = u_in(5.42)
        for g_idx, rg in enumerate(gate_rs):
            # Main brushed dark-shaded stainless housing
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_gate_mid, rg, z_plinth + 0.06,
                1.38, 0.21, 0.88,
                "foyer_stainless_interior",
            )
            # Recessed dark base kickplate
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_gate_mid, rg, z_plinth,
                1.34, 0.19, 0.06,
                "foyer_plinth_kickplate",
            )
            # Sleek dark gunmetal rounded/stepped top deck & angled front card-reader nose
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_gate_mid - 0.02, rg, z_plinth + 0.94,
                1.44, 0.23, 0.07,
                "foyer_gunmetal_dark",
            )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_gate_mid - 0.72, rg, z_plinth + 0.10,
                0.14, 0.22, 0.86,
                "foyer_gunmetal_dark",
            )
            # Small recessed front status display window (dim red cross indicator)
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_gate_mid - 0.795, rg, z_plinth + 0.48,
                0.02, 0.09, 0.11,
                "foyer_paddle_crimson",
            )
            # Retractable crimson triangular flap paddles between adjacent turnstiles (`01_foyer_detail.png`)
            if g_idx < len(gate_rs) - 1:
                r_gap_mid = 0.5 * (rg + gate_rs[g_idx + 1])
                for s_pad, r_pad in ((-1.0, rg + 0.22), (+1.0, gate_rs[g_idx + 1] - 0.22)):
                    _ = (r_gap_mid, s_pad)
                    _add_local_box(
                        mb, st_e, st_n, st_bearing, st_fwd, st_right,
                        u_gate_mid - 0.16, r_pad, z_plinth + 0.24,
                        0.04, 0.21, 0.58,
                        "foyer_paddle_crimson",
                    )

        # Stainless-steel tubular guide railing connecting right turnstile toward service booth (`r = -0.66..+0.08m`)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(5.12), -0.29, z_plinth + 0.94,
            0.05, 0.76, 0.045,
            "foyer_stainless_interior",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(5.12), -0.29, z_plinth + 0.16,
            0.04, 0.76, 0.035,
            "foyer_stainless_interior",
        )
        rb_cur = -0.64
        while rb_cur <= +0.06:
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(5.12), rb_cur, z_plinth,
                0.035, 0.03, 0.96,
                "foyer_stainless_interior",
            )
            rb_cur += 0.14

        # Suspended Black Illuminated Wayfinding Signbox (`↑ 乘车 | 售票 →`) + Hanging Drop Rods
        wf_e, wf_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(4.65), -1.48, 0.0)
        mb.add_textured_panel(
            wf_e, wf_n, 2.71,
            width=2.12, height=0.36,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_foyer_wayfinding",
            back_material="foyer_plinth_kickplate",
            thickness=0.09,
        )
        for r_rod in (-2.28, -0.68):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(4.65), r_rod, 2.89,
                0.04, 0.04, 1.18,
                "foyer_gunmetal_dark",
            )
        # Inner white dome CCTV camera hanging behind blue station sign (`01_foyer_detail.png` left of column)
        icam_e, icam_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(3.65), -0.46, 0.0)
        mb.add_cylinder(icam_e, icam_n, 2.76, 0.025, 0.025, 0.65, "foyer_column_beige_shaded", segments=6)
        mb.add_cylinder(icam_e, icam_n, 2.66, 0.075, 0.06, 0.10, "foyer_column_beige_shaded", segments=8)

        # Overhead Faregate Red `X` LED Status Bar (`depth = 5.85m`)
        ledb_e, ledb_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(5.85), -1.52, 0.0)
        mb.add_textured_panel(
            ledb_e, ledb_n, 2.40,
            width=1.48, height=0.22,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_foyer_led_bar",
            back_material="foyer_plinth_kickplate",
            thickness=0.08,
        )

        # Far-left concourse rear directional sign (`开往亦庄火车站 →`) & dim blue wall map (`depth = 9.4m`)
        fwf_e, fwf_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(9.35), -1.25, 0.0)
        mb.add_textured_panel(
            fwf_e, fwf_n, 2.04,
            width=0.92, height=0.18,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_foyer_wayfinding",
            back_material="foyer_plinth_kickplate",
            thickness=0.06,
        )
        fmp_e, fmp_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(9.45), -1.35, 0.0)
        mb.add_textured_panel(
            fmp_e, fmp_n, 1.56,
            width=0.88, height=0.56,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_column_service",
            back_material="foyer_plinth_kickplate",
            thickness=0.04,
        )

        # 4H. Mid-Ground Customer Service Glazed Booth (`客服中心玻璃亭`, `depth = 6.35..8.75m, r = -0.35..+1.45m`)
        # Real physical translucent reflective glass panes (`arch_glass_clear`) in booth window frames!
        b_u0, b_u1 = 6.35, 8.75
        b_r0, b_r1 = -0.35, +1.45
        b_umid = 0.5 * (b_u0 + b_u1)
        b_rmid = 0.5 * (b_r0 + b_r1)
        bp_bl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(b_u0 + 0.06), b_r0 + 0.08, z_plinth + 1.00)
        bp_br = _pt_local(st_e, st_n, st_fwd, st_right, u_in(b_u0 + 0.06), b_r1 - 0.08, z_plinth + 1.00)
        bp_tr = _pt_local(st_e, st_n, st_fwd, st_right, u_in(b_u0 + 0.06), b_r1 - 0.08, 2.52)
        bp_tl = _pt_local(st_e, st_n, st_fwd, st_right, u_in(b_u0 + 0.06), b_r0 + 0.08, 2.52)
        mb.add_quad(bp_bl, bp_br, bp_tr, bp_tl, "arch_glass_clear", uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
        # Front & left lower brushed-stainless counter walls + recessed dark kickplate + dark stone counter ledge
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_u0 + 0.06), b_rmid, z_plinth,
            0.10, b_r1 - b_r0 - 0.04, 0.11,
            "foyer_plinth_kickplate",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_u0 + 0.06), b_rmid, z_plinth + 0.11,
            0.12, b_r1 - b_r0, 0.84,
            "foyer_stainless_interior",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_u0 + 0.05), b_rmid, z_plinth + 0.95,
            0.22, b_r1 - b_r0 + 0.08, 0.06,
            "foyer_gunmetal_dark",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_umid), b_r0 + 0.06, z_plinth + 0.11,
            b_u1 - b_u0, 0.12, 0.84,
            "foyer_stainless_interior",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_umid), b_r0 + 0.05, z_plinth + 0.95,
            b_u1 - b_u0 + 0.06, 0.20, 0.06,
            "foyer_gunmetal_dark",
        )
        # Attendant console / ticket terminal silhouette inside left corner of booth (`01_foyer_detail.png`)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_u0 + 0.48), b_r0 + 0.42, z_plinth + 0.95,
            0.38, 0.46, 0.42,
            "foyer_gunmetal_dark",
        )
        # Upper booth dark-burgundy/gunmetal fascia header (`z = 2.52..2.70m`) & crisp vertical window mullions
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_u0 + 0.06), b_rmid, 2.52,
            0.16, b_r1 - b_r0 + 0.06, 0.18,
            "foyer_booth_burgundy",
            bottom=True,
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(b_umid), b_r0 + 0.06, 2.52,
            b_u1 - b_u0 + 0.06, 0.16, 0.18,
            "foyer_booth_burgundy",
            bottom=True,
        )
        for bm_u, bm_r in ((b_u0 + 0.06, b_r0 + 0.06), (b_u0 + 0.06, b_r0 + 0.92), (b_u0 + 0.06, b_r1 - 0.06), (b_u0 + 1.18, b_r0 + 0.06), (b_u1 - 0.06, b_r0 + 0.06)):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(bm_u), bm_r, z_plinth + 1.00,
                0.08, 0.08, 2.52 - (z_plinth + 1.00),
                "foyer_gunmetal_dark",
            )
        # Small red `X` indicator inside booth/escalator throat (`01_foyer_detail.png` left of column!)
        bx_e, bx_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(7.95), +1.28, 0.0)
        mb.add_textured_panel(
            bx_e, bx_n, 2.18,
            width=0.34, height=0.15,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_foyer_led_bar",
            back_material="foyer_plinth_kickplate",
            thickness=0.05,
        )

        # Slatted Mid-Concourse Lowered Ceiling Baffle Deck (`z = 3.12m`, `depth = 6.2..9.8m`)
        # Occludes the upper ceiling above the booth header just like `01_foyer_detail.png`, leaving only
        # a localized upper escalator throat glimpse above the burgundy fascia and the main bright opening through the booth!
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(7.85), -1.80, 3.16,
            3.50, 6.80, 0.18,
            "foyer_ceiling_grid_dark",
            bottom=True,
        )
        for du_slat in (6.40, 6.72, 7.04, 7.36, 7.68, 8.00, 8.32, 8.64, 8.96, 9.28):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(du_slat), +0.35, 3.10,
                0.08, 2.40, 0.05,
                "foyer_stainless_interior",
                bottom=True,
            )

        # 4I. Layer-2 Ascending 3D Escalator & Localized Bright Upper-Platform Daylight Opening (`遮挡后的扶梯与远端亮口`)
        esc_u0, esc_u1 = 8.15, 13.25
        esc_z0, esc_z1 = z_plinth, 3.70
        esc_r_mid = +0.18

        def _esc_ring(du_val: float, z_val: float, r_c: float, hw: float, hh: float) -> list[Vec3]:
            return [
                _pt_local(st_e, st_n, st_fwd, st_right, u_in(du_val), r_c + hw, z_val),
                _pt_local(st_e, st_n, st_fwd, st_right, u_in(du_val), r_c - hw, z_val),
                _pt_local(st_e, st_n, st_fwd, st_right, u_in(du_val), r_c - hw, z_val + hh),
                _pt_local(st_e, st_n, st_fwd, st_right, u_in(du_val), r_c + hw, z_val + hh),
            ]

        mb.add_loft(
            [_esc_ring(esc_u0, esc_z0, esc_r_mid, 0.42, 0.22), _esc_ring(esc_u1, esc_z1, esc_r_mid, 0.42, 0.22)],
            "foyer_gunmetal_dark",
            closed_v=True,
            cap_start=True,
            cap_end=True,
            uv_scale_m=1.2,
        )
        n_etreads = 14
        for et_i in range(n_etreads):
            ft = et_i / n_etreads
            du_t = esc_u0 + (esc_u1 - esc_u0) * ft
            zt = esc_z0 + (esc_z1 - esc_z0) * ft + 0.20
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(du_t + 0.16), esc_r_mid, zt,
                0.34, 0.80, 0.12,
                "foyer_door_recess_dark",
                top_material="foyer_stainless_interior",
            )
        for s_eb in (-1.0, +1.0):
            r_eb = esc_r_mid + s_eb * 0.52
            mb.add_loft(
                [_esc_ring(esc_u0 - 0.20, esc_z0, r_eb, 0.12, 0.84), _esc_ring(esc_u1, esc_z1, r_eb, 0.12, 0.84)],
                "foyer_escalator_bright_deck",
                closed_v=True,
                cap_start=True,
                cap_end=True,
                uv_scale_m=2.0,
            )
            mb.add_loft(
                [_esc_ring(esc_u0 - 0.24, esc_z0 + 0.84, r_eb, 0.055, 0.08), _esc_ring(esc_u1, esc_z1 + 0.84, r_eb, 0.055, 0.08)],
                "foyer_plinth_kickplate",
                closed_v=True,
                cap_start=True,
                cap_end=True,
                uv_scale_m=1.0,
            )

        # Localized Bright Daylight Well on right cheek & upper throat of escalator shaft (`depth = 8.6..11.6m`)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(9.80), -2.25, z_plinth,
            0.24, 3.60, 3.40,
            "foyer_wall_shadow_dark",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(9.65), +0.92, 1.48,
            2.40, 0.12, 2.15,
            "foyer_daylight_well",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(13.05), esc_r_mid + 0.05, 2.25,
            0.16, 1.25, 1.85,
            "foyer_daylight_well",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(10.85), esc_r_mid + 0.05, 4.05,
            3.60, 1.35, 0.12,
            "foyer_daylight_well",
            bottom=True,
        )

    else:
        # Legacy / B1 Interior Foyer (`内部进深` 5.4m inward from threshold)
        foyer_d = 5.40
        u_thresh = u_in(reveal_d)
        u_foyer_mid = u_in(reveal_d + foyer_d * 0.5)
        u_foyer_back = u_in(reveal_d + foyer_d)

        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_foyer_mid, 0.0, z_plinth - 0.04, foyer_d + 0.4, portal_w + 1.2, 0.05,
            "plaza_granite_light",
        )
        for side in (-1.0, 1.0):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_foyer_mid, side * (portal_w * 0.5 + 0.25), z_plinth, foyer_d, 0.35, z_portal_top - z_plinth,
                "concrete_light",
            )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_foyer_back, 0.0, z_plinth, 0.40, portal_w + 1.0, z_portal_top - z_plinth,
            "concrete_dark",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_foyer_mid, 0.0, z_portal_top - 0.18, foyer_d, portal_w + 0.6, 0.20,
            "station_body_grey",
            bottom=True,
        )
        for du in (0.95, 2.55, 4.15):
            for r_lt in (-1.75, +1.75):
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(reveal_d + du), r_lt, z_portal_top - 0.21, 0.95, 0.65, 0.04,
                    "foyer_ceiling_warm",
                    bottom=True,
                )

        # Interior cream structural column + lower directional plaque
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 2.45), +0.85 * (-end_sign), z_plinth, 0.72, 0.72, z_portal_top - z_plinth - 0.18,
            "concrete_light",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d + 2.08), +0.85 * (-end_sign), z_plinth + 1.08, 0.05, 0.42, 0.62,
            "bj_sign_security_check",
        )
        for rg in (-2.2, -1.2, -0.2):
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d + 3.85), rg * (-end_sign), z_plinth, 1.15, 0.18, 1.02,
                "metal_silver_clad",
            )
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_in(reveal_d + 3.25), rg * (-end_sign), z_plinth + 0.65, 0.06, 0.14, 0.14,
                "traffic_light_green" if rg < -1.0 else "traffic_light_red",
            )

        # Threshold upper stainless security bar grille (`Z = 3.24..3.90m`) + segmented PVC winter wind-curtain strips
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_thresh, 0.0, 3.24, 0.08, portal_w - 0.5, 0.07,
            "metal_silver_clad",
        )
        r_bar = -(portal_w * 0.5 - 0.45)
        while r_bar <= (portal_w * 0.5 - 0.45) + 0.01:
            _add_local_box(
                mb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_thresh, r_bar, 3.28, 0.05, 0.04, 0.62,
                "metal_silver_clad",
            )
            r_bar += 0.24
        for side in (-1.0, 1.0):
            for s_idx in range(5):
                r_slat = side * (portal_w * 0.5 - 0.42 - s_idx * 0.22)
                _add_local_box(
                    mb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_in(reveal_d + 0.10 + (s_idx % 2) * 0.02), r_slat, z_plinth + 0.02,
                    0.03, 0.19, 2.46,
                    "transom_glass_frosted",
                )

    # Hanging Dark-Blue Beijing Subway Entrance Lightbox (`(D) 荣京东街站`, `bj_sign_entrance_lightbox`)
    lb_e, lb_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(reveal_d - 0.08), -0.32 * r_viewer_right, 0.0)
    mb.add_textured_panel(
        lb_e,
        lb_n,
        3.04,
        width=2.62,
        height=0.48,
        facing_bearing_deg=out_brg,
        front_material="bj_sign_entrance_lightbox",
        back_material="portal_metal_dark",
        thickness=0.10,
    )
    # Small LED scrolling ticker box (with red dot-matrix text in A1 refine) + white dome CCTV camera on drop pole
    if is_a1 and refine:
        tk_e, tk_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(reveal_d - 0.08), +1.58 * r_viewer_right, 0.0)
        mb.add_textured_panel(
            tk_e, tk_n, 3.04,
            width=0.84, height=0.34,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_foyer_ticker",
            back_material="portal_metal_dark",
            thickness=0.10,
        )
    else:
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d - 0.08), +1.58 * r_viewer_right, 2.88, 0.10, 0.84, 0.34,
            "portal_metal_dark",
        )
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_in(reveal_d - 0.14), +1.58 * r_viewer_right, 2.98, 0.03, 0.56, 0.12,
            "traffic_light_red",
        )
    cam_e, cam_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_in(reveal_d - 0.38), +0.88 * r_viewer_right, 0.0)
    mb.add_cylinder(cam_e, cam_n, 3.18, 0.03, 0.03, 0.72, "guardrail_white", segments=6)
    mb.add_cylinder(cam_e, cam_n, 3.08, 0.09, 0.07, 0.12, "guardrail_white", segments=8)

    # 5. Exterior Freestanding Vertical `A1` Totem, Security Check Plaque & Notice Boards on Granite Landing
    totem_side = -r_viewer_right if is_a1 else +r_viewer_right
    u_props = end_sign * (st_hl + 0.36)

    r_totem = totem_side * (5.16 if refine else 4.18)
    _add_local_box(
        mb, st_e, st_n, st_bearing, st_fwd, st_right,
        u_props, r_totem, z_plinth, 0.18, 0.88, 0.56,
        "metal_silver_clad",
    )
    te, tn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_props, r_totem, 0.0)
    mb.add_textured_panel(
        te,
        tn,
        z_plinth + 0.56 + 0.86,
        width=0.88,
        height=1.72,
        facing_bearing_deg=out_brg,
        front_material="bj_sign_totem_a1",
        back_material="metal_silver_clad",
        thickness=0.16,
    )
    # Small dark-blue `安全检查 / Security Check` plaque mounted next to totem on portal mullion (`bj_125656430.jpg`)
    sec_e, sec_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, end_sign * (st_hl - 0.22), totem_side * (4.48 if refine else 3.55), 0.0)
    mb.add_textured_panel(
        sec_e,
        sec_n,
        z_plinth + 1.48,
        width=0.42,
        height=0.68,
        facing_bearing_deg=out_brg,
        front_material="bj_sign_security_check",
        back_material="portal_metal_dark",
        thickness=0.04,
    )

    # Left wing boards (`bj_125656430.jpg`): red/white prohibitory notice next to A1 (`idx_b==0`),
    # plus 2 white framed `北京市轨道交通乘客守则` passenger regulation boards (`idx_b==1, 2`)!
    board_offsets = (6.52, 7.92, 9.29) if refine else (5.65, 7.05, 8.42)
    for idx_b, r_mag in enumerate(board_offsets):
        rb = totem_side * r_mag
        for leg_off in (-0.48, +0.48):
            le, ln, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_props, rb + leg_off, 0.0)
            mb.add_cylinder(le, ln, z_plinth, 0.03, 0.03, 1.56, "metal_silver_clad", segments=6)
        be, bn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_props + end_sign * 0.03, rb, 0.0)
        b_mat = "bj_sign_notice_board" if idx_b == 0 else "bj_sign_passenger_rules"
        mb.add_textured_panel(
            be,
            bn,
            z_plinth + 1.16,
            width=1.18,
            height=0.98,
            facing_bearing_deg=out_brg,
            front_material=b_mat,
            back_material="metal_silver_clad",
            thickness=0.06,
        )

    # Right wing hooded boards (`bj_125656430.jpg` right): cyan/blue `北京市轨道交通线网图` metro network map & guide!
    opp_side = -totem_side
    for r_mag in (6.15, 7.55):
        rb = opp_side * r_mag
        for leg_off in (-0.44, +0.44):
            le, ln, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_props, rb + leg_off, 0.0)
            mb.add_cylinder(le, ln, z_plinth, 0.03, 0.03, 1.56, "metal_silver_clad", segments=6)
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_props + end_sign * 0.04, rb, z_plinth + 1.62, 0.24, 1.18, 0.04,
            "metal_silver_clad",
        )
        be, bn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_props + end_sign * 0.03, rb, 0.0)
        mb.add_textured_panel(
            be,
            bn,
            z_plinth + 1.14,
            width=1.06,
            height=0.92,
            facing_bearing_deg=out_brg,
            front_material="bj_sign_network_map",
            back_material="metal_silver_clad",
            thickness=0.06,
        )


def _add_side_flank_entrance(
    mb: MeshBuilder,
    st_e: float,
    st_n: float,
    st_bearing: float,
    st_fwd: tuple[float, float],
    st_right: tuple[float, float],
    u_center: float,
    z_plinth: float,
    show_boards: bool = True,
) -> None:
    """Add the wrap-around SW side concourse entrance (`bj_92237740.jpg` bottom-right & `bj_92237742.jpg` bottom-left)."""
    sw_brg = (st_bearing + 90.0) % 360.0
    open_len = 7.80
    z_top = 4.25
    r_outer = 10.96
    r_inner = 9.30

    for du in (-open_len * 0.5 + 0.22, +open_len * 0.5 - 0.22):
        _add_local_box(
            mb, st_e, st_n, st_bearing, st_fwd, st_right,
            u_center + du, (r_outer + r_inner) * 0.5, z_plinth, 0.44, r_outer - r_inner + 0.2, z_top - z_plinth,
            "portal_metal_dark",
        )
    _add_local_box(
        mb, st_e, st_n, st_bearing, st_fwd, st_right,
        u_center, (r_outer + r_inner) * 0.5, z_top - 0.24, open_len, r_outer - r_inner + 0.2, 0.26,
        "portal_metal_dark",
        bottom=True,
    )
    _add_local_box(
        mb, st_e, st_n, st_bearing, st_fwd, st_right,
        u_center, r_inner - 1.4, z_plinth, open_len + 0.6, 0.35, z_top - z_plinth,
        "concrete_dark",
    )
    _add_local_box(
        mb, st_e, st_n, st_bearing, st_fwd, st_right,
        u_center, r_inner - 0.6, z_top - 0.20, open_len * 0.72, 1.10, 0.05,
        "foyer_ceiling_warm",
        bottom=True,
    )
    se, sn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_center, r_inner + 0.15, 0.0)
    mb.add_textured_panel(
        se,
        sn,
        3.00,
        width=2.45,
        height=0.44,
        facing_bearing_deg=sw_brg,
        front_material="bj_sign_entrance_lightbox",
        back_material="portal_metal_dark",
        thickness=0.10,
    )
    if not show_boards:
        return
    for du_nb in (-open_len * 0.5 - 1.35, -open_len * 0.5 - 2.65):
        nbe, nbn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_center + du_nb, 11.20, 0.0)
        mb.add_textured_panel(
            nbe,
            nbn,
            z_plinth + 1.18,
            width=1.10,
            height=0.95,
            facing_bearing_deg=sw_brg,
            front_material="bj_sign_notice_board",
            back_material="metal_silver_clad",
            thickness=0.06,
        )


def _subtract_intervals(base_lo: float, base_hi: float, cuts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    segs = [(base_lo, base_hi)]
    for clo, chi in cuts:
        next_segs: list[tuple[float, float]] = []
        for slo, shi in segs:
            if chi <= slo or clo >= shi:
                next_segs.append((slo, shi))
            else:
                if slo < clo - 0.05:
                    next_segs.append((slo, clo))
                if chi + 0.05 < shi:
                    next_segs.append((chi, shi))
        segs = next_segs
    return segs


def _add_canted_louver_panel_segment(
    mb: MeshBuilder,
    st_e: float,
    st_n: float,
    st_fwd: tuple[float, float],
    st_right: tuple[float, float],
    u0: float,
    u1: float,
    side: float,
    z_lo: float,
    z_hi: float,
    r_top: float,
    r_bot: float,
    thickness: float,
    material: str = "station_louver_red_far",
) -> None:
    """Add a smooth 3D outward-canted facade segment (`Z = 4.35..9.20m`) mapped with mip-filtered
    `station_louver_red_far` so oblique views (`A`, `A-near`, `C`, `shift`) have zero Moiré rings."""
    def ring(z_val: float, r_out: float) -> list[Vec3]:
        r_in = r_out - thickness
        r_hi = max(side * r_in, side * r_out)
        r_lo = min(side * r_in, side * r_out)
        return [
            _pt_local(st_e, st_n, st_fwd, st_right, u0, r_hi, z_val),
            _pt_local(st_e, st_n, st_fwd, st_right, u1, r_hi, z_val),
            _pt_local(st_e, st_n, st_fwd, st_right, u1, r_lo, z_val),
            _pt_local(st_e, st_n, st_fwd, st_right, u0, r_lo, z_val),
        ]

    mb.add_loft(
        [ring(z_lo, r_bot), ring(z_hi, r_top)],
        material,
        closed_v=True,
        cap_start=True,
        cap_end=True,
        uv_scale_m=2.4,
    )


def _add_recessed_window_frame(
    mb: MeshBuilder,
    st_e: float,
    st_n: float,
    st_bearing: float,
    st_fwd: tuple[float, float],
    st_right: tuple[float, float],
    u0: float,
    u1: float,
    side: float,
    z0: float,
    z1: float,
    r_outer: float,
    recess_d: float = 0.42,
) -> None:
    """Build a crisp 3D recessed grey-framed window pocket (`station_body_grey` reveals + mullions + `window_dark_glass`)."""
    u_mid = (u0 + u1) * 0.5
    w_u = u1 - u0
    h_z = z1 - z0
    r_mid = side * (r_outer - recess_d * 0.5)
    r_glass = side * (r_outer - recess_d + 0.05)

    # Top lintel, bottom sill, left & right jamb reveals
    _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, u_mid, r_mid, z0, w_u, recess_d, 0.14, "station_body_grey")
    _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, u_mid, r_mid, z1 - 0.14, w_u, recess_d, 0.14, "station_body_grey", bottom=True)
    for uj in (u0 + 0.07, u1 - 0.07):
        _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, uj, r_mid, z0, 0.14, recess_d, h_z, "station_body_grey")
    # Mid horizontal transom + vertical center mullion if wide
    _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, u_mid, r_glass, (z0 + z1) * 0.5 - 0.06, w_u - 0.12, 0.14, 0.12, "station_body_grey")
    if w_u >= 1.8:
        _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, u_mid, r_glass, z0 + 0.12, 0.12, 0.14, h_z - 0.24, "station_body_grey")
    # Recessed dark glass pane
    _add_local_box(mb, st_e, st_n, st_bearing, st_fwd, st_right, u_mid, side * (r_outer - recess_d), z0 + 0.06, w_u - 0.08, 0.10, h_z - 0.12, "window_dark_glass")


def build_viaduct_and_station_meshes(
    cfg: dict[str, Any],
    ir_dir: Path,
) -> tuple[CustomMeshSpec, CustomMeshSpec]:
    """Build photo-accurate, Moiré-free Yizhuang Line elevated viaduct and Rongjingdongjie Station meshes."""
    vcfg = cfg.get("viaduct", {})
    anchor_e, anchor_n = [float(v) for v in vcfg.get("anchor_en_m", [148.2, -46.4])]
    bearing = float(vcfg.get("axis_bearing_deg", 147.8))
    fwd = bearing_unit_en(bearing)
    right = bearing_right_en(bearing)

    s0 = float(vcfg.get("span_start_m", -290.0))
    s1 = float(vcfg.get("span_end_m", 210.0))
    z_bot = float(vcfg.get("deck_bottom_z_m", 6.35))
    deck_w = float(vcfg.get("deck_width_m", 10.2))

    lcfg = (cfg.get("landmarks") or [{}])[0]
    st_e, st_n = [float(v) for v in lcfg.get("center_en_m", [anchor_e, anchor_n])]
    st_bearing = float(lcfg.get("axis_bearing_deg", bearing))
    st_len = float(lcfg.get("length_m", 122.0))
    st_w = float(lcfg.get("width_m", 22.0))
    st_fwd = bearing_unit_en(st_bearing)
    st_right = bearing_right_en(st_bearing)
    st_hl = st_len * 0.5  # 61.0m
    st_hw = st_w * 0.5    # 11.0m

    # =========================================================================
    # 1. YIZHUANG LINE ELEVATED VIADUCT
    # =========================================================================
    vmb = MeshBuilder("yizhuang_viaduct")

    _add_chamfered_girder_and_parapets(vmb, anchor_e, anchor_n, bearing, fwd, right, s0, -st_hl + 3.5, z_bot, deck_w)
    _add_chamfered_girder_and_parapets(vmb, anchor_e, anchor_n, bearing, fwd, right, st_hl - 3.5, s1, z_bot, deck_w)

    pier_positions_s = [
        -276.0,
        -244.0,
        -212.0,
        -180.0,
        -148.5,
        -96.0,
        82.0,
        112.0,
        142.0,
        172.0,
        200.0,
    ]
    for s in pier_positions_s:
        if s0 + 5.0 <= s <= s1 - 5.0:
            pe = anchor_e + fwd[0] * s
            pn = anchor_n + fwd[1] * s
            _add_flared_viaduct_pier(vmb, pe, pn, bearing, z_bot, deck_w)

    viaduct_obj = ir_dir / "meshes" / "yizhuang_viaduct.obj"
    vmb.export_obj(viaduct_obj)
    viaduct_spec = CustomMeshSpec(
        id="yizhuang_viaduct",
        obj_path="meshes/yizhuang_viaduct.obj",
        category="landmark",
        source="osm/way/120772579",
        materials=vmb.materials_used,
    )

    # =========================================================================
    # 2. RONGJINGDONGJIE STATION (荣京东街站 — HYBRID LOD RED LOUVER MONOLITH)
    # =========================================================================
    smb = MeshBuilder("rongjing_station")

    z_ground = 0.16   # Synced to `bj-street` forecourt top (`z = 0.160m`)
    z_plinth = 0.76   # Top of 5-step wide granite entrance plinth (`5 x 0.120m` uniform step rise!)
    z_roof = 15.80    # Crisp flush louver roofline (`bj_92237740.jpg` & `bj_92237742.jpg`)
    portal_w = 10.60
    z_portal_lintel = 12.45

    # -------------------------------------------------------------------------
    # 2A. Grounded Granite Plinth & Wrap-Around 5-Step Wide Granite Staircases
    # -------------------------------------------------------------------------
    r_ne_limit = -10.60  # HD(r) >= +11.35m, strictly clear of Hongda Middle Rd!

    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        0.0, (-10.60 + 12.10) * 0.5, 0.0,
        124.40, 12.10 - (-10.60), z_plinth,
        "plaza_granite_light",
        side_material="curb_granite",
    )

    num_steps = 5
    step_rise = (z_plinth - z_ground) / num_steps
    step_tread = 0.36
    refine = bool(cfg.get("a1_refine"))
    for end_sign in (-1.0, 1.0):
        u_apron_a = end_sign * 30.0
        u_apron_b = end_sign * 62.20
        u_apron_mid = (u_apron_a + u_apron_b) * 0.5
        apron_len = abs(u_apron_b - u_apron_a)
        if end_sign < 0 and refine:
            # =================================================================
            # R02 Batch 3 (`03-stone`): Exit A1 Segmented, Staggered, Chamfered &
            # Weathered 5-Course Granite Steps + Grout-Free M2 Sub-Tile UVs!
            # =================================================================
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_apron_mid, (r_ne_limit + 12.40) * 0.5, 0.0,
                apron_len, 12.40 - r_ne_limit, z_plinth - 0.015,
                "a1_step_joint_mortar",
                side_material="curb_granite",
            )
            # Helper emitting a granite block with explicit grout-free UVs inside one of the 6 clean sub-tiles of M2 granite_tile_03!
            def _add_granite_slab_block(
                ua: float,
                ub: float,
                ra: float,
                rb: float,
                z_bot_b: float,
                z_top_b: float,
                top_mat: str,
                riser_mat: str,
                nosing_mat: str | None,
                worn_mat: str | None,
                tile_seed: int,
                nosing_dir: str = "-u",
            ) -> None:
                tc = tile_seed % 3
                tr = (tile_seed // 3) % 2
                u0_uv = tc / 3.0 + 0.038
                u1_uv = (tc + 1) / 3.0 - 0.038
                v0_uv = tr / 2.0 + 0.048
                v1_uv = (tr + 1) / 2.0 - 0.048
                uv_top = ((u0_uv, v0_uv), (u1_uv, v0_uv), (u1_uv, v1_uv), (u0_uv, v1_uv))
                vm_uv = v0_uv + (v1_uv - v0_uv) * 0.32
                uv_strip = ((u0_uv, v0_uv), (u1_uv, v0_uv), (u1_uv, vm_uv), (u0_uv, vm_uv))

                cham = 0.020 if nosing_mat else 0.0
                over = 0.014 if nosing_mat else 0.0
                if nosing_dir == "-u":
                    # Front edge at `ua` (facing NW `-u`, toward camera!)
                    u_nose = ua - over
                    u_cham = u_nose + cham
                    # Top tread (`u_cham .. ub`)
                    smb.add_quad(
                        _pt_local(st_e, st_n, st_fwd, st_right, u_cham, ra, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, u_cham, rb, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, ub, rb, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, ub, ra, z_top_b),
                        top_mat,
                        uvs=uv_top,
                    )
                    if nosing_mat:
                        # 45-deg sky-catching chamfered nosing face (`边缘受光`)
                        z_ch = z_top_b - cham
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, ra, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, rb, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_cham, rb, z_top_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_cham, ra, z_top_b),
                            nosing_mat,
                            uvs=uv_strip,
                        )
                        z_riser_hi = z_ch - 0.012
                        # Short vertical nosing bullnose face + underside drip lip
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, ra, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, rb, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, rb, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, ra, z_ch),
                            nosing_mat,
                            uvs=uv_strip,
                        )
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, rb, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, rb, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, ra, z_riser_hi),
                            "a1_step_joint_mortar",
                        )
                    else:
                        z_riser_hi = z_top_b

                    # Main vertical riser + subtle lower 3.2cm splash/wear strip (`细微磨损`)
                    z_wear = min(z_riser_hi - 0.01, z_bot_b + 0.032) if worn_mat else z_bot_b
                    if z_riser_hi > z_wear + 0.002:
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_wear),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, rb, z_wear),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, rb, z_riser_hi),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_riser_hi),
                            riser_mat,
                            uvs=uv_strip,
                        )
                    if worn_mat and z_wear > z_bot_b + 0.002:
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, rb, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, rb, z_wear),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_wear),
                            worn_mat,
                            uvs=uv_strip,
                        )
                    # Block end cheeks inside the 8mm mortar joint gap (gives true 3D joint shadow!)
                    for r_end, flp in ((ra, True), (rb, False)):
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, r_end, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_end, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_end, z_top_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, u_nose, r_end, z_top_b),
                            riser_mat,
                            uvs=uv_strip,
                            flip=flp,
                        )
                else:
                    # SW side return steps (`+r` outward normal)
                    r_nose = rb + over
                    r_cham = r_nose - cham
                    smb.add_quad(
                        _pt_local(st_e, st_n, st_fwd, st_right, ua, ra, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, ua, r_cham, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, ub, r_cham, z_top_b),
                        _pt_local(st_e, st_n, st_fwd, st_right, ub, ra, z_top_b),
                        top_mat,
                        uvs=uv_top,
                    )
                    if nosing_mat:
                        z_ch = z_top_b - cham
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, r_cham, z_top_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, r_nose, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_nose, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_cham, z_top_b),
                            nosing_mat,
                            uvs=uv_strip,
                        )
                        smb.add_quad(
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, r_nose, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_nose, z_bot_b),
                            _pt_local(st_e, st_n, st_fwd, st_right, ub, r_nose, z_ch),
                            _pt_local(st_e, st_n, st_fwd, st_right, ua, r_nose, z_ch),
                            riser_mat,
                            uvs=uv_strip,
                        )

            # 1) Segmented Granite Slabs on Exit A1 Top Entrance Landing (`u = -62.20..-60.45m`, raised +2.5mm to prevent plinth z-fighting!)
            l_slab_w = 1.14
            l_joint = 0.007
            z_land_top = z_plinth + 0.0025
            for row_i, (lua, lub) in enumerate(((-62.20, -61.34), (-61.333, -60.45))):
                r_cur_l = r_ne_limit
                s_idx = 0
                stag = 0.57 if (row_i % 2 == 1) else 0.0
                if stag > 0:
                    _add_granite_slab_block(
                        lua, lub, r_cur_l, r_cur_l + stag - l_joint,
                        z_plinth - 0.015, z_land_top,
                        "a1_step_granite_m2", "a1_step_granite_m2", None, None,
                        tile_seed=row_i * 31 + 3,
                    )
                    r_cur_l += stag
                while r_cur_l < 12.40 - 0.05:
                    rb_l = min(12.40, r_cur_l + l_slab_w - l_joint)
                    tmat = "a1_step_granite_m2_var" if ((s_idx + row_i) % 3 == 1) else "a1_step_granite_m2"
                    _add_granite_slab_block(
                        lua, lub, r_cur_l, rb_l,
                        z_plinth - 0.015, z_land_top,
                        tmat, tmat, None, None,
                        tile_seed=row_i * 29 + s_idx * 7,
                    )
                    r_cur_l += l_slab_w
                    s_idx += 1

            # 2) 5 Stepped Granite Courses (`k = 1..5`): solid dark mortar sub-core + individual staggered chamfered blocks!
            slab_mod = 1.14
            joint_g = 0.008
            for k in range(1, num_steps + 1):
                out_ext = k * step_tread
                prev_ext = (k - 1) * step_tread
                z_step_top = z_plinth - (k - 1) * step_rise
                z_step_bot = z_step_top - step_rise
                u_front = -(62.20 + out_ext)
                u_back = -(62.20 + prev_ext) + 0.03
                r_hi = 12.40 + out_ext
                r_prev_hi = 12.40 + prev_ext

                # Recessed dark mortar core (`6mm` inset from block faces so every 8mm joint has deep dark shadow!)
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    (-30.0 + (u_front + 0.006)) * 0.5, (r_ne_limit + (r_hi - 0.006)) * 0.5, 0.0,
                    abs(-30.0 - (u_front + 0.006)), (r_hi - 0.006) - r_ne_limit, z_step_top - 0.005,
                    "a1_step_joint_mortar",
                )

                # Front NW-facing staggered granite step blocks (`r = r_ne_limit .. r_hi`)
                stagger = ((k % 2) * 0.57) + ((k % 3) - 1) * 0.09
                r_pos = r_ne_limit
                b_idx = 0
                if stagger > 0.12:
                    _add_granite_slab_block(
                        u_front, u_back, r_pos, r_pos + stagger - joint_g,
                        z_step_bot, z_step_top,
                        "a1_step_granite_m2", "a1_step_granite_m2_var", "a1_step_nosing_m2", "a1_step_riser_worn_m2",
                        tile_seed=k * 19 + 5,
                        nosing_dir="-u",
                    )
                    r_pos += stagger
                while r_pos < r_hi - 0.06:
                    rb_blk = min(r_hi, r_pos + slab_mod - joint_g)
                    if r_hi - rb_blk < 0.22:
                        rb_blk = r_hi
                    in_walk_zone = (-3.6 <= 0.5 * (r_pos + rb_blk) <= +3.8)
                    use_var = ((b_idx + k) % 3 == 0) or (in_walk_zone and (b_idx + k) % 2 == 0)
                    t_mat = "a1_step_granite_m2_var" if use_var else "a1_step_granite_m2"
                    r_mat = "a1_step_granite_m2_var" if in_walk_zone else t_mat
                    _add_granite_slab_block(
                        u_front, u_back, r_pos, rb_blk,
                        z_step_bot, z_step_top,
                        t_mat, r_mat, "a1_step_nosing_m2", "a1_step_riser_worn_m2",
                        tile_seed=k * 23 + b_idx * 11,
                        nosing_dir="-u",
                    )
                    r_pos = rb_blk + joint_g
                    b_idx += 1

                # SW corner return segmented granite step blocks (`u = u_back .. -30.0m`, `r = r_prev_hi .. r_hi`)
                u_pos = u_back
                sb_idx = 0
                while u_pos < -30.0 - 0.06:
                    ub_blk = min(-30.0, u_pos + slab_mod - joint_g)
                    t_mat = "a1_step_granite_m2_var" if ((sb_idx + k) % 3 == 1) else "a1_step_granite_m2"
                    _add_granite_slab_block(
                        u_pos, ub_blk, r_prev_hi - 0.03, r_hi,
                        z_step_bot, z_step_top,
                        t_mat, t_mat, "a1_step_nosing_m2", None,
                        tile_seed=k * 17 + sb_idx * 5,
                        nosing_dir="+r",
                    )
                    u_pos = ub_blk + joint_g
                    sb_idx += 1
        else:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_apron_mid, (r_ne_limit + 12.40) * 0.5, 0.0,
                apron_len, 12.40 - r_ne_limit, z_plinth,
                "plaza_granite_light",
                side_material="curb_granite",
            )
            for k in range(1, num_steps + 1):
                out_ext = k * step_tread
                z_step_top = z_plinth - (k - 1) * step_rise
                u_lo = min(end_sign * 30.0, end_sign * (62.20 + out_ext))
                u_hi = max(end_sign * 30.0, end_sign * (62.20 + out_ext))
                r_hi = 12.40 + out_ext
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    (u_lo + u_hi) * 0.5, (r_ne_limit + r_hi) * 0.5, 0.0,
                    u_hi - u_lo, r_hi - r_ne_limit, z_step_top,
                    "curb_granite",
                    top_material="plaza_granite_light",
                )

    for u_hr in (-51.5, +51.5):
        for r_post, z_post in ((12.50, z_plinth), (13.30, z_plinth - 0.30), (14.05, z_ground + 0.06)):
            pe, pn, _ = _pt_local(st_e, st_n, st_fwd, st_right, u_hr, r_post, 0.0)
            smb.add_cylinder(pe, pn, z_post, 0.03, 0.03, 0.90, "metal_silver_clad", segments=6)

    # -------------------------------------------------------------------------
    # 2B. Interior Train-Portal Liner, Recessed Skylight Deck & Under-Viaduct Entrances
    # -------------------------------------------------------------------------
    inner_len = st_len - 1.70
    inner_w = st_w - 1.24

    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        0.0, 0.0, z_bot, inner_len - 2.0, portal_w + 0.3, 0.65,
        "concrete_dark",
        bottom=True,
    )
    for end_sign in (-1.0, 1.0):
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            end_sign * (st_hl - 8.80), 0.0, z_portal_lintel - 0.25, 16.0, portal_w + 0.4, z_roof - 0.40 - (z_portal_lintel - 0.25),
            "station_body_grey",
            bottom=True,
        )
        # Dark interior portal shadow walls & lower web-pocket baffles (prevents tiny sky slivers peeking beside girder web in C-near!)
        for side in (-1.0, 1.0):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                end_sign * (st_hl - 8.80), side * (portal_w * 0.5 - 0.15), z_bot - 0.10, 16.0, 0.35, z_portal_lintel - z_bot + 0.20,
                "concrete_dark",
            )
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            end_sign * (st_hl - 14.50), 0.0, z_bot - 0.10, 0.45, portal_w + 0.4, z_portal_lintel - z_bot + 0.20,
            "concrete_dark",
        )
        for side in (-1.0, 1.0):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                end_sign * (st_hl - 1.05), side * (portal_w * 0.5 - 0.20), z_bot - 0.05, 1.40, 0.42, z_portal_lintel - z_bot + 0.15,
                "portal_metal_dark",
            )
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            end_sign * (st_hl - 1.05), 0.0, z_portal_lintel - 0.35, 1.40, portal_w + 0.4, 0.38,
            "portal_metal_dark",
            bottom=True,
        )

    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        0.0, 0.0, z_roof - 0.55, inner_len, inner_w, 0.22,
        "station_body_grey",
        top_material="metal_silver_clad",
    )

    refine = bool(cfg.get("a1_refine"))
    _add_under_viaduct_entrance(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        end_sign=-1.0, st_hl=st_hl, z_plinth=z_plinth, z_girder_bot=z_bot, is_a1=True, refine=refine,
    )
    _add_under_viaduct_entrance(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        end_sign=+1.0, st_hl=st_hl, z_plinth=z_plinth, z_girder_bot=z_bot, is_a1=False,
    )
    _add_side_flank_entrance(smb, st_e, st_n, st_bearing, st_fwd, st_right, u_center=-44.0, z_plinth=z_plinth,
                             show_boards=not cfg.get("a1_street_r05"))
    _add_side_flank_entrance(smb, st_e, st_n, st_bearing, st_fwd, st_right, u_center=+44.0, z_plinth=z_plinth)

    # -------------------------------------------------------------------------
    # 2C. ZONE 1 — NW Portal End Wall (`u = -61.0m`): Real 3D Vertical Louvers + Separated Glass Curtain Wall + 3D `荣京东街`
    # -------------------------------------------------------------------------
    u_nw_louv = -(st_hl - 0.13)
    if refine:
        # R02 Batch 2 (`02-glass`):
        # 1) NO solid `brick_red_trim` red backing board behind A1's left/right wing grilles!
        # 2) Recessed curtain wall (`u = -(st_hl - 0.42)`) separated by a genuine 0.19m air gap behind `0.130m`-pitch red blades:
        #    - Dark aluminum vertical curtain-wall mullions (`portal_metal_dark`) & inner silver pressure strips (`igu_spacer_silver`)
        #    - Lower tier (`z_plinth..4.26m`): clear-tinted reflective glass (`arch_glass_clear`) over real 3D corner interior rooms!
        #    - Upper tier (`4.34..12.42m`): translucent reflective frosted curtain-wall glass (`arch_glass_transom_coat` + frosted plenum)
        #      on the left wing (`03_left_right_grilles.png`), and recessed dark-mullion + frosted-slot curtain wall on the right wing (`03b_right_grille.png`)!
        cw_u_mull = -(st_hl - 0.41)
        cw_u_glass = -(st_hl - 0.43)
        cw_u_plenum = -(st_hl - 0.58)
        cw_r_posts = (5.24, 6.38, 7.52, 8.66, 9.80, 10.92)

        for side in (-1.0, 1.0):
            # Curtain-wall vertical mullions & horizontal transoms behind red louvers
            for r_mp in cw_r_posts:
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    cw_u_mull, side * r_mp, z_plinth, 0.06, 0.075, 12.45 - z_plinth,
                    "portal_metal_dark",
                )
            for z_tr, h_tr in ((z_plinth + 0.02, 0.05), (2.36, 0.065), (4.26, 0.085), (6.24, 0.075), (9.20, 0.075), (12.40, 0.08)):
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    cw_u_mull, side * 8.08, z_tr, 0.06, 5.76, h_tr,
                    "portal_metal_dark",
                )

            # Per-bay separated glass panes + inner silver IGU spacer beads
            for b_i in range(len(cw_r_posts) - 1):
                ra_w = min(side * (cw_r_posts[b_i] + 0.042), side * (cw_r_posts[b_i + 1] - 0.042))
                rb_w = max(side * (cw_r_posts[b_i] + 0.042), side * (cw_r_posts[b_i + 1] - 0.042))
                rm_w = 0.5 * (ra_w + rb_w)
                pw_w = rb_w - ra_w

                # Lower clear reflective glass (`z_plinth + 0.07 .. 4.25m`, split by sub-transom at `2.36m`)
                for z_la, z_lb in ((z_plinth + 0.07, 2.35), (2.43, 4.25)):
                    q0 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, ra_w, z_la)
                    q1 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, rb_w, z_la)
                    q2 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, rb_w, z_lb)
                    q3 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, ra_w, z_lb)
                    smb.add_quad(q0, q1, q2, q3, "arch_glass_clear", uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
                    for r_sp in (ra_w + 0.015, rb_w - 0.015):
                        _add_local_box(
                            smb, st_e, st_n, st_bearing, st_fwd, st_right,
                            cw_u_glass + 0.04, r_sp, z_la, 0.05, 0.022, z_lb - z_la,
                            "igu_spacer_silver",
                        )

                # Upper frosted reflective curtain-wall glass (`4.35 .. 12.40m`)
                for z_ua, z_ub in ((4.35, 6.23), (6.32, 9.19), (9.28, 12.39)):
                    q0 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, ra_w, z_ua)
                    q1 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, rb_w, z_ua)
                    q2 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, rb_w, z_ub)
                    q3 = _pt_local(st_e, st_n, st_fwd, st_right, cw_u_glass, ra_w, z_ub)
                    smb.add_quad(q0, q1, q2, q3, "arch_glass_wing_frosted", uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
                    for r_sp in (ra_w + 0.015, rb_w - 0.015):
                        _add_local_box(
                            smb, st_e, st_n, st_bearing, st_fwd, st_right,
                            cw_u_glass - 0.015, r_sp, z_ua, 0.03, 0.022, z_ub - z_ua,
                            "igu_spacer_silver",
                        )
                    _add_local_box(
                        smb, st_e, st_n, st_bearing, st_fwd, st_right,
                        cw_u_plenum, rm_w, z_ua - 0.01, 0.06, pw_w + 0.02, z_ub - z_ua + 0.02,
                        "glass_frosted_plenum_wing",
                    )

            # Real 3D Ground-Floor Behind-Glass Corner Rooms (`玻璃后室内空间`, `u = -60.45..-55.60m, |r| = 5.25..10.55m`)
            rm_u_mid = -58.00
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                rm_u_mid, side * 7.90, z_plinth - 0.04, 5.00, 5.40, 0.05,
                "plaza_granite_light",
            )
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                rm_u_mid, side * 7.90, 4.18, 5.00, 5.40, 0.14,
                "concrete_medium",
                bottom=True,
            )
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -55.55, side * (7.52 if side<0 and cfg.get("a1_street_r20") else 7.90),
                z_plinth, 0.24, 4.64 if side<0 and cfg.get("a1_street_r20") else 5.40, 3.45,
                "concrete_light" if side > 0 else "concrete_medium",
            )
            # Interior structural pier inside corner glass room (gives clear 3D parallax behind lower louvers!)
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -57.65, side * 6.55, z_plinth, 0.58, 0.58, 3.42,
                "concrete_light",
            )
            if side < 0:
                # Left wing behind-glass features (`03_left_right_grilles.png`): ochre equipment booth & twin fluorescent ceiling tubes!
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    -58.15, -8.55, z_plinth, 1.35, 1.85, 2.28,
                    "wing_room_kiosk_ochre",
                )
                for u_tube in (-58.65, -58.95):
                    _add_local_box(
                        smb, st_e, st_n, st_bearing, st_fwd, st_right,
                        u_tube, -9.15, 3.16, 0.10, 0.92, 0.045,
                        "foyer_daylight_well",
                        bottom=True,
                    )
            else:
                # Right wing behind-glass bright daylit inner wall & stainless equipment rail (`03b_right_grille.png`)
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    -57.85, +8.45, z_plinth, 0.95, 1.65, 2.15,
                    "concrete_light",
                )

        # High frieze above 12.45m (only visible in distant views A/A-near/C, never in fit64/right2m)
        for side in (-1.0, 1.0):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -(st_hl - 0.36), side * 8.10, z_portal_lintel, 0.16, 5.60, z_roof - 0.12 - z_portal_lintel,
                "brick_red_trim",
            )
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            -(st_hl - 0.36), 0.0, z_portal_lintel, 0.16, portal_w + 0.2, z_roof - 0.12 - z_portal_lintel,
            "brick_red_trim",
        )

        # Near-view A1 dedicated `0.122m` modular aluminum baffle pitch (`28mm x 48mm` slender fin profile):
        # Gives ~8.9px period on left wing AND ~4.2px period on right wing WITH real 52-deg oblique lateral see-through (`侧向透空`)!
        nw_pitch = 0.122
        nw_blade_w = 0.028
        nw_blade_d = 0.048
        u_blade_c = -(st_hl - 0.18)
        grille_antimoire = bool(cfg and cfg.get("a1_grille_mode") == "g1_antimoire")
        louver_mat = "station_louver_red_clean" if grille_antimoire else "station_louver_red"
        for side in (-1.0, 1.0):
            for z_tie, h_tie in ((z_plinth + 0.015, 0.050), (4.26, 0.070), (6.24, 0.055), (9.20, 0.055), (12.40, 0.070)):
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    -(st_hl - 0.24), side * 8.10, z_tie, 0.05, 5.72, h_tie,
                    louver_mat,
                )
        # Right-wing lower window heads (`z = 3.06m`, `03b_right_grille.png`)
        r_win_bays = ((5.60, 6.08), (6.51, 6.99), (7.42, 7.90), (8.46, 8.94), (9.37, 9.85), (10.28, 10.64))
        for rwa, rwb in r_win_bays:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -(st_hl - 0.22), +0.5 * (rwa + rwb), 3.04, 0.06, rwb - rwa + 0.04, 0.045,
                louver_mat,
            )

        for side in (-1.0, 1.0):
            r_cur = 5.26
            fin_idx = 0
            while r_cur <= st_hw - 0.02:
                r_pos = side * r_cur
                cuts_end: list[tuple[float, float]] = []
                if side > 0:
                    if any(rwa <= r_cur <= rwb for rwa, rwb in r_win_bays):
                        cuts_end.append((z_plinth, 3.06))
                    # Stepped upper frosted-glass reveal slots above `z = 6.50m` (`03b_right_grille.png` top margin)
                    if fin_idx in (6, 13, 19, 25, 31, 37, 43):
                        cuts_end.append((6.50, 8.10))
                for zlo, zhi in _subtract_intervals(z_plinth, z_portal_lintel, cuts_end):
                    _add_local_box(
                        smb, st_e, st_n, st_bearing, st_fwd, st_right,
                        u_blade_c, r_pos, zlo, nw_blade_d, nw_blade_w, zhi - zlo,
                        louver_mat,
                    )
                    if grille_antimoire and side < 0:
                        # Recessed narrower (22mm) inner baffle flange behind left-wing 28mm blade:
                        # Invisible at fit64/right2m/A1 (<18 deg), see-through at C-near/walk_783 (<42 deg),
                        # and physically closes sub-pixel luma-200 frosted slits at >42.5 deg (walk 600..700 & C)!
                        _add_local_box(
                            smb, st_e, st_n, st_bearing, st_fwd, st_right,
                            -(st_hl - 0.233), r_pos, zlo, 0.058, 0.022, zhi - zlo,
                            "station_louver_red_baffle",
                        )
                r_cur += nw_pitch
                fin_idx += 1

        # High frieze louvers above 12.45m (Nyquist-safe 0.24m pitch for far views A / A-near / C)
        r_cur = -10.88
        while r_cur <= 10.88 + 0.01:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_nw_louv, r_cur, z_portal_lintel, 0.22, 0.068, z_roof - z_portal_lintel,
                "station_louver_red",
            )
            r_cur += 0.24
    else:
        for side in (-1.0, 1.0):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -(st_hl - 0.42), side * 8.15, z_plinth, 0.18, 5.40, 3.60,
                "transom_glass_frosted",
            )
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                -(st_hl - 0.36), side * 8.15, 4.35, 0.16, 5.50, z_roof - 0.12 - 4.35,
                "brick_red_trim",
            )
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            -(st_hl - 0.36), 0.0, z_portal_lintel, 0.16, portal_w + 0.2, z_roof - 0.12 - z_portal_lintel,
            "brick_red_trim",
        )
        nw_pitch = 0.46
        nw_blade_w = 0.15
        for side in (-1.0, 1.0):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_nw_louv, side * 8.18, 4.06, 0.24, 5.58, 0.11,
                "station_louver_red",
            )
        for side in (-1.0, 1.0):
            r_cur = 5.40
            while r_cur <= st_hw + 0.02:
                r_pos = side * r_cur
                cuts_end = []
                if side > 0 and ((6.20 <= r_cur <= 6.80) or (7.70 <= r_cur <= 8.30) or (9.20 <= r_cur <= 9.80)):
                    cuts_end.append((z_plinth, 2.52))
                for zlo, zhi in _subtract_intervals(z_plinth, z_roof, cuts_end):
                    _add_local_box(
                        smb, st_e, st_n, st_bearing, st_fwd, st_right,
                        u_nw_louv, r_pos, zlo, 0.26, nw_blade_w, zhi - zlo,
                        "station_louver_red",
                    )
                r_cur += nw_pitch
        r_cur = -5.06
        while r_cur <= 5.06 + 0.01:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_nw_louv, r_cur, z_portal_lintel, 0.26, nw_blade_w, z_roof - z_portal_lintel,
                "station_louver_red",
            )
            r_cur += nw_pitch

    # Far SE Portal End Wall (`u = +61.0m`): clean mip-filtered `station_louver_red_far` + 3D `荣京东街` letters
    for side in (-1.0, 1.0):
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            +(st_hl - 0.16), side * 8.18, z_plinth, 0.32, 5.64, z_roof - z_plinth,
            "station_louver_red_far",
        )
    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        +(st_hl - 0.16), 0.0, z_portal_lintel, 0.32, portal_w + 0.2, z_roof - z_portal_lintel,
        "station_louver_red_far",
    )

    for end_sign in (-1.0, 1.0):
        out_brg = (st_bearing + (180.0 if end_sign < 0 else 0.0)) % 360.0
        ch_e, ch_n, _ = _pt_local(st_e, st_n, st_fwd, st_right, end_sign * st_hl, 0.0, 0.0)
        _add_3d_channel_text(
            smb,
            ch_e,
            ch_n,
            cz=13.95,
            facing_bearing_deg=out_brg,
            text="荣京东街",
            total_width=7.00,
            total_height=1.54,
            depth=0.24,
        )

    # -------------------------------------------------------------------------
    # 2D. ZONE 2 — Nearest NW-SW Corner Bastion (`u = -61.0 .. -48.5m` on SW flank, `side = +1`):
    #     Bold wide-pitch (`0.66m`) 3D vertical louver fins over warm terracotta backing + 3D corner windows!
    # -------------------------------------------------------------------------
    bastion_u0 = -61.0
    bastion_u1 = -48.5
    bastion_wins = [
        (-57.6, -55.3, 9.50, 14.30),
        (-53.8, -52.4, 7.25, 14.30),
        (-51.2, -49.8, 7.25, 12.05),
    ]
    # Warm terracotta solid backing behind the 3D corner louvers (cut cleanly around the 3 corner windows!)
    # Lower solid backing (`z_plinth .. 7.25m`): continuous across `[-60.85 .. -48.5]`
    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        (-60.85 + bastion_u1) * 0.5, +10.74, z_plinth, bastion_u1 - (-60.85), 0.16, 7.25 - z_plinth,
        "brick_red_trim",
    )
    # Upper top backing (`14.30 .. z_roof`)
    _add_local_box(
        smb, st_e, st_n, st_bearing, st_fwd, st_right,
        (-60.85 + bastion_u1) * 0.5, +10.74, 14.30, bastion_u1 - (-60.85), 0.16, z_roof - 0.10 - 14.30,
        "brick_red_trim",
    )
    # Vertical terracotta pier strips between corner windows (`7.25 .. 14.30m`)
    for ua, ub in ((-60.85, -57.6), (-55.3, -53.8), (-52.4, -51.2), (-49.8, -48.5)):
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            (ua + ub) * 0.5, +10.74, 7.25, ub - ua, 0.16, 14.30 - 7.25,
            "brick_red_trim",
        )
    # Fill below window 1 (`-57.6..-55.3`, `7.25..9.50`) and above window 3 (`-51.2..-49.8`, `12.05..14.30`)
    _add_local_box(smb, st_e, st_n, st_bearing, st_fwd, st_right, (-57.6 - 55.3) * 0.5, +10.74, 7.25, 2.30, 0.16, 2.25, "brick_red_trim")
    _add_local_box(smb, st_e, st_n, st_bearing, st_fwd, st_right, (-51.2 - 49.8) * 0.5, +10.74, 12.05, 1.40, 0.16, 2.25, "brick_red_trim")

    # 3D recessed grey-framed windows in NW-SW corner bastion
    for wu0, wu1, wz0, wz1 in bastion_wins:
        _add_recessed_window_frame(smb, st_e, st_n, st_bearing, st_fwd, st_right, wu0, wu1, +1.0, wz0, wz1, r_outer=10.82, recess_d=0.40)

    # Bold 3D vertical terracotta-red louver fins across NW-SW corner bastion (`pitch = 0.66m`, `blade_w = 0.24m`)
    u_cur = bastion_u0 + 0.20
    while u_cur <= bastion_u1 - 0.10:
        cuts_b: list[tuple[float, float]] = []
        for wu0, wu1, wz0, wz1 in bastion_wins:
            if wu0 + 0.08 <= u_cur <= wu1 - 0.08:
                cuts_b.append((wz0, wz1))
        for zlo, zhi in _subtract_intervals(z_plinth, z_roof, cuts_b):
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                u_cur, +10.90, zlo, 0.24, 0.20, zhi - zlo,
                "station_louver_red",
            )
        u_cur += 0.66

    # -------------------------------------------------------------------------
    # 2E. ZONE 3 — Oblique Mid-to-SE SW Flank (`u = -48.5 .. +61.0m`) & Full NE Flank (`side = -1`):
    #     Sculpted 3D faceted/canted louver panels mapped with mip-filtered `station_louver_red_far`
    #     + 3D recessed window pockets + broad 7.5m architectural bay ribs (100% ZERO MOIRÉ!)
    # -------------------------------------------------------------------------
    for side in (-1.0, 1.0):
        if cfg.get("a1_street_r10") and side < 0:
            from .a1_r10_side import add_side
            add_side(smb,st_e,st_n,st_bearing,st_fwd,st_right,r20=bool(cfg.get("a1_street_r20")))
            continue
        u_flank_start = -48.5 if side > 0 else -61.0
        u_flank_end = +61.0

        # 1) SE corner bastion (`u = +48.5 .. +61.0`, and NW-NE corner bastion `u = -61.0 .. -48.5` on NE side)
        bastion_spans = [(+48.5, +61.0)]
        if side < 0:
            bastion_spans.insert(0, (-61.0, -48.5))
        for bu0, bu1 in bastion_spans:
            wall_base = 4.35 if bu0 < 0 and side < 0 and cfg.get("a1_street_r05") else z_plinth
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                (bu0 + bu1) * 0.5, side * 10.84, wall_base, bu1 - bu0, 0.32, z_roof - wall_base,
                "station_louver_red_far",
            )
            # Corner window pockets on SE bastion
            sgn = 1.0 if bu0 > 0 else -1.0
            for a0, a1, wz0, wz1 in ((50.0, 51.3, 7.25, 12.05), (52.5, 53.8, 7.25, 14.30), (55.3, 57.6, 9.50, 14.30)):
                wu_a = min(sgn * a0, sgn * a1)
                wu_b = max(sgn * a0, sgn * a1)
                _add_recessed_window_frame(smb, st_e, st_n, st_bearing, st_fwd, st_right, wu_a, wu_b, side, wz0, wz1, r_outer=11.01, recess_d=0.38)

        # 2) Main Faceted Flank (`u = -48.5 .. +48.5m`):
        #    a) Outward-canted lower-mid louver fold (`Z = 4.35 .. 9.20m`, flaring from r=10.96m at Z=9.20m out to r=11.54m at Z=4.35m!)
        _add_canted_louver_panel_segment(
            smb, st_e, st_n, st_fwd, st_right,
            u0=-48.5, u1=+48.5, side=side,
            z_lo=4.35, z_hi=9.20, r_top=10.96, r_bot=11.54, thickness=0.30,
            material="station_louver_red_far",
        )
        # Crisp dark shadow reveal strip at bottom soffit of the canted apron (`Z = 4.32m`)
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            0.0, side * 11.16, 4.28, 97.0, 0.72, 0.08,
            "portal_metal_dark",
            bottom=True,
        )

        #    b) Upper vertical louver tier (`Z = 9.20 .. 15.80m` at `r = +-10.82..10.98m`) with true 3D recessed window pockets!
        upper_wins: list[tuple[float, float, float, float]] = []
        u_bay = -48.0
        while u_bay <= 33.1:
            upper_wins.append((u_bay + 2.2, u_bay + 4.4, 9.65, 14.10))
            upper_wins.append((u_bay + 5.8, u_bay + 7.2, 9.65, 14.10))
            u_bay += 15.0

        # Build upper red-louver wall cleanly AROUND every window opening (zero coplanar overlap!)
        # Continuous sill band (`9.20..9.65m`) and continuous upper fascia band (`14.10..15.80m`)
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            0.0, side * 10.82, 9.20, 97.0, 0.30, 0.45,
            "station_louver_red_far",
        )
        _add_local_box(
            smb, st_e, st_n, st_bearing, st_fwd, st_right,
            0.0, side * 10.82, 14.10, 97.0, 0.30, z_roof - 14.10,
            "station_louver_red_far",
        )
        # Pier segments between windows (`9.65..14.10m`)
        cur_u = -48.5
        for wu0, wu1, wz0, wz1 in upper_wins:
            if wu0 > cur_u + 0.05:
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    (cur_u + wu0) * 0.5, side * 10.82, 9.65, wu0 - cur_u, 0.30, 14.10 - 9.65,
                    "station_louver_red_far",
                )
            _add_recessed_window_frame(smb, st_e, st_n, st_bearing, st_fwd, st_right, wu0, wu1, side, wz0, wz1, r_outer=10.97, recess_d=0.44)
            cur_u = wu1
        if 48.5 > cur_u + 0.05:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                (cur_u + 48.5) * 0.5, side * 10.82, 9.65, 48.5 - cur_u, 0.30, 14.10 - 9.65,
                "station_louver_red_far",
            )

        #    c) Ground-floor louver piers & recessed glazed concourse bays (`Z = z_plinth .. 4.35m`, `u = -48.5 .. +48.5m`)
        gf_openings: list[tuple[float, float]] = []
        if side > 0:
            gf_openings.append((-47.9, -40.1))  # SW Exit A2 portal
        u_bay = -36.0
        while u_bay <= 25.0:
            gf_openings.append((u_bay + 3.0, u_bay + 6.4))  # 3.4m recessed dark-framed ground window bay
            u_bay += 15.0
        if side > 0:
            gf_openings.append((+40.1, +47.9))  # SW Exit B2 portal
        gf_openings.sort()

        cur_u = -48.5
        for gu0, gu1 in gf_openings:
            if gu0 > cur_u + 0.05:
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    (cur_u + gu0) * 0.5, side * 10.80, z_plinth, gu0 - cur_u, 0.34, 4.35 - z_plinth,
                    "station_louver_red_far",
                )
            # For non-entrance ground window bays, add crisp recessed dark glass + grey frame
            if abs(gu0 - (-47.9)) > 0.2 and abs(gu0 - 40.1) > 0.2:
                _add_recessed_window_frame(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    gu0, gu1, side, z_plinth, 4.28, r_outer=10.97, recess_d=0.48,
                )
            cur_u = gu1
        if 48.5 > cur_u + 0.05:
            _add_local_box(
                smb, st_e, st_n, st_bearing, st_fwd, st_right,
                (cur_u + 48.5) * 0.5, side * 10.80, z_plinth, 48.5 - cur_u, 0.34, 4.35 - z_plinth,
                "station_louver_red_far",
            )

        #    d) Nyquist-safe 3D vertical red pilaster ribs every ~2.50m (`3.75m` / `2.50m` half-bay rhythm, >=10px wide at oblique distance!)
        #       Eliminates the `ST(u)=-48.5m` visual contrast seam by casting genuine raking 3D shadow relief across the SW flank
        #       while remaining 100% free of high-frequency Moiré rings!
        u_rib = -48.5
        rib_step = 2.50 if side > 0 else 5.00
        while u_rib <= 48.51:
            # Skip upper rib segment directly inside an upper window opening
            in_upper_win = any((wu0 + 0.05) < u_rib < (wu1 - 0.05) for wu0, wu1, _, _ in upper_wins)
            if not in_upper_win:
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_rib, side * 10.99, 9.20, 0.22, 0.14, z_roof - 9.20,
                    "station_louver_red",
                )
            else:
                # Sill & lintel rib stubs below and above window pocket
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_rib, side * 10.99, 9.20, 0.22, 0.14, 0.45,
                    "station_louver_red",
                )
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_rib, side * 10.99, 14.10, 0.22, 0.14, z_roof - 14.10,
                    "station_louver_red",
                )
            # Canted mid-fold 3D rib (`4.35..9.20m`)
            _add_canted_louver_panel_segment(
                smb, st_e, st_n, st_fwd, st_right,
                u0=u_rib - 0.11, u1=u_rib + 0.11, side=side,
                z_lo=4.35, z_hi=9.20, r_top=11.05, r_bot=11.63, thickness=0.16,
                material="station_louver_red",
            )
            # Ground-floor pier 3D rib (`z_plinth..4.35m`) outside ground openings
            in_gf_open = any((gu0 - 0.05) < u_rib < (gu1 + 0.05) for gu0, gu1 in gf_openings)
            if not in_gf_open:
                _add_local_box(
                    smb, st_e, st_n, st_bearing, st_fwd, st_right,
                    u_rib, side * 10.99, z_plinth, 0.22, 0.14, 4.35 - z_plinth,
                    "station_louver_red",
                )
            u_rib += rib_step

    if cfg.get("a1_street_r05"):
        from .a1_r05_facade import add_a1_r05_facade
        add_a1_r05_facade(smb, st_e, st_n, st_bearing, st_fwd, st_right, r10=cfg.get("a1_street_r10",False))

    station_obj = ir_dir / "meshes" / "rongjing_station.obj"
    if cfg.get("a1_street_r06"):
        from .a1_r06_surfaces import extract_windows
        if cfg.get("a1_street_r09"):
            # Reveal the diffuser and framing behind the clerestory.
            transom=smb._faces_by_mat.pop("arch_glass_transom_coat",[])
            smb._faces_by_mat["arch_glass_clear"].extend(transom)
        extract_windows(smb, ir_dir, "station")
    smb.export_obj(station_obj)
    station_spec = CustomMeshSpec(
        id="rongjing_station",
        obj_path="meshes/rongjing_station.obj",
        category="landmark",
        source="osm/way/165274259",
        materials=smb.materials_used,
    )
    return viaduct_spec, station_spec
