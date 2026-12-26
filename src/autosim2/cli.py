"""AutoSim2 CLI entry point (`autosim citygen ...` or `python -m autosim2 citygen ...`)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from autosim2.citygen.builder import OUTPUTS_DIR, REPO_ROOT, build_city_ir, resolve_tile_configs
from autosim2.citygen.texture_gen import load_cjk_font
from autosim2.citygen.ue_runner import run_ue_assemble_and_render


def _parse_views(views_str: str) -> list[str]:
    views = [v.strip() for v in views_str.split(",") if v.strip()]
    if not views:
        raise ValueError("At least one view must be specified (e.g. 'A' or 'A,B,C')")
    return views


def _beijing_entry(cfg_path: Path, mode: str, *extra: str) -> bool:
    """Keep old commands on the same locked, manual-layer-safe map as the new launcher."""
    if cfg_path.resolve() != REPO_ROOT / "configs/cities/beijing_yizhuang_ronghua.yaml":
        return False
    subprocess.run([sys.executable, str(REPO_ROOT / "tools/beijing.py"), mode, *extra],
                   cwd=REPO_ROOT, check=True)
    return True


def _cmd_build(args: argparse.Namespace) -> int:
    configs = resolve_tile_configs(args.tile)
    for cfg_path in configs:
        if _beijing_entry(cfg_path, "build"):
            continue
        scene, scene_path, manifest_path = build_city_ir(cfg_path)
        print(
            f"[build] {scene.city_id}/{scene.tile_id} -> {scene_path} "
            f"(actors={len(scene.all_actors())}, meshes={len(scene.custom_meshes)}, "
            f"textures={len(scene.textures)}, cameras={[c.id for c in scene.cameras]})"
        )
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    configs = resolve_tile_configs(args.tile)
    views = _parse_views(args.views)
    for cfg_path in configs:
        if _beijing_entry(cfg_path, "gray" if args.look == "gray" else "day",
                          "--views", ",".join(views), "--ss", str(args.supersample)):
            continue
        scene, scene_path, _ = build_city_ir(cfg_path)
        print(
            f"[build] {scene.city_id}/{scene.tile_id}: "
            f"actors={len(scene.all_actors())}, meshes={len(scene.custom_meshes)}, textures={len(scene.textures)}"
        )
        report = run_ue_assemble_and_render(
            scene_json_path=scene_path,
            look=args.look,
            views=views,
            supersample=args.supersample,
        )
        dups = report.get("duplicate_actor_labels", [])
        print(
            f"[render] {scene.level_name} ({args.look}) in {report['elapsed_s']}s | "
            f"reloaded={report['reloaded_ok']} | actors={report['spawned_scene_actors']} | dups={len(dups)}"
        )
        for vid, info in report.get("final_outputs", {}).items():
            st = info["stats"]
            print(
                f"  view {vid}: {info['path']} "
                f"({int(st['width'])}x{int(st['height'])}, luma={st['mean_luma']:.1f}, std={st['std_luma']:.1f})"
            )
        if dups:
            print(f"  WARNING duplicate actor labels: {dups}", file=sys.stderr)
            return 1
    return 0


def _cmd_review(args: argparse.Namespace) -> int:
    """Create side-by-side gray vs final review.jpg contact sheets for tiles."""
    configs = resolve_tile_configs(args.tile)
    views = _parse_views(args.views)
    for cfg_path in configs:
        if cfg_path.resolve() == REPO_ROOT / "configs/cities/beijing_yizhuang_ronghua.yaml":
            print("[review] Beijing A1:", OUTPUTS_DIR / "a1/index.html")
            continue
        scene, _, _ = build_city_ir(cfg_path)
        base = OUTPUTS_DIR / "renders" / scene.city_id / scene.tile_id
        rows: list[tuple[str, Image.Image, Image.Image]] = []
        cell_w, cell_h = 960, 540
        for vid in views:
            g_path = base / "gray" / f"{vid}.png"
            f_path = base / "final" / f"{vid}.png"
            if g_path.exists() and f_path.exists():
                g_img = Image.open(g_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
                f_img = Image.open(f_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
                rows.append((vid, g_img, f_img))
        if not rows:
            print(f"[review] Skipping {scene.city_id}/{scene.tile_id}: missing gray/final pairs")
            continue
        header_h = 44
        pad = 12
        sheet_w = cell_w * 2 + pad * 3
        sheet_h = header_h + len(rows) * (cell_h + pad) + pad
        sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
        draw = ImageDraw.Draw(sheet)
        font = load_cjk_font(22, style="sans_bold")
        draw.text((pad, 10), f"{scene.city_id}/{scene.tile_id} — Gray vs Final Daylight", fill=(240, 242, 245), font=font)
        for idx, (vid, g_img, f_img) in enumerate(rows):
            y = header_h + idx * (cell_h + pad)
            sheet.paste(g_img, (pad, y))
            sheet.paste(f_img, (pad * 2 + cell_w, y))
            draw.rectangle([pad + 8, y + 8, pad + 130, y + 38], fill=(15, 18, 22))
            draw.text((pad + 16, y + 11), f"Gray · {vid}", fill=(240, 240, 240), font=font)
            draw.rectangle([pad * 2 + cell_w + 8, y + 8, pad * 2 + cell_w + 138, y + 38], fill=(15, 18, 22))
            draw.text((pad * 2 + cell_w + 16, y + 11), f"Final · {vid}", fill=(240, 240, 240), font=font)
        out_jpg = base / "review.jpg"
        sheet.save(out_jpg, format="JPEG", quality=92)
        print(f"[review] Wrote {out_jpg}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autosim", description="AutoSim2 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    cg = sub.add_parser("citygen", help="Procedural static urban district generator and UE 5.9 renderer")
    cg_sub = cg.add_subparsers(dest="citygen_cmd", required=True)

    p_build = cg_sub.add_parser("build", help="Generate CityIR scene.json, manifest.json, and meshes (no UE)")
    p_build.add_argument("--tile", required=True, help="Tile id, city/tile_id, YAML path, or 'all'")
    p_build.set_defaults(func=_cmd_build)

    p_render = cg_sub.add_parser("render", help="Build CityIR and assemble/save/reopen/render in UE 5.9")
    p_render.add_argument("--tile", required=True, help="Tile id, city/tile_id, YAML path, or 'all'")
    p_render.add_argument("--look", choices=["gray", "final", "rebuild"], default="gray")
    p_render.add_argument("--views", default="A", help="Comma-separated camera IDs (e.g. A or A,B,C)")
    p_render.add_argument("--supersample", type=int, default=2, choices=[1, 2], help="Render supersampling factor")
    p_render.set_defaults(func=_cmd_render)

    p_review = cg_sub.add_parser("review", help="Generate side-by-side gray/final review.jpg")
    p_review.add_argument("--tile", required=True, help="Tile id, city/tile_id, YAML path, or 'all'")
    p_review.add_argument("--views", default="A,B,C")
    p_review.set_defaults(func=_cmd_review)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
