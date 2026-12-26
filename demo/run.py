"""Build the isolated UE5.9 Pingjiang sample, or rephotograph its saved map."""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
from autosim2.citygen import builder, ue_runner  # noqa: E402

OUT = ROOT / "outputs/demo"
UE = ROOT / "ue/PingjiangDemo"
PROJECT = UE / "PingjiangDemo.uproject"
MAP = "/Game/CityGen/Maps/PingjiangDemo"
IR = OUT / "city_ir/suzhou/gusu_pingjiang_01/scene.json"


def setup():
    original = ROOT / "ue/AutoSim2City"
    (UE / "Content").mkdir(parents=True, exist_ok=True)
    (UE / "Config").mkdir(exist_ok=True)
    if not PROJECT.exists():
        shutil.copyfile(original / "AutoSim2City.uproject", PROJECT)
    project = json.loads(PROJECT.read_text(encoding="utf-8"))
    # This standalone map does not use the optional port-8000 editor server.
    if not any(p["Name"] == "ModelContextProtocol" for p in project["Plugins"]):
        project["Plugins"].append(dict(Name="ModelContextProtocol", Enabled=False))
        PROJECT.write_text(json.dumps(project, indent=2), encoding="utf-8")
    startup = UE / "Content/Python/init_unreal.py"
    startup.parent.mkdir(exist_ok=True)
    if not startup.exists():
        shutil.copyfile(HERE / "viewport.py", startup)
    ini = UE / "Config/DefaultEngine.ini"
    if not ini.exists():
        data = (
            (original / "Config/DefaultEngine.ini")
            .read_text(encoding="utf-8")
            .split("[/Script/AndroidFileServer")[0]
        )
        data = data.replace(
            "DefaultGraphicsRHI=DefaultGraphicsRHI_DX12",
            "DefaultGraphicsRHI=DefaultGraphicsRHI_DX12\n-D3D12TargetedShaderFormats=PCD3D_SM5\n+D3D12TargetedShaderFormats=PCD3D_SM6",
        )
        ini.write_text(data, encoding="utf-8")
    builder.UE_PROJECT_PATH = ue_runner.UE_PROJECT_PATH = PROJECT
    builder.OUTPUTS_DIR = ue_runner.OUTPUTS_DIR = OUT
    ue_runner.UE_SCRIPT_PATH = HERE / "ue_demo.py"


def build():
    from streetscape import enhance

    raw = ROOT / "configs/cities/suzhou_gusu_pingjiang.yaml"
    cfg = yaml.safe_load(raw.read_text("utf-8"))
    cfg["level_name"] = "PingjiangDemo"
    cfg["display_bays"] = True
    a = cfg["cameras"][0]
    cfg["cameras"] += [
        dict(a, id="Hero", position_en_m=[-24.1, -66.9, 1.35], bearing_deg=336, pitch_deg=1.0, hfov_deg=72),
        dict(a, id="Side", position_en_m=[-21.4, -75.4, 1.35], bearing_deg=339, hfov_deg=73),
    ]
    cfg["cameras"] += [
        dict(a, id="Lane", position_en_m=[-22.0, -73.0, 1.35], bearing_deg=340, pitch_deg=1.5, hfov_deg=70),
        dict(
            a, id="Quay", position_en_m=[-26.7, -57.8, 1.35], bearing_deg=319, pitch_deg=-1.5, hfov_deg=82
        ),
    ]
    cfg["lighting"].update(
        sun_intensity=8.2,
        sky_intensity=1.93,
        sun_azimuth_deg=181,
        sun_elevation_deg=50,
        saturation=0.94,
        exposure_bias=0.29,
    )
    temp = OUT / "pingjiang.yaml"
    temp.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    _, path, manifest = builder.build_city_ir(temp)
    scene = json.loads(path.read_text(encoding="utf-8"))
    enhance(scene, cfg, path.parent)
    path.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    meta["custom_meshes"] = scene["custom_meshes"]
    meta["textures"] = scene["textures"]
    meta["counts"].update(
        {k: len(scene[k]) for k in meta["counts"] if k in scene and isinstance(scene[k], (list, dict))}
    )
    meta["references"] = scene["references"]
    manifest.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true", help="Load saved map without reimporting")
    parser.add_argument("--views", default="Hero,A,C,Side,Lane,Quay")
    parser.add_argument("--quick", action="store_true", help="Single-resolution test")
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    setup()
    OUT.mkdir(parents=True, exist_ok=True)
    if not args.replay:
        build()
    if args.build_only:
        sys.exit()
    os.environ["AS2_DEMO_REPLAY"] = "1" if args.replay else "0"
    look = "replay" if args.replay else ("preview" if args.quick else "final")
    ue_runner.LOOK_RESOLUTION[look] = (1920, 1080)
    dest = OUT / "renders/suzhou/gusu_pingjiang_01" / look
    if (dest / "render_report.json").exists():
        (dest / "render_report.json").unlink()
    report = ue_runner.run_ue_assemble_and_render(
        IR, look, args.views.split(","), 1 if args.quick else 2, 900
    )
    if 'shaderplatform="PCD3D_SM6"' not in Path(report["log_path"]).read_text(
        encoding="utf-8", errors="replace"
    ):
        raise RuntimeError("Check Windows SM6 project settings")
    ini = UE / "Config/DefaultEngine.ini"
    ini.write_text(
        ini.read_text(encoding="utf-8").replace(
            "/Engine/Maps/Templates/Template_Default.Template_Default", MAP + ".PingjiangDemo"
        ),
        encoding="utf-8",
    )
    print(report["ue_map_path"], report["elapsed_s"], list(report["final_outputs"]), report["log_path"])
