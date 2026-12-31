"""Generate an offline HTML overview dashboard for all managed AutoSim2 UE 5.9 projects."""

from __future__ import annotations

import html
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
TOOLS_DIR = HERE.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from ue_scene_manager.registry import PACKS_ROOT, PROJECT_SPECS, UE_ROOT  # noqa: E402


def generate_dashboard() -> Path:
    reports_root = PACKS_ROOT / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)
    cards_html: List[str] = []

    for proj_name, spec in PROJECT_SPECS.items():
        rep_path = reports_root / proj_name / "report.json"
        if not rep_path.exists():
            continue
        rep: Dict[str, Any] = json.loads(rep_path.read_bytes())
        geom = rep["geometry"]
        tr = rep["traffic"]
        uproj_rel = f"../../../ue/{proj_name}/{proj_name}.uproject"

        shots_html = []
        for bm in rep.get("benchmarks", []):
            img_rel = f"{proj_name}/{bm['camera_id']}.png"
            shots_html.append(
                f"""
                <figure class="shot">
                  <a href="{html.escape(img_rel)}" target="_blank">
                    <img src="{html.escape(img_rel)}" alt="{html.escape(bm['title'])}" loading="lazy" />
                  </a>
                  <figcaption>
                    <strong>{html.escape(bm['title'])}</strong>
                    <span>{bm['median_fps']} FPS · {bm['median_ms']} ms (P95 {bm['p95_ms']} ms) · {bm['resolution']}</span>
                  </figcaption>
                </figure>
                """
            )

        parcels_str = ", ".join(rep.get("active_parcels") or ["(全景模式)"])
        cards_html.append(
            f"""
            <section class="card" id="{html.escape(proj_name)}">
              <div class="card-head">
                <div>
                  <h2>{html.escape(rep['display_name'])}</h2>
                  <p class="meta">
                    工程路径: <code>ue/{html.escape(proj_name)}/{html.escape(proj_name)}.uproject</code> ·
                    默认关卡: <code>{html.escape(rep['saved_map'])}</code> ·
                    模式: <code>{html.escape(rep['mode'])}</code>
                  </p>
                </div>
                <div class="badges">
                  <span class="badge ok">Nanite {geom['nanite_coverage_ratio']*100:.1f}%</span>
                  <span class="badge">池化材质 {geom['pooled_material_instances']}</span>
                  <span class="badge">交通参与者 {tr['requested_summary']['total_participants']} ({tr['preset']})</span>
                  <span class="badge">优化档: {html.escape(rep['optimization_profile'])}</span>
                </div>
              </div>
              <p class="meta">
                已加载街段: <code>{html.escape(parcels_str)}</code> ·
                静态网格 Actor: <strong>{geom['static_mesh_actors']}</strong> ·
                不透明三角面: <strong>{geom['nanite_opaque_triangles']:,}</strong> ·
                分离玻璃三角面: <strong>{geom['non_nanite_glass_triangles']:,}</strong> ·
                HISM 实例: <strong>{tr['ue_spawned']['hism_instances']}</strong> ·
                动态轮组角色: <strong>{tr['ue_spawned']['dynamic_actors']}</strong>
              </p>
              <div class="grid">{''.join(shots_html)}</div>
            </section>
            """
        )

    page = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>AutoSim2 · 多工程 UE 5.9 场景管理与性能看板</title>
  <style>
    :root {{ color-scheme: dark; --bg:#0e1116; --panel:#161b22; --line:#2b3340; --txt:#e6edf3; --sub:#9aa7b4; --acc:#4ea1ff; --ok:#2ea043; }}
    body {{ margin:0; font-family:"Segoe UI","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--txt); padding:28px 36px; }}
    h1 {{ margin:0 0 6px; font-size:24px; }}
    .lead {{ color:var(--sub); margin:0 0 24px; font-size:14px; }}
    .card {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:20px 22px; margin-bottom:24px; }}
    .card-head {{ display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; }}
    h2 {{ margin:0 0 6px; font-size:18px; color:#fff; }}
    .meta {{ margin:4px 0 12px; color:var(--sub); font-size:13px; line-height:1.6; }}
    code {{ background:#0b0e13; padding:2px 6px; border-radius:5px; color:#9ecbff; font-size:12px; }}
    .badges {{ display:flex; gap:8px; flex-wrap:wrap; }}
    .badge {{ background:#212834; border:1px solid var(--line); padding:4px 10px; border-radius:999px; font-size:12px; }}
    .badge.ok {{ border-color:var(--ok); color:#7ee787; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(340px, 1fr)); gap:14px; margin-top:10px; }}
    .shot {{ margin:0; background:#0b0e13; border:1px solid var(--line); border-radius:8px; overflow:hidden; }}
    .shot img {{ width:100%; aspect-ratio:16/9; object-fit:cover; display:block; }}
    .shot figcaption {{ padding:9px 12px; display:flex; justify-content:space-between; gap:8px; font-size:12px; color:var(--sub); flex-wrap:wrap; }}
    .shot figcaption strong {{ color:var(--txt); }}
  </style>
</head>
<body>
  <h1>AutoSim2 · 北京多区域独立 UE 5.9 工程与渲染优化看板</h1>
  <p class="lead">六套独立 UE 5.9 工程（北京全景、望京、中关村、和平里、国贸 CBD、上地清河）统一坐标架、多模态交通配置与实机 1080p 帧率验收。</p>
  {''.join(cards_html)}
</body>
</html>
"""
    out_html = reports_root / "index.html"
    out_html.write_text(page, encoding="utf-8")
    print(f"[DASHBOARD] Wrote {out_html}")
    return out_html


if __name__ == "__main__":
    generate_dashboard()
