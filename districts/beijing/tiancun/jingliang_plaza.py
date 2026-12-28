"""Standalone single-load Jingliang Plaza (`京粮广场`, OSM `w679644066`) neighbor-cell constructor & conflict proposal.

Positioning & Azimuth Conflict Record (`BJ06-ports.md` & `assignment.json` for H05 `tiancun`):
  - Registered camera `W21_facade` sits at `(-17662.6, 1963.1)` inside cell `[-18, 1]`, only `36.9 m` south of
    `Y = 2000`, looking `28.77°` (`[-14.23°, +71.77°]` NNW to ENE).
  - True OSM footprint of Jingliang Plaza (`w679644066`: `[(-17838.99, 2235.09), (-17838.44, 2046.61),
    (-17774.16, 2044.98), (-17773.62, 2232.91)]`) lies **100.000% inside north neighbor cell `[-18, 2]`**,
    fronting Hanhe Rd / Xingjisi Auxiliary Rd (`旱河路/行集寺路辅路 w169692399`) on its WEST edge `X ~ -17838.7`
    (confirmed by the street caption `行集寺路辅路` and Baidu mini-map in `W21_facade`).
  - Relative to the registered eye `(-17662.6, 1963.1)`, `w679644066` spans azimuth **`-64.60°` to `-22.37°`
    (`295.4°–337.6°` NW)** — completely outside the registered `[-14.23°, +71.77°]` view cone!
  - Rule compliance:
      1. NEVER drag/shift Jingliang Plaza southeast into `[-18, 1]`, and NEVER rotate/alter `Ref_W21_facade`.
      2. H05 `core` builds the true Tiancun Rd (`田村路`) & Hanhe Rd (`旱河路`) intersection and genuine
         Tiancun Rd residential-commercial frontage (`田村路住商`) strictly inside `[-18, 1]`.
      3. This module provides `build_jingliang_plaza_world(ir, target_scope)` at the exact unshifted `w679644066`
         coordinates in `[-18, 2]` for single-owner neighbor-cell assignment by Agent 1.
"""

from __future__ import annotations

from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

JINGLIANG_OSM = [
    (-17838.99, 2235.09),
    (-17838.44, 2046.61),
    (-17774.16, 2044.98),
    (-17773.62, 2232.91),
]


def jingliang_palette(ir, prefix: str = "JLP_W_") -> dict:
    return {
        "louver_grey": ir.mat(f"{prefix}LouverGrey", "#6c7279", kind="metal", rough=0.44, metal=0.38),
        "zigzag_blue": ir.mat(f"{prefix}ZigzagBlue", "#1c54a8", kind="paint", rough=0.36, metal=0.16),
        "frame_silver": ir.mat(f"{prefix}FrameSilver", "#c7ccd1", kind="metal", rough=0.34, metal=0.52),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#b9b3a7", rough=0.68),
        "mall_glass": ir.mat(f"{prefix}MallGlass", "#384e5c", kind="facade_glass", rough=0.08, metal=0.18),
        "hehegu_red": ir.mat(f"{prefix}HeheguRed", "#a82622", kind="paint", rough=0.40, emit=0.22),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f2f1ec", rough=0.35, emit=0.30),
    }


def build_jingliang_plaza_world(
    ir,
    target_scope,
    *,
    scope_origin_xy: tuple[float, float] = (0.0, 0.0),
    clip_y_max: float | None = None,
) -> dict:
    """Build Jingliang Plaza (`w679644066`) at exact unshifted ENU coordinates in cell `[-18, 2]`.

    Models the west Hanhe Rd (`行集寺路辅路`) commercial facade documented in `W21_facade`:
    grey horizontal-louver curtain wall, cobalt-blue zig-zag architectural band, glazed SW/NW anchor
    corners, and 1F commercial dining podium (`和合谷` & retail bays).
    """
    p = jingliang_palette(ir)
    ox, oy = scope_origin_xy
    y_lim = 1e9 if clip_y_max is None else float(clip_y_max)
    clip_rect = sbox(-1e6, -1e6, 1e6, y_lim)

    poly = Polygon(JINGLIANG_OSM).intersection(clip_rect)
    if poly.is_empty:
        return p

    loc = translate(poly, xoff=-ox, yoff=-oy)
    target_scope.extrude_shapely(loc, 0.14, 5.20, wall_mat=p["podium_stone"], top_mat=p["podium_stone"])
    target_scope.extrude_shapely(loc.buffer(-0.20), 5.20, 17.60, wall_mat=p["louver_grey"], top_mat=p["frame_silver"])
    target_scope.extrude_shapely(loc, 17.60, 18.20, wall_mat=p["frame_silver"], top_mat=p["frame_silver"])

    # Signature cobalt-blue zig-zag band & 1F red dining fascia along the West Hanhe Rd facade (`X = -17838.6`)
    y_end = min(y_lim - 0.5, 2232.0)
    if y_end > 2052.0:
        span_y = y_end - 2048.0
        mid_y = 0.5 * (2048.0 + y_end)
        wx_w = -17838.65
        target_scope.box((wx_w - ox, mid_y - oy, 4.15), (0.35, span_y - 2.0, 0.95), p["hehegu_red"])
        target_scope.box((wx_w - ox, mid_y - oy, 11.20), (0.28, span_y - 4.0, 2.20), p["zigzag_blue"])
        # Glazed SW anchor corner (`(-17838.4, 2046.6 .. 2064.0)`, `Z = 5.2..21.5 m`)
        sw_end = min(y_end, 2064.0)
        target_scope.box((-17830.0 - ox, 0.5 * (2046.8 + sw_end) - oy, 11.0), (17.0, sw_end - 2046.8, 21.6), p["mall_glass"])

    return p
