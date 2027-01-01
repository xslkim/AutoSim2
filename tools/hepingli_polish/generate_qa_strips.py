"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Greater Hepingli & Greater Taiyanggong Groups (`hepingli-core`, `hepingli-ditan`,
`hepingli-bridge`, 2 Independent Blind Holdouts `HPL-HO1-S` & `HPL-HO2-S`, Northeast
`taiyanggong` / `taiyanggong-north` backed by unified `taiyanggong-master`, and 6 3D BEV Views).
Defaults to `--subdir rev_03_polish`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "hpl_core_landmarks": (
        "hepingli-core",
        [
            ("Pano_HPL_01_F", 0.34, 0.44, 2.4, "2.4x 5号线A2白框站亭、双侧夏树浓荫与红砖阳台楼"),
            ("Pano_HPL_01_R", 0.56, 0.46, 2.4, "2.4x 北口回望A2站亭、注意交通安全牌与西南红檐楼"),
            ("Pano_HPL_02_F", 0.48, 0.40, 2.4, "2.4x 东单菜市场4层深炭灰石材楼与3D红金门头"),
            ("Pano_HPL_02_R", 0.50, 0.38, 2.5, "2.5x 东单菜市场东北角2-4F蓝灰幕墙与石材矮挡墙"),
            ("Pano_HPL_03_F", 0.40, 0.38, 2.4, "2.4x 北京商报5F稻香村转角楼与天丰利灰蓝多屏商业立面"),
            ("Pano_HPL_03_R", 0.64, 0.36, 2.5, "2.5x 天丰利多彩商业广告屏、肯德基红白门头与行道树单车"),
            ("Pano_HPL_04_F", 0.28, 0.40, 2.4, "2.4x 和平里七区4F苏式红坡顶烟囱板楼与细密铁艺院墙"),
            ("Pano_HPL_05_F", 0.54, 0.36, 2.4, "2.4x 和平里医院绿琉璃瓦歇山金字影壁与17开间门诊楼"),
        ],
    ),
    "hpl_ditan_bridge_and_holdouts": (
        "MULTI",
        [
            ("hepingli-ditan:Pano_HPL_06_F", 0.46, 0.46, 2.5, "2.5x 地坛东门歇山琉璃牌楼、6石墩与松柏宫墙"),
            ("hepingli-ditan:Pano_HPL_07_F", 0.68, 0.38, 2.5, "2.5x 金鼎轩黄琉璃瓦重檐牌楼+哑光黑糖果TANGO+12F粉米住宅"),
            ("hepingli-ditan:Pano_HPL_07_R", 0.38, 0.42, 2.4, "2.4x 南口回望12F粉米阳台空调楼、灰石辅楼与黑石糖果"),
            ("hepingli-ditan:Pano_HPL_08_F", 0.62, 0.36, 2.4, "2.4x 中粮置地16F深炭灰密肋双塔与浅灰花岗岩基座"),
            ("hepingli-ditan:Pano_HPL_08_R", 0.36, 0.36, 2.4, "2.4x 中粮4F斜切石框玻璃附楼(平安银行)、公交站与天桥"),
            ("hepingli-bridge:Pano_HPL_09_F", 0.48, 0.36, 2.4, "2.4x 和平西桥3D铭牌绿指路牌、黄黑墩柱与蓝星/贵州大厦"),
            ("hepingli-bridge:Pano_HPL_10_F", 0.32, 0.38, 2.4, "2.4x 和平东桥悬挑箱梁、金鸡百花影城底商与桥下停车场"),
            ("hepingli-core:Holdout_HPL_HO1_S", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 HO1] 和平里中街东望西街交口"),
            ("hepingli-ditan:Holdout_HPL_HO2_S", 0.48, 0.46, 2.3, "2.3x [独立盲测留验 HO2] 东辅路北望地坛东门与林荫轴"),
        ],
    ),
    "hpl_taiyanggong_ext": (
        "MULTI",
        [
            ("taiyanggong:Pano_TYG_02_facade", 0.50, 0.42, 2.4, "2.4x 凯德MALL香槟银灰流线横带幕墙与海底捞/BHG灯箱"),
            ("taiyanggong:Pano_C09_KD_F", 0.50, 0.42, 2.3, "2.3x C09-KD-F 凯德MALL东北仰视与太阳公元高层群"),
            ("taiyanggong:Pano_C09_KD_R", 0.42, 0.42, 2.3, "2.3x C09-KD-R 凯德MALL弧形入口中庭、10号线C口与后塔"),
            ("taiyanggong:Pano_C09_BY_F", 0.50, 0.46, 2.3, "2.3x C09-BY-F 太阳宫中路北段联通灰石楼与中建玖合府"),
            ("taiyanggong-north:Pano_C09_BY_R", 0.48, 0.44, 2.3, "2.3x C09-BY-R 太阳宫北街口回望太阳公元28-32F塔群"),
            ("taiyanggong-north:Pano_C09_HK_F", 0.50, 0.46, 2.3, "2.3x C09-HK-F 太阳宫北街L型信号杆、绿路名牌与太阳公元"),
            ("taiyanggong:Pano_C09_HK_R", 0.48, 0.46, 2.3, "2.3x C09-HK-R 太阳宫北街东段车道箭头、护栏与人朝分红砖楼"),
            ("taiyanggong-north:Pano_C09_NE_F", 0.50, 0.46, 2.3, "2.3x C09-NE-F 太阳宫北延灰瓦白院墙、双侧冬树与双侧高层"),
            ("taiyanggong-north:Pano_C09_NE_R", 0.50, 0.46, 2.3, "2.3x C09-NE-R 太阳宫北延回望双绿灯龙门架、停车场与双通信塔"),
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
    ap.add_argument("--subdir", default="rev_03_polish")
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
    generated = []

    for sheet_name, (default_pid, rows) in AUDIT_SHEETS.items():
        resolved_rows = []
        for vid_spec, cx, cy, zm, zlbl in rows:
            pid, vid = vid_spec.split(":", 1) if ":" in vid_spec else (default_pid, vid_spec)
            if pid in parcel_map:
                v_obj = next((v for v in parcel_map[pid]["views"] if v["id"] == vid), None)
                if v_obj is not None:
                    resolved_rows.append((pid, vid, v_obj, cx, cy, zm, zlbl))
        if not resolved_rows:
            continue

        total_w = pad + 4 * (panel_w + pad)
        total_h = pad + len(resolved_rows) * (panel_h + hdr_h + pad)
        sheet = Image.new("RGB", (total_w, total_h), (18, 24, 30))
        draw = ImageDraw.Draw(sheet)

        for r_idx, (pid, vid, v, cx, cy, zoom, z_lbl) in enumerate(resolved_rows):
            ue_path = render_root / pid / f"{vid}.png"
            if not ue_path.is_file():
                continue
            ue_img = Image.open(ue_path).convert("RGB")
            ref_info = v["refs"][0] if v.get("refs") else None
            ref_path = Path(ref_info["abs_path"]) if (ref_info and ref_info.get("abs_path")) else None
            ref_img = Image.open(ref_path).convert("RGB") if (ref_path and ref_path.is_file()) else ue_img

            y_top = pad + r_idx * (panel_h + hdr_h + pad)
            hold_tag = " [独立盲测留验 HOLDOUT]" if v.get("is_holdout") else ""
            draw.text(
                (pad + 4, y_top + 6),
                f"[{pid} | {vid}]{hold_tag} Hdg={v['heading_deg']}° Pit={v['pitch_deg']}° FOV={v['hfov']}° | {z_lbl}",
                fill=(255, 196, 128) if v.get("is_holdout") else (232, 242, 246),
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
                (p_ref, f"1. 百度街景 ({ref_info['id'] if ref_info else 'N/A'})"),
                (p_onion, "2. 50% 半透明叠影对齐"),
                (p_ue, f"3. UE 5.9 {args.subdir} (1920px)"),
                (p_zoom, f"4. {z_lbl} (左街景 | 右UE)"),
            ]
            for c_idx, (p_im, cap_txt) in enumerate(panels):
                x_left = pad + c_idx * (panel_w + pad)
                sheet.paste(p_im, (x_left, y_top + hdr_h))
                draw.rectangle([(x_left, y_top + hdr_h), (x_left + panel_w, y_top + hdr_h + 22)], fill=(12, 17, 22))
                draw.text((x_left + 6, y_top + hdr_h + 3), cap_txt, fill=(170, 236, 220), font=font_sm)

        out_p = qa_dir / f"qa_{sheet_name}.png"
        sheet.save(out_p)
        generated.append(str(out_p))

    if "hepingli-bev" in parcel_map:
        bev_views = parcel_map["hepingli-bev"]["views"]
        cols = 2
        rows_n = (len(bev_views) + cols - 1) // cols
        bw, bh = 680, 382
        bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
        bdraw = ImageDraw.Draw(bsheet)
        for idx, v in enumerate(bev_views):
            vid = v["id"]
            up = render_root / "hepingli-bev" / f"{vid}.png"
            if not up.is_file():
                continue
            r_i, c_i = divmod(idx, cols)
            xl = pad + c_i * (bw + pad)
            yt = pad + r_i * (bh + hdr_h + pad)
            short_title = v["title"]
            while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                short_title = short_title[:-1]
            bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
            im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
            bsheet.paste(im, (xl, yt + hdr_h))
        out_bev = qa_dir / "qa_hepingli_bev.png"
        bsheet.save(out_bev)
        generated.append(str(out_bev))

    print(f"[HEPINGLI QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
