"""Standalone single-load cross-tile placement proposal & world builder for Huaifang Wanda Plaza (`w705955724`).

Conflict Analysis & Single-Ownership Proposal (`BJ06-ports.md` & `BJ06.md`):
  1. Registered `S17_facade` (`2023-01-06`, eye `(-8335.2, -10769.4)`, heading `176.0 deg`, HFOV `86.0 deg` -> `133..219 deg`)
     shows the silver-grey horizontal-louver & terracotta-red folded facade of Beijing Huaifang Wanda Plaza (`北京槐房万达广场`)
     and `槐房金街` from `"槐房南路"` (visible in bottom-right Baidu UI caption & mini-map).
  2. In `outputs/beijing_city/source.sqlite`, Huaifang Wanda Plaza (`OSM w705955724`, 4 levels) spans:
       `bounds = [-8214.01, -10967.20, -7940.02, -10729.72]`
       - `73.875%` area inside cell `[-9, -11]` (F05 `xingong`, `X <= -8000`)
       - `26.125%` area inside east neighbor cell `[-8, -11]` (`X > -8000`, extending to `-7940.02`)
     From registered `S17_facade` `(-8335.2, -10769.4)`, `w705955724` subtends azimuth `78.69..130.19 deg` (centroid `103.51 deg`),
     which has **ZERO overlap** with the registered `133..219 deg` frustum (`S17_facade` XY was mis-registered ~240 m west onto
     Huaifang West Rd instead of Huaifang South Rd `w764589053` around `(-8085, -10718)` looking `176 deg` South at the `Y ≈ -10730.5`
     north entrance!).
  3. Meanwhile, Xingong Subway Station center node `n1080681418` lies at `(-8293.07, -11029.94)` in south neighbor cell `[-9, -12]`.
  4. Per `BJ06.md` & `BJ06-ports.md`:
     - We do NOT rotate `Ref_S17_facade` by `72.49 deg`, do NOT translate Wanda west to `(-8335, -10810)`, and do NOT slice/duplicate
       Wanda at `X = -8000.0` inside F05 `core`.
     - Instead, this module exposes `WANDA_PLACEMENT_PROPOSAL` and `build_huaifang_wanda_world(ir, world_root)` so Agent 1
       can load Wanda **ONCE** across `[-9, -11]` + `[-8, -11]` at its true OSM `w705955724` footprint once `BD_004` `F05-XG`
       verifies which entrance faces Huaifang South Rd vs Huaifang West Rd.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display

WANDA_OSM_WAY = "w705955724"

WANDA_FOOTPRINT_ENU = (
    (-8214.01, -10752.22),
    (-8213.03, -10851.51),
    (-8102.20, -10850.43),
    (-8101.06, -10967.20),
    (-7967.58, -10965.91),
    (-7967.72, -10950.19),
    (-7940.02, -10949.94),
    (-7941.71, -10772.08),
    (-7978.52, -10729.72),
    (-8145.08, -10731.37),
    (-8144.89, -10751.54),
)

WANDA_PLACEMENT_PROPOSAL = {
    "osm_way": WANDA_OSM_WAY,
    "name": "北京槐房万达广场",
    "cells": {"[-9,-11]": 0.73875, "[-8,-11]": 0.26125},
    "recommended_owner": "Agent 1 cross-tile join (`[-9,-11]` primary + `[-8,-11]` east span, single-load world call)",
    "world_anchor_xy": [-8062.0, -10730.5],
    "north_facade_road": "槐房南路 (OSM w764589053, Y ≈ -10721.8 .. -10716.9)",
    "west_arterial_road": "槐房西路 (OSM w1301437532, X ≈ -8319.9 .. -8300.9)",
    "subway_center_node": {"osm": "n1080681418", "xy_m": [-8293.07, -11029.94], "cell": [-9, -12]},
    "conflict_note": (
        "S17_facade registered at (-8335.2,-10769.4) heading 176.0 deg (frustum 133..219 deg) has zero overlap "
        "with w705955724 (azimuth 78.69..130.19 deg); UI caption in S17_facade reads '槐房南路', indicating the "
        "photo looks ~176 deg South from Huaifang South Rd into Wanda's north facade rather than from Huaifang West Rd."
    ),
    "pending_verification": "BD_004 F05-XG pair to confirm north vs west entrance orientation and subway exit positions",
}


def build_huaifang_wanda_world(ir, world_root, *, shop_index_base: int = 100) -> dict:
    """Single-load world-coordinate builder for Huaifang Wanda Plaza (`w705955724`) across `[-9,-11]` & `[-8,-11]`.

    Uses shape evidence from `S17_facade` (silver-grey horizontal louver brow, terracotta-red folded corner volume,
    diamond-lattice entrance portal, glass curtain wall, and `槐房金街` commercial wing) anchored on true OSM `w705955724`.
    NOT invoked inside single-tile F05 `core` (which must stay <= X=-8000.0).
    """
    p = {
        "louver_silver": ir.mat("XG_Wanda_SilverLouver", "#b9c0c8", kind="metal", rough=0.34, metal=0.58),
        "terracotta": ir.mat("XG_Wanda_TerracottaFold", "#9e5540", kind="plain", rough=0.58),
        "diamond_white": ir.mat("XG_Wanda_DiamondWhite", "#d8dce2", kind="plain", rough=0.48),
        "curtain_glass": ir.mat("XG_Wanda_CurtainGlass", "#4d6475", kind="facade_glass", rough=0.08),
        "clear_glass": ir.mat("XG_Wanda_EntryGlass", "#3d5463", kind="glass", rough=0.07),
        "dark_mullion": ir.mat("XG_Wanda_DarkFrame", "#23272c", kind="metal", rough=0.38, metal=0.48),
        "interior_wall": ir.mat("XG_Wanda_InteriorWall", "#36312c", kind="plain", rough=0.78),
        "warm_light": ir.mat("XG_Wanda_WarmLight", "#f5e3c2", kind="plain", rough=0.36, emit=0.55),
        "sign_red": ir.mat("XG_Wanda_SignRed", "#a52a28", kind="paint", rough=0.42),
    }

    # Main 4-level mall envelope on true OSM `w705955724` polygon (`Z = 0.16..21.8 m`)
    world_root.prism(WANDA_FOOTPRINT_ENU, 0.16, 14.20, p["curtain_glass"])
    world_root.prism(WANDA_FOOTPRINT_ENU, 14.20, 21.80, p["louver_silver"])

    # Signature North Facade (`Y ≈ -10730.5`, facing `槐房南路` as seen in `S17_facade`!):
    # Terracotta-red folded right-west corner projection + diamond-grid left portal + 2 entrance displays
    world_root.box((-8098.0, -10730.2, 11.2), (38.0, 3.2, 10.4), p["terracotta"])
    world_root.box((-8034.0, -10730.0, 5.4), (32.0, 2.4, 10.4), p["diamond_white"])
    tones = (p["sign_red"], p["terracotta"], p["louver_silver"], p["diamond_white"])
    for idx, wx_e in enumerate((-8068.0, -8054.0)):
        storefront_display(
            world_root.child((wx_e, -10731.2, 0.18), math.pi),
            3.60,
            shop_index_base + idx,
            p["dark_mullion"],
            p["warm_light"],
            p["diamond_white"],
            tones,
            clear_depth=2.40,
        )
    return p
