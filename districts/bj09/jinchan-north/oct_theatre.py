"""Unique `core` constructor for OCT Grand Theatre (`华侨城大剧院`, OSM `w630718939`) in BJ09 C14 `jinchan-north`.

Strictly inside cell `[3, -5]` world ENU bounds `[3000, -5000, 4000, -4000]`.
Loaded once in `C14` `core` (`build_blocks`), never duplicated in `C14` `context` or `C13` `core`.
BJ09 revision strengthens the northern auditorium/rehearsal wing, NE blue-glazed corner atrium,
horizontal sunshade fins, and north forecourt steps visible behind the west park grove in `C14-JB`.
"""
from __future__ import annotations


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def build_oct_theatre_unique(ir, world_root, p: dict[str, int]) -> None:
    """Build OCT Grand Theatre (`w630718939`) faceted metallic shells, NE glazed wing, flytower & signage."""
    # Stepped granite podium plinth matching real OSM `w630718939` (`X in [3012, 3116], Y in [-4999.4, -4884]`)
    world_root.box((3068.0, -4950.0, 0.45), (96.0, 96.0, 0.90), p["stone_plinth"])
    world_root.box((3076.0, -4993.5, 0.42), (48.0, 11.2, 0.84), p["stone_plinth"])
    world_root.box((3088.0, -4893.5, 0.42), (52.0, 17.0, 0.84), p["stone_plinth"])

    shells = (
        (3082.0, -4964.0, 58.0, 48.0, 22.8),
        (3052.0, -4950.0, 52.0, 44.0, 24.2),
        (3104.0, -4980.0, 30.0, 32.0, 17.6),
        (3056.0, -4908.0, 54.0, 38.0, 20.8),  # Northern auditorium wing (`Y in [-4927, -4889]`)
    )
    for sx, sy, wx, wy, zt in shells:
        pts_b = [
            (sx - 0.5 * wx, sy - 0.5 * wy, 0.85),
            (sx + 0.5 * wx, sy - 0.5 * wy, 0.85),
            (sx + 0.5 * wx, sy + 0.5 * wy, 0.85),
            (sx - 0.5 * wx, sy + 0.5 * wy, 0.85),
            (sx - 0.44 * wx, sy - 0.43 * wy, zt),
            (sx + 0.54 * wx, sy - 0.44 * wy, zt - 1.1),
            (sx + 0.48 * wx, sy + 0.46 * wy, zt),
            (sx - 0.46 * wx, sy + 0.46 * wy, zt),
        ]
        world_root.mesh(
            pts_b,
            ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)),
            p["oct_silver"],
        )
        world_root.box((sx + 0.50 * wx - 0.3, sy, 4.1), (0.8, 0.72 * wy, 6.4), p["oct_glass"])
        world_root.box((sx, sy - 0.50 * wy + 0.3, 4.1), (0.72 * wx, 0.8, 6.4), p["oct_glass"])
        world_root.box((sx, sy + 0.50 * wy - 0.3, 4.1), (0.68 * wx, 0.8, 6.2), p["oct_glass"])
        for rz in (8.8, 13.8, 18.8):
            if rz < zt - 1.4:
                world_root.box((sx + 0.51 * wx, sy, rz), (0.35, 0.85 * wy, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy - 0.51 * wy, rz), (0.85 * wx, 0.35, 0.22), p["oct_silver_dk"])
                world_root.box((sx, sy + 0.51 * wy, rz), (0.82 * wx, 0.35, 0.22), p["oct_silver_dk"])

    # Strengthened North-East Glazed Atrium & VIP Wing (`X in [3083, 3115], Y in [-4930, -4887], Z = 0.85..18.6 m`)
    # Directly corresponds to the blue-green curtain-wall + silver cornice upper facade visible behind trees in `C14-JB-F`!
    world_root.box((3099.0, -4908.5, 9.7), (31.0, 42.0, 17.7), p["oct_silver"])
    world_root.box((3099.5, -4908.5, 18.85), (32.6, 43.6, 0.65), p["oct_silver_dk"])
    _quad_v(world_root, 3114.58, -4927.0, 3114.58, -4890.0, 1.4, 17.4, p["oct_blue_glass"])
    _quad_v(world_root, 3085.5, -4887.42, 3113.5, -4887.42, 1.4, 17.4, p["oct_blue_glass"])
    for my_n in range(-4926, -4889, 4):
        world_root.box((3114.68, float(my_n), 9.4), (0.24, 0.22, 16.2), p["oct_silver_dk"])
    for mx_n in range(3087, 3114, 4):
        world_root.box((float(mx_n), -4887.32, 9.4), (0.22, 0.24, 16.2), p["oct_silver_dk"])
    for hz_n in (5.4, 9.6, 13.8):
        world_root.box((3114.72, -4908.5, hz_n), (0.30, 37.5, 0.20), p["oct_silver"])
        world_root.box((3099.5, -4887.28, hz_n), (28.5, 0.30, 0.20), p["oct_silver"])
    # North rehearsal portico canopy (`Y = -4886.0`)
    world_root.box((3100.0, -4885.6, 5.2), (16.0, 3.8, 0.42), p["oct_silver_dk"])
    for cx_n in (3093.5, 3100.0, 3106.5):
        world_root.cylinder((cx_n, -4884.1, 0.84), (cx_n, -4884.1, 5.0), 0.24, p["oct_silver"], 10)

    # East main grand foyer projecting glass canopy (`facing Jinchan West Rd & Main/Offset cameras`)
    world_root.box((3113.8, -4956.0, 6.85), (6.4, 28.0, 0.48), p["oct_silver_dk"])
    for cy_col in (-4968.0, -4960.0, -4952.0, -4944.0):
        world_root.cylinder((3115.6, cy_col, 0.85), (3115.6, cy_col, 6.65), 0.28, p["oct_silver"], 12)

    # White stage flytower & rooftop acoustic louver penthouse (`Z = 21.6..34.2 m`)
    world_root.box((3064.0, -4954.0, 27.8), (34.0, 30.0, 12.4), p["oct_fly_white"])
    world_root.box((3082.0, -4954.0, 31.2), (6.0, 29.6, 5.2), p["oct_silver_dk"])
    world_root.box((3072.0, -4912.0, 22.4), (24.0, 18.0, 3.4), p["oct_silver_dk"])

    # Iconic OCT Grand Theatre facade emblems
    world_root.text_3d("OCT", (3084.0, -4988.4, 15.2), 1.45, p["oct_green"], local_yaw=0.45, max_width=6.0, bold=True, depth=0.12)
    world_root.text_3d("华侨城·大剧院", (3095.5, -4983.0, 14.8), 1.55, p["oct_navy"], local_yaw=0.45, max_width=16.5, bold=True, depth=0.12)
    world_root.text_3d("OCT GRAND THEATRE", (3112.0, -4956.0, 14.2), 1.05, p["oct_navy"], local_yaw=1.5707963, max_width=22.0, bold=True, depth=0.10)
