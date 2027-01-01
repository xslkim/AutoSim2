"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `2.5x Sync-Zoom Crop`)
across all Greater Zhongguancun Groups (`zgc`, `zgc-n`, `zhichun`, `chengfu`, `wudaokou` + Independent
Blind Holdouts `Holdout_A01_K2` / `Holdout_A05_WD_R` + 3 Outer Co-Loaded Sub-Districts + 6 3D BEV Views).

Usage:
  python -B tools/zhongguancun_polish/generate_qa_strips.py --subdir rev_02_polish
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "zgc_core_landmarks": (
        "MULTI",
        [
            ("zgc:Pano_ZGC_02_axis", 0.50, 0.42, 2.4, "2.4x 中关村大街钢箱梁拱顶天桥与海龙科贸天际线"),
            ("zgc:Pano_A01_F", 0.48, 0.45, 2.5, "2.5x A01-F 天桥钢箱梁、圆柱墩与西侧公交站亭遮挡"),
            ("zgc:Pano_A01_R", 0.52, 0.44, 2.5, "2.5x A01-R 过桥回望拱顶天桥、梯道与e世界弧形幕墙"),
            ("zgc:Pano_ZGC_02_facade", 0.50, 0.40, 2.4, "2.4x 鼎好电子大厦20F银蓝竖梃主塔、6F流线弧形银铝裙房与商业门头"),
            ("zgc:Pano_ZGC_03_facade", 0.50, 0.46, 2.5, "2.5x 领展购物广场暖米陶板、橙红折板与丹棱街花箱"),
            ("zgc:Pano_ZGC_03_axis", 0.50, 0.46, 2.4, "2.4x 丹棱街商务峡谷、空中连廊与双黄线红绿花箱"),
            ("zgc:Pano_A01_DL_F", 0.56, 0.46, 2.5, "2.5x A01-DL-F 领展东端锐角四层凹窗与花箱收头"),
            ("zgc:Pano_A01_DL_R", 0.42, 0.48, 2.5, "2.5x A01-DL-R 领展东端粉框底商与新中关首层台阶"),
            ("zgc:Pano_A01_K1", 0.50, 0.45, 2.4, "2.4x A01-K1 中关村一号桥四向天桥与暗红非机动车道"),
            ("zgc-n:Pano_ZGC_01_facade", 0.50, 0.42, 2.5, "2.5x 理想国际大厦深蓝灰横向条带幕墙、极细暗银竖梃与辅路冬树护栏"),
            ("zgc-n:Pano_ZGC_01_axis", 0.48, 0.44, 2.4, "2.4x 北四环导流V线、防撞桶与中成重檐传统阁楼冠顶"),
            ("zgc-n:Pano_B01_F", 0.48, 0.44, 2.4, "2.4x B01-F 北四环西路理想国际、辉煌时代与方正大厦"),
            ("zgc-n:Pano_B01_K1", 0.50, 0.45, 2.5, "2.5x B01-K1 中关村一号桥四向廊桥与北岸红坡顶六层楼"),
            ("zgc-n:Pano_B01_K2", 0.50, 0.45, 2.5, "2.5x B01-K2 一号桥下穿箱梁挡墙、黄护栏与四向天桥"),
        ],
    ),
    "wudaokou_zhichun_viaducts": (
        "MULTI",
        [
            ("zhichun:Pano_ZGC_04_axis", 0.50, 0.42, 2.5, "2.5x 13号线知春路明黄钢箱梁、七拱站棚与下穿主路"),
            ("zhichun:Pano_A02_F", 0.50, 0.42, 2.5, "2.5x A02-F 东向回望天蓝铁路钢梁与明黄13号线双桥"),
            ("zhichun:Pano_A02_R", 0.50, 0.42, 2.5, "2.5x A02-R 西向正看明黄钢箱梁腹板加劲肋与门式墩"),
            ("zhichun:Pano_ZGC_04_facade", 0.50, 0.46, 2.5, "2.5x 知春路剥落白瓷老楼、中国茶叶门头与12F空调板楼"),
            ("zhichun:Pano_A02_QZ_F", 0.52, 0.46, 2.5, "2.5x A02-QZ-F 老楼深灰砂浆剥落斑块与外挂白空调阵"),
            ("zhichun:Pano_A02_QZ_R", 0.46, 0.46, 2.5, "2.5x A02-QZ-R 知春路南侧烟火餐饮底商与国槐步道"),
            ("chengfu:Pano_WDK_01_facade", 0.50, 0.36, 2.4, "2.4x 清华科技园深灰石材基座绿篱、企业导视碑与启迪四塔避难层天际线"),
            ("chengfu:Pano_A04_F", 0.48, 0.38, 2.4, "2.4x A04-F 成府路启迪四塔通透蓝玻竖肋与中央绿篱"),
            ("chengfu:Pano_A04_R", 0.52, 0.38, 2.4, "2.4x A04-R 西向回望启迪四塔顶部冠架与创新大厦"),
            ("chengfu:Ref_A04_D", 0.50, 0.48, 2.5, "2.5x A04-D 南门大台阶中央叠水与纯白树状折面玻璃棚"),
            ("wudaokou:Pano_WDK_01_axis", 0.50, 0.42, 2.5, "2.5x 五道口13号线三拱波浪高架站、双侧地铁站徽与优盛竖幅广告"),
            ("wudaokou:Pano_A05_F", 0.50, 0.42, 2.5, "2.5x A05-F 西侧看五道口波浪站房、防撞限高架与优盛大厦"),
            ("wudaokou:Pano_A05_R", 0.50, 0.44, 2.5, "2.5x A05-R 桥下回望高架箱梁、站厅出入口与斑马线"),
            ("wudaokou:Pano_A05_WD_F", 0.48, 0.44, 2.5, "2.5x A05-WD-F 东侧回看波浪站棚、橙路缘绿隔板与华联BHG"),
            ("wudaokou:Ref_A05_D", 0.50, 0.48, 2.5, "2.5x A05-D 五道口站前首层连续3D餐饮门头与桥下界面"),
        ],
    ),
    "holdouts_and_outer_3districts": (
        "MULTI",
        [
            ("zgc:Holdout_A01_K2", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 A01-K2] 海淀北一街口南望鼎好科贸与大天桥"),
            ("wudaokou:Holdout_A05_WD_R", 0.50, 0.44, 2.3, "2.3x [独立盲测留验 A05-WD-R] 五道口东侧独立留验视角"),
            ("wanliu:Pano_WL_01_facade", 0.50, 0.44, 2.4, "2.4x 万柳华联购物中心与巴沟枢纽主立面"),
            ("wanliu:Pano_A03_F", 0.50, 0.45, 2.4, "2.4x A03-F 巴沟路万柳街景正看"),
            ("wanliu:Pano_WL_02_facade", 0.50, 0.45, 2.4, "2.4x 万柳中路居住与商业界面"),
            ("xueyuan:Pano_WDK_02_facade", 0.50, 0.44, 2.4, "2.4x 学院路中国矿业大学弧形彩虹校门、大红灯笼与民族楼重檐顶"),
            ("xueyuan:Pano_A06_F", 0.50, 0.45, 2.4, "2.4x A06-F 学院路高校走廊、公交亭、绿隔板冬树与校园退界"),
            ("xueyuan:Pano_A06_QH_F", 0.50, 0.45, 2.4, "2.4x A06-QH-F 清华东路北京林业大学学研大厦阶梯斗拱高塔与砖铁围墙"),
            ("xueqing:Pano_QH_01_facade", 0.50, 0.44, 2.4, "2.4x 学清路圣熙8号购物中心洞石立面、屋顶钢网架招牌与白护栏停车"),
            ("xueqing:Pano_A07_F", 0.50, 0.45, 2.4, "2.4x A07-F 石板房南路圣熙8号商业门头、中央白护栏与路侧泊车"),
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
    ap = argparse.ArgumentParser(description="Generate Zhongguancun multi-panel visual QA audit sheets.")
    ap.add_argument("--subdir", default="rev_02_polish", help="Render subdirectory under outputs/zhongguancun_polish")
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

    if "zgc-bev" in parcel_map:
        bev_views = [
            v for v in parcel_map["zgc-bev"]["views"]
            if (render_root / "zgc-bev" / f"{v['id']}.png").is_file()
        ]
        if bev_views:
            cols = 2
            rows_n = (len(bev_views) + cols - 1) // cols
            bw, bh = 680, 382
            bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
            bdraw = ImageDraw.Draw(bsheet)
            for idx, v in enumerate(bev_views):
                vid = v["id"]
                up = render_root / "zgc-bev" / f"{vid}.png"
                r_i, c_i = divmod(idx, cols)
                xl = pad + c_i * (bw + pad)
                yt = pad + r_i * (bh + hdr_h + pad)
                short_title = v["title"]
                while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                    short_title = short_title[:-1]
                bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
                im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
                bsheet.paste(im, (xl, yt + hdr_h))
            out_bev = qa_dir / "qa_zgc_bev.png"
            bsheet.save(out_bev)
            generated.append(str(out_bev))

    print(f"[ZHONGGUANCUN QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
