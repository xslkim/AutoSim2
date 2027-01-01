"""Generate Multi-Panel Visual Audit Sheets (`100%` + `50% Onion-Skin` + `UE 5.9` + `2.5x Sync-Zoom Crop`)
across all South & West Beijing (`BeijingFengtai`) Groups (`fengke`, `fengtai-abp`, `xingong`,
`nanyuan-brt`, `nanyuan-north`, `nanyuan-heyi`, Independent Blind Holdouts `Holdout_F03_ZD_R` &
`Holdout_F01_TL_R`, Co-Loaded West Beijing `fushi-brt` & `tiancun`, and `fengtai-bev`).

Usage:
  python -B tools/fengtai_polish/generate_qa_strips.py --subdir rev_02_polish
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "fengtai_polish"

AUDIT_SHEETS: Dict[str, Tuple[str, List[Tuple[str, float, float, float, str]]]] = {
    "fengke_and_abp_core": (
        "MULTI",
        [
            ("fengke:Pano_S18_axis", 0.50, 0.42, 2.4, "2.4x 丰科路摩天写字楼峡谷、诺德汉威玻璃幕墙群与主辅绿带"),
            ("fengke:Pano_F03_FK_F", 0.52, 0.42, 2.5, "2.5x F03-FK-F 丰科万达折面裙房LED、金丰凹窗角与中央黑栏绿篱"),
            ("fengke:Pano_F03_FK_R", 0.48, 0.42, 2.5, "2.5x F03-FK-R 五圈路北回望金丰竖翼、万达裙房与双挑路灯"),
            ("fengke:Pano_F03_WH_F", 0.52, 0.42, 2.4, "2.4x F03-WH-F 外环西路右进右出T口、万达红字高塔与连续中分带"),
            ("fengke:Pano_F03_WH_R", 0.46, 0.42, 2.5, "2.5x F03-WH-R 汉威国际四区橙红4字精神堡垒与三区双玻塔楼"),
            ("fengke:Pano_F03_YZ_F", 0.48, 0.52, 2.5, "2.5x F03-YZ-F 外环西路T口红铺慢行道、导流V线与圆弧黄缘石"),
            ("fengke:Pano_F03_YZ_R", 0.46, 0.44, 2.5, "2.5x F03-YZ-R 主辅岛头双挑路灯基座、红4字竖碑与玻璃幕墙"),
            ("fengke:Pano_F03_ZD_F", 0.52, 0.44, 2.5, "2.5x F03-ZD-F 诺德22F横带高塔、中铁建工集团与中央黑铁栏圆弧收头"),
            ("fengtai-abp:Pano_S18_facade", 0.50, 0.42, 2.4, "2.4x 总部基地(ABP)6-9层独栋矩阵、红色园区立碑与绿盒松树广场"),
            ("fengtai-abp:Pano_F04_AB_F", 0.52, 0.45, 2.5, "2.5x F04-AB-F 广场南二路西北角永和大王门房、反光方桩与棕灰独栋楼"),
            ("fengtai-abp:Pano_F04_AB_R", 0.48, 0.45, 2.5, "2.5x F04-AB-R 东移回看门房东端墙、凤凰医疗独栋遮挡闭合与木围栏"),
            ("fengtai-abp:Pano_F04_MG_F", 0.52, 0.46, 2.5, "2.5x F04-MG-F 总部基地九区北门红檐岗亭、道闸与8号楼深褐基座幕墙"),
            ("fengtai-abp:Pano_F04_MG_R", 0.48, 0.46, 2.5, "2.5x F04-MG-R 九区8号楼门牌外角、门岗安全岛与路缘白框顺停车列"),
            ("fengtai-abp:Pano_F04_QT_F", 0.52, 0.46, 2.5, "2.5x F04-QT-F 广场南二路东门厅白石狮、内部访客环道与白色球穹"),
            ("fengtai-abp:Pano_F04_QT_R", 0.48, 0.46, 2.5, "2.5x F04-QT-R 丰台科技园建发二层内凹门厅柱脚与路侧顺停泊位"),
        ],
    ),
    "xingong_and_nanyuan_south_axis": (
        "MULTI",
        [
            ("xingong:Pano_S17_axis", 0.50, 0.46, 2.4, "2.4x 槐房西路11m绿网中分带、西侧白墙18F高板与东侧不锈钢公交亭"),
            ("xingong:Pano_S17_facade", 0.52, 0.44, 2.5, "2.5x 北京槐房万达广场3D银白暖金褐菱格立面、挑高内凹中庭与银百叶挑檐"),
            ("xingong:Pano_F05_XG_F", 0.54, 0.44, 2.5, "2.5x F05-XG-F 万达西翼银白暖金菱格幕墙、圆弧陶金百叶与星巴克通廊"),
            ("xingong:Pano_F05_XG_R", 0.46, 0.44, 2.5, "2.5x F05-XG-R 槐房南路回望金街锐角银百叶悬挑、梯形菱格门套与高杆环形灯"),
            ("xingong:Pano_F05_DM_F", 0.54, 0.45, 2.5, "2.5x F05-DM-F 万达北东段地下车库蓝顶P牌坡道、灰白横条墙与镂空方亭"),
            ("xingong:Pano_F05_DM_R", 0.44, 0.45, 2.5, "2.5x F05-DM-R 商场东北端万槐金街橙色竖招、镂空角塔与白护栏断面"),
            ("xingong:Pano_F05_XL_F", 0.56, 0.46, 2.5, "2.5x F05-XL-F 槐房西路东广场地铁新宫站B口蓝灰地面亭与万达陶红立面"),
            ("xingong:Pano_F05_XL_R", 0.46, 0.46, 2.5, "2.5x F05-XL-R 西主路回看地铁新宫站B口北门厅角柱、公交亭与宽中分带"),
            ("xingong:Pano_F05_NK_F", 0.48, 0.46, 2.4, "2.4x F05-NK-F 新宫商业二街口米色围墙方端柱、红灯笼高灯杆与斑马线"),
            ("xingong:Pano_F05_NK_R", 0.54, 0.46, 2.4, "2.4x F05-NK-R 南口回拍围墙端柱、绿围挡及后方橙色弧面万达IMAX体量"),
            ("nanyuan-brt:Pano_S16_axis", 0.48, 0.44, 2.5, "2.5x 南苑路蓝色BRT1和义农场岛站、无轨电车接触网、天桥红梯与红白六层楼"),
            ("nanyuan-brt:Pano_F01_BR_F", 0.48, 0.45, 2.5, "2.5x F01-BR-F 南端看BRT1蓝腰板屏蔽门、中分带天桥与右侧中国邮政底商"),
            ("nanyuan-brt:Pano_F01_BR_R", 0.52, 0.45, 2.5, "2.5x F01-BR-R 过天桥回看中分带天桥落脚、BRT检票亭与黄色防撞桶分流鼻"),
            ("nanyuan-brt:Pano_F01_JM_F", 0.52, 0.46, 2.5, "2.5x F01-JM-F 东辅路4.5m步道退距、7m涂白冬树、橘粉砖柱院门与6F红砖板楼"),
            ("nanyuan-brt:Pano_F01_JM_R", 0.46, 0.46, 2.5, "2.5x F01-JM-R 铁轨北回望宽步道涂白树列、橘粉院门与后院6层砖红板楼"),
            ("nanyuan-brt:Pano_F01_BK_F", 0.50, 0.46, 2.5, "2.5x F01-BK-F 东辅路入口蓝牌、4.5m步道涂白树列、扇纹瓷砖院墙与后排商贸楼"),
            ("nanyuan-brt:Pano_F01_BK_R", 0.48, 0.46, 2.5, "2.5x F01-BK-R 北侧回望宽步道7m涂白冬树、变压器双电杆与主辅绿篱岛头"),
            ("nanyuan-brt:Pano_F01_TL_F", 0.50, 0.50, 2.5, "2.5x F01-TL-F 南苑路西辅路横向平交双钢轨、X形道口灯杆与BRT白栏断口"),
            ("nanyuan-heyi:Pano_S16_facade", 0.52, 0.45, 2.5, "2.5x 和义世纪家家福3层超市白框蓝玻、石球前场与北侧6层红白底商楼"),
            ("nanyuan-heyi:Pano_F02_HY_F", 0.52, 0.45, 2.5, "2.5x F02-HY-F 超市绿门头结构白柱、石球阻车阵与右侧南过街天桥梯道"),
            ("nanyuan-heyi:Pano_F02_HY_R", 0.48, 0.45, 2.5, "2.5x F02-HY-R 支路北回看6层红褐端墙蓝底地产门头与超市北侧立面"),
            ("nanyuan-north:Pano_F06_JJ_F", 0.50, 0.46, 2.5, "2.5x F06-JJ-F 通久路口西南双圆球灌木端头、中国结信号灯杆与BRT断口"),
            ("nanyuan-north:Pano_F06_JJ_R", 0.50, 0.46, 2.5, "2.5x F06-JJ-R 跨通久路回望连续架空电车线、BRT中央白栏与主辅绿岛"),
            ("nanyuan-north:Pano_F06_DK_F", 0.50, 0.46, 2.5, "2.5x F06-DK-F 久敬庄路东口双黄线、暗红非机动车道与北侧施工围挡岛头"),
            ("nanyuan-north:Pano_F06_DK_R", 0.50, 0.46, 2.5, "2.5x F06-DK-R 东口全幅回看北支深绿围挡导流岛、信号架与高压铁塔"),
            ("nanyuan-north:Pano_F06_BF_F", 0.48, 0.46, 2.5, "2.5x F06-BF-F 大红门南路分流口西主辅带终结、国际电商大厦与东BRT延续"),
            ("nanyuan-north:Pano_F06_BF_R", 0.52, 0.46, 2.5, "2.5x F06-BF-R 北侧回望无西辅路三幅断面、国际电商弧形角塔与院墙树列"),
        ],
    ),
    "holdouts_and_west_coloaded": (
        "MULTI",
        [
            ("fengke:Holdout_F03_ZD_R", 0.50, 0.45, 2.3, "2.3x [独立盲测留验 F03-ZD-R] 汽车博物馆南路北口回拍丰科路黑栏中分带与双塔"),
            ("nanyuan-brt:Holdout_F01_TL_R", 0.50, 0.48, 2.3, "2.3x [独立盲测留验 F01-TL-R] 南苑路西辅路道口南回拍横向平交铁轨与BRT断口"),
            ("fushi-brt:Pano_W21_axis", 0.50, 0.44, 2.4, "2.4x 京西主包 · 阜石路1.8km连续多肋箱梁高架、双柱门式墩与高架BRT4站箱"),
            ("fushi-brt:Pano_H04_PT_F", 0.50, 0.45, 2.4, "2.4x H04-PT-F 阜石路高架BRT4北侧上下折返无障碍斜坡道、横跨连廊与绿林"),
            ("fushi-brt:Pano_H04_PT_R", 0.50, 0.45, 2.4, "2.4x H04-PT-R 东端上转折平台扩口柱与变截面牛腿刚接BRT4站层"),
            ("fushi-brt:Pano_H04_PD_F", 0.50, 0.46, 2.4, "2.4x H04-PD-F 西端180度圆弧折返平台扩口方柱与公园松林背景"),
            ("fushi-brt:Pano_H04_PD_R", 0.50, 0.46, 2.4, "2.4x H04-PD-R 西侧回望180度圆弧折返平台、双层斜坡道与北辅路"),
            ("fushi-brt:Pano_H04_ND_F", 0.50, 0.46, 2.4, "2.4x H04-ND-F 阜石路高架南侧横跨连廊、三跑直跑梯道与东南高层住区"),
            ("fushi-brt:Pano_H04_ND_R", 0.50, 0.46, 2.4, "2.4x H04-ND-R 南侧回拍三跑直跑梯道、灰石挡土景墙与42m高压输电铁塔"),
            ("tiancun:Pano_W21_facade", 0.54, 0.44, 2.4, "2.4x 京西主包 · 田村路京粮广场银灰百叶宝蓝折带主立面、和合谷与前场单车列"),
            ("tiancun:Pano_H05_YS_F", 0.50, 0.46, 2.4, "2.4x H05-YS-F 阜石路桥下中央红砖分隔岛双柱门式墩、龙徽红馆与东南高板"),
            ("tiancun:Pano_H05_YS_R", 0.50, 0.46, 2.4, "2.4x H05-YS-R 玉泉路口回拍中央桥墩分隔岛、多肋箱梁底腹与南侧铁塔梯道"),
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
    ap = argparse.ArgumentParser(description="Generate BeijingFengtai multi-panel visual QA audit sheets.")
    ap.add_argument("--subdir", default="rev_02_polish", help="Render subdirectory under outputs/fengtai_polish")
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

    if "fengtai-bev" in parcel_map:
        bev_views = [
            v for v in parcel_map["fengtai-bev"]["views"]
            if (render_root / "fengtai-bev" / f"{v['id']}.png").is_file()
        ]
        if bev_views:
            cols = 2
            rows_n = (len(bev_views) + cols - 1) // cols
            bw, bh = 680, 382
            bsheet = Image.new("RGB", (pad + cols * (bw + pad), pad + rows_n * (bh + hdr_h + pad)), (18, 24, 30))
            bdraw = ImageDraw.Draw(bsheet)
            for idx, v in enumerate(bev_views):
                vid = v["id"]
                up = render_root / "fengtai-bev" / f"{vid}.png"
                r_i, c_i = divmod(idx, cols)
                xl = pad + c_i * (bw + pad)
                yt = pad + r_i * (bh + hdr_h + pad)
                short_title = v["title"]
                while len(short_title) > 10 and bdraw.textlength(short_title, font=font_hd) > bw - 14:
                    short_title = short_title[:-1]
                bdraw.text((xl + 4, yt + 6), short_title, fill=(232, 242, 246), font=font_hd)
                im = Image.open(up).convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS)
                bsheet.paste(im, (xl, yt + hdr_h))
            out_bev = qa_dir / "qa_fengtai_bev.png"
            bsheet.save(out_bev)
            generated.append(str(out_bev))

    print(f"[FENGTAI QA STRIPS OK] Generated {len(generated)} multi-panel audit sheets in {qa_dir}")


if __name__ == "__main__":
    main()
