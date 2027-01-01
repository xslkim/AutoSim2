"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Greater Shangdi — Qinghe High-Speed Rail Tech Hub Groups (`shangdi-info`, `shangdi-five`,
`shangdi-ten`, `shangdi-hub`, `shangdi` + Independent Blind Holdouts `Holdout_H01_SJ_R` /
`Holdout_H06_SN_R` + 6 3D BEV Views).

Usage:
  python -B tools/shangdi_polish/generate_qa_strips.py --subdir rev_01_master
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "shangdi_info_and_five": (
        "MULTI",
        [
            ("shangdi-info:Pano_SD_01_axis", 0.50, 0.44, 2.4, "2.4x 信息路南向科技走廊·实创大厦红褐弧角与金融科贸"),
            ("shangdi-info:Pano_SD_01_facade", 0.50, 0.44, 2.5, "2.5x 实创大厦10F红褐陶板条窗·白圆柱架空与S实创门楼"),
            ("shangdi-info:Pano_N01_SC_F", 0.48, 0.44, 2.5, "2.5x N01-SC-F 实创大厦双圆柱玻璃鼓楼与两层纯白入口"),
            ("shangdi-info:Pano_N01_SC_R", 0.52, 0.44, 2.5, "2.5x N01-SC-R 信息路回望金融科贸中国银行与实创东翼"),
            ("shangdi-info:Pano_N01_SJ_F", 0.50, 0.44, 2.4, "2.4x N01-SJ-F 上地三街门户信息大厦·创业大厦双卫星锅"),
            ("shangdi-info:Pano_H01_SJ_F", 0.50, 0.44, 2.4, "2.4x H01-SJ-F 上地三街东口科创门户建筑群与绿篱走廊"),
            ("shangdi-five:Pano_SD_03_axis", 0.50, 0.45, 2.4, "2.4x 上地五街研发林荫走廊·高立二千与留创园圆筒楼"),
            ("shangdi-five:Pano_SD_03_facade", 0.50, 0.44, 2.5, "2.5x 高立二千暖黄赭石砖·切角墨青幕墙与屋顶白钢花架"),
            ("shangdi-five:Ref_SD_detail_02", 0.50, 0.52, 2.5, "2.5x SD_detail_02 高立二千伸缩门·门岗亭·快递箱与道闸"),
            ("shangdi-five:Pano_N02_GL_F", 0.50, 0.44, 2.5, "2.5x N02-GL-F 高立二千西南切角幕墙与昊海大厦院落"),
            ("shangdi-five:Pano_H02_CX_F", 0.50, 0.45, 2.4, "2.4x H02-CX-F 上地四街创新大厦深绿网围栏与科技综合楼"),
            ("shangdi-five:Pano_H02_LJ_F", 0.50, 0.44, 2.4, "2.4x H02-LJ-F 上地六街弘源首著·研华·自主创新玻璃幕墙簇"),
        ],
    ),
    "shangdi_ten_hub_and_line13": (
        "MULTI",
        [
            ("shangdi-ten:Pano_SD_02_axis", 0.50, 0.42, 2.4, "2.4x 上地十街宽幅大道·辉煌国际广场阶梯高塔天际线"),
            ("shangdi-ten:Pano_SD_02_facade", 0.50, 0.42, 2.5, "2.5x 辉煌国际深炭灰花岗岩竖肋高塔·U形裙房与连廊"),
            ("shangdi-ten:Ref_SD_detail_03", 0.50, 0.48, 2.5, "2.5x SD_detail_03 辉煌国际干挂石材胶缝·3D底商与三旗杆"),
            ("shangdi-ten:Pano_H03_SJ_F", 0.50, 0.44, 2.4, "2.4x H03-SJ-F 上地十街辉煌国际南界面与蓝透拱形单车棚"),
            ("shangdi-ten:Pano_H03_JJ_F", 0.50, 0.44, 2.4, "2.4x H03-JJ-F 上地九街丁字口数码科技广场挑角与融科融智"),
            ("shangdi-hub:Pano_H06_QH_F", 0.50, 0.42, 2.5, "2.5x H06-QH-F 清河高铁站飞翼金木纹大挑檐·V柱与红金站徽"),
            ("shangdi-hub:Pano_H06_QH_R", 0.50, 0.44, 2.5, "2.5x H06-QH-R 清河站西广场回望G7琥珀声屏障高架与匝道"),
            ("shangdi-hub:Pano_H06_GJ_F", 0.50, 0.45, 2.5, "2.5x H06-GJ-F 清河站西广场清玻候车雨棚·站名碑与进站厅"),
            ("shangdi-hub:Pano_H06_ZY_F", 0.50, 0.44, 2.5, "2.5x H06-ZY-F G7京新跨线门洞与清河站二层落客高架引桥"),
            ("shangdi-hub:Pano_H06_SN_F", 0.50, 0.45, 2.5, "2.5x H06-SN-F 清河交通枢纽纯白模块站房·直梯与L形通道墙"),
            ("shangdi:Pano_SD_04_axis", 0.50, 0.44, 2.4, "2.4x 上地东路13号线上地站走廊与远景G7白色独塔斜拉桥"),
            ("shangdi:Pano_SD_04_facade", 0.50, 0.45, 2.5, "2.5x 13号线上地站银灰铝板站房·地铁门头与双层单车棚"),
            ("shangdi:Ref_SD_detail_01", 0.50, 0.48, 2.5, "2.5x SD_detail_01 上地站A口深炭黑弧形钢拱雨棚与进站台阶"),
            ("shangdi:Pano_A08_F", 0.50, 0.38, 2.5, "2.5x A08-F 京新高速G7纯白A形独塔斜拉桥扇形拉索与站房"),
            ("shangdi:Pano_A08_R", 0.50, 0.42, 2.5, "2.5x A08-R 回望上地站二层玻璃站厅·通信单管塔与上地佳园"),
        ],
    ),
    "shangdi_holdouts_and_stereo": (
        "MULTI",
        [
            ("shangdi-info:Holdout_H01_SJ_R", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 H01-SJ-R] 上地三街东口反向独立盲测留验"),
            ("shangdi-hub:Holdout_H06_SN_R", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 H06-SN-R] 清河交通枢纽北侧反向独立盲测留验"),
            ("shangdi-info:Pano_N01_SJ_R", 0.50, 0.44, 2.4, "2.4x N01-SJ-R 上地三街反向回望信息路与中关村创业大厦圆冠"),
            ("shangdi-five:Pano_N02_WJ_F", 0.50, 0.45, 2.4, "2.4x N02-WJ-F 上地五街研发园区铁艺围栏与林荫步道"),
            ("shangdi-five:Pano_N02_GL_R", 0.50, 0.44, 2.4, "2.4x N02-GL-R 高立二千反向视差与上地五街东向街景"),
            ("shangdi-five:Pano_H02_TC_F", 0.50, 0.45, 2.4, "2.4x H02-TC-F 创业路与上地四街交口园区建筑及底商"),
            ("shangdi-five:Pano_H02_LJ_R", 0.50, 0.44, 2.4, "2.4x H02-LJ-R 上地六街玻璃幕墙研发楼簇反向遮挡核验"),
            ("shangdi-ten:Pano_H03_SJ_R", 0.50, 0.44, 2.4, "2.4x H03-SJ-R 上地十街西向回望辉煌国际塔群与绿隔带"),
            ("shangdi-ten:Pano_H03_JJ_R", 0.50, 0.44, 2.4, "2.4x H03-JJ-R 上地九街丁字口反向回望京蒙高科与融科围栏"),
            ("shangdi-hub:Pano_H06_GJ_R", 0.50, 0.45, 2.4, "2.4x H06-GJ-R 清河站西广场公交枢纽候车廊反向视差核验"),
            ("shangdi-hub:Pano_H06_ZY_R", 0.50, 0.44, 2.4, "2.4x H06-ZY-R 清河站落客高架匝道与G7箱梁桥墩反向核验"),
            ("shangdi-hub:Pano_H06_CY_F", 0.50, 0.45, 2.4, "2.4x H06-CY-F 创业路东侧近清河枢纽衔接街景与高架走廊"),
            ("shangdi:Ref_A08_D", 0.50, 0.38, 2.5, "2.5x A08-D 京新高速G7纯白A形斜拉桥索塔锚固区与扇形拉索特写"),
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
    ap = argparse.ArgumentParser(description="Generate Greater Shangdi multi-panel visual QA audit sheets.")
    ap.add_argument("--subdir", default="rev_01_master", help="Render subdirectory under outputs/shangdi_polish")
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
            if ":" in vid_spec:
                pid, vid = vid_spec.split(":", 1)
            else:
                pid, vid = default_pid, vid_spec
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

    if "shangdi-bev" in parcel_map:
        bev_views = [
            v for v in parcel_map["shangdi-bev"]["views"]
            if (render_root / "shangdi-bev" / f"{v['id']}.png").is_file()
        ]
        if bev_views:
            cols = 2
            rows_n = (len(bev_views) + cols - 1) // cols
            bw, bh = 680, 382
            bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
            bdraw = ImageDraw.Draw(bsheet)
            for idx, v in enumerate(bev_views):
                vid = v["id"]
                up = render_root / "shangdi-bev" / f"{vid}.png"
                r_i, c_i = divmod(idx, cols)
                xl = pad + c_i * (bw + pad)
                yt = pad + r_i * (bh + hdr_h + pad)
                short_title = v["title"]
                while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                    short_title = short_title[:-1]
                bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
                im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
                bsheet.paste(im, (xl, yt + hdr_h))
            out_bev = qa_dir / "qa_shangdi_bev.png"
            bsheet.save(out_bev)
            generated.append(str(out_bev))

    print(f"[SHANGDI QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
