"""Verify local migration, actual OBJ landmark reprojection and saved Unreal captures."""
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/a1"
TILE = Path("beijing/yizhuang_ronghua_01")
BASE = ROOT / "outputs/baseline/bj"
R01 = OUT / "r01"


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def compare(a, b):
    x, y = (np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) for p in (a, b))
    assert x.shape == y.shape and x.std() > 5 and y.std() > 5
    return round(float(np.abs(x-y).mean()), 3)


def rig(path):
    # Read exported OBJ centimetres. Resolve the transom trim edges, jamb / lintel
    # intersections and four rigid signs in station coordinates, not predicted pixel positions.
    vertices = []
    groups = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("v "):
            vertices.append([float(v) / 100 for v in line.split()[1:]])
        elif line.startswith("usemtl "):
            mat = line.split()[1]
        elif line.startswith("f "):
            groups.setdefault(mat, set()).update(int(i.split("/")[0])-1 for i in line.split()[1:])
    e, n, z = np.array(vertices).T
    theta = np.radians(147.8)
    sn, cs = np.sin(theta), np.cos(theta)
    d = (e-148.2)*sn + (n+46.4)*cs + 60.6
    r = (e-148.2)*cs - (n+46.4)*sn
    local = np.round(np.stack((d, r, z), axis=1), 3)

    def points(m, depth):
        p = local[list(groups[m])]
        return p[np.abs(p[:, 0] - depth) < .001]

    frame = "portal_metal_dark"
    trim = points(frame, -.06)
    upper = trim[trim[:, 2] > 5.8, 2].min()
    lower = trim[(trim[:, 2] < 5.0) & (trim[:, 2] > 3.9), 2].max()
    # The viaduct enclosure shares this plane above 6 m. Only pick the
    # nine clerestory mullions at their feet, not the outer enclosure.
    uprights = points(frame, -.05)
    feet = np.unique(uprights[(uprights[:, 2] > 3.9) & (uprights[:, 2] < 4.6), 1])
    assert len(feet) == 18
    span = feet[-2:].mean()
    jamb = points(frame, -.08)
    foot = jamb[:, 2].min()
    aperture = np.abs(jamb[jamb[:, 2] == foot, 1]).min()
    lintel = jamb[jamb[:, 2] > 3.6, 2].min()
    anchors = [(-.05, s*span, height) for height in (upper, lower) for s in (-1, 1)]
    anchors += [(-.08, s*aperture, height) for height in (lintel, foot) for s in (-1, 1)]
    for mid, depth in (("bj_sign_entrance_lightbox", 1.72), ("bj_sign_totem_a1", -.84),
                       ("bj_sign_notice_board", -.82), ("bj_sign_network_map", -.82)):
        p = points(mid, depth)
        if mid == "bj_sign_network_map":
            rs = np.unique(p[:, 1])
            assert len(rs) == 4
            for x in rs.reshape(2, 2):
                anchors.append((depth, x.mean(), p[:, 2].mean()))
        else:
            anchors.append((p.min(axis=0) + p.max(axis=0)) * .5)
    grille = points("metal_silver_clad", 1.81)
    half = np.max(np.abs(grille[grille[:, 2] == 3.24, 1]))
    anchors += [(1.81, s*half, 3.24) for s in (-1, 1)]
    return np.array([(148.2+(a-60.6)*sn+b*cs, -46.4+(a-60.6)*cs-b*sn, c) for a,b,c in anchors])


def project(xyz, cam):
    eye = np.asarray(cam["position_en_m"], float)
    eye[2] += cam["height_above_surface_m"]
    yaw, pitch, hfov = np.radians([cam["bearing_deg"], cam["pitch_deg"], cam["hfov_deg"]])
    fwd = np.array([np.sin(yaw), np.cos(yaw), 0.])
    right = np.array([np.cos(yaw), -np.sin(yaw), 0.])
    up = np.array([0., 0., 1.])
    offset = xyz-eye
    depth = offset @ (np.cos(pitch)*fwd + np.sin(pitch)*up)
    assert depth.min() > 0
    y = offset @ (np.sin(pitch)*fwd - np.cos(pitch)*up)
    return np.c_[offset @ right, y] * (480 / np.tan(hfov/2) / depth[:, None]) + [480, 360]


def main():
    measured = {}
    old = BASE / "city_ir" / TILE
    for name, count in (("meshes", 8), ("textures", 60)):
        files = list((old/name).glob("*"))
        assert len(files) == count
        for f in files:
            assert f.read_bytes() == (OUT/"fit/city_ir"/TILE/name/f.name).read_bytes(), f
        measured["identical_" + name] = count
    measured["migrated_map_mae_255"] = compare(BASE/"renders/C-near.png", OUT/"baseline/C-near.png")
    report = read(ROOT/"outputs/v3/a1.json")
    target = np.array(report["photo_px"])
    pixels, errors = [], []
    for stage in ("fit", "gray"):
        folder = OUT/stage/"city_ir"/TILE
        cams = {v["id"]: v for v in read(folder/"scene.json")["cameras"]}
        assert np.isclose(np.linalg.norm(np.subtract(cams["fit64"]["position_en_m"], cams["right2m"]["position_en_m"])), 2)
        pixels.append(project(rig(folder/"meshes/rongjing_station.obj"), cams["fit64"]))
        err = np.linalg.norm(pixels[-1]-target, axis=1)
        errors.append(err)
        measured[stage+"_frame_median_px"] = round(float(np.median(err[:8])), 2)
        measured[stage+"_other_same_photo_median_px"] = round(float(np.median(err[8:])), 2)
    with (R01/"errors.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["landmark", "photo_x", "photo_y", "old_x", "old_y", "new_x", "new_y", "old_error", "new_error"])
        for i, name in enumerate(report["labels"]):
            w.writerow([name, *np.round([*target[i], *pixels[0][i], *pixels[1][i], errors[0][i], errors[1][i]], 2)])
    for phase in ("baseline", "fit", "gray", "day", "replay"):
        path = OUT/phase/"renders"/TILE/("gray" if phase in ("fit","gray") else "final")/"render_report.json"
        if not path.exists() and phase in ("day","replay"):
            measured[phase] = "pending"
            continue
        data = read(path)
        assert data["ok"] and data["reloaded_ok"] and not data["duplicate_actor_labels"]
        measured[phase] = {"map": data["ue_map_path"], "views": data["views"], "actors": len(data["labels"])}
        if phase == "replay":
            bindings = data["roughness_bindings"]
            assert {"plaza_granite_light", "sidewalk_brick_herringbone"}.issubset(bindings)
            measured[phase]["roughness_maps"] = bindings
    if measured["replay"] != "pending" and measured["day"] != "pending":
        for view in ["A1", "C-near"]:
            measured[view+"_replay_mae_255"] = compare(OUT/"day"/(view+".png"), OUT/"replay"/(view+".png"))
    print(json.dumps(measured, indent=2))
    (OUT/"verification.json").write_text(json.dumps(measured, indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    main()
