"""Build the single-page offline interactive comparison workbench:
  outputs/wangjing_polish/index.html

Features:
  - Top tabs grouped into Core 4 Parcels + Outer 4 Extension Parcels
  - Secondary view navigation bar with keyboard Left/Right & URL #hash deep links
  - 4 View Modes:
      1) Side-by-side 2-up (Streetview vs UE 5.9 Lumen GI / Latest Rev)
      2) Side-by-side 3-up (Streetview vs Cycles Baseline vs UE 5.9 Lumen GI, or Streetview vs Baseline vs Rev_XX)
      3) Curtain Slider overlay (interactive vertical split with zoom & pan)
      4) Onion-skin Overlay (0-100% opacity slider + blink toggle with zoom & pan)
  - Native multi-version support: automatically scans outputs/wangjing_polish/rev_*/ when present
  - Reference sub-switcher (Registered main photo + SV30 + BD_001..003 F/R/D photos)
  - Synchronized normalized (x/W, y/H) wheel zoom, drag pan, double-click zoom, & per-view preset focus chips
  - 5-category per-view diagnostic card with checkable issues, source file links, Copy View Tag button,
    and persistent Review Checklist Basket for copying consolidated Phase 2 instructions
  - Strict broken-image validator: asserts every referenced image path resolves to a non-empty file on disk!
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_ROOT = REPO_ROOT / "outputs" / "wangjing_polish"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from diagnostics import DEFAULT_DIAG, VIEW_DIAGNOSTICS  # noqa: E402


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


KNOWN_REVISION_LABELS: Dict[str, str] = {
    "rev_01_bev": "REV_01_BEV (全局BEV初版)",
    "rev_02_polish": "REV_02_POLISH (街景对位版)",
    "rev_03_master": "REV_03_MASTER (全域统一版)",
    "rev_04_polish": "REV_04_POLISH (全街景深度精修版)",
}
DEFAULT_LATEST_REV = "rev_04_polish"


def discover_revisions() -> List[Dict[str, str]]:
    """Auto-discover Phase 2 revision folders `outputs/wangjing_polish/rev_XX/`, ensuring `rev_04_polish` is supported & ordered."""
    found: Dict[str, Dict[str, str]] = {}
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            meta_file = child / "meta.json"
            label = KNOWN_REVISION_LABELS.get(child.name, child.name.upper())
            if meta_file.is_file():
                try:
                    label = json.loads(meta_file.read_bytes()).get("label", label)
                except Exception:
                    pass
            found[child.name] = {"id": child.name, "label": label, "dir": str(child)}
    for req_id, req_lbl in KNOWN_REVISION_LABELS.items():
        if req_id not in found and (OUT_ROOT / req_id).exists():
            found[req_id] = {"id": req_id, "label": req_lbl, "dir": str(OUT_ROOT / req_id)}
    return [found[k] for k in sorted(found.keys())]


def load_gi_proof_meta() -> Dict[str, Any]:
    rep_file = OUT_ROOT / "ue_capture_baseline_ue_report.json"
    info: Dict[str, Any] = {
        "delta_rgb": 0.0,
        "engine_version": "UE 5.9",
        "cvars": {},
        "off_rel": "gi_proof_off.png" if (OUT_ROOT / "gi_proof_off.png").is_file() else None,
        "on_rel": "gi_proof_on.png" if (OUT_ROOT / "gi_proof_on.png").is_file() else None,
    }
    if rep_file.is_file():
        rep = json.loads(rep_file.read_bytes())
        info["delta_rgb"] = rep.get("gi_on_vs_off_mae_rgb255", 0.0)
        info["engine_version"] = rep.get("engine_version", "UE 5.9")
        info["cvars"] = rep.get("cvars", {})
    return info


def build_payload() -> Dict[str, Any]:
    cam_file = OUT_ROOT / "cameras.json"
    catalog = json.loads(cam_file.read_bytes())
    revisions = discover_revisions()
    gi_meta = load_gi_proof_meta()

    missing_files: List[str] = []
    checked_count = 0

    def verify_rel(rel_path: str | None, ctx: str) -> str | None:
        nonlocal checked_count
        if not rel_path:
            return None
        abs_p = (OUT_ROOT / rel_path).resolve()
        checked_count += 1
        if not abs_p.is_file() or abs_p.stat().st_size == 0:
            missing_files.append(f"{ctx} -> {rel_path} ({abs_p})")
        return rel_path

    if gi_meta["off_rel"]:
        verify_rel(gi_meta["off_rel"], "gi_proof_off")
    if gi_meta["on_rel"]:
        verify_rel(gi_meta["on_rel"], "gi_proof_on")

    parcels_payload = []
    for p in catalog["parcels"]:
        pid = p["id"]
        views_payload = []
        for v in p["views"]:
            vid = v["id"]
            full_key = f"{pid}/{vid}"
            diag_entry = VIEW_DIAGNOSTICS.get(full_key, DEFAULT_DIAG)

            refs_checked = []
            for r in v.get("refs", []):
                verify_rel(r["rel_path"], f"{full_key} ref {r['id']}")
                refs_checked.append(
                    {
                        "id": r["id"],
                        "label": r["label"],
                        "path": r["rel_path"],
                        "wh": r["wh"],
                        "meta": r["meta"],
                        "is_private": bool(r.get("is_private", False)),
                    }
                )

            cycles_rel = verify_rel(v.get("cycles_rel"), f"{full_key} cycles")
            raw_ue_rel = v.get("ue_rel")
            ue_rel = verify_rel(raw_ue_rel, f"{full_key} ue_baseline") if (raw_ue_rel and (OUT_ROOT / raw_ue_rel).is_file()) else None

            # Version map (baseline / baseline_ue + rev_01_bev, rev_02_polish, rev_03_master, rev_04_polish)
            versions: Dict[str, Dict[str, Any]] = {
                "baseline_ue": {
                    "id": "baseline_ue",
                    "label": "精修前 Baseline (baseline_ue)",
                    "ue": ue_rel,
                    "cycles": cycles_rel,
                },
                "baseline": {
                    "id": "baseline",
                    "label": "精修前 Baseline (baseline_ue)",
                    "ue": ue_rel,
                    "cycles": cycles_rel,
                },
            }
            has_any_ue = ue_rel is not None
            latest_available_ue = ue_rel
            latest_available_cyc = cycles_rel
            for rev in revisions:
                rev_dir = Path(rev["dir"])
                r_ue = rev_dir / "ue" / pid / f"{vid}.png"
                r_ue_alt = rev_dir / pid / f"{vid}.png"
                r_cyc = rev_dir / "cycles" / pid / f"{vid}.png"
                ue_p = r_ue if r_ue.is_file() else (r_ue_alt if r_ue_alt.is_file() else None)
                cyc_p = r_cyc if r_cyc.is_file() else None
                if ue_p or cyc_p:
                    has_any_ue = has_any_ue or (ue_p is not None)
                    cur_ue = verify_rel(rel_from_out(ue_p), f"{full_key} {rev['id']} ue") if ue_p else latest_available_ue
                    cur_cyc = verify_rel(rel_from_out(cyc_p), f"{full_key} {rev['id']} cycles") if cyc_p else latest_available_cyc
                    if cur_ue:
                        latest_available_ue = cur_ue
                    if cur_cyc:
                        latest_available_cyc = cur_cyc
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": cur_ue,
                        "cycles": cur_cyc,
                    }
                elif latest_available_ue or latest_available_cyc:
                    # Fallback cleanly to latest prior UE render when a revision is awaiting UE capture or unmodified
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": latest_available_ue,
                        "cycles": latest_available_cyc,
                    }
            if not has_any_ue:
                missing_files.append(f"{full_key} -> neither baseline_ue nor rev_* UE render exists")

            views_payload.append(
                {
                    "key": full_key,
                    "id": vid,
                    "parcel": pid,
                    "short": v["short"],
                    "title": v["title"],
                    "kind": v["kind"],
                    "closeup": bool(v.get("closeup", False)),
                    "eye": v["eye"],
                    "target": v["target"],
                    "hfov": v["hfov"],
                    "heading_deg": v["heading_deg"],
                    "pitch_deg": v["pitch_deg"],
                    "frame_wh": v["frame_wh"],
                    "render_wh": v["render_wh"],
                    "est_basis": v["est_basis"],
                    "source_files": v["source_files"],
                    "refs": refs_checked,
                    "versions": versions,
                    "priority": diag_entry["priority"],
                    "headline": diag_entry["headline"],
                    "focuses": diag_entry["focuses"],
                    "diag": diag_entry["diag"],
                }
            )

        parcels_payload.append(
            {
                "id": pid,
                "group": p["group"],
                "name": p["name"],
                "road": p["road"],
                "version": p["version"],
                "bounds_xy_m": p["bounds_xy_m"],
                "source_dir": p["source_dir"],
                "ref_to_view": p.get("ref_to_view", {}),
                "views": views_payload,
            }
        )

    if missing_files:
        raise FileNotFoundError(
            f"Broken local image links detected ({len(missing_files)}):\n  " + "\n  ".join(missing_files)
        )

    bev_map_rel = None
    for rev in reversed(revisions):
        cand = Path(rev["dir"]) / "bev_master_plan.png"
        if cand.is_file():
            bev_map_rel = rel_from_out(cand)
            break
    if bev_map_rel:
        verify_rel(bev_map_rel, "bev_master_plan")

    rev_ids = [r["id"] for r in revisions]
    default_rev = DEFAULT_LATEST_REV if DEFAULT_LATEST_REV in rev_ids else (rev_ids[-1] if rev_ids else "baseline_ue")

    payload = {
        "project": catalog["project"],
        "ue_map": catalog["ue_map"],
        "origin_enu_m": catalog["origin_enu_m"],
        "origin_wgs84": catalog["origin_wgs84"],
        "bev_map_rel": bev_map_rel,
        "bev_bounds_enu": [-500.0, 6900.0, 3800.0, 11400.0],
        "default_rev": default_rev,
        "revisions": [{"id": "baseline_ue", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    (OUT_ROOT / "diagnostics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>望京地区（BeijingWangjing）· 实景三维逐机位对比与调优工作台</title>
<style>
:root{
  --bg:#f3f5f2;
  --surface:#ffffff;
  --surface-alt:#edf2ef;
  --ink:#172529;
  --sub:#516268;
  --muted:#73858b;
  --line:#d2dcd7;
  --line-strong:#b6c6bf;
  --teal:#0c5b5d;
  --teal-soft:#e4f1ef;
  --teal-dark:#084143;
  --amber:#a85d0d;
  --amber-soft:#fdf3e4;
  --red:#b12a2a;
  --red-soft:#fdecec;
  --green:#186c43;
  --green-soft:#e6f5ec;
  --shadow:0 1px 3px rgba(16,35,38,.06),0 6px 18px rgba(16,35,38,.05);
  --radius:10px;
}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);font:14px/1.55 "Microsoft YaHei","Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
body{margin:0 auto;padding:0 clamp(12px,2vw,30px) 44px;max-width:2200px}
button,input,select{font:inherit}
button{cursor:pointer;color:var(--ink);border:1px solid var(--line);background:var(--surface);border-radius:7px;padding:6px 11px;line-height:1.3;transition:background .15s,border-color .15s,color .15s}
button:hover:not(:disabled){background:var(--surface-alt);border-color:var(--line-strong)}
button:disabled{opacity:.42;cursor:not-allowed}
button[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:#fff}
:focus-visible{outline:2px solid #c5841d;outline-offset:2px}
code{font-family:Consolas,"Cascadia Code",ui-monospace,monospace;font-size:12.5px;background:#eef3f0;padding:1px 5px;border-radius:4px;color:#0c4d4f}

/* Header */
.topbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px 18px;padding:14px 0 12px;border-bottom:1px solid var(--line)}
.brand h1{margin:0;font-size:clamp(18px,1.5vw,23px);letter-spacing:.02em;font-weight:700;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.brand small{display:block;font:600 11px/1.5 system-ui;letter-spacing:.14em;color:var(--teal);text-transform:uppercase;margin-bottom:2px}
.badges{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:4px 10px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--sub)}
.pill.gi{background:var(--green-soft);border-color:#b3dec4;color:var(--green)}
.pill.btn-pill{cursor:pointer}
.pill.btn-pill:hover{filter:brightness(.97)}
.pill.basket-btn{background:var(--teal-soft);border-color:#a8d4d2;color:var(--teal-dark)}

/* Parcel Navigation */
.parcel-bar{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;padding:10px 0 8px;border-bottom:1px solid var(--line)}
.parcel-group{display:flex;align-items:center;flex-wrap:wrap;gap:6px}
.group-tag{font-size:11.5px;font-weight:700;color:var(--muted);letter-spacing:.06em;padding:2px 6px;border-radius:5px;background:#e6ece9}
.group-tag.bev{color:#fff;background:#186c43}
.group-tag.core{color:var(--teal-dark);background:var(--teal-soft)}
.parcel-btn{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;font-weight:600;font-size:13.5px}
.parcel-btn .cnt{font-size:11.5px;opacity:.72;font-weight:500}
.parcel-btn .pdot{width:7px;height:7px;border-radius:50%;background:#c2442d}
.parcel-btn .pdot.p1{background:#d4861e}
.parcel-btn[aria-pressed=true] .pdot{background:#9ff5d4}

/* Camera Sub-nav */
.cam-bar{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:9px 0 8px}
.cam-btn{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:5px 10px;background:#fff}
.cam-btn .num{font:700 11px/1 system-ui;color:var(--muted)}
.cam-btn[aria-pressed=true] .num{color:#b6e6e3}
.cam-btn .kind-tag{font-size:10.5px;padding:1px 5px;border-radius:4px;font-weight:700}
.cam-btn .kind-tag.reg{background:#e3f1f1;color:var(--teal-dark)}
.cam-btn .kind-tag.est{background:var(--amber-soft);color:var(--amber)}
.cam-btn .kind-tag.chk{background:#eceff0;color:#55666c}
.cam-btn[aria-pressed=true] .kind-tag{background:rgba(255,255,255,.22);color:#fff}

/* Main Control Toolbar */
.toolbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 14px;padding:8px 12px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);margin-bottom:10px}
.tool-row{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px}
.seg{display:inline-flex;background:var(--surface-alt);padding:3px;border-radius:8px;gap:2px}
.seg button{border-color:transparent;background:transparent;padding:5px 10px;font-size:13px;font-weight:500}
.seg button:hover:not([aria-pressed=true]){background:#dce5e0}
.seg button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.sub-strip{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:0 0 10px}
.sub-strip .lbl{font-size:12px;font-weight:700;color:var(--sub);margin-right:2px}
.focus-btn{font-size:12.5px;padding:4px 10px;border-radius:999px;background:#fff}
.focus-btn[aria-pressed=true]{background:var(--teal);color:#fff;border-color:var(--teal)}
.ref-btn{font-size:12px;padding:4px 9px;border-radius:6px}
.ref-btn[aria-pressed=true]{background:#224c68;border-color:#224c68;color:#fff}
.zoom-box{display:inline-flex;align-items:center;gap:4px;background:var(--surface-alt);padding:3px 6px;border-radius:8px;font-size:12.5px}
.zoom-box button{padding:3px 8px;font-size:12.5px;border-color:transparent;background:#fff}
.zoom-val{min-width:44px;text-align:center;font-weight:700;font-variant-numeric:tabular-nums}
.coord-readout{font:600 12px/1 Consolas,monospace;color:var(--sub);min-width:118px;text-align:right}
.nav-step{display:inline-flex;align-items:center;gap:5px}
.nav-step span{font-size:12.5px;font-weight:600;color:var(--sub);min-width:48px;text-align:center}

/* Stage Grids */
#stageWrap{margin-bottom:10px}
.grid-stage{display:grid;gap:10px;align-items:start;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr))}
.pane-card{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow)}
.pane-card.primary-ue{border-color:#9fc5c1}
.pane-head{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 12px;background:#f8faf9;border-bottom:1px solid var(--line);font-size:13px}
.pane-card.primary-ue .pane-head{background:#e7f3f1}
.pane-title{font-weight:700;display:flex;align-items:center;gap:7px}
.pane-tag{font-size:11px;font-weight:700;padding:1px 6px;border-radius:4px;background:#dce6e3;color:var(--ink)}
.pane-card.primary-ue .pane-tag{background:var(--teal);color:#fff}
.pane-meta{color:var(--sub);font-size:12px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.pane-meta a{color:var(--teal);text-decoration:none;font-weight:600}
.pane-meta a:hover{text-decoration:underline}

/* Zoomable Viewport Box */
.viewport{position:relative;overflow:hidden;background:#ced6d3;cursor:grab;user-select:none;touch-action:none;width:100%}
.viewport.zoomed{cursor:grab}
.viewport.dragging{cursor:grabbing}
.viewport img.sync-img{display:block;width:100%;height:auto;transform-origin:0 0;will-change:transform;pointer-events:none}
.crosshair{position:absolute;width:16px;height:16px;margin:-8px 0 0 -8px;border:2px solid #ffea70;border-radius:50%;box-shadow:0 0 0 1px rgba(0,0,0,.65);pointer-events:none;opacity:0;transition:opacity .12s;z-index:6}
.viewport.show-cross .crosshair{opacity:1}

/* Curtain & Onion-skin Overlay Stages */
.overlay-wrap{max-width:min(100%,1260px);margin:0 auto}
.overlay-controls{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px 14px;padding:8px 12px;background:#f8faf9;border-bottom:1px solid var(--line);font-size:12.5px}
.overlay-controls input[type=range]{width:220px;accent-color:var(--teal);vertical-align:middle}
.overlay-stage{position:relative;overflow:hidden;background:#ced6d3;user-select:none;touch-action:none;cursor:grab}
.overlay-stage.dragging{cursor:grabbing}
.overlay-layer{position:relative;width:100%}
.overlay-layer img{display:block;width:100%;height:auto;transform-origin:0 0;will-change:transform;pointer-events:none}
.overlay-top{position:absolute;inset:0;overflow:hidden;pointer-events:none}
.overlay-top img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;transform-origin:0 0;will-change:transform}
.curtain-handle{position:absolute;top:0;bottom:0;width:3px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.45),0 0 10px rgba(0,0,0,.35);z-index:8;cursor:ew-resize}
.curtain-knob{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:34px;height:34px;border-radius:50%;background:var(--teal);color:#fff;border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px}
.curtain-pill{position:absolute;top:12px;z-index:7;background:rgba(15,28,32,.78);color:#fff;padding:3px 9px;border-radius:999px;font-size:12px;font-weight:600;pointer-events:none}
.curtain-pill.left{left:12px}
.curtain-pill.right{right:12px}

/* Diagnostic Card */
.diag-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px 16px;margin-top:12px}
.diag-top{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px 16px;padding-bottom:11px;border-bottom:1px solid var(--line)}
.diag-title h2{margin:0 0 4px;font-size:16.5px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.prio{font-size:11px;font-weight:800;padding:2px 7px;border-radius:5px;letter-spacing:.04em}
.prio.P0{background:var(--red-soft);color:var(--red);border:1px solid #f0bcbc}
.prio.P1{background:var(--amber-soft);color:var(--amber);border:1px solid #efd2a6}
.prio.P2{background:var(--green-soft);color:var(--green);border:1px solid #b8e0c7}
.headline{margin:0;color:var(--teal-dark);font-weight:600;font-size:13.5px}
.diag-actions{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
.btn-primary{background:var(--teal);border-color:var(--teal);color:#fff;font-weight:600}
.btn-primary:hover{background:var(--teal-dark);border-color:var(--teal-dark);color:#fff}
.meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:10px 18px;padding:11px 0;border-bottom:1px solid var(--line);font-size:12.5px}
.meta-item b{display:block;color:var(--muted);font-size:11.5px;margin-bottom:3px;text-transform:uppercase;letter-spacing:.05em}
.src-chips{display:flex;flex-wrap:wrap;gap:5px}
.src-chip{font-family:Consolas,monospace;font-size:12px;padding:2px 7px;background:#edf3f1;border:1px solid #c9dad5;border-radius:5px;color:var(--teal-dark);cursor:pointer}
.src-chip:hover{background:#dceae6}

.diag-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:10px;padding-top:12px}
.cat-box{border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfb;transition:border-color .15s,background .15s}
.cat-box.checked{border-color:var(--teal);background:#eff8f7}
.cat-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:5px}
.cat-head label{display:flex;align-items:center;gap:7px;font-weight:700;font-size:13px;cursor:pointer;color:var(--ink)}
.cat-head input[type=checkbox]{accent-color:var(--teal);width:15px;height:15px}
.cat-body{margin:0;color:#36484e;font-size:13px;line-height:1.58}

/* Footer & Modals */
footer{margin-top:18px;padding-top:12px;border-top:1px solid var(--line);color:var(--sub);font-size:12.5px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
dialog{border:1px solid var(--line-strong);border-radius:12px;padding:0;max-width:min(94vw,1080px);width:100%;box-shadow:0 20px 50px rgba(0,0,0,.22);background:var(--surface);color:var(--ink)}
dialog::backdrop{background:rgba(12,24,27,.52)}
.dlg-head{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line)}
.dlg-head h3{margin:0;font-size:15.5px}
.dlg-body{padding:14px 16px;max-height:78vh;overflow:auto}
.gi-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.gi-pair img{width:100%;border-radius:8px;border:1px solid var(--line)}
.basket-text{width:100%;min-height:220px;font-family:Consolas,monospace;font-size:12.5px;padding:10px;border:1px solid var(--line-strong);border-radius:8px;background:#f7faf9;color:var(--ink)}
.toast{position:fixed;bottom:22px;right:22px;background:var(--ink);color:#fff;padding:9px 15px;border-radius:8px;font-size:13px;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.22);opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity .18s,transform .18s;z-index:50}
.toast.show{opacity:1;transform:translateY(0)}
.empty-note{padding:28px;text-align:center;color:var(--sub);font-size:13.5px}

/* Full-Page All-Views Side-by-Side Comparison Gallery */
.gallery-sec{margin-top:20px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px 16px}
.gallery-top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px 16px;padding-bottom:12px;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:15;background:var(--surface)}
.gallery-top h2{margin:0;font-size:17px;display:flex;align-items:center;gap:8px}
.gal-group-hd{margin:18px 0 10px;padding:8px 12px;border-left:4px solid var(--teal);background:var(--surface-alt);border-radius:0 7px 7px 0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
.gal-group-hd h3{margin:0;font-size:15px}
.gal-row{border:1px solid var(--line);border-radius:9px;overflow:hidden;margin-bottom:14px;background:#fcfdfc}
.gal-row.active-row{border-color:var(--teal);box-shadow:0 0 0 2px rgba(12,91,93,.15)}
.gal-row-hd{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 12px;padding:8px 12px;background:#f4f8f6;border-bottom:1px solid var(--line)}
.gal-row-title{font-weight:700;font-size:13.5px;display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.gal-row-acts{display:flex;align-items:center;flex-wrap:wrap;gap:5px}
.gal-row-acts button{padding:3px 9px;font-size:12px}
.gal-grid{display:grid;grid-template-columns:repeat(var(--gcols,2),minmax(0,1fr));gap:8px;padding:8px;background:#eef2f0}
.gal-cell{background:#fff;border:1px solid var(--line);border-radius:7px;overflow:hidden;display:flex;flex-direction:column}
.gal-cell.ue-cell{border-color:#9fc5c1}
.gal-cell-cap{display:flex;justify-content:space-between;align-items:center;padding:5px 10px;font-size:12px;font-weight:600;background:#f8faf9;border-bottom:1px solid var(--line);color:var(--sub)}
.gal-cell.ue-cell .gal-cell-cap{background:#e7f3f1;color:var(--teal-dark)}
.gal-cell img{display:block;width:100%;height:auto;background:#cfd7d4;cursor:zoom-in}
.gal-diag-bar{padding:7px 12px;font-size:12.5px;color:var(--sub);border-top:1px solid var(--line);background:#fff}

@media(max-width:1080px){
  .grid-stage[data-cols="3"]{--cols:2}
  .gal-grid{--gcols:2!important}
}
@media(max-width:740px){
  .grid-stage,.gal-grid{--cols:1!important;--gcols:1!important}
  .gi-pair{grid-template-columns:1fr}
  .overlay-controls input[type=range]{width:150px}
}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">
    <small>AUTOSIM2 · BEIJING WANGJING · GLOBAL BEV-FIRST RECONSTRUCTION</small>
    <h1>望京地区实景三维 · 全局 BEV 统一建图与多视角街景对比工作台</h1>
  </div>
  <div class="badges">
    <span class="pill" id="statsPill">9 分组 · 62 机位</span>
    <button class="pill btn-pill" id="jumpGalleryBtn" style="background:#0c5b5d;border-color:#0c5b5d;color:#fff">一页长卷浏览全部「街景 vs 渲染图」 ↓</button>
    <button class="pill btn-pill" id="openBevMap" style="background:#e6f5ec;border-color:#9fd8b5;color:#145c38">全局 BEV 机位坐标地图</button>
    <button class="pill gi btn-pill" id="openGiProof" title="查看硬件光追 Lumen 全局光照开启前后像素实测对比">HWRT Lumen GI 已验证</button>
    <button class="pill basket-btn btn-pill" id="openBasket">待改备忘清单 (<span id="basketCount">0</span>)</button>
  </div>
</header>

<section class="parcel-bar" id="parcelBar" aria-label="切换地块"></section>
<nav class="cam-bar" id="camBar" aria-label="切换机位"></nav>

<section class="toolbar">
  <div class="tool-row">
    <div class="seg" id="modeSeg" role="group" aria-label="对比模式"></div>
    <div class="seg" id="revSeg" role="group" aria-label="模型版本"></div>
  </div>
  <div class="tool-row">
    <div class="zoom-box">
      <button id="zoomOut" title="缩小">−</button>
      <span class="zoom-val" id="zoomPct">100%</span>
      <button id="zoomIn" title="放大">+</button>
      <button id="zoomReset" title="重置视图 (0)">重置</button>
    </div>
    <span class="coord-readout" id="coordReadout">光标 (—, —)</span>
    <div class="nav-step">
      <button id="prevBtn" title="上一机位 (←)">←</button>
      <span id="stepPos">1 / 50</span>
      <button id="nextBtn" title="下一机位 (→)">→</button>
    </div>
  </div>
</section>

<div class="sub-strip" id="refStrip" hidden></div>
<div class="sub-strip" id="focusStrip"></div>

<main id="stageWrap"></main>

<section class="diag-card" id="diagCard"></section>

<section class="gallery-sec" id="gallerySec">
  <div class="gallery-top">
    <div>
      <h2>全区「百度街景 / 3D 实景 vs UE 5.9 精修渲染图」一页式并排对比长卷</h2>
      <div style="font-size:12.5px;color:var(--sub)">直接向下滚动即可逐点对比全部实景照片与渲染画面；点击任意图片或右上「载入放大/卷帘台」可进入同步缩放与叠影核对。</div>
    </div>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg" id="galScopeSeg" role="group" aria-label="长卷范围"></div>
      <div class="seg" id="galColSeg" role="group" aria-label="长卷列数"></div>
    </div>
  </div>
  <div id="galleryBody"></div>
</section>

<footer>
  <div>离线本机目视对照 · 百度街景原图保留于原目录（不复制入库、不做贴图） · 冻结基线只读</div>
  <div>快捷键：<code>← / →</code> 切机位 · <code>1-4</code> 切模式 · 滚轮同步缩放 / 拖拽同步平移 · 双击 2.5× · <code>0</code> 重置</div>
</footer>

<dialog id="giDialog">
  <div class="dlg-head">
    <h3>UE 5.9 硬件光追全局光照（HWRT Hit-Lighting Lumen GI）实测验证</h3>
    <button id="closeGi">关闭</button>
  </div>
  <div class="dlg-body">
    <p id="giSummary" style="margin:0 0 12px;color:var(--sub);font-size:13px"></p>
    <div class="gi-pair" id="giPair"></div>
  </div>
</dialog>

<dialog id="bevDialog" style="max-width:min(95vw,1380px)">
  <div class="dlg-head">
    <h3>望京核心连片区（3.2 × 2.5 km）全局统一 BEV 建筑底图与多视角机位分布（点击机位圆点直接跳转）</h3>
    <button id="closeBev">关闭</button>
  </div>
  <div class="dlg-body">
    <div id="bevMapBox" style="position:relative;width:100%;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#ecf1eb"></div>
  </div>
</dialog>

<dialog id="basketDialog">
  <div class="dlg-head">
    <h3>已勾选的调优指令清单（可直接粘贴发给 Agent 启动阶段二改模）</h3>
    <div style="display:flex;gap:8px">
      <button class="btn-primary" id="copyBasket">一键复制全部清单</button>
      <button id="clearBasket">清空</button>
      <button id="closeBasket">关闭</button>
    </div>
  </div>
  <div class="dlg-body">
    <p style="margin:0 0 8px;color:var(--sub);font-size:12.5px">在任意机位的五类差异卡片上勾选需要修改的项目，系统会自动按地块、机位、源码路径与问题归类汇总：</p>
    <textarea class="basket-text" id="basketText" readonly></textarea>
  </div>
</dialog>

<div class="toast" id="toast">已复制</div>

<script>
const APP_DATA = __APP_DATA_JSON__;

const CAT_META = [
  ['camera', '① 相机 / 视场角偏差'],
  ['massing', '② 建筑大体量与天际线'],
  ['facade', '③ 幕墙分格与玻璃反射'],
  ['ground15m', '④ 首层 15m 裙房 / 入口 / 店招'],
  ['street_env', '⑤ 道路护栏 / 标线 / 行道树 / 遮挡'],
];

const flatViews = [];
for (const p of APP_DATA.parcels) {
  for (const v of p.views) {
    flatViews.push({ parcel: p, view: v });
  }
}

const state = {
  idx: flatViews.length > 1 ? 1 : 0,
  mode: 'pair',       // 'pair' | 'triple' | 'curtain' | 'onion'
  rev: APP_DATA.default_rev || APP_DATA.revisions[APP_DATA.revisions.length - 1].id,
  refIdx: 0,
  overlayEngine: 'ue', // 'ue' | 'cycles'
  curtainPct: 50,
  onionPct: 50,
  blinkOn: false,
  blinkTimer: null,
  activeFocus: '',
  galScope: 'all',      // 'all' | 'core_bev' | 'current'
  galCols: 2,           // 2 (Streetview vs Selected Rev) | 3 (Streetview vs Prev/Baseline vs Selected Rev)
  galRefs: {},          // view.key -> selected refIdx inside gallery row
  // Normalized pan & zoom:
  // transform: translate(tx*W, ty*H) scale(scale) with transform-origin: 0 0
  // Center normalized point (cx, cy) maps to (0.5, 0.5) => tx = 0.5 - cx*scale, ty = 0.5 - cy*scale
  scale: 1.0,
  tx: 0.0,
  ty: 0.0,
  basket: {}, // key: `${view.key}::${catKey}` -> { viewKey, parcel, viewId, catLabel, text, sources }
};

try {
  const saved = localStorage.getItem('wj_polish_basket_v1');
  if (saved) state.basket = JSON.parse(saved);
} catch {}

const $ = id => document.getElementById(id);
let toastTimer = null;
function showToast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 1800);
}

async function copyText(txt, okMsg = '已复制到剪贴板') {
  try {
    await navigator.clipboard.writeText(txt);
    showToast(okMsg);
  } catch {
    const ta = document.createElement('textarea');
    ta.value = txt;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    ta.remove();
    showToast(okMsg);
  }
}

function saveBasket() {
  try { localStorage.setItem('wj_polish_basket_v1', JSON.stringify(state.basket)); } catch {}
  $('basketCount').textContent = Object.keys(state.basket).length;
}

function curEntry() { return flatViews[state.idx]; }
function curView() { return flatViews[state.idx].view; }
function curParcel() { return flatViews[state.idx].parcel; }

function clampPan() {
  if (state.scale <= 1.0001) {
    state.scale = 1.0;
    state.tx = 0.0;
    state.ty = 0.0;
    return;
  }
  const minT = 1.0 - state.scale;
  state.tx = Math.max(minT, Math.min(0.0, state.tx));
  state.ty = Math.max(minT, Math.min(0.0, state.ty));
}

function applyTransform() {
  clampPan();
  $('zoomPct').textContent = Math.round(state.scale * 100) + '%';
  const css = `translate(${(state.tx * 100).toFixed(4)}%, ${(state.ty * 100).toFixed(4)}%) scale(${state.scale.toFixed(4)})`;
  document.querySelectorAll('.sync-img').forEach(img => {
    img.style.transform = css;
  });
  document.querySelectorAll('.viewport, .overlay-stage').forEach(vp => {
    vp.classList.toggle('zoomed', state.scale > 1.01);
  });
}

function resetView(clearFocus = true) {
  state.scale = 1.0;
  state.tx = 0.0;
  state.ty = 0.0;
  if (clearFocus) state.activeFocus = '';
  applyTransform();
  renderFocusStrip();
}

function focusOn(xNorm, yNorm, scaleVal, label = '') {
  state.scale = Math.max(1.0, Math.min(6.0, scaleVal));
  state.tx = 0.5 - xNorm * state.scale;
  state.ty = 0.5 - yNorm * state.scale;
  state.activeFocus = label;
  applyTransform();
  renderFocusStrip();
}

function zoomAround(newScale, uNorm, vNorm) {
  newScale = Math.max(1.0, Math.min(6.0, newScale));
  if (Math.abs(newScale - state.scale) < 1e-4) return;
  // Image normalized coord under cursor before zoom:
  const imgX = (uNorm - state.tx) / state.scale;
  const imgY = (vNorm - state.ty) / state.scale;
  state.scale = newScale;
  state.tx = uNorm - imgX * state.scale;
  state.ty = vNorm - imgY * state.scale;
  state.activeFocus = '';
  applyTransform();
  renderFocusStrip();
}

function stopBlink() {
  if (state.blinkTimer) {
    clearInterval(state.blinkTimer);
    state.blinkTimer = null;
  }
  state.blinkOn = false;
}

function getVersionAssets(v, revId) {
  return v.versions[revId] || v.versions.baseline_ue || v.versions.baseline;
}

function go(newIdx) {
  stopBlink();
  state.idx = (newIdx + flatViews.length) % flatViews.length;
  state.refIdx = 0;
  state.scale = 1.0;
  state.tx = 0.0;
  state.ty = 0.0;
  state.activeFocus = '';
  const v = curView();
  history.replaceState(null, '', '#' + v.key);
  renderAll();
}

function renderParcels() {
  const bar = $('parcelBar');
  const activePid = curParcel().id;
  bar.innerHTML = '';

  const groups = [
    { key: 'bev', label: '全局 BEV 鸟瞰总览 · 4.3×4.5km 统一规划', cls: 'bev' },
    { key: 'core', label: '大望京北核心四区 · 多角度街景精调', cls: 'core' },
    { key: 'ext', label: '大望京南东四区 · 全域统一精调', cls: 'ext' },
  ];
  for (const g of groups) {
    const gParcels = APP_DATA.parcels.filter(x => x.group === g.key);
    if (!gParcels.length) continue;
    const wrap = document.createElement('div');
    wrap.className = 'parcel-group';
    const tag = document.createElement('span');
    tag.className = 'group-tag ' + g.cls;
    tag.textContent = g.label;
    wrap.appendChild(tag);

    for (const p of gParcels) {
      const btn = document.createElement('button');
      btn.className = 'parcel-btn';
      btn.setAttribute('aria-pressed', String(p.id === activePid));
      const hasP0 = p.views.some(v => v.priority === 'P0');
      btn.innerHTML = `<span class="pdot ${hasP0 ? 'p0' : 'p1'}"></span>${p.name}<span class="cnt">${p.views.length}</span>`;
      btn.title = `${p.id} · ${p.road} (${p.version})`;
      btn.onclick = () => {
        const firstIdx = flatViews.findIndex(x => x.parcel.id === p.id);
        if (firstIdx >= 0) go(firstIdx);
      };
      wrap.appendChild(btn);
    }
    bar.appendChild(wrap);
  }
}

function renderCamBar() {
  const bar = $('camBar');
  const p = curParcel();
  const activeKey = curView().key;
  bar.innerHTML = '';
  p.views.forEach((v, i) => {
    const btn = document.createElement('button');
    btn.className = 'cam-btn';
    btn.setAttribute('aria-pressed', String(v.key === activeKey));
    const kCls = v.kind === 'registered' ? 'reg' : (v.kind === 'estimated' ? 'est' : 'chk');
    const kTxt = v.kind === 'registered' ? '登记' : (v.kind === 'estimated' ? '估算' : '模型');
    btn.innerHTML = `<span class="num">${String(i + 1).padStart(2, '0')}</span><span>${v.short}</span><span class="kind-tag ${kCls}">${kTxt}</span>`;
    btn.onclick = () => {
      const targetIdx = flatViews.findIndex(x => x.view.key === v.key);
      if (targetIdx >= 0) go(targetIdx);
    };
    bar.appendChild(btn);
  });
}

function renderToolbar() {
  const v = curView();
  const hasRevs = APP_DATA.revisions.length > 1;
  const verAssets = getVersionAssets(v, state.rev);
  const modes = [
    ['pair', '1 · 双图 (街景 vs UE)'],
    ['triple', hasRevs ? '2 · 三图 (街景 / 基线 / 精修)' : '2 · 三图 (街景 / Cycles / UE)'],
    ['curtain', '3 · 卷帘拉杆叠图'],
    ['onion', '4 · 半透明叠影'],
  ];
  const seg = $('modeSeg');
  seg.innerHTML = '';
  for (const [mid, mlbl] of modes) {
    const b = document.createElement('button');
    b.textContent = mlbl;
    b.setAttribute('aria-pressed', String(state.mode === mid));
    b.onclick = () => {
      stopBlink();
      state.mode = mid;
      renderToolbar();
      renderStage();
    };
    seg.appendChild(b);
  }

  const rseg = $('revSeg');
  rseg.innerHTML = '';
  for (const r of APP_DATA.revisions) {
    const b = document.createElement('button');
    b.textContent = r.label;
    b.setAttribute('aria-pressed', String(state.rev === r.id));
    b.onclick = () => {
      state.rev = r.id;
      renderToolbar();
      renderStage();
      renderGallery();
    };
    rseg.appendChild(b);
  }
  if (!hasRevs) {
    const hint = document.createElement('span');
    hint.style.cssText = 'font-size:11.5px;color:var(--muted);padding:0 7px;align-self:center';
    hint.textContent = '阶段二生成 rev_01 后自动解锁前后同框对比';
    rseg.appendChild(hint);
  }

  $('stepPos').textContent = `${state.idx + 1} / ${flatViews.length}`;
}

function renderRefStrip() {
  const v = curView();
  const strip = $('refStrip');
  if (!v.refs || v.refs.length <= 1) {
    strip.hidden = true;
    strip.innerHTML = '';
    return;
  }
  strip.hidden = false;
  strip.innerHTML = '<span class="lbl">切换街景参考图（同点多视角 / 补拍）：</span>';
  v.refs.forEach((r, i) => {
    const b = document.createElement('button');
    b.className = 'ref-btn';
    b.textContent = r.label;
    b.title = r.meta;
    b.setAttribute('aria-pressed', String(i === state.refIdx));
    b.onclick = () => {
      const p = curParcel();
      const targetVid = p.ref_to_view && p.ref_to_view[r.id];
      if (targetVid && targetVid !== v.id) {
        const jumpIdx = flatViews.findIndex(x => x.parcel.id === p.id && x.view.id === targetVid);
        if (jumpIdx >= 0) {
          go(jumpIdx);
          showToast(`已同步切换至 ${r.id} 精确同机位渲染 (${targetVid})`);
          return;
        }
      }
      state.refIdx = i;
      renderRefStrip();
      renderStage();
    };
    strip.appendChild(b);
  });
}

function renderFocusStrip() {
  const v = curView();
  const strip = $('focusStrip');
  strip.innerHTML = '<span class="lbl">同步聚焦预设：</span>';
  const allBtn = document.createElement('button');
  allBtn.className = 'focus-btn';
  allBtn.textContent = '全图 100%';
  allBtn.setAttribute('aria-pressed', String(state.scale <= 1.01 && !state.activeFocus));
  allBtn.onclick = () => resetView(true);
  strip.appendChild(allBtn);

  for (const f of (v.focuses || [])) {
    const b = document.createElement('button');
    b.className = 'focus-btn';
    b.textContent = `${f.label} (${f.scale.toFixed(1)}×)`;
    b.setAttribute('aria-pressed', String(state.activeFocus === f.label));
    b.onclick = () => {
      if (state.activeFocus === f.label) resetView(true);
      else focusOn(f.x, f.y, f.scale, f.label);
    };
    strip.appendChild(b);
  }
}

function attachSyncHandlers(vp) {
  let drag = null;

  vp.addEventListener('wheel', e => {
    if (e.ctrlKey || e.metaKey || !e.deltaY) return;
    e.preventDefault();
    const rect = vp.getBoundingClientRect();
    const u = (e.clientX - rect.left) / rect.width;
    const w = (e.clientY - rect.top) / rect.height;
    const factor = e.deltaY < 0 ? 1.22 : (1 / 1.22);
    zoomAround(state.scale * factor, u, w);
  }, { passive: false });

  vp.addEventListener('dblclick', e => {
    const rect = vp.getBoundingClientRect();
    const u = (e.clientX - rect.left) / rect.width;
    const w = (e.clientY - rect.top) / rect.height;
    if (state.scale > 1.15) resetView(true);
    else zoomAround(2.5, u, w);
  });

  vp.addEventListener('pointerdown', e => {
    if (e.button !== 0 || e.target.closest('.curtain-handle')) return;
    if (state.scale <= 1.01) return;
    vp.setPointerCapture(e.pointerId);
    vp.classList.add('dragging');
    drag = { x: e.clientX, y: e.clientY, tx: state.tx, ty: state.ty };
  });

  vp.addEventListener('pointermove', e => {
    const rect = vp.getBoundingClientRect();
    const u = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const w = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
    const imgX = Math.max(0, Math.min(1, (u - state.tx) / state.scale));
    const imgY = Math.max(0, Math.min(1, (w - state.ty) / state.scale));
    $('coordReadout').textContent = `(${imgX.toFixed(3)}, ${imgY.toFixed(3)})`;

    document.querySelectorAll('.viewport').forEach(el => {
      el.classList.add('show-cross');
      const ch = el.querySelector('.crosshair');
      if (ch) {
        ch.style.left = (u * 100).toFixed(2) + '%';
        ch.style.top = (w * 100).toFixed(2) + '%';
      }
    });

    if (drag && vp.hasPointerCapture(e.pointerId)) {
      state.tx = drag.tx + (e.clientX - drag.x) / rect.width;
      state.ty = drag.ty + (e.clientY - drag.y) / rect.height;
      state.activeFocus = '';
      applyTransform();
    }
  });

  vp.addEventListener('pointerleave', () => {
    document.querySelectorAll('.viewport').forEach(el => el.classList.remove('show-cross'));
  });

  const endDrag = () => { drag = null; vp.classList.remove('dragging'); };
  vp.addEventListener('pointerup', endDrag);
  vp.addEventListener('pointercancel', endDrag);
}

function makePaneCard(title, tag, metaTxt, imgPath, wh, isPrimaryUe = false) {
  const fig = document.createElement('figure');
  fig.className = 'pane-card' + (isPrimaryUe ? ' primary-ue' : '');
  const head = document.createElement('figcaption');
  head.className = 'pane-head';
  head.innerHTML = `<span class="pane-title"><span>${title}</span><span class="pane-tag">${tag}</span></span>` +
    `<span class="pane-meta"><span>${metaTxt}</span>${imgPath ? `<a href="${imgPath}" target="_blank" rel="noopener">原图 ↗</a>` : ''}</span>`;
  fig.appendChild(head);

  if (!imgPath) {
    const empty = document.createElement('div');
    empty.className = 'empty-note';
    empty.textContent = '该估算/补拍机位无对应 Cycles 基线图，请使用 UE 5.9 Lumen GI 对比或切回双图模式。';
    fig.appendChild(empty);
    return fig;
  }

  const vp = document.createElement('div');
  vp.className = 'viewport';
  const img = new Image();
  img.className = 'sync-img';
  img.src = imgPath;
  img.alt = `${title} · ${curView().key}`;
  if (wh) { img.width = wh[0]; img.height = wh[1]; }
  const cross = document.createElement('div');
  cross.className = 'crosshair';
  vp.append(img, cross);
  attachSyncHandlers(vp);
  fig.appendChild(vp);
  return fig;
}

function renderStage() {
  const wrap = $('stageWrap');
  const v = curView();
  const activeRef = (v.refs && v.refs[state.refIdx]) || null;
  const baseVer = v.versions.baseline_ue || v.versions.baseline;
  const selVer = getVersionAssets(v, state.rev);
  const hasRevs = APP_DATA.revisions.length > 1 && state.rev !== 'baseline' && state.rev !== 'baseline_ue';

  wrap.innerHTML = '';

  if (state.mode === 'pair' || state.mode === 'triple') {
    const grid = document.createElement('div');
    grid.className = 'grid-stage';
    const cards = [];

    if (activeRef) {
      cards.push(makePaneCard(
        '百度街景原图',
        activeRef.id,
        `${activeRef.meta} · ${activeRef.wh[0]}×${activeRef.wh[1]}`,
        activeRef.path,
        activeRef.wh,
        false
      ));
    }

    if (state.mode === 'triple') {
      if (hasRevs) {
        const rev03Ver = v.versions.rev_03_master;
        const useRev03 = (state.rev === 'rev_04_polish' && rev03Ver && rev03Ver.ue && !(baseVer && baseVer.ue));
        const midVer = (baseVer && baseVer.ue) ? baseVer : (useRev03 ? rev03Ver : (v.versions.rev_01_bev || baseVer));
        const midTitle = (baseVer && baseVer.ue) ? '精修前基线 (旧分块 Baseline)' : (useRev03 ? '上一版全域基座 (rev_03_master)' : '精修前基座 (BEV 初版 rev_01_bev)');
        const midTag = (baseVer && baseVer.ue) ? 'baseline_ue' : (useRev03 ? 'rev_03_master' : 'rev_01_bev');
        cards.push(makePaneCard(
          midTitle,
          midTag,
          `UE 5.9 HWRT Lumen GI · HFOV ${v.hfov}°`,
          midVer ? midVer.ue : null,
          v.render_wh,
          false
        ));
      } else {
        cards.push(makePaneCard(
          'Cycles 基线渲染',
          curParcel().version,
          baseVer.cycles ? `Blender Cycles · HFOV ${v.hfov}°` : '仅登记机位含 Cycles',
          baseVer.cycles,
          v.frame_wh,
          false
        ));
      }
    }

    cards.push(makePaneCard(
      hasRevs ? `精修后 (${selVer.label})` : 'UE 5.9 硬件光追 Lumen GI',
      hasRevs ? selVer.id : 'HWRT Hit-Lighting',
      `${v.render_wh[0]}×${v.render_wh[1]} · HFOV ${v.hfov}°`,
      selVer.ue || baseVer.ue,
      v.render_wh,
      true
    ));

    grid.style.setProperty('--cols', String(cards.length));
    grid.dataset.cols = String(cards.length);
    cards.forEach(c => grid.appendChild(c));
    wrap.appendChild(grid);
    applyTransform();
    return;
  }

  // Curtain or Onion-skin Overlay Mode
  const topPath = (state.overlayEngine === 'cycles' && (selVer.cycles || baseVer.cycles))
    ? (selVer.cycles || baseVer.cycles)
    : (selVer.ue || baseVer.ue);
  const topLabel = (state.overlayEngine === 'cycles' && (selVer.cycles || baseVer.cycles))
    ? 'Cycles 基线'
    : `UE 5.9 Lumen GI (${selVer.label})`;
  const bottomPath = activeRef ? activeRef.path : (baseVer.cycles || baseVer.ue);
  const bottomLabel = activeRef ? `百度街景 · ${activeRef.id}` : 'Cycles 基线';

  const outer = document.createElement('div');
  outer.className = 'pane-card overlay-wrap primary-ue';

  const ctrl = document.createElement('div');
  ctrl.className = 'overlay-controls';
  const leftCtrl = document.createElement('div');
  leftCtrl.style.cssText = 'display:flex;align-items:center;gap:8px;flex-wrap:wrap';
  leftCtrl.innerHTML = `<strong>叠图目标：</strong>`;
  const btnUe = document.createElement('button');
  btnUe.textContent = 'UE 5.9 Lumen GI';
  btnUe.setAttribute('aria-pressed', String(state.overlayEngine === 'ue'));
  btnUe.onclick = () => { state.overlayEngine = 'ue'; renderStage(); };
  const btnCyc = document.createElement('button');
  btnCyc.textContent = 'Cycles 基线';
  btnCyc.disabled = !(selVer.cycles || baseVer.cycles);
  btnCyc.setAttribute('aria-pressed', String(state.overlayEngine === 'cycles'));
  btnCyc.onclick = () => { state.overlayEngine = 'cycles'; renderStage(); };
  leftCtrl.append(btnUe, btnCyc);

  const rightCtrl = document.createElement('div');
  rightCtrl.style.cssText = 'display:flex;align-items:center;gap:8px;flex-wrap:wrap';

  const stage = document.createElement('div');
  stage.className = 'overlay-stage';

  const baseLayer = document.createElement('div');
  baseLayer.className = 'overlay-layer';
  const imgBot = new Image();
  imgBot.className = 'sync-img';
  imgBot.src = bottomPath;
  imgBot.alt = bottomLabel;
  baseLayer.appendChild(imgBot);

  const topLayer = document.createElement('div');
  topLayer.className = 'overlay-top';
  const imgTop = new Image();
  imgTop.className = 'sync-img';
  imgTop.src = topPath;
  imgTop.alt = topLabel;
  topLayer.appendChild(imgTop);

  const pillL = document.createElement('span');
  pillL.className = 'curtain-pill left';
  pillL.textContent = bottomLabel;
  const pillR = document.createElement('span');
  pillR.className = 'curtain-pill right';
  pillR.textContent = topLabel;

  stage.append(baseLayer, topLayer, pillL, pillR);
  attachSyncHandlers(stage);

  if (state.mode === 'curtain') {
    const rng = document.createElement('input');
    rng.type = 'range'; rng.min = '0'; rng.max = '100'; rng.value = String(state.curtainPct);
    const valLbl = document.createElement('span');
    valLbl.style.cssText = 'font-weight:700;min-width:44px';
    valLbl.textContent = state.curtainPct + '%';
    const resetC = document.createElement('button');
    resetC.textContent = '居中 50%';

    const handle = document.createElement('div');
    handle.className = 'curtain-handle';
    handle.innerHTML = '<div class="curtain-knob">⇄</div>';
    stage.appendChild(handle);

    const setSplit = pct => {
      state.curtainPct = Math.max(0, Math.min(100, pct));
      rng.value = String(Math.round(state.curtainPct));
      valLbl.textContent = Math.round(state.curtainPct) + '%';
      topLayer.style.clipPath = `inset(0 0 0 ${state.curtainPct}%)`;
      handle.style.left = state.curtainPct + '%';
    };
    setSplit(state.curtainPct);
    rng.oninput = () => setSplit(Number(rng.value));
    resetC.onclick = () => setSplit(50);

    let draggingHandle = false;
    handle.addEventListener('pointerdown', e => {
      e.stopPropagation();
      draggingHandle = true;
      handle.setPointerCapture(e.pointerId);
    });
    handle.addEventListener('pointermove', e => {
      if (!draggingHandle) return;
      const rect = stage.getBoundingClientRect();
      setSplit(((e.clientX - rect.left) / rect.width) * 100);
    });
    const endH = () => { draggingHandle = false; };
    handle.addEventListener('pointerup', endH);
    handle.addEventListener('pointercancel', endH);

    rightCtrl.append(document.createTextNode('卷帘分割：'), rng, valLbl, resetC);
  } else {
    // Onion-skin overlay
    const rng = document.createElement('input');
    rng.type = 'range'; rng.min = '0'; rng.max = '100'; rng.value = String(state.onionPct);
    const valLbl = document.createElement('span');
    valLbl.style.cssText = 'font-weight:700;min-width:44px';
    valLbl.textContent = state.onionPct + '%';

    const setOp = pct => {
      state.onionPct = Math.max(0, Math.min(100, pct));
      rng.value = String(Math.round(state.onionPct));
      valLbl.textContent = Math.round(state.onionPct) + '%';
      topLayer.style.opacity = String(state.onionPct / 100);
    };
    setOp(state.onionPct);
    rng.oninput = () => { stopBlink(); setOp(Number(rng.value)); };

    const q0 = document.createElement('button'); q0.textContent = '0% 街景'; q0.onclick = () => { stopBlink(); setOp(0); };
    const q50 = document.createElement('button'); q50.textContent = '50% 叠影'; q50.onclick = () => { stopBlink(); setOp(50); };
    const q100 = document.createElement('button'); q100.textContent = '100% 渲染'; q100.onclick = () => { stopBlink(); setOp(100); };
    const blinkBtn = document.createElement('button');
    blinkBtn.textContent = '闪烁交替对照';
    blinkBtn.setAttribute('aria-pressed', String(state.blinkOn));
    blinkBtn.onclick = () => {
      if (state.blinkOn) {
        stopBlink();
        blinkBtn.setAttribute('aria-pressed', 'false');
      } else {
        state.blinkOn = true;
        blinkBtn.setAttribute('aria-pressed', 'true');
        let toggle = false;
        state.blinkTimer = setInterval(() => {
          toggle = !toggle;
          topLayer.style.opacity = toggle ? '1' : '0';
          valLbl.textContent = toggle ? '100%' : '0%';
        }, 750);
      }
    };
    rightCtrl.append(document.createTextNode('渲染不透明度：'), rng, valLbl, q0, q50, q100, blinkBtn);
  }

  ctrl.append(leftCtrl, rightCtrl);
  outer.append(ctrl, stage);
  wrap.appendChild(outer);
  applyTransform();
}

function buildCopyTag(v, includeFocus = false) {
  const focusPart = (includeFocus && state.activeFocus) ? ` | 焦点: ${state.activeFocus}` : '';
  return `[${v.parcel} | ${v.id}]${focusPart}\n源码: ${v.source_files.join(', ')}\n相机: ENU(${v.eye.join(', ')}) -> (${v.target.join(', ')}) | Heading=${v.heading_deg}° Pitch=${v.pitch_deg}° HFOV=${v.hfov}° (${v.frame_wh[0]}x${v.frame_wh[1]})`;
}

function renderDiagCard() {
  const p = curParcel();
  const v = curView();
  const card = $('diagCard');

  const srcHtml = v.source_files.map(sf => `<span class="src-chip" data-copy="${sf}" title="点击复制源码路径">${sf}</span>`).join('');
  const catHtml = CAT_META.map(([ck, clbl]) => {
    const bKey = `${v.key}::${ck}`;
    const isChecked = Boolean(state.basket[bKey]);
    return `
      <div class="cat-box ${isChecked ? 'checked' : ''}" data-ck="${ck}">
        <div class="cat-head">
          <label><input type="checkbox" data-bkey="${bKey}" ${isChecked ? 'checked' : ''}><span>${clbl}</span></label>
        </div>
        <p class="cat-body">${v.diag[ck] || '—'}</p>
      </div>
    `;
  }).join('');

  card.innerHTML = `
    <div class="diag-top">
      <div class="diag-title">
        <h2>
          <span class="prio ${v.priority}">${v.priority}</span>
          <span>${p.name} · ${v.title}</span>
          <code>[${v.parcel} | ${v.id}]</code>
        </h2>
        <p class="headline">核心诊断：${v.headline}</p>
      </div>
      <div class="diag-actions">
        <button class="btn-primary" id="copyTagBtn">复制该机位调优标签</button>
        <button id="copyAllCatsBtn">勾选本机位全部差异</button>
      </div>
    </div>

    <div class="meta-grid">
      <div class="meta-item">
        <b>相机 ENU 参数与视场角</b>
        <div>Eye: <code>[${v.eye.map(n => n.toFixed(2)).join(', ')}]</code> · Target: <code>[${v.target.map(n => n.toFixed(2)).join(', ')}]</code></div>
        <div>航向 <code>${v.heading_deg}°</code> · 俯仰 <code>${v.pitch_deg}°</code> · HFOV <code>${v.hfov}°</code> · 原图画幅 <code>${v.frame_wh[0]}×${v.frame_wh[1]}</code> · UE <code>${v.render_wh[0]}×${v.render_wh[1]}</code></div>
      </div>
      <div class="meta-item">
        <b>机位来源与边界定位</b>
        <div>${v.est_basis}</div>
        <div>地块范围 ENU <code>[${p.bounds_xy_m.join(', ')}]</code> · 冻结基线 <code>${p.version}</code></div>
      </div>
      <div class="meta-item">
        <b>负责该画面的建模源码（点击复制路径）</b>
        <div class="src-chips">${srcHtml}</div>
      </div>
    </div>

    <div class="diag-grid">${catHtml}</div>
  `;

  $('copyTagBtn').onclick = () => copyText(buildCopyTag(v, true), `已复制 [${v.parcel} | ${v.id}] 调优标签`);
  $('copyAllCatsBtn').onclick = () => {
    for (const [ck, clbl] of CAT_META) {
      const bKey = `${v.key}::${ck}`;
      state.basket[bKey] = {
        viewKey: v.key,
        parcel: v.parcel,
        viewId: v.id,
        catLabel: clbl,
        text: v.diag[ck] || '',
        sources: v.source_files,
      };
    }
    saveBasket();
    renderDiagCard();
    showToast(`已将 [${v.parcel} | ${v.id}] 全部 5 项加入待改清单`);
  };

  card.querySelectorAll('.src-chip').forEach(el => {
    el.onclick = () => copyText(el.dataset.copy, `已复制 ${el.dataset.copy}`);
  });

  card.querySelectorAll('input[type=checkbox][data-bkey]').forEach(cb => {
    cb.onchange = () => {
      const bKey = cb.dataset.bkey;
      const ck = bKey.split('::')[1];
      const clbl = CAT_META.find(x => x[0] === ck)[1];
      if (cb.checked) {
        state.basket[bKey] = {
          viewKey: v.key,
          parcel: v.parcel,
          viewId: v.id,
          catLabel: clbl,
          text: v.diag[ck] || '',
          sources: v.source_files,
        };
      } else {
        delete state.basket[bKey];
      }
      cb.closest('.cat-box').classList.toggle('checked', cb.checked);
      saveBasket();
    };
  });
}

function formatBasketMarkdown() {
  const entries = Object.values(state.basket);
  if (!entries.length) return '（暂未勾选任何修改项。请在页面下方五类差异卡片左侧打勾。）';
  const byView = {};
  for (const e of entries) {
    if (!byView[e.viewKey]) byView[e.viewKey] = [];
    byView[e.viewKey].push(e);
  }
  const lines = ['请按以下逐机位勾选清单进入望京地区第二阶段精调：', ''];
  for (const [vk, list] of Object.entries(byView)) {
    const first = list[0];
    lines.push(`### [${first.parcel} | ${first.viewId}]`);
    lines.push(`- 源码定位：${first.sources.join(', ')}`);
    for (const item of list) {
      lines.push(`- **${item.catLabel}**：${item.text}`);
    }
    lines.push('');
  }
  return lines.join('\n');
}

function renderGallery() {
  const scopeSeg = $('galScopeSeg');
  const colSeg = $('galColSeg');
  const body = $('galleryBody');
  if (!scopeSeg || !body) return;

  const coreBevTotal = APP_DATA.parcels.filter(p => p.group !== 'ext').reduce((a, p) => a + p.views.length, 0);
  const scopes = [
    ['all', `大望京全区 8 地块 + BEV (${flatViews.length}组)`],
    ['core_bev', `北核心四地块 + 全局BEV (${coreBevTotal}组)`],
    ['current', `仅当前分组 (${curParcel().name})`],
  ];
  scopeSeg.innerHTML = '';
  for (const [sid, slbl] of scopes) {
    const b = document.createElement('button');
    b.textContent = slbl;
    b.setAttribute('aria-pressed', String(state.galScope === sid));
    b.onclick = () => { state.galScope = sid; renderGallery(); };
    scopeSeg.appendChild(b);
  }

  const colModes = [
    [2, '双列 (百度实景 vs 渲染图)'],
    [3, '三列 (百度实景 / 精修前 / 精修后)'],
  ];
  colSeg.innerHTML = '';
  for (const [cid, clbl] of colModes) {
    const b = document.createElement('button');
    b.textContent = clbl;
    b.setAttribute('aria-pressed', String(state.galCols === cid));
    b.onclick = () => { state.galCols = cid; renderGallery(); };
    colSeg.appendChild(b);
  }

  const parcelsToShow = APP_DATA.parcels.filter(p => {
    if (state.galScope === 'current') return p.id === curParcel().id;
    if (state.galScope === 'core_bev') return p.group === 'bev' || p.group === 'core';
    return true;
  });

  body.innerHTML = '';
  const activeKey = curView().key;

  for (const p of parcelsToShow) {
    const ghd = document.createElement('div');
    ghd.className = 'gal-group-hd';
    ghd.innerHTML = `<h3>${p.name} <span style="font-weight:500;color:var(--sub);font-size:13px">· ${p.road}（共 ${p.views.length} 个对比视角）</span></h3>` +
      `<code style="font-size:12px">ENU ${JSON.stringify(p.bounds_xy_m)}</code>`;
    body.appendChild(ghd);

    for (const v of p.views) {
      const flatIdx = flatViews.findIndex(x => x.view.key === v.key);
      const rIdx = state.galRefs[v.key] || 0;
      const refObj = (v.refs && v.refs[rIdx]) || (v.refs && v.refs[0]) || null;
      const baseVer = v.versions.baseline_ue || v.versions.baseline || {};
      const rev01Ver = v.versions.rev_01_bev || baseVer;
      const rev03Ver = v.versions.rev_03_master || rev01Ver;
      const selVer = getVersionAssets(v, state.rev);
      const ueImg = selVer.ue || baseVer.ue;

      const row = document.createElement('article');
      row.className = 'gal-row' + (v.key === activeKey ? ' active-row' : '');

      const hd = document.createElement('div');
      hd.className = 'gal-row-hd';
      const kTxt = v.kind === 'registered' ? '实测/登记' : (v.kind === 'estimated' ? '补拍对位' : '模型侧视');
      hd.innerHTML = `
        <div class="gal-row-title">
          <span class="prio ${v.priority}">${v.priority}</span>
          <span>${p.name} · ${v.short}</span>
          <span style="font-weight:500;color:var(--sub)">— ${v.title}</span>
          <code>${v.id}</code>
          <span style="font-size:11.5px;color:var(--muted)">(${kTxt} · 航向 ${v.heading_deg}° · HFOV ${v.hfov}°)</span>
        </div>
      `;

      const acts = document.createElement('div');
      acts.className = 'gal-row-acts';
      if (v.refs && v.refs.length > 1) {
        v.refs.forEach((rf, i) => {
          const rb = document.createElement('button');
          rb.textContent = rf.id;
          rb.title = `${rf.label} (${rf.meta})`;
          rb.setAttribute('aria-pressed', String(i === rIdx));
          rb.onclick = () => {
            const targetVid = p.ref_to_view && p.ref_to_view[rf.id];
            if (targetVid && targetVid !== v.id) {
              const jumpIdx = flatViews.findIndex(x => x.parcel.id === p.id && x.view.id === targetVid);
              if (jumpIdx >= 0) {
                go(jumpIdx);
                window.scrollTo({ top: 0, behavior: 'smooth' });
                showToast(`已跳转至 ${rf.id} 精确标定同机位对比 (${targetVid})`);
                return;
              }
            }
            state.galRefs[v.key] = i;
            renderGallery();
          };
          acts.appendChild(rb);
        });
      }
      const zoomBtn = document.createElement('button');
      zoomBtn.className = 'btn-primary';
      zoomBtn.textContent = '载入放大 / 卷帘台 ↑';
      zoomBtn.onclick = () => {
        state.idx = flatIdx;
        state.refIdx = rIdx;
        renderAll();
        window.scrollTo({ top: 0, behavior: 'smooth' });
      };
      const tagBtn = document.createElement('button');
      tagBtn.textContent = '复制标签';
      tagBtn.onclick = () => copyText(buildCopyTag(v, false), `已复制 [${v.parcel} | ${v.id}]`);
      acts.append(zoomBtn, tagBtn);
      hd.appendChild(acts);
      row.appendChild(hd);

      const grid = document.createElement('div');
      grid.className = 'gal-grid';
      const cols = [];

      if (refObj) {
        const cRef = document.createElement('div');
        cRef.className = 'gal-cell';
        cRef.innerHTML = `<div class="gal-cell-cap"><span>百度实景图 · ${refObj.label}</span><span>${refObj.wh[0]}×${refObj.wh[1]}</span></div>` +
          `<img loading="lazy" src="${refObj.path}" alt="${refObj.label}" width="${refObj.wh[0]}" height="${refObj.wh[1]}">`;
        cRef.querySelector('img').onclick = zoomBtn.onclick;
        cols.push(cRef);
      }

      if (state.galCols === 3) {
        const prevVer = (state.rev === 'rev_04_polish' && rev03Ver && rev03Ver.ue) ? rev03Ver : ((state.rev === 'rev_02_polish' && rev01Ver && rev01Ver.ue && !baseVer.ue) ? rev01Ver : (baseVer.ue ? baseVer : rev01Ver));
        const prevLbl = (prevVer === rev03Ver && state.rev === 'rev_04_polish') ? '上一版 (rev_03_master)' : ((prevVer === baseVer && baseVer.ue) ? '精修前基线 (baseline_ue)' : 'BEV统一初版 (rev_01_bev)');
        if (prevVer && prevVer.ue) {
          const cPrev = document.createElement('div');
          cPrev.className = 'gal-cell';
          cPrev.innerHTML = `<div class="gal-cell-cap"><span>${prevLbl}</span><span>UE 5.9 Lumen GI</span></div>` +
            `<img loading="lazy" src="${prevVer.ue}" alt="${prevLbl}" width="${v.render_wh[0]}" height="${v.render_wh[1]}">`;
          cPrev.querySelector('img').onclick = zoomBtn.onclick;
          cols.push(cPrev);
        }
      }

      if (ueImg) {
        const cUe = document.createElement('div');
        cUe.className = 'gal-cell ue-cell';
        cUe.innerHTML = `<div class="gal-cell-cap"><span>UE 5.9 渲染图 · ${selVer.label}</span><span>${v.render_wh[0]}×${v.render_wh[1]} · HWRT Lumen GI</span></div>` +
          `<img loading="lazy" src="${ueImg}" alt="${v.key}" width="${v.render_wh[0]}" height="${v.render_wh[1]}">`;
        cUe.querySelector('img').onclick = zoomBtn.onclick;
        cols.push(cUe);
      }

      grid.style.setProperty('--gcols', String(cols.length));
      cols.forEach(c => grid.appendChild(c));
      row.appendChild(grid);

      const dbar = document.createElement('div');
      dbar.className = 'gal-diag-bar';
      dbar.innerHTML = `<strong>对照说明：</strong>${v.headline}`;
      row.appendChild(dbar);

      body.appendChild(row);
    }
  }
}

function renderAll() {
  renderParcels();
  renderCamBar();
  renderToolbar();
  renderRefStrip();
  renderFocusStrip();
  renderStage();
  renderDiagCard();
  renderGallery();
}

// Header & Global Controls
const bevCnt = APP_DATA.parcels.filter(p => p.group === 'bev').reduce((a, p) => a + p.views.length, 0);
const coreCnt = APP_DATA.parcels.filter(p => p.group === 'core').reduce((a, p) => a + p.views.length, 0);
const extCnt = flatViews.length - bevCnt - coreCnt;
$('statsPill').textContent = `${APP_DATA.parcels.length} 分组 · ${flatViews.length} 机位（BEV ${bevCnt} + 核心 ${coreCnt} + 扩展 ${extCnt}）· ${APP_DATA.verified_images} 图已验`;
if ($('jumpGalleryBtn')) {
  $('jumpGalleryBtn').onclick = () => {
    $('gallerySec').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
}

if ($('openBevMap')) {
  if (!APP_DATA.bev_map_rel) {
    $('openBevMap').hidden = true;
  } else {
    $('openBevMap').onclick = () => {
      const box = $('bevMapBox');
      const [x0, y0, x1, y1] = APP_DATA.bev_bounds_enu;
      let pinsHtml = `<img src="${APP_DATA.bev_map_rel}" alt="BEV Master Plan" style="display:block;width:100%;height:auto">`;
      flatViews.forEach((entry, idx) => {
        if (entry.parcel.group === 'bev') return;
        const [ex, ey] = entry.view.eye;
        if (ex < x0 || ex > x1 || ey < y0 || ey > y1) return;
        const uPct = ((ex - x0) / (x1 - x0)) * 100;
        const vPct = (1 - (ey - y0) / (y1 - y0)) * 100;
        const isNewSv = entry.view.id.startsWith('SV_') || entry.view.id.startsWith('Pano_');
        const col = entry.parcel.group === 'ext' ? '#1953a0' : (isNewSv ? '#d9480f' : '#0c5b5d');
        pinsHtml += `<button type="button" data-jump="${idx}" title="[${entry.parcel.name}] ${entry.view.short} (${entry.view.id}) · 航向 ${entry.view.heading_deg}°" style="position:absolute;left:${uPct.toFixed(2)}%;top:${vPct.toFixed(2)}%;transform:translate(-50%,-50%);padding:2px 6px;font-size:10.5px;font-weight:700;border-radius:999px;background:${col};color:#fff;border:1.5px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.35);z-index:4">${entry.view.id.replace(/^Ref_WJ_|^Ref_SYQ_|^Ref_ART_|^Est_|^Pano_/,'')}</button>`;
      });
      box.innerHTML = pinsHtml;
      box.querySelectorAll('button[data-jump]').forEach(b => {
        b.onclick = () => {
          $('bevDialog').close();
          go(Number(b.dataset.jump));
        };
      });
      $('bevDialog').showModal();
    };
  }
}
$('closeBev').onclick = () => $('bevDialog').close();
$('openGiProof').textContent = `HWRT Lumen GI · ΔRGB=${APP_DATA.gi_meta.delta_rgb}`;
$('openGiProof').onclick = () => {
  const gm = APP_DATA.gi_meta;
  $('giSummary').innerHTML = `引擎版本：<code>${gm.engine_version}</code> · 全局光照关闭 vs 开启硬件光追 Hit-Lighting Lumen GI 像素平均绝对差 <strong>ΔRGB = ${gm.delta_rgb}</strong>（8-bit RGB）· 实测 CVars：<code>${JSON.stringify(gm.cvars)}</code>`;
  const pair = $('giPair');
  pair.innerHTML = '';
  if (gm.off_rel && gm.on_rel) {
    pair.innerHTML = `
      <div><div style="font-weight:700;margin-bottom:5px">关闭全局光照 (GI OFF)</div><img src="${gm.off_rel}" alt="GI OFF"></div>
      <div><div style="font-weight:700;margin-bottom:5px;color:var(--green)">开启硬件光追 Lumen GI (Hit-Lighting ON)</div><img src="${gm.on_rel}" alt="GI ON"></div>
    `;
  }
  $('giDialog').showModal();
};
$('closeGi').onclick = () => $('giDialog').close();

$('openBasket').onclick = () => {
  $('basketText').value = formatBasketMarkdown();
  $('basketDialog').showModal();
};
$('closeBasket').onclick = () => $('basketDialog').close();
$('copyBasket').onclick = () => copyText(formatBasketMarkdown(), '已复制全部待改备忘清单');
$('clearBasket').onclick = () => {
  state.basket = {};
  saveBasket();
  $('basketText').value = formatBasketMarkdown();
  renderDiagCard();
};

$('prevBtn').onclick = () => go(state.idx - 1);
$('nextBtn').onclick = () => go(state.idx + 1);
$('zoomIn').onclick = () => zoomAround(state.scale * 1.35, 0.5, 0.5);
$('zoomOut').onclick = () => zoomAround(state.scale / 1.35, 0.5, 0.5);
$('zoomReset').onclick = () => resetView(true);

document.addEventListener('keydown', e => {
  if (e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return;
  if (e.key === 'ArrowLeft') { e.preventDefault(); go(state.idx - 1); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); go(state.idx + 1); }
  else if (e.key === '0') { resetView(true); }
  else if (e.key === '1') { state.mode = 'pair'; renderToolbar(); renderStage(); }
  else if (e.key === '2') { state.mode = 'triple'; renderToolbar(); renderStage(); }
  else if (e.key === '3') { state.mode = 'curtain'; renderToolbar(); renderStage(); }
  else if (e.key === '4') { state.mode = 'onion'; renderToolbar(); renderStage(); }
});

function routeFromHash() {
  const h = decodeURIComponent(location.hash.replace(/^#/, ''));
  if (!h) return;
  const found = flatViews.findIndex(x => x.view.key === h || x.view.id === h || x.parcel.id === h);
  if (found >= 0) state.idx = found;
}
window.addEventListener('hashchange', () => { routeFromHash(); renderAll(); });

saveBasket();
routeFromHash();
renderAll();
</script>
</body>
</html>
"""


def main() -> None:
    payload = build_payload()
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out_html = OUT_ROOT / "index.html"
    out_html.write_text(HTML_TEMPLATE.replace("__APP_DATA_JSON__", data_json), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    print(
        f"[OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} parcels, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
