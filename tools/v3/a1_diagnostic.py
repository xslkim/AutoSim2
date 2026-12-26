"""A1 single-view diagnostic for the BJ v2 station. No UE or image modifications."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
# Snapshot of bj/.../beijing_assets/station_viaduct.py, _add_under_viaduct_entrance.
# Metres from A1 facade, right across facade, up from local datum.
# Photo observations at 960x720 and C-near observations at 960x540 are approximate.
# Sign centres and grille ends are withheld from the solver. They are NOT a second view.
POINTS = [
    ("上窗左上", (-.05, -5.30, 6.17), (319, 97), (264, 165)),
    ("上窗右上", (-.05,  5.30, 6.17), (746, 156), (640, 159)),
    ("上窗左下", (-.05, -5.30, 4.12), (319, 202), (264, 238)),
    ("上窗右下", (-.05,  5.30, 4.12), (746, 241), (640, 235)),
    ("左门柱内上", (-.08, -3.32, 3.90), (357, 211), (327, 244)),
    ("右门柱内上", (-.08,  3.32, 3.90), (722, 242), (569, 242)),
    ("左门柱内下", (-.08, -3.32, .76), (357, 441), (327, 358)),
    ("右门柱内下", (-.08,  3.32, .76), (722, 432), (569, 358)),
    ("站名灯箱中心", (1.72, -.32, 3.04), (480, 304), (445, 279)),
    ("A1 导视牌中心", (-.84, -4.18, 2.18), (299, 360), (291, 302)),
    ("禁令牌中心", (-.82, -5.65, 1.92), (212, 352), (237, 316)),
    ("第一块蓝牌中心", (-.82, 6.15, 1.90), (793, 357), (680, 317)),
    ("第二块蓝牌中心", (-.82, 7.55, 1.90), (850, 360), (737, 317)),
    ("内栅左下", (1.81, -3.35, 3.24), (357, 284), (351, 271)),
    ("内栅右下", (1.81, 3.35, 3.24), (659, 298), (566, 270)),
]
FIT = 8
PHOTO = np.array([p[2] for p in POINTS], float)
RENDER = np.array([p[3] for p in POINTS], float)
OLD = np.array([104.3, 19.1, 1.76, 143.5, 4.5, 72.])


def axes(bearing):
    a = np.deg2rad(bearing)
    return np.array([np.sin(a), np.cos(a), 0]), np.array([np.cos(a), -np.sin(a), 0])


def xyz():
    forward, right = axes(147.8)
    return np.array([np.array([148.2, -46.4, z]) + (d - 60.6) * forward + r * right
                     for _, (d, r, z), _, _ in POINTS])


def project(cam, height=720):
    e, n, z, bearing, pitch, hfov = cam
    fwd, right = axes(bearing)
    p = np.deg2rad(pitch)
    up = np.array([0., 0., 1.])
    offset = xyz() - [e, n, z]
    depth = offset @ (np.cos(p) * fwd + np.sin(p) * up)
    if min(depth) < .1:
        return np.full_like(PHOTO, 1e5)
    y = offset @ (np.sin(p) * fwd - np.cos(p) * up)
    scale = (480. / np.tan(np.deg2rad(hfov / 2))) / depth
    return np.c_[480 + scale * (offset @ right), height / 2 + scale * y]


def solve(hfov):
    # Keep old eye height. 4:3, centred rectilinear lens, square pixels, no roll.
    # Compare several focal lengths instead of claiming the true focal length.
    def camera(x):
        return np.array([x[0], x[1], OLD[2], x[2], x[3], hfov])
    def residual(x):
        return (project(camera(x))[:FIT] - PHOTO[:FIT]).ravel()
    bounds = ([90, 0, 92, -15], [140, 40, 205, 25])
    return camera(least_squares(residual, OLD[[0, 1, 3, 4]], bounds=bounds).x)

def stats(cam, observed=PHOTO, height=720):
    points = project(cam, height)
    errors = np.linalg.norm(points - observed, axis=1)
    return {
        "enu_eye_m_bearing_pitch_hfov_deg": cam.round(5).tolist(),
        "fit_median_px": round(float(np.median(errors[:FIT])), 1),
        "check_median_px": round(float(np.median(errors[FIT:])), 1),
        "projected": points.round(1).tolist(),
        "errors_px": errors.round(1).tolist(),
    }


def main():
    report = {
        "context": "V2 fixed geometry, manual landmarks, 960x720. Check points are from the SAME photo. "
                   "Pinhole diagnostic only. Not UE renders or a surveyed camera.",
        "labels": [p[0] for p in POINTS],
        "xyz_m": xyz().round(5).tolist(),
        "photo_px": PHOTO.tolist(), "render_px": RENDER.tolist(), "fit_count": FIT,
        "render_sanity_960x540": stats(OLD, RENDER, 540),
        "variants": {"旧机位": stats(OLD),
                     **{f"试算 {f}°": stats(solve(f)) for f in (48, 56, 64, 72, 80, 88)}},
    }
    out = ROOT / "outputs/v3"
    out.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    (out / "a1.json").write_text(payload + "\n", encoding="utf-8")
    template = (ROOT / "tools/v3/a1_view.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(template.replace("__A1_DATA__", payload), encoding="utf-8")
    print("V2 screenshot projection sanity, fit median (px)", report["render_sanity_960x540"]["fit_median_px"])
    for label, row in report["variants"].items():
        print(label, "fit / check median (px)", row["fit_median_px"], row["check_median_px"])


if __name__ == "__main__":
    main()
