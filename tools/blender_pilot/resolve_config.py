#!/usr/bin/env python3
"""
Resolve AutoSim2 BL (Blender -> UE) configuration from:
  - configs/parallel.yaml
  - configs/cities/suzhou_gusu_pingjiang.yaml
  - configs/sipo_comparison.yaml

Produces a self-contained JSON file (`outputs/parallel/bl/source/resolved_config.json`)
with SHA-256 hashes of input configs, resolved landmark overrides (removing deprecated
`steps_per_side`), resolved camera transforms for both Blender (ENU meters) and Unreal
Engine (centimeters, left-handed), and resolved directional sun light vectors.

Works with PyYAML if installed, or falls back to an embedded deterministic YAML subset
parser so it runs cleanly under any standalone Python, Blender Python, or UE Python.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _parse_scalar(val: str) -> Any:
    val = val.strip()
    if not val:
        return None
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "none", "~"):
        return None
    if re.fullmatch(r"[+-]?\d+", val):
        return int(val)
    if re.fullmatch(r"[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?", val):
        return float(val)
    return val


def _split_top_level(text: str, sep: str = ",") -> List[str]:
    parts: List[str] = []
    cur: List[str] = []
    depth = 0
    in_quote: str | None = None
    for ch in text:
        if in_quote:
            cur.append(ch)
            if ch == in_quote:
                in_quote = None
        else:
            if ch in ('"', "'"):
                in_quote = ch
                cur.append(ch)
            elif ch in ("[", "{"):
                depth += 1
                cur.append(ch)
            elif ch in ("]", "}"):
                depth -= 1
                cur.append(ch)
            elif ch == sep and depth == 0:
                parts.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_inline(val: str) -> Any:
    val = val.strip()
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_inline(p) for p in _split_top_level(inner, ",")]
    if val.startswith("{") and val.endswith("}"):
        inner = val[1:-1].strip()
        if not inner:
            return {}
        out: Dict[str, Any] = {}
        for item in _split_top_level(inner, ","):
            k, v = item.split(":", 1)
            out[k.strip()] = _parse_inline(v.strip())
        return out
    return _parse_scalar(val)


def _strip_comment(line: str) -> str:
    in_quote: str | None = None
    for i, ch in enumerate(line):
        if in_quote:
            if ch == in_quote:
                in_quote = None
        else:
            if ch in ('"', "'"):
                in_quote = ch
            elif ch == "#" and (i == 0 or line[i - 1].isspace()):
                return line[:i].rstrip()
    return line.rstrip()


def _fallback_load_yaml(text: str) -> Any:
    cleaned: List[Tuple[int, str]] = []
    for raw in text.splitlines():
        s = _strip_comment(raw)
        if not s.strip():
            continue
        indent = len(s) - len(s.lstrip(" "))
        cleaned.append((indent, s.strip()))

    def parse_block(idx: int, min_indent: int) -> Tuple[Any, int]:
        if idx >= len(cleaned):
            return {}, idx
        first_indent, first_content = cleaned[idx]
        if first_indent < min_indent:
            return {}, idx
        is_list = first_content.startswith("- ") or first_content == "-"
        if is_list:
            arr: List[Any] = []
            while idx < len(cleaned):
                ind, content = cleaned[idx]
                if ind < first_indent:
                    break
                if ind > first_indent:
                    raise ValueError(f"Unexpected list indent at: {content}")
                if not (content.startswith("- ") or content == "-"):
                    break
                rest = content[1:].strip()
                idx += 1
                if not rest:
                    sub, idx = parse_block(idx, first_indent + 1)
                    arr.append(sub)
                elif ":" in rest and not rest.startswith("[") and not rest.startswith("{") and not rest.startswith('"'):
                    # Check if inline key: val inside list item
                    k_part, v_part = rest.split(":", 1)
                    if "://" in rest and k_part.strip() in ("http", "https"):
                        arr.append(_parse_inline(rest))
                    else:
                        item_dict: Dict[str, Any] = {}
                        v_str = v_part.strip()
                        if v_str:
                            item_dict[k_part.strip()] = _parse_inline(v_str)
                        else:
                            sub, idx = parse_block(idx, first_indent + 1)
                            item_dict[k_part.strip()] = sub
                        while idx < len(cleaned) and cleaned[idx][0] > first_indent:
                            c_ind, c_cont = cleaned[idx]
                            ck, cv = c_cont.split(":", 1)
                            cv_s = cv.strip()
                            idx += 1
                            if cv_s:
                                item_dict[ck.strip()] = _parse_inline(cv_s)
                            else:
                                sub, idx = parse_block(idx, c_ind + 1)
                                item_dict[ck.strip()] = sub
                        arr.append(item_dict)
                else:
                    arr.append(_parse_inline(rest))
            return arr, idx
        else:
            mapping: Dict[str, Any] = {}
            while idx < len(cleaned):
                ind, content = cleaned[idx]
                if ind < first_indent:
                    break
                if ind > first_indent:
                    raise ValueError(f"Unexpected mapping indent at: {content}")
                if content.startswith("- "):
                    break
                k, v = content.split(":", 1)
                k = k.strip()
                v = v.strip()
                idx += 1
                if v:
                    mapping[k] = _parse_inline(v)
                else:
                    sub, idx = parse_block(idx, first_indent + 1)
                    mapping[k] = sub
            return mapping, idx

    result, _ = parse_block(0, 0)
    return result


def load_yaml_file(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except Exception:
        return _fallback_load_yaml(text)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_deg_signed(angle: float) -> float:
    """Wrap degrees to (-180, 180]."""
    a = (angle + 180.0) % 360.0 - 180.0
    if a <= -180.0:
        a += 360.0
    return round(a, 6)


def enu_to_ue_cm(e_m: float, n_m: float, u_m: float) -> List[float]:
    return [round(100.0 * e_m, 4), round(-100.0 * n_m, 4), round(100.0 * u_m, 4)]


def compute_camera_spec(view_id: str, cam: Dict[str, Any]) -> Dict[str, Any]:
    pos_en = cam["position_en_m"]
    height = float(cam["height_above_surface_m"])
    eye_enu = [round(float(pos_en[0]), 6), round(float(pos_en[1]), 6), round(float(pos_en[2]) + height, 6)]
    bearing_deg = float(cam["bearing_deg"])
    pitch_deg = float(cam["pitch_deg"])
    hfov_deg = float(cam["hfov_deg"])

    # Blender forward vector (-Z local) in ENU (X=East, Y=North, Z=Up):
    # bearing b clockwise from North (+Y), pitch p upward (+Z)
    b_rad = math.radians(bearing_deg)
    p_rad = math.radians(pitch_deg)
    look_dir_enu = [
        round(math.sin(b_rad) * math.cos(p_rad), 8),
        round(math.cos(b_rad) * math.cos(p_rad), 8),
        round(math.sin(p_rad), 8),
    ]
    # Blender XYZ Euler rotation for standard camera (default looks down -Z, Y up):
    # rot_x = 90 + pitch_deg, rot_y = 0, rot_z = -bearing_deg
    blender_euler_deg = [round(90.0 + pitch_deg, 6), 0.0, round(-bearing_deg, 6)]

    # Unreal Engine camera transform:
    # Net ENU -> UE cm: (100*E, -100*N, 100*U)
    # UE Yaw = bearing_deg - 90 (wrapped to (-180, 180]), UE Pitch = pitch_deg, Roll = 0
    ue_location_cm = enu_to_ue_cm(eye_enu[0], eye_enu[1], eye_enu[2])
    ue_yaw_deg = normalize_deg_signed(bearing_deg - 90.0)
    ue_rotator_deg = {
        "pitch": round(pitch_deg, 6),
        "yaw": ue_yaw_deg,
        "roll": 0.0,
    }

    return {
        "id": view_id,
        "kind": cam.get("kind", "landmark"),
        "focus_id": cam.get("focus_id", ""),
        "description": cam.get("description", ""),
        "surface_position_enu_m": [float(x) for x in pos_en],
        "height_above_surface_m": height,
        "eye_enu_m": eye_enu,
        "bearing_deg": bearing_deg,
        "pitch_deg": pitch_deg,
        "hfov_deg": hfov_deg,
        "look_dir_enu": look_dir_enu,
        "blender_euler_xyz_deg": blender_euler_deg,
        "ue_location_cm": ue_location_cm,
        "ue_rotator_deg": ue_rotator_deg,
    }


def compute_sun_spec(lighting: Dict[str, Any]) -> Dict[str, Any]:
    az_deg = float(lighting["sun_azimuth_deg"])
    el_deg = float(lighting["sun_elevation_deg"])
    az_rad = math.radians(az_deg)
    el_rad = math.radians(el_deg)

    # Azimuth is bearing from North clockwise pointing AT the sun.
    to_sun_enu = [
        round(math.sin(az_rad) * math.cos(el_rad), 8),
        round(math.cos(az_rad) * math.cos(el_rad), 8),
        round(math.sin(el_rad), 8),
    ]
    # Light rays propagate opposite to `to_sun_enu`.
    ray_dir_enu = [-x for x in to_sun_enu]
    ray_dir_ue = [round(ray_dir_enu[0], 8), round(-ray_dir_enu[1], 8), round(ray_dir_enu[2], 8)]

    # UE DirectionalLight shines along local +X:
    # Forward = (cos(Pitch)*cos(Yaw), cos(Pitch)*sin(Yaw), sin(Pitch))
    # Ray travel bearing = az_deg + 180 -> UE Yaw = (az_deg + 180) - 90 = az_deg + 90
    ue_sun_yaw = normalize_deg_signed(az_deg + 90.0)
    ue_sun_pitch = round(-el_deg, 6)

    out = copy.deepcopy(lighting)
    out.update(
        {
            "to_sun_dir_enu": to_sun_enu,
            "light_ray_dir_enu": ray_dir_enu,
            "light_ray_dir_ue": ray_dir_ue,
            "ue_directional_light_rotator_deg": {
                "pitch": ue_sun_pitch,
                "yaw": ue_sun_yaw,
                "roll": 0.0,
            },
        }
    )
    return out


def resolve_all(repo_root: Path) -> Dict[str, Any]:
    parallel_path = repo_root / "configs" / "parallel.yaml"
    city_path = repo_root / "configs" / "cities" / "suzhou_gusu_pingjiang.yaml"
    comp_path = repo_root / "configs" / "sipo_comparison.yaml"

    parallel_cfg = load_yaml_file(parallel_path)
    city_cfg = load_yaml_file(city_path)
    comp_cfg = load_yaml_file(comp_path)

    lane_bl = parallel_cfg["lanes"]["bl"]

    # Landmarks with override (explicitly drop deprecated steps_per_side on overridden bridge)
    landmarks = copy.deepcopy(city_cfg.get("landmarks", {}))
    for lm_id, lm_override in comp_cfg.get("landmark_override", {}).items():
        merged = copy.deepcopy(landmarks.get(lm_id, {}))
        merged.pop("steps_per_side", None)
        merged.update(copy.deepcopy(lm_override))
        landmarks[lm_id] = merged

    # Cameras indexed by ID, then resolved via sipo_comparison.yaml `views`
    base_cameras = {c["id"]: c for c in city_cfg.get("cameras", [])}
    resolved_views: Dict[str, Any] = {}
    for view_key, view_rule in comp_cfg.get("views", {}).items():
        parent_id = view_rule.get("inherit", view_key)
        if parent_id not in base_cameras:
            raise KeyError(f"View '{view_key}' inherits unknown camera '{parent_id}'")
        merged_cam = copy.deepcopy(base_cameras[parent_id])
        for k, v in view_rule.items():
            if k != "inherit":
                merged_cam[k] = copy.deepcopy(v)
        merged_cam["id"] = view_key
        resolved_views[view_key] = compute_camera_spec(view_key, merged_cam)

    # Lighting & render entirely from sipo_comparison.yaml
    resolved_lighting = compute_sun_spec(comp_cfg["lighting"])
    resolved_render = copy.deepcopy(comp_cfg["render"])

    sample = copy.deepcopy(comp_cfg["sample"])
    ext = float(sample["background_extension_m"])
    sample["extended_east_range_m"] = [sample["east_range_m"][0] - ext, sample["east_range_m"][1] + ext]
    sample["extended_north_range_m"] = [sample["north_range_m"][0] - ext, sample["north_range_m"][1] + ext]

    return {
        "schema": "citygen.bl.resolved.v1",
        "city_id": city_cfg["city_id"],
        "tile_id": city_cfg["tile_id"],
        "seed": int(comp_cfg["seed"]),
        "origin_wgs84": city_cfg["origin_wgs84"],
        "units": parallel_cfg["units"],
        "axes": parallel_cfg["axes"],
        "target_ue_cm_formula": parallel_cfg["target_ue_cm"],
        "lane": lane_bl,
        "coverage": parallel_cfg["coverage"],
        "input_checksums_sha256": {
            "configs/parallel.yaml": sha256_file(parallel_path),
            "configs/cities/suzhou_gusu_pingjiang.yaml": sha256_file(city_path),
            "configs/sipo_comparison.yaml": sha256_file(comp_path),
        },
        "datum": city_cfg["datum"],
        "sample": sample,
        "waterways": city_cfg["waterways"],
        "roads": city_cfg["roads"],
        "landmarks": landmarks,
        "views": resolved_views,
        "lighting": resolved_lighting,
        "render": resolved_render,
        "references": city_cfg.get("references", []),
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out_path = repo_root / "outputs" / "parallel" / "bl" / "source" / "resolved_config.json"
    if len(sys.argv) > 1:
        out_path = Path(sys.argv[1]).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    resolved = resolve_all(repo_root)
    out_path.write_text(json.dumps(resolved, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[resolve_config] Wrote {out_path}")
    for vid, v in resolved["views"].items():
        print(
            f"  View {vid:5s}: ENU={v['eye_enu_m']} -> UE_cm={v['ue_location_cm']} "
            f"Yaw/Pitch/HFOV={v['ue_rotator_deg']['yaw']}/{v['ue_rotator_deg']['pitch']}/{v['hfov_deg']}"
        )
    sipo = resolved["landmarks"]["sipo_bridge"]
    print(
        f"  Sipo Bridge: width={sipo['deck_width_m']}m clear_span={sipo['clear_span_m']}m "
        f"top_z={sipo['deck_top_z_m']}m steps_E={sipo['steps_east']} steps_W={sipo['steps_west']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
