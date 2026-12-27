"""Read-only registration checks on a Beijing DistrictIR review folder.

Coordinates are ENU metres. Only a registered street-axis view and a pair of
long, nearly parallel yellow road markings can yield a lane measurement.
No image, estimated lane width, source script or model-specific transform is used.
"""
import argparse
from dataclasses import dataclass
from itertools import combinations
import json
import math
from pathlib import Path
import re

import numpy as np


def _coincident(refs):
    groups = {}
    for ref in refs:
        point = ref.get("enu_from_guomao_v6_m")
        if not point or len(point) < 2:
            continue
        xy = tuple(float(v) for v in point[:2])
        if all(math.isfinite(v) for v in xy):
            groups.setdefault(xy, []).append(ref["id"])
    return [ids for ids in groups.values() if len(ids) > 1]


def _axis_views(views, refs):
    # A facade, a detail crop or a hand-placed presentation view can quite
    # legitimately look from a median. Do not treat these as driving views.
    lookup = {ref["id"]: ref for ref in refs}
    for view in views:
        name = view["id"]
        key = view.get("reference") or name.removeprefix("Ref_")
        ref = lookup.get(key)
        if not ref or view.get("closeup") or ref.get("is_closeup"):
            continue
        if not key.lower().endswith("_axis"):
            continue
        eye = np.asarray(view["eye"], dtype=float)
        look = np.asarray(view["target"], dtype=float) - eye
        length = np.linalg.norm(look[:2])
        if 1.0 <= eye[2] <= 4.0 and length > 1e-6 and abs(look[2]) < .36 * length:
            yield name, key, eye[:2], look[:2] / length


def _paint_faces(core, section):
    # Only marking slots, not similarly coloured traffic lights, hazard
    # stripes or planters. The established road datum for this pack is Z=0.
    slots = [i for i, m in enumerate(section["materials"])
             if re.sub("[^a-z]", "", m["name"].lower()).endswith(
                 ("amberline", "yellowline", "doubleyellow", "yellowmarking", "busline"))]
    if not slots:
        return
    # At kilometre-scale ENU offsets float32 roundoff can make the diagonal
    # of a narrow stripe appear shorter than its side. Rejoin triangles by
    # their shared long edge before measuring the rectangle.
    edges = {}
    for batch in section["batches"]:
        path = (core / batch["file"]).resolve()
        if path.parent != core or path.suffix.lower() != ".npz":
            raise ValueError(f"Unexpected core batch path {path}")
        with np.load(path, allow_pickle=False) as data:
            ids = np.flatnonzero(np.isin(data["mat_indices"].ravel(), slots))
            if not ids.size:
                continue
            starts = data["loop_starts"].ravel()[ids]
            totals = data["loop_totals"].ravel()[ids]
            loops = data["loops"].ravel()
            verts = data["verts"].reshape(-1, 3)
            for size in (3, 4):
                ix = starts[totals == size, None] + np.arange(size)
                faces = verts[loops[ix]].astype(float)
                z = faces[:, :, 2]
                flat = (np.ptp(z, axis=1) < .001) & (np.max(np.abs(z), axis=1) <= .025)
                for face in faces[flat]:
                    if size == 4:
                        yield face
                        continue
                    for i in range(3):
                        a, b, c = face[i], face[(i+1) % 3], face[(i+2) % 3]
                        if np.linalg.norm(b - a) <= 6.:
                            continue
                        key = tuple(sorted((tuple(a), tuple(b))))
                        if key in edges:
                            yield np.array([a, c, b, edges.pop(key)])
                        else:
                            edges[key] = c.copy()


@dataclass
class _Strip:
    tangent: np.ndarray
    center: np.ndarray
    half_length: float
    width: float


