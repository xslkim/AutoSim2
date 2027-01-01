"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Citywide Beijing 2nd-to-6th Ring Panorama Groups (`BeijingPanorama`).

Usage:
  python -B tools/panorama_polish/generate_qa_strips.py --subdir rev_01_master
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "panorama_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "ring2_to_ring4_icons": (
        "MULTI",
        [
            ("ring2-imperial:CAM_R01_Tiananmen_Rostrum", 0.50, 0.44, 2.4, "2.4x 天安门城楼重檐黄琉璃、金水桥华表与长安街华灯"),
            ("ring2-imperial:CAM_R03_NCPA_Titanium_Dome", 0.50, 0.46, 2.4, "2.4x 国家大剧院钛金属巨蛋、渐开玻璃帷幕与水面"),
            ("ring2-imperial:CAM_R04_Qianmen_Zhengyangmen", 0.50, 0.44, 2.4, "2.4x 前门正阳门箭楼四层白框箭窗与重檐歇山顶"),
            ("ring2-imperial:CAM_R05_Tiantan_Qiniandian", 0.50, 0.42, 2.4, "2.4x 天坛祈年殿三重蓝琉璃瓦圆顶与三层汉白玉圆坛"),
            ("ring2-imperial:CAM_M02_GalaxySOHO_Domes", 0.50, 0.44, 2.4, "2.4x 朝阳门银河SOHO四座流线白铝板穹顶与空中连廊"),
            ("ring2-imperial:CAM_M01_Sanlitun_TaikooLi", 0.50, 0.46, 2.4, "2.4x 三里屯太古里南区adidas黑白菱格旗舰店与广场"),
            ("ring3-5-hubs:CAM_S01_Guomao_CBD_Master", 0.50, 0.42, 2.4, "2.4x 混合挂载大国贸guomao-cbd-master挖孔无缝衔接"),
            ("ring3-5-hubs:CAM_R06_West3rdRing_CCTVTower", 0.50, 0.36, 2.4, "2.4x 西三环405m中央广播电视塔金色宫灯观景楼"),
            ("ring3-5-hubs:CAM_R07_Olympic_BirdsNest", 0.50, 0.44, 2.4, "2.4x 北四环国家体育场鸟巢编织钢构与红看台碗"),
            ("ring3-5-hubs:CAM_R08_Wangjing_SOHO", 0.50, 0.42, 2.4, "2.4x 望京SOHO三座流线白铝带鹅卵石山峰塔"),
        ],
    ),
    "ring5_to_ring6_gateways": (
        "MULTI",
        [
            ("ring3-5-hubs:CAM_F01_Shougang_BigAir", 0.50, 0.44, 2.4, "2.4x 首钢滑雪大跳台雪飞天彩带与70m双曲冷却塔"),
            ("ring3-5-hubs:CAM_F02_Shougang_BlastFurnace3", 0.50, 0.44, 2.4, "2.4x 首钢三号高炉、热风炉群、天蓝钢桁架与秀池"),
            ("ring3-5-hubs:CAM_F03_SummerPalace_Foxiangge", 0.50, 0.42, 2.4, "2.4x 颐和园昆明湖东堤刷白垂柳与万寿山佛香阁"),
            ("ring5-6-gateways:CAM_F04_798_Bauhaus_Factory", 0.50, 0.46, 2.4, "2.4x 798艺术区五跨包豪斯锯齿弧顶红砖厂房"),
            ("ring5-6-gateways:CAM_F05_Yizhuang_Rongjing_A1", 0.50, 0.46, 2.4, "2.4x 亦庄荣京东街朱红百叶高架地铁站与大族广场"),
            ("ring5-6-gateways:CAM_C03_Tongzhou_3CulturalIcons", 0.50, 0.46, 2.4, "2.4x 通州副中心三大文化建筑白帆与森林书苑银杏柱"),
            ("ring5-6-gateways:CAM_C04_CapitalAirport_T3", 0.50, 0.44, 2.4, "2.4x 首都机场T3金铜巨龙三角天窗屋顶与国航机群"),
            ("ring5-6-gateways:CAM_C05_LugouBridge_Wanping", 0.50, 0.46, 2.4, "2.4x 永定河十一孔卢沟桥石狮望柱与明代宛平城楼"),
        ],
    ),
}


