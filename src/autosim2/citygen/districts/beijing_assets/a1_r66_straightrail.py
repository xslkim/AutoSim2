"""Straight exit from the separated lane to the Rongjing stop line.

Keep the opposite carriageway, crossing paint, elevated station warning board
heading and island hardware. The divider itself is built in a separate pass.
All chainages and transverse distances are in the existing Rongjing frame.
"""

from pathlib import Path

import numpy as np

from . import a1_r27_grove as grove
from . import a1_r36_divider as old
from .roads_streetscape import RJ_ORIGIN

# Original R36 fence deformation, independent of the new vehicle trajectory.
_KNOTS = np.linspace(103.02, 150.1, 16)[-7:]
_SHIFT = (1.34, 1.40, 1.32, 1.015, 0.505, 0.107, 0.0)
_CLIPS = "R40_RailClamps"
_FRONT = "R19_Frontage"


def _write_positions(lines, xyz, ids):
    for i in ids:
        x, y, z = xyz[i] * 100.0
        lines[i] = f"v {x:.3f} {y:.3f} {z:.3f}"


def _metal(root, spec, path):
    """Invert the displacement per vertex, including the R40 socket details."""
    uid = spec["id"]
    raw = (root / spec["obj_path"]).read_text("utf8")
    head, lines, xyz, rest, groups = old._raw_vertices(raw)
    s, r = ((xyz[:, :2] - RJ_ORIGIN) @ old.rails._AXES).T
    if uid == _FRONT:
        ids = np.flatnonzero((abs(s - 151.46) < 0.62) & (abs(r - 10.62) < 0.315))
        if len(ids) != 1734:
            raise ValueError("R39 post has changed")
        right = np.zeros(len(xyz), dtype=bool)
        right[ids] = True
        for block in groups.split("\nusemtl "):
            key, faces = block.split("\n", 1)
            ix = np.fromstring(faces.replace("f ", "").replace("/", " "), sep=" ", dtype=int).reshape(
                -1, 3, 3
            )
            hit = right[ix[:, :, 0] - 1]
            if np.any(hit.any(1) != hit.all(1)) or (key == "r19_no_walk" and not hit.all()):
                raise ValueError("R39 sign shares a face with another object")
        xyz[ids, :2] += 0.60 * old.rails._AXES[:, 0] + 1.32 * old._RIGHT
    else:
        # The prior alignment first deviates after the post at 131.268.
        # Everything between 130 and that post is already straight.
        shift = np.interp(s, _KNOTS, _SHIFT)
        ids = np.flatnonzero((s > _KNOTS[0] + 0.00001) & (s < 150.28) & (abs(r - 10.42 - shift) < 0.18))
        if len(ids) != {old._RAILS: 8268, _CLIPS: 3946}[uid]:
            raise ValueError("Unknown R36/R40 railing profile on " + uid)
        prev = xyz[ids, :2].copy()
        xyz[ids, :2] = np.round(prev + (1.34 - shift[ids, None]) * old._RIGHT, 5)
        # Some collar corners sit almost exactly on the first knot. Keep
        # unchanged face normals when the displacement rounds to zero.
        ids = ids[(np.abs(xyz[ids, :2] - prev) > 0.000001).any(axis=1)]
        rest = old._rail_normals(rest, xyz, ids)
    _write_positions(lines, xyz, ids)
    result = head + "\n" + "\n".join(lines) + "\nvt " + rest + "\nusemtl " + groups
    path.write_text(result.rstrip() + "\n", encoding="utf8", newline="\n")
    return len(ids)


def _road(root, spec, path):
    """Use the matching straight arrow 17 m upstream as a shape reference."""
    fields, grid, groups = grove._read(root / spec["obj_path"])
    xyz = np.asarray([v[2:].split() for v in fields[0]], dtype=float) * 0.01
    s, r = grid.T
    z = xyz[:, 2]
    # R65 has no remaining cat's eyes within the island extension. Never
    # absorb a newly introduced insert or the adjacent inspection cover.
    if np.any((abs(r - 7.55) < 0.065) & (s > 132.0) & (s < 153.01) & (z < 0.04)):
        raise ValueError("Unexpected raised marker on the island extension")
    stripe = (abs(abs(r - 7.55) - 0.075) < 0.0001) & (abs(s - 143.4) < 9.61) & (z < 0.022)
    arrow = (r > 8.82) & (r < 11.08) & (z <= 0.022)
    src = arrow & (s > 124.48) & (s < 129.56)
    dst = arrow & (s > 141.48) & (s < 146.56)
    for key, n_strip, n_arrow in (
        ("road_marking_white", 10, 28),
        ("r31_lane", 2, 0),
        ("r31_arrow", 0, 10),
    ):
        faces = groups[key]
        ids = faces[:, :, 0]
        drop = stripe[ids].all(1)
        before = faces[src[ids].all(1)]
        after = faces[dst[ids].all(1)]
        if (drop.sum(), len(before), len(after)) != (n_strip, n_arrow, n_arrow):
            raise ValueError("Unexpected station approach paint in " + key)
        if n_arrow:
            a, b = before[:, :, 0], after[:, :, 0]
            if np.max(abs(s[b] - s[a] - 17.0)) > 0.00003 or np.max(abs(z[a] - z[b])) > 0.00001:
                raise ValueError("R31 arrow charts no longer match")
            # Preserve each original longitudinal station, UV and height.
            # Only the lateral bend changes. Both sets share flat face
            # orientation in their straight form, including the side walls.
            xyz[b, :2] += (r[a] - r[b])[:, :, None] * old._RIGHT
            _write_positions(fields[0], xyz, np.unique(b))
            for i, j in zip(before[:, 0, 2], after[:, 0, 2]):
                fields[2][j] = fields[2][i]
        groups[key] = faces[~drop]
    grove._write(path, spec["id"], fields, groups)


def finish_straightrail(scene, folder):
    if scene.get("r66_straightrail") or not scene.get("r40_barriers"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    stats = {}
    for uid in (old._RAILS, _CLIPS, _FRONT, old._ROAD):
        spec = specs[uid]
        rel = f"meshes/{uid}_r66_exit.obj"
        if uid == old._ROAD:
            _road(root, spec, root / rel)
        else:
            stats[uid] = _metal(root, spec, root / rel)
        spec["obj_path"] = rel
        scene.setdefault("r66_meshes", []).append(uid)
    # The only outer-lane arrow in beijing_street_furniture sits at s=68
    # and is already centred on r=10.20. Leave that actor unchanged.
    scene["r39_post"]["position_sr"] = [152.06, 11.94]
    scene["r66_straightrail"] = dict(
        estimated=True,
        rail_r_m=11.76,
        arrow_r_m=10.20,
        post_sr=[152.06, 11.94],
        vertices=stats,
        arrow_triangles=38,
        removed_paint=12,
        removed_studs=0,
    )
