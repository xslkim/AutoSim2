"""Unique `core` constructor for OCT Grand Theatre (`华侨城大剧院`, OSM `w630718939`) in BJ08 C14 `jinchan-north`.

Strictly inside cell `[3, -5]` world ENU bounds `[3000, -5000, 4000, -4000]`.
Loaded once in `C14` `core` (`build_blocks`), never duplicated in `C14` `context` or `C13` `core`.
"""
from __future__ import annotations


def build_oct_theatre_unique(ir, world_root, p: dict[str, int]) -> None:
    """Build OCT Grand Theatre (`w630718939`) faceted metallic shells, flytower, glazed lobby & signage."""
    # Stepped granite podium plinth matching the real OSM `w630718939` outline (`X in [3012, 3112], Y in [-4999.4, -4886]`)
    world_root.box((3068.0, -4954.0, 0.45), (96.0, 88.0, 0.90), p["stone_plinth"])
    world_root.box((3076.0, -4993.5, 0.42), (48.0, 11.2, 0.84), p["stone_plinth"])

    shells = (
        (3082.0, -4964.0, 58.0, 48.0, 22.8),
        (3052.0, -4950.0, 52.0, 44.0, 24.2),
        (3104.0, -4980.0, 30.0, 32.0, 17.6),
        (3056.0, -4908.0, 54.0, 38.0, 20.4),  # Northern auditorium wing (`Y in [-4927, -4889]` per OSM `w630718939`!)
    )
    for sx, sy, wx, wy, zt in shells:
        pts_b = [
            (sx - 0.5 * wx, sy - 0.5 * wy, 0.85),
            (sx + 0.5 * wx, sy - 0.5 * wy, 0.85),
            (sx + 0.5 * wx, sy + 0.5 * wy, 0.85),
            (sx - 0.5 * wx, sy + 0.5 * wy, 0.85),
            (sx - 0.44 * wx, sy - 0.43 * wy, zt),
            (sx + 0.54 * wx, sy - 0.44 * wy, zt - 1.2),
            (sx + 0.48 * wx, sy + 0.46 * wy, zt),
            (sx - 0.46 * wx, sy + 0.46 * wy, zt),
        ]
        world_root.mesh(
            pts_b,
            ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)),
            p["oct_silver"],
        )
        # East & South/North recessed dark-glass curtain-wall lobbies
        world_root.box((sx + 0.50 * wx - 0.3, sy, 4.1), (0.8, 0.72 * wy, 6.4), p["oct_glass"])
        world_root.box((sx, sy - 0.50 * wy + 0.3, 4.1), (0.72 * wx, 0.8, 6.4), p["oct_glass"])
        world_root.box((sx, sy + 0.50 * wy - 0.3, 4.1), (0.68 * wx, 0.8, 6.0), p["oct_glass"])
        for rz in (8.8, 13.8, 18.8):
            if rz < zt - 1.5:
                world_root.box((sx + 0.51 * wx, sy, rz), (0.35, 0.85 * wy, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy - 0.51 * wy, rz), (0.85 * wx, 0.35, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy + 0.51 * wy, rz), (0.82 * wx, 0.35, 0.22), p["oct_silver_dk"])

    # East main grand foyer projecting glass canopy (`facing Jinchan West Rd & Main/Offset cameras!`)
    world_root.box((3113.8, -4956.0, 6.85), (6.4, 28.0, 0.48), p["oct_silver_dk"])
    for cy_col in (-4968.0, -4960.0, -4952.0, -4944.0):
        world_root.cylinder((3115.6, cy_col, 0.85), (3115.6, cy_col, 6.65), 0.28, p["oct_silver"], 12)

    # White stage flytower rising above the metallic shells (`Z = 21.8..34.2 m`)
    world_root.box((3064.0, -4954.0, 27.8), (34.0, 30.0, 12.4), p["oct_fly_white"])
    world_root.box((3082.0, -4954.0, 31.2), (6.0, 29.6, 5.2), p["oct_silver_dk"])

    # Iconic OCT Grand Theatre facade emblems (visible from both south/east & north/east!)
    world_root.text_3d("OCT", (3084.0, -4988.4, 15.2), 1.45, p["oct_green"], local_yaw=0.45, max_width=6.0, bold=True, depth=0.12)
    world_root.text_3d("华侨城·大剧院", (3095.5, -4983.0, 14.8), 1.55, p["oct_navy"], local_yaw=0.45, max_width=16.5, bold=True, depth=0.12)
    world_root.text_3d("OCT GRAND THEATRE", (3112.0, -4956.0, 14.2), 1.05, p["oct_navy"], local_yaw=1.5707963, max_width=22.0, bold=True, depth=0.10)
