"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Beijing Olympic Green & North Central Axis Groups (`oly-axis`, `oly`, `anli`, `datun`,
`beiyuan` + Independent Blind Holdouts `Holdout_B06_AL_R` / `Holdout_B02_BR_R` + Co-Loaded `g6-beishatan`
& `g6-east` + 6 3D BEV Views).

Usage:
  python -B tools/olympic_polish/generate_qa_strips.py --subdir rev_02_polish
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "olympic_venues_and_n5r": (
        "MULTI",
        [
            ("oly-axis:Pano_OLY_01_facade", 0.50, 0.44, 2.4, "2.4x 国家体育场鸟巢马鞍形编织银钢桁架、红内胆与冰裂纹广场"),
            ("oly-axis:Pano_B05_NC_F", 0.52, 0.46, 2.5, "2.5x B05-NC-F 鸟巢东环场冰裂纹铺地、地格栅、白旗座与编织钢立面"),
            ("oly-axis:Pano_B05_NC_R", 0.46, 0.45, 2.5, "2.5x B05-NC-R 东环场北望弧形编织钢立面、旗杆列与高杆泛光灯"),
            ("oly-axis:Pano_OLY_01_axis", 0.50, 0.42, 2.4, "2.4x 国家体育场北路东南望景观大道、叶片高杆灯、玲珑塔与鸟巢"),
            ("oly-axis:Pano_B05_F", 0.48, 0.42, 2.5, "2.5x B05-F 仰望玲珑塔七层三棱玻璃舱、叶片高杆灯纵列与奥林匹克塔"),
            ("oly-axis:Pano_B05_R", 0.50, 0.44, 2.5, "2.5x B05-R 跨中轴西移东南看配对叶片高杆灯视差反转、玲珑塔与鸟巢"),
            ("oly-axis:Pano_N5R_01_axis", 0.50, 0.45, 2.5, "2.5x N5R_01_axis 北五环东向绿防眩板、北苑路46出口绿门架与高压塔"),
            ("oly-axis:Pano_N5R_01_barrier", 0.52, 0.44, 2.5, "2.5x N5R_01_barrier 科星路北望林萃双跨线桥与右侧折顶隔音屏声屏障"),
            ("oly:Pano_B04_SL_R", 0.50, 0.44, 2.5, "2.5x B04-SL-R 近景平拍水立方多面体冰蓝ETFE气枕幕墙与东门"),
            ("oly:Pano_OLY_03_WaterCube", 0.50, 0.45, 2.4, "2.4x OLY_03 景观大道东南望鸟巢全景、叶片高杆灯列与花岗岩广场"),
            ("oly:Pano_OLY_02_facade", 0.50, 0.38, 2.4, "2.4x OLY_02_facade 北辰西路仰视盘古大观192m龙头飞檐与白石竖肋"),
            ("oly:Pano_OLY_02_axis", 0.48, 0.45, 2.4, "2.4x OLY_02_axis 北辰西路66柱白石柱廊、六灯笼华灯、门架与会议中心"),
            ("oly:Pano_B04_F", 0.50, 0.42, 2.4, "2.4x B04-F 西南仰拍盘古大观龙头至公寓五连塔序列与白石菱格柱廊"),
            ("oly:Pano_B04_R", 0.48, 0.44, 2.4, "2.4x B04-R 西北仰拍盘古大观66根花岗岩通高柱廊与深蓝幕墙"),
        ],
    ),
    "anli_brt_and_line5_viaducts": (
        "MULTI",
        [
            ("anli:Pano_YYC_01_axis", 0.50, 0.45, 2.5, "2.5x 安立路北向对称天蓝封闭BRT岛式站台、电车接触网与亚运村峡谷"),
            ("anli:Pano_YYC_01_facade", 0.50, 0.44, 2.5, "2.5x 安立路西侧全聚德圆徽裙房、慧忠北里弧形阳台高塔与凯富红字冠顶"),
            ("anli:Pano_B06_F", 0.50, 0.45, 2.5, "2.5x B06-F 慧忠北里站北端南拍天蓝BRT站房、安立花园与天创世缘"),
            ("anli:Pano_B06_R", 0.50, 0.45, 2.5, "2.5x B06-R BRT站南端北望橘红专用道虚线、悬臂蓝牌、站门与凯富酒店"),
            ("anli:Ref_B06_D", 0.50, 0.48, 2.5, "2.5x B06-D 慧忠北里三层花岗岩商业裙房银行店招与白格栅绿玻特写"),
            ("anli:Pano_B06_AL_F", 0.50, 0.46, 2.5, "2.5x B06-AL-F 安立路东侧斜拍东翼天蓝BRT站房、白护栏与西侧高塔"),
            ("datun:Pano_YYC_02_axis", 0.50, 0.44, 2.5, "2.5x 大屯路东向5/15号线转折封闭铝板换乘天桥、箱梁与大屯路信号杆"),
            ("datun:Pano_YYC_02_facade", 0.50, 0.45, 2.5, "2.5x 大屯路西北角巡逻警务站、QM深黑穿孔铝板盒、绿围挡与跨街连廊"),
            ("datun:Pano_B07_F", 0.50, 0.44, 2.5, "2.5x B07-F 桥东回望大屯路东银灰弧顶高架站、T形墩换乘廊桥与中石化"),
            ("datun:Pano_B07_R", 0.50, 0.45, 2.5, "2.5x B07-R 桥西东北拍5号线箱梁、提前收头白护栏警示牌与换乘天桥"),
            ("datun:Ref_B07_D", 0.50, 0.46, 2.5, "2.5x B07-D 大屯路东站封闭换乘连廊翠绿条窗、银铝板与T形盖梁特写"),
            ("beiyuan:Pano_TYG_01_axis", 0.50, 0.44, 2.5, "2.5x 北苑路北向路中5号线混凝土箱梁、白透光声屏障、Y形墩与夏槐"),
            ("beiyuan:Pano_TYG_01_facade", 0.50, 0.44, 2.5, "2.5x 北苑路西侧阳光新干线梯形飘窗高塔、圆角玻璃鼓楼与红砖健身诊所"),
            ("beiyuan:Pano_B08_F", 0.50, 0.45, 2.5, "2.5x B08-F 北苑路南向回望路中5号线连续高架声屏障与北四环门户"),
            ("beiyuan:Pano_B08_R", 0.50, 0.45, 2.5, "2.5x B08-R 北苑路南点西北拍5号线Y形墩、指路蓝门架与阳光新干线"),
            ("beiyuan:Ref_B08_D", 0.50, 0.46, 2.5, "2.5x B08-D 阳光新干线立体梯形飘窗、圆角转角窗与声屏障边缘特写"),
        ],
    ),
    "holdouts_and_g6_coloaded": (
        "MULTI",
        [
            ("anli:Holdout_B06_AL_R", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 B06-AL-R] 安立路东半幅北望BRT中央走廊与天桥序列"),
            ("g6-beishatan:Holdout_B02_BR_R", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 B02-BR-R] 北沙滩桥下东南回望京藏高速G6走廊断面"),
            ("g6-beishatan:Pano_QH_02_axis", 0.50, 0.45, 2.4, "2.4x QH_02_axis 京藏高速G6辅路西北向北沙滩桥引桥与隔音屏"),
            ("g6-beishatan:Pano_B02_F", 0.50, 0.45, 2.4, "2.4x B02-F 京藏高速北沙滩南段东南回拍G6主辅路与健翔桥天际线"),
            ("g6-beishatan:Pano_B02_R", 0.50, 0.45, 2.4, "2.4x B02-R 京藏高速北沙滩南端西北平拍过街天桥与北沙滩桥"),
            ("g6-beishatan:Pano_B02_BR_F", 0.50, 0.45, 2.4, "2.4x B02-BR-F 北沙滩桥南进口西北拍跨线立交桥体与指路蓝牌"),
            ("g6-east:Pano_QH_02_facade", 0.50, 0.44, 2.4, "2.4x QH_02_facade 北沙滩桥东北角农机院/写字楼立面与辅路断面"),
            ("g6-east:Pano_B03_F", 0.50, 0.45, 2.4, "2.4x B03-F 北沙滩桥北侧东南回拍立交引道、指路门架与桥东写字楼"),
            ("g6-east:Pano_B03_R", 0.50, 0.45, 2.4, "2.4x B03-R 北沙滩桥东辅路北向清华东路东口门户高层"),
            ("g6-east:Pano_B03_BT_F", 0.50, 0.45, 2.4, "2.4x B03-BT-F 北沙滩桥东侧西北拍跨G6主线桥箱梁与海淀天际线"),
            ("g6-east:Pano_B03_BT_R", 0.50, 0.45, 2.4, "2.4x B03-BT-R 北沙滩桥中段东南回拍G6东辅路连续办公界面"),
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
    ap = argparse.ArgumentParser(description="Generate Beijing Olympic Green & North Axis multi-panel visual QA audit sheets.")
    ap.add_argument("--subdir", default="rev_02_polish", help="Render subdirectory under outputs/olympic_polish")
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

    if "olympic-bev" in parcel_map:
        bev_views = [
            v for v in parcel_map["olympic-bev"]["views"]
            if (render_root / "olympic-bev" / f"{v['id']}.png").is_file()
        ]
        if bev_views:
            cols = 2
            rows_n = (len(bev_views) + cols - 1) // cols
            bw, bh = 680, 382
            bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
            bdraw = ImageDraw.Draw(bsheet)
            for idx, v in enumerate(bev_views):
                vid = v["id"]
                up = render_root / "olympic-bev" / f"{vid}.png"
                r_i, c_i = divmod(idx, cols)
                xl = pad + c_i * (bw + pad)
                yt = pad + r_i * (bh + hdr_h + pad)
                short_title = v["title"]
                while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                    short_title = short_title[:-1]
                bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
                im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
                bsheet.paste(im, (xl, yt + hdr_h))
            out_bev = qa_dir / "qa_olympic_bev.png"
            bsheet.save(out_bev)
            generated.append(str(out_bev))

    print(f"[OLYMPIC QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