def _crop_zoom(img: Image.Image, cx: float, cy: float, zoom: float, out_wh: Tuple[int, int]) -> Image.Image:
    w, h = img.size
    cw = max(32.0, w / zoom)
    ch = max(32.0, h / zoom)
    x0 = max(0.0, min(w - cw, cx * w - 0.5 * cw))
    y0 = max(0.0, min(h - ch, cy * h - 0.5 * ch))
    cropped = img.crop((int(round(x0)), int(round(y0)), int(round(x0 + cw)), int(round(y0 + ch))))
    return cropped.resize(out_wh, Image.Resampling.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subdir", default="rev_02_polish")
    args = ap.parse_args()

    cam_spec = json.loads((OUT_ROOT / "cameras.json").read_bytes())
    render_root = OUT_ROOT / args.subdir
    qa_dir = render_root / "qa_strips"
    qa_dir.mkdir(parents=True, exist_ok=True)

    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
    except Exception:
        font_hd = font_sm = ImageFont.load_default()

    parcel_map = {p["id"]: p for p in cam_spec["parcels"]}
    panel_w, panel_h = 460, 288
    pad = 10
    hdr_h = 34
    generated: List[str] = []

    for sheet_name, (default_pid, rows) in AUDIT_SHEETS.items():
        resolved_rows = []
        for vid_spec, cx, cy, zm, zlbl in rows:
            pid, vid = vid_spec.split(":", 1) if ":" in vid_spec else (default_pid, vid_spec)
            if pid in parcel_map:
                v_obj = next((v for v in parcel_map[pid]["views"] if v["id"] == vid), None)
                ue_path = render_root / pid / f"{vid}.png"
                if v_obj is not None and ue_path.is_file():
                    resolved_rows.append((pid, vid, v_obj, ue_path, cx, cy, zm, zlbl))
        if not resolved_rows:
            continue

        total_w = pad + 4 * (panel_w + pad)
        total_h = pad + len(resolved_rows) * (panel_h + hdr_h + pad)
        sheet = Image.new("RGB", (total_w, total_h), (18, 24, 30))
        draw = ImageDraw.Draw(sheet)

        for r_idx, (pid, vid, v, ue_path, cx, cy, zoom, z_lbl) in enumerate(resolved_rows):
            ue_img = Image.open(ue_path).convert("RGB")
            ref_info = v["refs"][0] if v.get("refs") else None
            ref_path = Path(ref_info["abs_path"]) if (ref_info and ref_info.get("abs_path")) else None
            ref_img = Image.open(ref_path).convert("RGB") if (ref_path and ref_path.is_file()) else ue_img

            y_top = pad + r_idx * (panel_h + hdr_h + pad)
            draw.text(
                (pad + 4, y_top + 6),
                f"[{pid} | {vid}] Hdg={v['heading_deg']}° Pit={v['pitch_deg']}° FOV={v['hfov']}° | {z_lbl}",
                fill=(232, 242, 246),
                font=font_hd,
            )

            p_ref = ref_img.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
            p_ue = ue_img.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
            p_onion = Image.blend(p_ref, p_ue, alpha=0.50)

            half_w = (panel_w - 4) // 2
            z_ref = _crop_zoom(ref_img, cx, cy, zoom, (half_w, panel_h))
            z_ue = _crop_zoom(ue_img, cx, cy, zoom, (half_w, panel_h))
            p_zoom = Image.new("RGB", (panel_w, panel_h), (255, 200, 60))
            p_zoom.paste(z_ref, (0, 0))
            p_zoom.paste(z_ue, (half_w + 4, 0))

            panels = [
                (p_ref, f"1. 实景对照 ({ref_info['id'] if ref_info else 'N/A'})"),
                (p_onion, "2. 50% 半透明叠影对齐"),
                (p_ue, f"3. UE 5.9 {args.subdir} (1920px)"),
                (p_zoom, f"4. {z_lbl} (左实景 | 右UE)"),
            ]
            for c_idx, (p_im, cap_txt) in enumerate(panels):
                x_left = pad + c_idx * (panel_w + pad)
                sheet.paste(p_im, (x_left, y_top + hdr_h))
                draw.rectangle([(x_left, y_top + hdr_h), (x_left + panel_w, y_top + hdr_h + 22)], fill=(12, 17, 22))
                draw.text((x_left + 6, y_top + hdr_h + 3), cap_txt, fill=(170, 236, 220), font=font_sm)

        out_p = qa_dir / f"qa_{sheet_name}.png"
        sheet.save(out_p)
        generated.append(str(out_p))

    if "pano-bev" in parcel_map:
        bev_views = [v for v in parcel_map["pano-bev"]["views"] if (render_root / "pano-bev" / f"{v['id']}.png").is_file()]
        if bev_views:
            cols = 2
            rows_n = (len(bev_views) + cols - 1) // cols
            bw, bh = 680, 382
            bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
            bdraw = ImageDraw.Draw(bsheet)
            for idx, v in enumerate(bev_views):
                up = render_root / "pano-bev" / f"{v['id']}.png"
                r_i, c_i = divmod(idx, cols)
                xl = pad + c_i * (bw + pad)
                yt = pad + r_i * (bh + hdr_h + pad)
                short_title = v["title"]
                while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                    short_title = short_title[:-1]
                bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
                im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
                bsheet.paste(im, (xl, yt + hdr_h))
            out_bev = qa_dir / "qa_pano_bev.png"
            bsheet.save(out_bev)
            generated.append(str(out_bev))

    print(f"[PANORAMA QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
