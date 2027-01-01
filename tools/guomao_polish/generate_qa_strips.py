"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Greater Guomao Groups (`guomao-cbd-core` P0/P1 Stereo + Four-Direction SV + Independent Blind Holdouts
`GM-HO1-S` / `GM-HO2-S` + 5 East Chaoyang Sub-Districts + 8 3D BEV Views).

Usage:
  python -B tools/guomao_polish/generate_qa_strips.py --subdir rev_03_polish
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "cbd_p0_landmarks": (
        "guomao-cbd-core",
        [
            ("Pano_GM_05_F", 0.44, 0.56, 2.5, "2.5x 中国尊36m双曲编织外扩裙摆与1号门拱门"),
            ("Pano_GM_05_R", 0.34, 0.55, 2.4, "2.4x 中国尊东北2号门双曲裙摆与共享单车廊"),
            ("Pano_GM_01_F", 0.35, 0.54, 2.5, "2.5x 国贸地铁E1黑色菱格玻璃亭与爱马仕幕墙"),
            ("Pano_GM_01_R", 0.72, 0.44, 2.5, "2.5x 爱马仕浅青灰细竖梃2F幕墙与东三环箱梁"),
            ("Pano_GM_02_R", 0.50, 0.36, 2.5, "2.5x 国贸桥多肋箱梁桥腹、折弯PVC管与黄黑防撞墩"),
            ("Pano_GM_03_F", 0.74, 0.48, 2.4, "2.4x 光华桥北竖纹混凝土挡土墙与嘉里中心双塔"),
        ],
    ),
    "cbd_p1_yintai_cctv_soho": (
        "guomao-cbd-core",
        [
            ("Pano_GM_08_F", 0.50, 0.52, 2.5, "2.5x 银泰石材镂空方格灯柱塔与YINTAI.COM红字"),
            ("Pano_GM_08_R", 0.76, 0.46, 2.4, "2.4x 银泰HUAWEI弧顶西裙房与镂空石塔"),
            ("Pano_GM_04_F", 0.28, 0.46, 2.4, "2.4x 央视大裤衩悬挑斜交钢网与台基6座白卫星锅"),
            ("Pano_GM_06_F", 0.68, 0.38, 2.4, "2.4x 正大中心双塔、4F白竖百叶裙房与智慧灯杆"),
            ("Pano_GM_07_F", 0.48, 0.36, 2.4, "2.4x 中央公园绿围挡、地铁G口与中国尊/中服/人寿"),
            ("Pano_GM_09_F", 0.68, 0.46, 2.5, "2.5x 建外SOHO 12号楼3F玻璃百叶底商与矮白栏杆"),
            ("Pano_GM_09_R", 0.54, 0.42, 2.4, "2.4x 建外SOHO西区白窄框塔群、电子警察杆与华彬中心"),
            ("Pano_GM_10_F", 0.58, 0.45, 2.5, "2.5x 大北窑东钢箱梁过街天桥、花岗岩花池与北电239m"),
        ],
    ),
    "cbd_expanded_and_holdouts": (
        "guomao-cbd-core",
        [
            ("Holdout_GM_HO1_S", 0.48, 0.38, 2.3, "2.3x [独立盲测留验 HO1] 景园街回望中国尊与正大双塔"),
            ("Holdout_GM_HO2_S", 0.50, 0.40, 2.3, "2.3x [独立盲测留验 HO2] 双花园北望东三环与国贸群塔"),
            ("Ref_SV05_Subway_E1", 0.52, 0.42, 2.3, "2.3x 国贸地铁E1口图腾柱、金色方尖碑与中国尊央视"),
            ("Ref_SV08_SOHO_Arcade", 0.46, 0.46, 2.3, "2.3x 建外SOHO东区Villa 6白方格内街与东区2号楼"),
            ("Ref_SV09_ThePlace_SkyScreen", 0.50, 0.38, 2.4, "2.4x 世贸天阶深钢桁架220m多色LED天幕与欧式砂岩拱窗"),
            ("Ref_SV11_Wanda_Jianguo", 0.52, 0.42, 2.4, "2.4x 建国路万达香槟石竖肋、商业灯箱与球形绿篱"),
            ("Ref_SV13_Jingguang_Hujialou", 0.46, 0.38, 2.4, "2.4x 209m京广中心弧面深蓝塔与呼家楼居民楼"),
            ("Ref_SV14_WFC_Crystal", 0.50, 0.44, 2.4, "2.4x WFC水晶双塔与白色斜交三角玻璃雨棚"),
            ("Ref_SV15_Tonghui_River", 0.50, 0.48, 2.4, "2.4x 通惠河汉白玉雕花石栏、三孔石拱桥与垂柳水面"),
            ("Ref_SV19_Parkview_Green", 0.34, 0.42, 2.4, "2.4x 侨福芳草地白色斜交钢网金字塔与东大桥走廊"),
            ("Ref_SV21_Beijing_SKP", 0.52, 0.42, 2.4, "2.4x 北京SKP玫瑰古铜竖肋、1F奢品橱窗、华贸三塔与金色护栏"),
        ],
    ),
    "east_chaoyang_5districts": (
        "MULTI",
        [
            ("joy-pilot:Pano_E11_facade", 0.50, 0.42, 2.4, "2.4x 朝阳大悦城香槟银横百叶主立面与大悦公寓104m"),
            ("joy-pilot:Pano_C10_DY_F", 0.50, 0.44, 2.3, "2.3x C10-DY-F 国益大厦暖石立面与大悦城走廊"),
            ("joy-pilot:Pano_E11_axis", 0.50, 0.44, 2.3, "2.3x E11_axis 朝阳北路东延E>5300商住天际线与烤鱼底商"),
            ("guangqu:Ref_E13_axis", 0.50, 0.45, 2.4, "2.4x 广渠快速高架箱梁走廊"),
            ("guangqu:Ref_E13_facade", 0.50, 0.44, 2.4, "2.4x 百子湾今日美术馆与苹果社区"),
            ("gaobeidian:Ref_E12_facade", 0.50, 0.45, 2.4, "2.4x 高碑店古典家具街中式彩绘牌楼"),
            ("jinchan:Pano_E14_axis", 0.50, 0.46, 2.3, "2.3x 金蝉西路华侨城大剧院与维吉妮亚三拱跨街连廊"),
            ("jinchan-north:Pano_C14_JB_F", 0.50, 0.46, 2.3, "2.3x 金蝉北段富力又一城25-30F高层住宅群天际线"),
            ("jinchan-north:Pano_C14_DT_F", 0.50, 0.46, 2.3, "2.3x 厚俸桥竖肋混凝土挡土墙与富力又一城远景"),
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
            if ":" in vid_spec:
                pid, vid = vid_spec.split(":", 1)
            else:
                pid, vid = default_pid, vid_spec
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

    if "guomao-bev" in parcel_map:
        bev_views = parcel_map["guomao-bev"]["views"]
        cols = 2
        rows_n = (len(bev_views) + cols - 1) // cols
        bw, bh = 680, 382
        bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
        bdraw = ImageDraw.Draw(bsheet)
        for idx, v in enumerate(bev_views):
            vid = v["id"]
            up = render_root / "guomao-bev" / f"{vid}.png"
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
        out_bev = qa_dir / "qa_guomao_bev.png"
        bsheet.save(out_bev)
        generated.append(str(out_bev))

    print(f"[GUOMAO QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
