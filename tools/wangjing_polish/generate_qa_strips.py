"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all 8 Greater Wangjing Districts + 3D BEV Views.

Usage:
  python -B tools/wangjing_polish/generate_qa_strips.py --subdir rev_04_polish
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "wangjing_polish"

# Key audit views + 2.5x zoom normalized (cx, cy, zoom) targets per district
AUDIT_SPECS: Dict[str, List[Tuple[str, float, float, float, str]]] = {
    "syq-ikea": [
        ("Ref_SYQ_01_facade", 0.16, 0.43, 2.4, "2.4x IKEA蓝盒与金黄字"),
        ("Ref_SYQ_01_facade", 0.78, 0.46, 2.4, "2.4x 四元西桥人行折梯与路牌"),
        ("Pano_C04_F", 0.56, 0.44, 2.4, "2.4x C04-F 桥前近景梯道与护栏"),
        ("Pano_C04_R", 0.24, 0.44, 2.3, "2.3x C04-R 退移视角宜家与匝道"),
        ("Pano_C04_D", 0.52, 0.46, 2.5, "2.5x C04-D 折梯箱梁牛腿特写"),
    ],
    "wj-greenland": [
        ("Ref_WJ_02_axis", 0.18, 0.28, 2.4, "2.4x 浦项圆角高塔与折面裙房"),
        ("Ref_WJ_02_axis", 0.46, 0.43, 2.5, "2.5x 远景保利中央公园与百叶楔形楼"),
        ("Ref_WJ_02_facade", 0.52, 0.34, 2.4, "2.4x 260m绿地斜交网格与通透玻璃"),
        ("Est_C07_F", 0.62, 0.56, 2.5, "2.5x C07-F 悬挑折面玻璃入口与深绿围挡"),
        ("Est_C07_R", 0.48, 0.45, 2.3, "2.3x C07-R 宏泰东街回看天际线"),
        ("Ref_WJ_detail_02", 0.50, 0.52, 2.5, "2.5x 绿地裙房幕墙与围挡特写"),
    ],
    "wj-huacai": [
        ("Ref_WJ_03_facade", 0.48, 0.28, 2.4, "2.4x 智选假日酒店深灰方格窗"),
        ("Ref_WJ_03_facade", 0.66, 0.68, 2.6, "2.6x 弧形商业转角+白兔雕塑+公交"),
        ("Ref_WJ_03_facade", 0.22, 0.62, 2.5, "2.5x 左侧常绿松柏林与CSC门头"),
        ("Est_C08_F", 0.52, 0.48, 2.3, "2.3x C08-F 广顺北北向看华彩与东湖湾"),
        ("Est_C08_R", 0.48, 0.48, 2.3, "2.3x C08-R 广顺北南向看华彩国际公寓"),
        ("Est_C08_D", 0.50, 0.55, 2.5, "2.5x C08-D 商业中庭与白兔吉祥物特写"),
    ],
    "wj-soho": [
        ("Ref_WJ_01_facade", 0.45, 0.38, 2.4, "2.4x 望京SOHO三塔流线铝带与百叶内衬"),
        ("Ref_WJ_detail_01", 0.50, 0.50, 2.5, "2.5x 曲面铝板竖缝与商业亭特写"),
        ("Ref_WJ_01_axis", 0.52, 0.42, 2.4, "2.4x 阜通东大街CBD摩天楼峡谷"),
        ("Est_C06_F", 0.48, 0.45, 2.3, "2.3x C06-F 阜通东正看SOHO"),
        ("Est_C06_R", 0.50, 0.46, 2.3, "2.3x C06-R 阜通东回看嫣然与宝星"),
    ],
    "wj": [
        ("Ref_WJ_04_facade", 0.48, 0.42, 2.4, "2.4x 西园四区双拱冠塔楼与2F韩国城底商"),
        ("Ref_WJ_detail_03", 0.50, 0.52, 2.5, "2.5x 2F中韩双语店招特写"),
        ("Ref_WJ_04_axis", 0.46, 0.42, 2.4, "2.4x 望京街双柱指路牌与公交车"),
        ("Est_C05_F", 0.48, 0.46, 2.3, "2.3x C05-F 望京街西北进站视角"),
        ("Ref_WJ_04_bikelane", 0.50, 0.52, 2.4, "2.4x 阜通西大街夏季绿荫与红非机动车道"),
    ],
    "jingmi": [
        ("Ref_SYQ_01_axis", 0.50, 0.45, 2.4, "2.4x 京密路机场线曲线双箱梁与V形墩"),
        ("Ref_SYQ_01_closeup", 0.50, 0.48, 2.5, "2.5x 混凝土盖梁支座垫石特写"),
        ("Pano_C03_F", 0.50, 0.46, 2.3, "2.3x C03-F 京密路西南回看四元桥方向"),
        ("Pano_C03_R", 0.48, 0.46, 2.3, "2.3x C03-R 京密路东北向高架延伸"),
    ],
    "art798": [
        ("Ref_ART_01_axis", 0.48, 0.46, 2.4, "2.4x 酒仙桥北路出租车与冬树林"),
        ("Ref_ART_03_798Bauhaus", 0.50, 0.46, 2.5, "2.5x 悦·美术馆锈钢板门头与折拱窗"),
        ("Ref_ART_04_798GallerySt", 0.50, 0.48, 2.4, "2.4x 798路UCCA外摆咖啡伞与海报"),
        ("Pano_C01_UC_F", 0.48, 0.46, 2.3, "2.3x 798路 UCCA红砖展馆与外摆伞"),
        ("Pano_C01_JX_F", 0.50, 0.48, 2.3, "2.3x 酒仙桥北路 798北门入口"),
    ],
    "art751": [
        ("Ref_ART_01_facade", 0.52, 0.45, 2.4, "2.4x 751北路蒸汽管架+远景螺旋煤气罐+白面包车"),
        ("Ref_ART_02_closeup", 0.50, 0.48, 2.5, "2.5x 格构钢支架与铝皮保温弯头特写"),
        ("Pano_C02_F", 0.50, 0.45, 2.3, "2.3x C02-F 751北路正看双烟囱与三轮车"),
        ("Pano_C02_ZJ_F", 0.50, 0.46, 2.4, "2.4x 751中街四层重型架空管廊"),
    ],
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
    ap.add_argument("--subdir", default="rev_04_polish")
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

    # 1. Build per-district 4-column streetview comparison strips
    generated = []
    for pid, rows in AUDIT_SPECS.items():
        if pid not in parcel_map:
            continue
        views_by_id = {v["id"]: v for v in parcel_map[pid]["views"]}
        valid_rows = [r for r in rows if r[0] in views_by_id]
        if not valid_rows:
            continue

        total_w = pad + 4 * (panel_w + pad)
        total_h = pad + len(valid_rows) * (panel_h + hdr_h + pad)
        sheet = Image.new("RGB", (total_w, total_h), (20, 26, 28))
        draw = ImageDraw.Draw(sheet)

        for r_idx, (vid, cx, cy, zoom, z_lbl) in enumerate(valid_rows):
            v = views_by_id[vid]
            ue_path = render_root / pid / f"{vid}.png"
            if not ue_path.is_file():
                continue
            ue_img = Image.open(ue_path).convert("RGB")
            ref_info = v["refs"][0] if v.get("refs") else None
            ref_path = (OUT_ROOT / ref_info["rel_path"]).resolve() if ref_info else None
            ref_img = Image.open(ref_path).convert("RGB") if (ref_path and ref_path.is_file()) else ue_img

            y_top = pad + r_idx * (panel_h + hdr_h + pad)
            draw.text(
                (pad + 4, y_top + 6),
                f"[{pid} | {vid}] {v['short']} — Heading={v['heading_deg']}° Pitch={v['pitch_deg']}° HFOV={v['hfov']}° | 放大检视: {z_lbl}",
                fill=(230, 242, 238),
                font=font_hd,
            )

            p_ref = ref_img.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
            p_ue = ue_img.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
            p_onion = Image.blend(p_ref, p_ue, alpha=0.50)

            # 4th panel: split 2.5x zoom crop (left half = streetview crop, right half = UE crop!)
            half_w = (panel_w - 4) // 2
            z_ref = _crop_zoom(ref_img, cx, cy, zoom, (half_w, panel_h))
            z_ue = _crop_zoom(ue_img, cx, cy, zoom, (half_w, panel_h))
            p_zoom = Image.new("RGB", (panel_w, panel_h), (255, 200, 60))
            p_zoom.paste(z_ref, (0, 0))
            p_zoom.paste(z_ue, (half_w + 4, 0))

            panels = [
                (p_ref, f"1. 百度街景 ({ref_info['id'] if ref_info else 'N/A'})"),
                (p_onion, "2. 50% 叠影轮廓对齐"),
                (p_ue, f"3. UE 5.9 {args.subdir} (1920px)"),
                (p_zoom, f"4. {z_lbl} (左街景 | 右UE)"),
            ]
            for c_idx, (p_im, cap_txt) in enumerate(panels):
                x_left = pad + c_idx * (panel_w + pad)
                sheet.paste(p_im, (x_left, y_top + hdr_h))
                draw.rectangle([(x_left, y_top + hdr_h), (x_left + panel_w, y_top + hdr_h + 22)], fill=(12, 18, 20))
                draw.text((x_left + 6, y_top + hdr_h + 3), cap_txt, fill=(175, 238, 220), font=font_sm)

        out_p = qa_dir / f"qa_{pid}.png"
        sheet.save(out_p)
        generated.append(str(out_p))

    # 2. Build 3D BEV Overview contact sheet (`wangjing-bev`, all 8 BEV views)
    if "wangjing-bev" in parcel_map:
        bev_views = parcel_map["wangjing-bev"]["views"]
        cols = 2
        rows_n = (len(bev_views) + cols - 1) // cols
        bw, bh = 680, 382
        bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (20, 26, 28))
        bdraw = ImageDraw.Draw(bsheet)
        for idx, v in enumerate(bev_views):
            vid = v["id"]
            up = render_root / "wangjing-bev" / f"{vid}.png"
            if not up.is_file():
                continue
            r_i, c_i = divmod(idx, cols)
            xl = pad + c_i * (bw + pad)
            yt = pad + r_i * (bh + hdr_h + pad)
            bdraw.text((xl + 4, yt + 6), f"[wangjing-bev | {vid}] {v['title']}", fill=(230, 242, 238), font=font_hd)
            im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
            bsheet.paste(im, (xl, yt + hdr_h))
        out_bev = qa_dir / "qa_wangjing_bev.png"
        bsheet.save(out_bev)
        generated.append(str(out_bev))

    print(f"[QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
