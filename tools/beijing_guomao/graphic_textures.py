"""
High-Resolution Commercial Graphic, Storefront Menu, Luxury Poster, Bus-Stop Lightbox,
Subway Schematic, Wanda LED Billboard, and The Place 2K LED Sky-Screen Texture Generator (`graphic_textures.py`).

Eliminates every blank white/blue poster rectangle at 1.65m eye level by synthesizing crisp,
typographically rich Chinese/English illuminated commercial graphics using Pillow & Noto Sans SC.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from ir_model import FONT_CANDIDATES, OUT_ROOT

CUSTOM_TEX_DIR = OUT_ROOT / "art" / "custom_pbr"


def _get_pil_font(size_px: int) -> ImageFont.FreeTypeFont:
    fp = next((p for p in FONT_CANDIDATES if p.exists()), None)
    if fp is not None:
        return ImageFont.truetype(str(fp), size=size_px)
    return ImageFont.load_default()


def _vertical_gradient(w: int, h: int, top_rgb: Tuple[int, int, int], bot_rgb: Tuple[int, int, int]) -> np.ndarray:
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    c0 = np.array(top_rgb, dtype=np.float32)[None, None, :]
    c1 = np.array(bot_rgb, dtype=np.float32)[None, None, :]
    return np.broadcast_to(np.clip(c0 * (1.0 - t) + c1 * t, 0, 255).astype(np.uint8), (h, w, 3)).copy()


def ensure_commercial_graphic_textures() -> Dict[str, str]:
    """Generates and caches 9 high-resolution commercial graphic PNGs, returning {key: abs_path_str}."""
    CUSTOM_TEX_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, str] = {}

    # 1. 世贸天阶 2048x1024 LED Sky-Screen Cosmic Aurora & Deep-Ocean Whale Artwork (`gfx_skyscreen_aurora`)
    p_sky = CUSTOM_TEX_DIR / "T_GM_gfx_skyscreen_aurora_BC.png"
    if not p_sky.exists():
        W, H = 2048, 1024
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = xx / W, yy / H
        # Vibrant cosmic teal- sapphire-violet aurora waves + golden starlight & bioluminescent ribbons!
        w1 = np.sin(u * 14.0 + np.cos(v * 6.0) * 2.2) * 0.5 + 0.5
        w2 = np.sin(u * 23.0 - v * 8.5 + 1.4) * 0.5 + 0.5
        band = np.exp(-(((v - 0.50 - 0.18 * np.sin(u * 9.4)) / 0.24) ** 2))
        r = 18.0 + 175.0 * (w2 ** 2.2) * band + 55.0 * np.exp(-(((u - 0.5) / 0.25) ** 2))
        g = 42.0 + 195.0 * w1 * band + 68.0 * (1.0 - np.abs(v - 0.5) * 1.6)
        b = 118.0 + 132.0 * np.clip(band + 0.35 * w1, 0.0, 1.0)
        # LED modular cabinet grid lines (subtle dark 1px seams every 32px like real sv_09 sky screen!)
        grid = ((xx.astype(np.int32) % 32 == 0) | (yy.astype(np.int32) % 32 == 0)).astype(np.float32)
        rgb = np.stack([r, g, b], axis=-1) * (1.0 - 0.22 * grid[:, :, None])
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
        dr = ImageDraw.Draw(im)
        rng = random.Random(901)
        for _ in range(260):
            sx, sy = rng.randint(20, W - 20), rng.randint(20, H - 20)
            sr = rng.randint(2, 6)
            dr.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 244, 196))
        f_big = _get_pil_font(86)
        f_sub = _get_pil_font(42)
        dr.text((520, 420), "THE PLACE · 世贸天阶", fill=(255, 248, 225), font=f_big)
        dr.text((645, 535), "全北京向上看  ·  DREAM SKY SCREEN", fill=(165, 238, 255), font=f_sub)
        im.save(p_sky)
    out["gfx_skyscreen_aurora"] = str(p_sky)

    # 2. Artisan Café Espresso & Pastry Menu Board (`gfx_cafe_menu`, 1024x1024)
    p_cafe = CUSTOM_TEX_DIR / "T_GM_gfx_cafe_menu_BC.png"
    if not p_cafe.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (28, 38, 34), (18, 24, 22)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((36, 36, 988, 988), outline=(198, 162, 102), width=6)
        dr.text((88, 72), "RESERVE COFFEE · 臻选现磨咖啡", fill=(242, 212, 152), font=_get_pil_font(46))
        dr.line([(88, 142), (936, 142)], fill=(140, 118, 78), width=3)
        items = [
            ("美式现磨咖啡  Americano", "¥ 28"),
            ("丝绒燕麦拿铁  Oat Velvet Latte", "¥ 36"),
            ("焦糖玛奇朵    Caramel Macchiato", "¥ 38"),
            ("桂花酒酿冷萃  Osmanthus Cold Brew", "¥ 42"),
            ("手冲瑰夏单品  Panama Geisha Pour", "¥ 68"),
            ("法式黄油可颂  Butter Croissant", "¥ 22"),
            ("提拉米苏切块  Classic Tiramisu", "¥ 39"),
        ]
        f_row = _get_pil_font(34)
        for idx, (nm, pr) in enumerate(items):
            yy = 185 + idx * 74
            dr.text((92, yy), nm, fill=(244, 240, 232), font=f_row)
            dr.text((810, yy), pr, fill=(242, 198, 116), font=f_row)
        # Illustrated golden latte cup & croissant circles at bottom
        dr.rounded_rectangle((88, 725, 480, 940), radius=22, fill=(52, 38, 28), outline=(196, 154, 94), width=3)
        dr.ellipse((135, 760, 275, 900), fill=(214, 174, 126), outline=(250, 244, 235), width=10)
        dr.ellipse((165, 790, 245, 870), fill=(138, 86, 46))
        dr.text((295, 795), "今日臻选豆\n云南保山日晒", fill=(245, 226, 188), font=_get_pil_font(28))
        dr.rounded_rectangle((525, 725, 936, 940), radius=22, fill=(24, 68, 48), outline=(142, 198, 162), width=3)
        dr.text((565, 785), "SEASONAL SPECIAL\n金秋桂花厚乳拿铁", fill=(238, 250, 242), font=_get_pil_font(32))
        im.save(p_cafe)
    out["gfx_cafe_menu"] = str(p_cafe)

    # 3. Luxury Swiss Watch & Haute Couture Editorial Lightbox Posters (`gfx_luxury_watch` & `gfx_luxury_fashion`)
    p_watch = CUSTOM_TEX_DIR / "T_GM_gfx_luxury_watch_BC.png"
    if not p_watch.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (16, 22, 34), (38, 48, 66)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((28, 28, 996, 996), outline=(212, 180, 116), width=4)
        dr.text((240, 78), "ATELIER GENÈVE", fill=(236, 208, 148), font=_get_pil_font(56))
        dr.text((310, 152), "AUTOMATIC CHRONOGRAPH", fill=(186, 198, 214), font=_get_pil_font(28))
        # Detailed metallic watch dial illustration
        cx, cy, r = 512, 525, 235
        dr.rectangle((cx - 72, cy - 330, cx + 72, cy + 330), fill=(154, 162, 174))
        dr.ellipse((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), fill=(216, 184, 122))
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(14, 24, 44), outline=(245, 224, 176), width=8)
        for hr in range(12):
            ang = math.radians(hr * 30.0)
            x0, y0 = cx + math.cos(ang) * (r - 36), cy + math.sin(ang) * (r - 36)
            x1, y1 = cx + math.cos(ang) * (r - 12), cy + math.sin(ang) * (r - 12)
            dr.line([(x0, y0), (x1, y1)], fill=(238, 212, 155), width=6)
        dr.line([(cx, cy), (cx - 95, cy - 115)], fill=(248, 232, 192), width=9)
        dr.line([(cx, cy), (cx + 145, cy - 75)], fill=(248, 232, 192), width=6)
        dr.text((255, 885), "北京国贸商城 · 银泰 in01 旗舰店", fill=(226, 216, 196), font=_get_pil_font(34))
        im.save(p_watch)
    out["gfx_luxury_watch"] = str(p_watch)

    p_fash = CUSTOM_TEX_DIR / "T_GM_gfx_luxury_fashion_BC.png"
    if not p_fash.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (238, 226, 214), (196, 172, 152)), mode="RGB")
        dr = ImageDraw.Draw(im)
        # Editorial geometric art-deco fashion silhouette & warm terracotta/crimson accents
        dr.polygon([(140, 960), (380, 250), (644, 250), (884, 960)], fill=(158, 38, 42))
        dr.ellipse((430, 110, 594, 274), fill=(54, 38, 34))
        dr.polygon([(380, 250), (512, 460), (644, 250)], fill=(245, 236, 226))
        dr.rectangle((48, 48, 976, 976), outline=(48, 38, 34), width=5)
        dr.text((195, 76), "MAISON  in01  BEIJING", fill=(36, 28, 26), font=_get_pil_font(54))
        dr.text((240, 865), "AUTUMN / WINTER COLLECTION", fill=(252, 244, 236), font=_get_pil_font(36))
        im.save(p_fash)
    out["gfx_luxury_fashion"] = str(p_fash)

    # 4. Corporate & Retail Bank Wealth LED Wall (`gfx_bank_wealth`)
    p_bank = CUSTOM_TEX_DIR / "T_GM_gfx_bank_wealth_BC.png"
    if not p_bank.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (14, 52, 112), (8, 28, 68)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((42, 42, 982, 982), outline=(112, 182, 255), width=4)
        dr.text((88, 86), "全球财富管理 · PRIVATE BANKING", fill=(255, 255, 255), font=_get_pil_font(48))
        dr.text((88, 162), "跨境金融 · 家族信托 · 绿色人民币债券 · 实时外汇牌价", fill=(158, 212, 255), font=_get_pil_font(28))
        # Ascending golden financial curve + rate table
        pts_chart = [(100, 560), (240, 510), (380, 535), (520, 420), (680, 365), (880, 255)]
        dr.line(pts_chart, fill=(255, 212, 96), width=10)
        for px, py in pts_chart:
            dr.ellipse((px - 11, py - 11, px + 11, py + 11), fill=(255, 242, 175))
        rates = [("USD / CNY", "7.1842", "7.1986"), ("EUR / CNY", "7.8120", "7.8345"), ("HKD / CNY", "0.9215", "0.9248")]
        for ri, (cur, buy, sell) in enumerate(rates):
            ry = 650 + ri * 86
            dr.rounded_rectangle((88, ry, 936, ry + 68), radius=12, fill=(18, 68, 138))
            dr.text((120, ry + 14), cur, fill=(255, 255, 255), font=_get_pil_font(34))
            dr.text((480, ry + 14), f"买入 {buy}", fill=(124, 242, 178), font=_get_pil_font(32))
            dr.text((725, ry + 14), f"卖出 {sell}", fill=(255, 214, 122), font=_get_pil_font(32))
        im.save(p_bank)
    out["gfx_bank_wealth"] = str(p_bank)

    # 5. 24H Convenience Store Illuminated Beverage & Bento Fridge Wall (`gfx_convenience_fridge`)
    p_conv = CUSTOM_TEX_DIR / "T_GM_gfx_convenience_fridge_BC.png"
    if not p_conv.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (242, 248, 252), (215, 228, 238)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, 1024, 135), fill=(244, 108, 30))
        dr.text((76, 36), "便利蜂 24H · 鲜食热饮 · 冰镇冷萃", fill=(255, 255, 255), font=_get_pil_font(48))
        rng = random.Random(2407)
        bottle_cols = [(220, 38, 38), (32, 152, 72), (245, 168, 24), (28, 118, 216), (138, 68, 178), (242, 92, 124)]
        for shelf_i in range(5):
            sy = 240 + shelf_i * 155
            dr.rectangle((36, sy + 96, 988, sy + 114), fill=(96, 106, 118))
            for bx in range(62, 940, 56):
                col = rng.choice(bottle_cols)
                bh = rng.randint(68, 92)
                dr.rounded_rectangle((bx, sy + 95 - bh, bx + 40, sy + 95), radius=8, fill=col)
                dr.rectangle((bx + 4, sy + 95 - bh + 22, bx + 36, sy + 95 - bh + 44), fill=(250, 250, 248))
        for door_x in (341, 682):
            dr.line([(door_x, 135), (door_x, 1024)], fill=(138, 148, 158), width=10)
        im.save(p_conv)
    out["gfx_convenience_fridge"] = str(p_conv)

    # 6. Wanda Plaza Corner Blue-Sky Botanical LED Display (`gfx_wanda_billboard_sky`, 1:1 from `sv_11`!)
    p_wanda = CUSTOM_TEX_DIR / "T_GM_gfx_wanda_billboard_sky_BC.png"
    if not p_wanda.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (24, 118, 226), (156, 220, 255)), mode="RGB")
        dr = ImageDraw.Draw(im)
        # Fluffy white clouds + lush green meadow + sunflower/sprout & CBD shopping festival text (`sv_11`!)
        for cx, cy, cr in ((220, 240, 95), (310, 220, 115), (410, 250, 85), (760, 190, 105), (850, 210, 85)):
            dr.ellipse((cx - cr, cy - cr * 0.65, cx + cr, cy + cr * 0.65), fill=(250, 253, 255))
        dr.polygon([(0, 740), (360, 680), (720, 725), (1024, 675), (1024, 1024), (0, 1024)], fill=(76, 174, 58))
        dr.line([(540, 760), (540, 520)], fill=(54, 138, 42), width=16)
        dr.ellipse((475, 445, 605, 575), fill=(252, 192, 28), outline=(255, 242, 148), width=12)
        dr.text((92, 345), "北京 CBD 万达广场", fill=(255, 255, 255), font=_get_pil_font(76))
        dr.text((112, 855), "EAT WELL · LIVE WELL · 城市生活新中心", fill=(255, 252, 228), font=_get_pil_font(38))
        im.save(p_wanda)
    out["gfx_wanda_billboard_sky"] = str(p_wanda)

    # 7. Beijing Subway Line 1 / Line 6 / Line 10 Illuminated Schematic Map (`gfx_subway_map`)
    p_sub = CUSTOM_TEX_DIR / "T_GM_gfx_subway_map_BC.png"
    if not p_sub.exists():
        im = Image.new("RGB", (1024, 1024), (246, 248, 250))
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, 1024, 140), fill=(16, 57, 115))
        dr.text((64, 40), "北京轨道交通线网图 · 国贸 / 呼家楼换乘站", fill=(255, 255, 255), font=_get_pil_font(42))
        # Line 1 Crimson E-W, Line 10 Sky-Blue Loop N-S, Line 6 Ochre-Gold E-W
        dr.line([(60, 620), (964, 620)], fill=(194, 42, 48), width=22)     # 1号线
        dr.line([(520, 180), (520, 940)], fill=(0, 146, 188), width=22)    # 10号线
        dr.line([(60, 340), (964, 340)], fill=(184, 134, 24), width=20)    # 6号线
        for sx, sy, lbl in ((520, 620, "国贸站 Guomao"), (520, 340, "呼家楼 Hujialou"), (260, 620, "永安里"), (800, 620, "大望路"), (520, 480, "金台夕照"), (520, 800, "双井")):
            dr.ellipse((sx - 22, sy - 22, sx + 22, sy + 22), fill=(255, 255, 255), outline=(24, 32, 44), width=7)
            dr.text((sx + 30, sy - 46), lbl, fill=(22, 32, 48), font=_get_pil_font(30))
        im.save(p_sub)
    out["gfx_subway_map"] = str(p_sub)

    # 8. Taikoo Li Sanlitun Neon Fashion & Youth Trend Corner LED Display (`gfx_taikooli_led`, 1:1 from `sv_17`!)
    p_tkl = CUSTOM_TEX_DIR / "T_GM_gfx_taikooli_led_BC.png"
    if not p_tkl.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (92, 58, 212), (228, 74, 152)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.ellipse((140, 180, 884, 924), fill=(42, 186, 235), outline=(255, 246, 210), width=10)
        dr.polygon([(260, 780), (512, 260), (764, 780)], fill=(252, 212, 58))
        dr.rectangle((36, 36, 988, 988), outline=(255, 255, 255), width=6)
        dr.text((145, 86), "三里屯太古里", fill=(255, 255, 255), font=_get_pil_font(86))
        dr.text((155, 196), "TAIKOO LI SANLITUN", fill=(228, 246, 255), font=_get_pil_font(44))
        dr.text((210, 865), "LET'S PLAY FASHION · 潮玩北京", fill=(255, 252, 235), font=_get_pil_font(40))
        im.save(p_tkl)
    out["gfx_taikooli_led"] = str(p_tkl)

    # 9. Beijing SKP Rose-Bronze Haute Horlogerie & Couture Vitrine (`gfx_skp_luxury`, 1:1 from `sv_21`!)
    p_skp = CUSTOM_TEX_DIR / "T_GM_gfx_skp_luxury_BC.png"
    if not p_skp.exists():
        im = Image.fromarray(_vertical_gradient(1024, 1024, (44, 28, 30), (18, 12, 14)), mode="RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((36, 36, 988, 988), outline=(218, 168, 146), width=5)
        dr.ellipse((322, 210, 702, 590), outline=(228, 180, 158), width=12)
        dr.text((395, 345), "SKP", fill=(238, 192, 170), font=_get_pil_font(118))
        dr.text((215, 650), "BEIJING SKP · 北京SKP", fill=(246, 224, 212), font=_get_pil_font(48))
        dr.text((230, 735), "RENDEZ-VOUS · HAUTE COUTURE", fill=(196, 156, 140), font=_get_pil_font(32))
        im.save(p_skp)
    out["gfx_skp_luxury"] = str(p_skp)

    # 10. National Aquatics Center "Water Cube" Seamless Voronoi ETFE Pneumatic Bubble Facade (`gfx_water_cube_etfe`)
    p_wc = CUSTOM_TEX_DIR / "T_GM_gfx_water_cube_etfe_BC.png"
    if not p_wc.exists():
        S = 1024
        rng_wc = random.Random(200808)
        pts = [(rng_wc.uniform(0.0, 1.0), rng_wc.uniform(0.0, 1.0)) for _ in range(54)]
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / float(S)
        d1 = np.full((S, S), 99.0, dtype=np.float32)
        d2 = np.full((S, S), 99.0, dtype=np.float32)
        for px, py in pts:
            # Periodic toroidal distance so the 24m x 24m Voronoi ETFE pattern tiles seamlessly!
            dx = np.abs(xx - px)
            dx = np.minimum(dx, 1.0 - dx)
            dy = np.abs(yy - py)
            dy = np.minimum(dy, 1.0 - dy)
            dist = np.sqrt(dx * dx + dy * dy)
            swap1 = dist < d1
            d2 = np.where(swap1, d1, np.minimum(d2, dist))
            d1 = np.where(swap1, dist, d1)
        edge = np.clip((d2 - d1) / 0.095, 0.0, 1.0)
        pillow = np.power(edge, 0.45)
        seam = (edge < 0.085).astype(np.float32)
        r = np.clip(28.0 + 78.0 * pillow - 18.0 * seam, 14, 255)
        g = np.clip(126.0 + 102.0 * pillow - 64.0 * seam, 45, 255)
        b = np.clip(214.0 + 40.0 * pillow - 95.0 * seam, 75, 255)
        Image.fromarray(np.stack([r, g, b], axis=-1).astype(np.uint8), mode="RGB").save(p_wc)
    out["gfx_water_cube_etfe"] = str(p_wc)

    # 11. Tiananmen Rostrum Red-Wall White Placards (`gfx_tiananmen_placard_L` & `gfx_tiananmen_placard_R`, 1:1 from `sv_25`)
    for key_pl, txt_pl in (
        ("gfx_tiananmen_placard_L", "中华人民共和国万岁"),
        ("gfx_tiananmen_placard_R", "世界人民大团结万岁"),
    ):
        p_pl = CUSTOM_TEX_DIR / f"T_GM_{key_pl}_BC.png"
        if not p_pl.exists():
            im = Image.new("RGB", (1536, 256), (168, 28, 30))
            dr = ImageDraw.Draw(im)
            dr.rectangle((8, 8, 1528, 248), outline=(232, 194, 108), width=6)
            dr.text((92, 54), txt_pl, fill=(252, 250, 244), font=_get_pil_font(128))
            im.save(p_pl)
        out[key_pl] = str(p_pl)

    # 12. Seamless Cylindrical Barrel-Tile Roof PBR Packs (`黄琉璃瓦` / `蓝琉璃瓦` / `老北京胡同青灰瓦`)
    roof_specs = [
        ("gfx_roof_imperial_yellow", (216, 152, 28), (168, 108, 14), 46),  # Glossy golden glazed tile
        ("gfx_roof_imperial_blue", (28, 72, 158), (16, 44, 108), 48),      # Glossy Temple of Heaven cobalt tile
        ("gfx_roof_hutong_grey", (88, 92, 96), (58, 61, 65), 176),         # Matte Old Beijing Siheyuan grey clay tile
    ]
    for rkey, hi_rgb, lo_rgb, rough_u8 in roof_specs:
        p_rbc = CUSTOM_TEX_DIR / f"T_GM_{rkey}_BC.png"
        p_rn = CUSTOM_TEX_DIR / f"T_GM_{rkey}_N.png"
        p_rorm = CUSTOM_TEX_DIR / f"T_GM_{rkey}_ORM.png"
        if not (p_rbc.exists() and p_rn.exists() and p_rorm.exists()):
            S = 512
            yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / float(S)
            # 8 longitudinal barrel-tile ribs + 10 horizontal overlapping tile joints per 1.8m tile
            phase = xx * 8.0 * (2.0 * math.pi)
            rib = 0.5 + 0.5 * np.cos(phase)
            joint = ((yy * 10.0) % 1.0 < 0.08).astype(np.float32)
            shade = np.clip(rib * (1.0 - 0.28 * joint), 0.0, 1.0)[:, :, None]
            c_hi = np.array(hi_rgb, dtype=np.float32)[None, None, :]
            c_lo = np.array(lo_rgb, dtype=np.float32)[None, None, :]
            bc_arr = np.clip(c_lo + (c_hi - c_lo) * shade, 0, 255).astype(np.uint8)
            Image.fromarray(bc_arr, mode="RGB").save(p_rbc)

            nx = -0.52 * np.sin(phase)
            ny = -0.35 * joint
            nz = np.sqrt(np.maximum(0.1, 1.0 - nx * nx - ny * ny))
            n_arr = np.stack([(nx * 0.5 + 0.5) * 255.0, (ny * 0.5 + 0.5) * 255.0, (nz * 0.5 + 0.5) * 255.0], axis=-1).astype(np.uint8)
            Image.fromarray(n_arr, mode="RGB").save(p_rn)

            ao = np.clip(175.0 + 80.0 * rib * (1.0 - 0.35 * joint), 80, 255).astype(np.uint8)
            ro = np.clip(rough_u8 + 34.0 * joint, 25, 245).astype(np.uint8)
            met = np.full((S, S), 18, dtype=np.uint8)
            Image.fromarray(np.stack([ao, ro, met], axis=-1), mode="RGB").save(p_rorm)
        out[f"{rkey}_bc"] = str(p_rbc)
        out[f"{rkey}_n"] = str(p_rn)
        out[f"{rkey}_orm"] = str(p_rorm)

    # 13. 4 Seamless Architectural Window-Grid PBR Facades for 46,000+ Tiled Beijing Buildings (`12.2m x 12.2m`)
    facade_specs = [
        # (key, wall_rgb, glass_hi_rgb, glass_lo_rgb, cols, rows, win_w_frac, win_h_frac, wall_rough, glass_rough, glass_metal)
        ("gfx_facade_office_glass", (158, 166, 174), (74, 106, 134), (36, 56, 76), 4, 3, 0.84, 0.76, 115, 24, 135),
        ("gfx_facade_office_stone", (196, 188, 174), (58, 76, 92), (32, 44, 56), 4, 3, 0.62, 0.64, 168, 28, 108),
        ("gfx_facade_res_warm", (202, 191, 175), (62, 78, 92), (34, 45, 56), 4, 4, 0.56, 0.54, 192, 34, 82),
        ("gfx_facade_res_brick", (164, 112, 92), (58, 72, 86), (30, 40, 50), 4, 4, 0.54, 0.52, 204, 36, 78),
    ]
    for fkey, w_rgb, g_hi, g_lo, ncols, nrows, wf, hf, w_ro, g_ro, g_met in facade_specs:
        p_fbc = CUSTOM_TEX_DIR / f"T_GM_{fkey}_BC.png"
        p_fn = CUSTOM_TEX_DIR / f"T_GM_{fkey}_N.png"
        p_form = CUSTOM_TEX_DIR / f"T_GM_{fkey}_ORM.png"
        if not (p_fbc.exists() and p_fn.exists() and p_form.exists()):
            S = 512
            bc = np.broadcast_to(np.array(w_rgb, dtype=np.uint8)[None, None, :], (S, S, 3)).copy()
            ao = np.full((S, S), 242, dtype=np.uint8)
            ro = np.full((S, S), w_ro, dtype=np.uint8)
            met = np.full((S, S), 14, dtype=np.uint8)
            hmap = np.full((S, S), 0.75, dtype=np.float32)

            rng_f = random.Random(fkey)
            cw, ch = S // ncols, S // nrows
            for ri in range(nrows):
                y_sp = ri * ch
                bc[y_sp : y_sp + 4, :] = np.clip(np.array(w_rgb) * 0.78, 0, 255).astype(np.uint8)
                hmap[y_sp : y_sp + 5, :] = 1.0
                for ci in range(ncols):
                    x0 = ci * cw + int(cw * (1.0 - wf) * 0.5)
                    x1 = (ci + 1) * cw - int(cw * (1.0 - wf) * 0.5)
                    y0 = ri * ch + int(ch * (1.0 - hf) * 0.52)
                    y1 = (ri + 1) * ch - int(ch * (1.0 - hf) * 0.48)
                    # Outer window frame sill
                    bc[max(0, y0 - 4) : min(S, y1 + 4), max(0, x0 - 4) : min(S, x1 + 4)] = (82, 86, 90)
                    ao[max(0, y0 - 4) : min(S, y1 + 4), max(0, x0 - 4) : min(S, x1 + 4)] = 195
                    hmap[max(0, y0 - 4) : min(S, y1 + 4), max(0, x0 - 4) : min(S, x1 + 4)] = 0.55
                    # Recessed reflective glass pane with subtle per-room curtain/blind variation
                    v_var = rng_f.uniform(0.84, 1.22)
                    t_grad = np.linspace(0.0, 1.0, max(1, y1 - y0), dtype=np.float32)[:, None, None]
                    pane = (np.array(g_hi, dtype=np.float32)[None, None, :] * (1.0 - t_grad) + np.array(g_lo, dtype=np.float32)[None, None, :] * t_grad) * v_var
                    if rng_f.random() < 0.22:
                        # Subtle warm interior daylight curtain/glow behind glass
                        pane = pane * 0.65 + np.array([188.0, 168.0, 132.0])[None, None, :] * 0.35
                    bc[y0:y1, x0:x1] = np.clip(pane, 0, 255).astype(np.uint8)
                    ao[y0:y1, x0:x1] = 225
                    ro[y0:y1, x0:x1] = g_ro
                    met[y0:y1, x0:x1] = g_met
                    hmap[y0:y1, x0:x1] = 0.15
                    # Center vertical window mullion bar
                    xm = (x0 + x1) // 2
                    bc[y0:y1, xm - 1 : xm + 2] = (118, 122, 126)
                    ro[y0:y1, xm - 1 : xm + 2] = 95
                    hmap[y0:y1, xm - 1 : xm + 2] = 0.50

            gx = np.roll(hmap, -1, axis=1) - np.roll(hmap, 1, axis=1)
            gy = np.roll(hmap, -1, axis=0) - np.roll(hmap, 1, axis=0)
            nx = -gx * 1.4
            ny = -gy * 1.4
            nz = np.sqrt(np.maximum(0.1, 1.0 - np.clip(nx * nx + ny * ny, 0.0, 0.9)))
            n_arr = np.stack([(nx * 0.5 + 0.5) * 255.0, (ny * 0.5 + 0.5) * 255.0, (nz * 0.5 + 0.5) * 255.0], axis=-1).astype(np.uint8)

            Image.fromarray(bc, mode="RGB").save(p_fbc)
            Image.fromarray(n_arr, mode="RGB").save(p_fn)
            Image.fromarray(np.stack([ao, ro, met], axis=-1), mode="RGB").save(p_form)
        out[f"{fkey}_bc"] = str(p_fbc)
        out[f"{fkey}_n"] = str(p_fn)
        out[f"{fkey}_orm"] = str(p_form)

    # 14. v6.0 5th-Ring Bespoke Signage & Big Air "Flying Apsaras" Iridescent Ribbon Cladding (`sv_32`, `sv_34`, `bj_92237740`)
    p_rj = CUSTOM_TEX_DIR / "T_GM_gfx_sign_rongjing_station_BC.png"
    if not p_rj.exists():
        im = Image.new("RGB", (1024, 256), (22, 26, 34))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([12, 12, 1012, 244], radius=18, fill=(28, 34, 46), outline=(186, 62, 48), width=6)
        dr.rounded_rectangle([38, 46, 198, 210], radius=24, fill=(198, 28, 92), outline=(245, 245, 250), width=4)
        dr.text((64, 62), "亦庄线", font=_get_pil_font(38), fill=(255, 255, 255))
        dr.text((70, 118), "YZ LINE", font=_get_pil_font(28), fill=(255, 232, 242))
        dr.text((238, 38), "荣京东街站", font=_get_pil_font(104), fill=(76, 168, 255))
        dr.text((244, 164), "Rongjingdongjie Station", font=_get_pil_font(42), fill=(220, 234, 252))
        im.save(p_rj)
    out["gfx_sign_rongjing_station_bc"] = str(p_rj)

    p_hd = CUSTOM_TEX_DIR / "T_GM_gfx_sign_hongda_rd_BC.png"
    if not p_hd.exists():
        im = Image.new("RGB", (1024, 512), (16, 78, 156))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([14, 14, 1010, 498], radius=22, fill=(16, 78, 156), outline=(246, 248, 250), width=12)
        dr.text((190, 66), "宏 达 中 路", font=_get_pil_font(118), fill=(250, 252, 255))
        dr.line([(72, 242), (952, 242)], fill=(246, 248, 250), width=7)
        dr.text((198, 272), "HONGDA  ZHONGLU", font=_get_pil_font(64), fill=(245, 248, 252))
        dr.text((255, 378), "← 荣华中路      荣京东街 →", font=_get_pil_font(48), fill=(255, 224, 110))
        im.save(p_hd)
    out["gfx_sign_hongda_rd_bc"] = str(p_hd)

    p_798 = CUSTOM_TEX_DIR / "T_GM_gfx_sign_798_gallery_BC.png"
    if not p_798.exists():
        im = Image.new("RGB", (1024, 256), (34, 32, 32))
        dr = ImageDraw.Draw(im)
        dr.rectangle([8, 8, 1016, 248], fill=(38, 35, 34), outline=(188, 64, 44), width=8)
        dr.rectangle([28, 36, 248, 220], fill=(196, 46, 36))
        dr.text((48, 62), "798", font=_get_pil_font(96), fill=(252, 248, 242))
        dr.text((284, 44), "北京798当代艺术中心", font=_get_pil_font(64), fill=(246, 242, 234))
        dr.text((288, 142), "798 BAUHAUS ART FACTORY · DASHANZI", font=_get_pil_font(34), fill=(214, 168, 128))
        im.save(p_798)
    out["gfx_sign_798_gallery_bc"] = str(p_798)

    p_rib_bc = CUSTOM_TEX_DIR / "T_GM_gfx_bigair_ribbon_BC.png"
    p_rib_n = CUSTOM_TEX_DIR / "T_GM_gfx_bigair_ribbon_N.png"
    p_rib_orm = CUSTOM_TEX_DIR / "T_GM_gfx_bigair_ribbon_ORM.png"
    if not (p_rib_bc.exists() and p_rib_n.exists() and p_rib_orm.exists()):
        W_r, H_r = 1024, 256
        u = np.linspace(0.0, 1.0, W_r, dtype=np.float32)[None, :]
        v = np.linspace(0.0, 1.0, H_r, dtype=np.float32)[:, None]
        # Smooth Dunhuang Flying-Ribbon gradient (`sv_32`: jade emerald -> spring lime -> warm golden amber -> coral orange)
        c0 = np.array([76.0, 172.0, 134.0])[None, None, :]
        c1 = np.array([154.0, 204.0, 112.0])[None, None, :]
        c2 = np.array([238.0, 192.0, 74.0])[None, None, :]
        c3 = np.array([232.0, 112.0, 62.0])[None, None, :]
        wave = np.clip(u + 0.12 * np.sin(v * math.pi * 2.0), 0.0, 1.0)[..., None]
        col = np.where(
            wave < 0.42,
            c0 + (c1 - c0) * (wave / 0.42),
            np.where(wave < 0.76, c1 + (c2 - c1) * ((wave - 0.42) / 0.34), c2 + (c3 - c2) * ((wave - 0.76) / 0.24)),
        )
        seam = (np.abs(np.sin(u * math.pi * 32.0)) > 0.985) | (np.abs(np.sin(v * math.pi * 6.0)) > 0.982)
        col = col * np.where(seam[..., None], 0.80, 1.0)
        Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), mode="RGB").save(p_rib_bc)
        n_rib = np.zeros((H_r, W_r, 3), dtype=np.uint8)
        n_rib[:, :] = [128, 128, 255]
        n_rib[seam] = [110, 116, 246]
        Image.fromarray(n_rib, mode="RGB").save(p_rib_n)
        orm_rib = np.zeros((H_r, W_r, 3), dtype=np.uint8)
        orm_rib[:, :, 0] = np.where(seam, 185, 250)
        orm_rib[:, :, 1] = np.where(seam, 125, 62)
        orm_rib[:, :, 2] = 115
        Image.fromarray(orm_rib, mode="RGB").save(p_rib_orm)
    out["gfx_bigair_ribbon_bc"] = str(p_rib_bc)
    out["gfx_bigair_ribbon_n"] = str(p_rib_n)
    out["gfx_bigair_ribbon_orm"] = str(p_rib_orm)

    # 15. v7.0 6th-Ring Bespoke Signage & BCIA T3 Golden-Copper Dragon Triangular Skylight Roof (`refs/BJ_6TH_RING/`)
    p_t3 = CUSTOM_TEX_DIR / "T_GM_gfx_sign_bcia_t3_BC.png"
    if not p_t3.exists():
        im = Image.new("RGB", (1024, 256), (168, 30, 32))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([10, 10, 1014, 246], radius=16, fill=(176, 32, 34), outline=(238, 198, 118), width=8)
        dr.text((52, 34), "北京首都国际机场  3号航站楼", font=_get_pil_font(66), fill=(252, 248, 238))
        dr.text((56, 136), "BEIJING CAPITAL INTERNATIONAL AIRPORT · TERMINAL 3", font=_get_pil_font(32), fill=(248, 222, 168))
        im.save(p_t3)
    out["gfx_sign_bcia_t3_bc"] = str(p_t3)

    p_bmc = CUSTOM_TEX_DIR / "T_GM_gfx_sign_tongzhou_bmc_BC.png"
    if not p_bmc.exists():
        im = Image.new("RGB", (1024, 256), (26, 52, 86))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([10, 10, 1014, 246], radius=16, fill=(28, 56, 92), outline=(218, 184, 118), width=8)
        dr.text((48, 34), "北京城市副中心 · 大运河博物馆", font=_get_pil_font(64), fill=(250, 248, 242))
        dr.text((52, 138), "GRAND CANAL MUSEUM OF BEIJING · TONGZHOU", font=_get_pil_font(34), fill=(216, 228, 244))
        im.save(p_bmc)
    out["gfx_sign_tongzhou_bmc_bc"] = str(p_bmc)

    p_lg = CUSTOM_TEX_DIR / "T_GM_gfx_stele_lugou_xiaoyue_BC.png"
    if not p_lg.exists():
        im = Image.new("RGB", (512, 1024), (74, 72, 68))
        dr = ImageDraw.Draw(im)
        dr.rectangle([18, 18, 494, 1006], fill=(64, 62, 58), outline=(196, 190, 178), width=14)
        dr.rectangle([42, 42, 470, 982], outline=(156, 150, 138), width=4)
        for idx_ch, ch_s in enumerate(("盧", "溝", "曉", "月")):
            dr.text((166, 110 + idx_ch * 205), ch_s, font=_get_pil_font(168), fill=(236, 224, 192))
        im.save(p_lg)
    out["gfx_stele_lugou_xiaoyue_bc"] = str(p_lg)

    p_g4501 = CUSTOM_TEX_DIR / "T_GM_gfx_sign_g4501_ring6_BC.png"
    if not p_g4501.exists():
        im = Image.new("RGB", (1024, 512), (18, 108, 62))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([12, 12, 1012, 500], radius=22, fill=(18, 108, 62), outline=(246, 248, 246), width=12)
        dr.rounded_rectangle([42, 44, 312, 178], radius=16, fill=(204, 34, 32), outline=(250, 250, 250), width=5)
        dr.text((66, 52), "国家高速", font=_get_pil_font(36), fill=(252, 252, 252))
        dr.rounded_rectangle([46, 102, 308, 174], radius=10, fill=(18, 108, 62))
        dr.text((74, 104), "G4501", font=_get_pil_font(58), fill=(252, 252, 252))
        dr.text((348, 56), "北 京 六 环 路", font=_get_pil_font(94), fill=(252, 252, 252))
        dr.line([(56, 232), (968, 232)], fill=(246, 248, 246), width=6)
        dr.text((92, 266), "← 首都机场 · 未来科学城      城市副中心 · 大兴 →", font=_get_pil_font(38), fill=(252, 242, 168))
        dr.text((196, 368), "BEIJING 6TH RING EXPRESSWAY", font=_get_pil_font(44), fill=(238, 246, 240))
        im.save(p_g4501)
    out["gfx_sign_g4501_ring6_bc"] = str(p_g4501)

    p_t3r_bc = CUSTOM_TEX_DIR / "T_GM_gfx_t3_dragon_roof_v2_BC.png"
    p_t3r_n = CUSTOM_TEX_DIR / "T_GM_gfx_t3_dragon_roof_v2_N.png"
    p_t3r_orm = CUSTOM_TEX_DIR / "T_GM_gfx_t3_dragon_roof_v2_ORM.png"
    if not (p_t3r_bc.exists() and p_t3r_n.exists() and p_t3r_orm.exists()):
        S_t = 512
        uu = np.linspace(0.0, 1.0, S_t, dtype=np.float32)[None, :]
        vv = np.linspace(0.0, 1.0, S_t, dtype=np.float32)[:, None]
        # Norman Foster T3 Rich Burnished Golden-Copper Dragon Scale + Triangular North-South Daylight Skylights!
        gu = (uu * 8.0) % 1.0
        gv = (vv * 8.0) % 1.0
        skylight = (gv > 0.56) & (np.abs(gu - 0.5) < (gv - 0.56) * 0.68)
        seam_t = (gu < 0.05) | (gv < 0.05) | (np.abs((gu - 0.5) - (gv - 0.5) * 0.7) < 0.025)
        gold_base = np.array([216.0, 126.0, 40.0])[None, None, :] * (0.88 + 0.18 * np.sin(uu * math.pi * 16.0)[..., None])
        glass_sky = np.array([128.0, 174.0, 206.0])[None, None, :]
        col_t = np.where(skylight[..., None], glass_sky, gold_base)
        col_t = np.where(seam_t[..., None] & (~skylight[..., None]), col_t * 0.68, col_t)
        Image.fromarray(np.clip(col_t, 0, 255).astype(np.uint8), mode="RGB").save(p_t3r_bc)
        n_t = np.zeros((S_t, S_t, 3), dtype=np.uint8)
        n_t[:, :] = [128, 128, 255]
        n_t[seam_t] = [104, 110, 240]
        n_t[skylight] = [128, 145, 252]
        Image.fromarray(n_t, mode="RGB").save(p_t3r_n)
        orm_t = np.zeros((S_t, S_t, 3), dtype=np.uint8)
        orm_t[:, :, 0] = np.where(seam_t, 168, 248)
        orm_t[:, :, 1] = np.where(skylight, 36, 126)
        orm_t[:, :, 2] = np.where(skylight, 65, 168)
        Image.fromarray(orm_t, mode="RGB").save(p_t3r_orm)
    out["gfx_t3_dragon_roof_bc"] = str(p_t3r_bc)
    out["gfx_t3_dragon_roof_n"] = str(p_t3r_n)
    out["gfx_t3_dragon_roof_orm"] = str(p_t3r_orm)

    return out