def _strip(face):
    xy = face[:, :2]
    edges = np.roll(xy, -1, axis=0) - xy
    shortest = edges[np.argmin(np.linalg.norm(edges, axis=1))]
    w = np.linalg.norm(shortest)
    if not .05 <= w <= .22:
        return None
    # Derive the longitudinal axis from the short end of a rectangular stripe.
    # Use the two long edges for better precision at large world coordinates.
    tangent = np.array([shortest[1], -shortest[0]]) / w
    long_edges = edges[np.linalg.norm(edges, axis=1) > 6.]
    if len(long_edges) != 2:
        return None
    axis = (long_edges[0] - long_edges[1]) * .5
    length = np.linalg.norm(axis)
    if length < 6. or abs(axis @ tangent) < .995 * length:
        return None
    axis /= length
    normal = np.array([axis[1], -axis[0]])
    along = (xy - xy[0]) @ axis
    across = (xy - xy[0]) @ normal
    width = np.ptp(across)
    if abs(width - w) > .005:
        return None
    center = xy[0] + .5 * (axis * (along.min() + along.max())
                            + normal * (across.min() + across.max()))
    return _Strip(axis, center, .5 * length, width)


def _nearby(strips, eye, look):
    for s in strips:
        direction = float(look @ s.tangent)
        if abs(direction) < math.cos(math.radians(12)):
            continue
        axis = s.tangent if direction > 0 else -s.tangent
        along = (s.center - eye) @ axis
        # Require markings at the camera, with at least 4 m continuing ahead.
        # This rejects a distant double line across a junction or behind a turn.
        if along - s.half_length > .01 or along + s.half_length < 4.:
            continue
        lateral = float((s.center - eye) @ np.array([axis[1], -axis[0]]))
        if abs(lateral) <= 7.:
            yield axis, lateral, s.width


def _lane(strips, name, ref, eye, look):
    candidates = []
    for (a, x, w), (b, y, h) in combinations(_nearby(strips, eye, look), 2):
        delta = abs(y - x)
        if abs(w - h) > .025 or float(a @ b) < math.cos(math.radians(.5)):
            continue
        # Top and bottom faces, and triangle halves, have near-zero separation.
        if not .06 <= delta - .5 * (w + h) <= .57:
            continue
        offset = -.5 * (x + y)
        edge = .5 * delta + .25 * (w + h)
        axis = a + b
        angle = math.degrees(math.atan2(axis[0]*look[1] - axis[1]*look[0], axis @ look))
        candidates.append((abs(offset), float(offset), float(edge), float(delta), angle))
    if not candidates:
        return None
    _, offset, edge, spacing, angle = min(candidates)
    # At these ENU magnitudes float32 precision is about 1 mm.
    offset = 0. if abs(offset) < .0005 else offset
    angle = 0. if abs(angle) < .0005 else angle
    within = abs(offset) <= edge + .001
    direction = "双黄线内" if within else ("右侧" if offset > 0 else "左侧")
    return {
        "camera": name, "reference": ref, "direction": direction,
        "offset_m": round(offset, 4), "half_band_m": round(edge, 4),
        "stripe_spacing_m": round(spacing, 4), "heading_error_deg": round(angle, 3),
        "within_band": within,
        "description": (f"{name} 位于{direction}，相对双黄线中轴横偏 {offset:+.3f} m"
                        f"（沿视线前进方向，右正左负），线带外缘距中轴约 {edge:.3f} m。")
    }


def check(job_dir: Path) -> dict:
    """Return warnings for actual centre-band conflicts and non-blocking provenance notes."""
    folder = Path(job_dir)
    assignment = json.loads((folder / "assignment.json").read_bytes())
    views = json.loads((folder / "views.json").read_bytes())
    refs = assignment["reference_views"]
    groups = _coincident(refs)
    core = (folder / "core").resolve()
    section = json.loads((core / "section.json").read_bytes())
    cameras = list(_axis_views(views, refs))
    lanes = []
    if cameras:
        strips = [s for face in _paint_faces(core, section) if (s := _strip(face)) is not None]
        for camera in cameras:
            result = _lane(strips, *camera)
            if result is not None:
                lanes.append(result)
    # Prioritise the requested Danleng survey when a package has several axes.
    lanes.sort(key=lambda item: (item["reference"] != "ZGC_03_axis", not item["within_band"]))
    return {
        "issues": [row["description"] + "请核对车道中心与登记相机是否压线。"
                   for row in lanes if row["within_band"]],
        "same_position": groups,
        "same_position_note": ("所列原始参考图登记在同一平面位置。转头或变焦不能提供三角测深基线。"
                               if groups else ""),
        "lane": lanes[0] if lanes else None,
        "lanes": lanes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job_dir", type=Path, help="Folder with assignment.json, views.json and core/")
    args = parser.parse_args()
    result = check(args.job_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
