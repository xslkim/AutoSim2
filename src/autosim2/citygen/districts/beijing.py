"""Beijing Yizhuang (荣华中路至荣京东街站) district procedural builder (`beijing/yizhuang_ronghua_01`)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

from autosim2.citygen.districts.beijing_assets.buildings import build_etown_buildings_mesh
from autosim2.citygen.districts.beijing_assets.roads_streetscape import (
    build_road_network_mesh,
    build_street_furniture_and_trees,
)
from autosim2.citygen.districts.beijing_assets.station_viaduct import (
    build_viaduct_and_station_meshes,
)
from autosim2.citygen.districts.beijing_assets.textures import (
    register_beijing_textures_and_materials,
)
from autosim2.citygen.schema import ActorSpec, CityIRScene, TextureAssetSpec


def apply_a1_materials(scene: CityIRScene, ir_dir: Path, cfg: dict[str, Any] | None = None) -> None:
    """Copy the attributed material set into this build, keeping the IR portable."""
    kit = Path(__file__).resolve().parents[4] / "assets/materials/M1-v01"
    entries = json.loads((kit / "manifest.json").read_text("utf-8"))["materials"]
    targets = {"granite_tile": ("plaza_granite_light", 2.0),
               "herringbone_pavement": ("sidewalk_brick_herringbone", 1.25)}
    channels = {"diff": "texture_id", "nor_dx": "normal_texture_id", "rough": "roughness_texture_id"}
    for entry in entries:
        material, metre_per_uv = targets[entry["id"]]
        spec = scene.materials[material]
        spec.uv_scale = [metre_per_uv / entry["width_metres"]] * 2
        spec.source = entry["source"]
        for f in entry["files"]:
            name = f["name"]
            data = kit / name
            if hashlib.sha256(data.read_bytes()).hexdigest() != f["sha256"]:
                raise ValueError(f"Changed A1 material source: {name}")
            shutil.copyfile(data, ir_dir / "textures" / name)
            tid = "a1_" + data.stem
            scene.textures.append(TextureAssetSpec(tid, "textures/" + name, f["sRGB"], entry["source"]))
            setattr(spec, channels[f["channel"]], tid)
    # Actual window reflections come from the 3D scene via physical translucent glass + frosted behind-glass plenum.
    glass = scene.materials["transom_glass_frosted"]
    glass.texture_id = None
    glass.base_color = [0.78, 0.85, 0.84]
    glass.roughness = 0.06
    glass.metallic = 0.72
    glass.specular = 1.0

    # Bind M2-v01 2K granite & orthogonal herringbone trial kit on dedicated A1 instances (preserving M1-v01 untouched!).
    kit_m2 = Path(__file__).resolve().parents[4] / "assets/materials/M2-v01"
    if (kit_m2 / "READY").is_file():
        m2_entries = json.loads((kit_m2 / "manifest.json").read_text("utf-8"))["materials"]
        m2_tex: dict[tuple[str, str], str] = {}
        for entry in m2_entries:
            eid = entry["id"]
            for f in entry["files"]:
                name = f["name"]
                data = kit_m2 / name
                if hashlib.sha256(data.read_bytes()).hexdigest() != f["sha256"]:
                    raise ValueError(f"Changed A1 M2 material source: {name}")
                shutil.copyfile(data, ir_dir / "textures" / name)
                tid = "a1_m2_" + data.stem
                scene.textures.append(TextureAssetSpec(tid, "textures/" + name, f["sRGB"], entry["source"]))
                m2_tex[(eid, f["channel"])] = tid

        from autosim2.citygen.schema import MaterialSpec

        def _bind_m2_granite(mat_id: str, tint: list[float], uv: list[float], gray_v: float) -> None:
            scene.materials[mat_id] = MaterialSpec(
                base_color=[1.0, 1.0, 1.0],
                roughness=0.78,
                metallic=0.0,
                specular=0.45,
                texture_id=m2_tex[("granite_tile_03", "diff")],
                normal_texture_id=m2_tex[("granite_tile_03", "nor_dx")],
                roughness_texture_id=m2_tex[("granite_tile_03", "rough")],
                texture_tint_linear=tint,
                uv_scale=uv,
                gray_value=gray_v,
                gray_roughness=0.80,
                source="https://polyhaven.com/a/granite_tile_03",
            )

        paving_mode = str((cfg or {}).get("a1_paving_mode", "r03"))
        band_tint = [3.18, 3.75, 4.42] if paving_mode in ("p2_a1_brick_lift", "p3_a1_brick_and_band") else [3.44, 4.28, 5.36]
        brick_tint = [5.15, 5.95, 6.95] if paving_mode in ("p2_a1_brick_lift", "p3_a1_brick_and_band") else [3.12, 3.86, 4.92]
        brick_rough = 0.87 if paving_mode in ("p2_a1_brick_lift", "p3_a1_brick_and_band") else 0.84
        brick_spec = 0.28 if paving_mode in ("p2_a1_brick_lift", "p3_a1_brick_and_band") else 0.38

        # Grout-free sub-tile UV mapped [1.0, 1.0] granite step blocks, bright sky-lit chamfered nosings & worn riser bases
        _bind_m2_granite("a1_step_granite_m2", [3.38, 4.20, 5.28], [1.0, 1.0], 0.68)
        _bind_m2_granite("a1_step_granite_m2_var", [3.06, 3.82, 4.80], [1.0, 1.0], 0.65)
        _bind_m2_granite("a1_step_nosing_m2", [3.96, 4.90, 6.08], [1.0, 1.0], 0.74)
        _bind_m2_granite("a1_step_riser_worn_m2", [2.42, 3.00, 3.76], [1.0, 1.0], 0.58)
        _bind_m2_granite("a1_plaza_band_granite_m2", band_tint, [1.0, 1.0], 0.70)

        # Exit A1 arrival forecourt orthogonal 90-deg herringbone permeable pavers (`1.44m` repeat -> 12x24cm neutral grey bricks)
        hb_scale = 2.0 / 1.44
        scene.materials["a1_forecourt_herringbone_m2"] = MaterialSpec(
            base_color=[1.0, 1.0, 1.0],
            roughness=brick_rough,
            metallic=0.0,
            specular=brick_spec,
            texture_id=m2_tex[("herringbone_pavement_03", "diff")],
            normal_texture_id=m2_tex[("herringbone_pavement_03", "nor_dx")],
            roughness_texture_id=m2_tex[("herringbone_pavement_03", "rough")],
            texture_tint_linear=brick_tint,
            uv_scale=[hb_scale, hb_scale],
            gray_value=0.56,
            gray_roughness=0.84,
            source="https://polyhaven.com/a/herringbone_pavement_03",
        )


def build_district(cfg: dict[str, Any], scene: CityIRScene, ir_dir: Path) -> None:
    """Populate CityIR scene for Beijing Yizhuang (`beijing/yizhuang_ronghua_01`)."""
    from autosim2.citygen.schema import CustomMeshSpec, MaterialSpec
    # 1. Procedural PBR textures & crisp Chinese signage PNGs
    register_beijing_textures_and_materials(scene, ir_dir)
    if cfg.get("a1_finish"):
        apply_a1_materials(scene, ir_dir, cfg)
        if cfg.get("a1_grille_mode") == "g1_antimoire":
            # Band-limited fluorocarbon terracotta louver finish (eliminates 2px horizontal groove & 8pi normal beat in 1x motion)
            scene.materials["station_louver_red_clean"] = MaterialSpec(
                base_color=[0.605, 0.192, 0.128],
                roughness=0.43,
                metallic=0.22,
                specular=0.42,
                gray_value=0.45,
                gray_roughness=0.72,
            )
            scene.materials["station_louver_red_baffle"] = MaterialSpec(
                base_color=[0.66, 0.205, 0.138],
                roughness=0.58,
                metallic=0.14,
                specular=0.22,
                emissive_color=[0.245, 0.070, 0.047],
                emissive_strength=0.28,
                gray_value=0.42,
                gray_roughness=0.76,
            )

    if cfg.get("a1_street_r05"):
        for key, color, roughness, metal in [
            ("r05_moped_wine", [.435,.097,.118], .32, .32),
            ("r05_rubber", [.085,.092,.109], .76, .03),
            ("r05_dock", [.122,.206,.32], .39, .4),
            ("r05_cabinet", [.594,.623,.637], .56, .23),
            ("r05_road_fence", [.743,.664,.465], .46, .26),
        ]:
            scene.materials[key] = MaterialSpec(base_color=color, roughness=roughness, metallic=metal)
        # Reference fronts are oxide brown even along the lit return wall.
        if "station_louver_red_clean" in scene.materials:
            scene.materials["station_louver_red_clean"].base_color = [.47, .212, .163]
            backing = scene.materials["station_louver_red_baffle"]
            backing.base_color = [.446,.191,.152]
            backing.emissive_strength = .065
        scene.materials["station_louver_red"].texture_tint_linear = [.66,.83,.84]
        scene.materials["concrete_medium"].texture_tint_linear = [.77,.81,.87]

    # 2. Multi-part architectural & urban meshes (authored directly in local ENU meters)
    roads_mesh = build_road_network_mesh(cfg, ir_dir)
    viaduct_mesh, station_mesh = build_viaduct_and_station_meshes(cfg, ir_dir)
    guardrails_mesh, furniture_mesh, trees_mesh = build_street_furniture_and_trees(cfg, ir_dir)
    buildings_mesh = build_etown_buildings_mesh(cfg, ir_dir)

    scene.custom_meshes.extend(
        [
            roads_mesh,
            viaduct_mesh,
            station_mesh,
            guardrails_mesh,
            furniture_mesh,
            trees_mesh,
            buildings_mesh,
        ]
    )

    # 3. Place world-ENU mesh actors (`position=[0,0,0], bearing_deg=90.0` => zero UE yaw)
    scene.roads.append(
        ActorSpec(
            id="road_network_beijing",
            category="roads",
            kind="mesh",
            mesh_id=roads_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm/way/187903275",
            tags=["rongjing_east_st", "ronghua_middle_rd", "hongda_middle_rd"],
        )
    )
    scene.landmarks.append(
        ActorSpec(
            id="yizhuang_line_viaduct",
            category="landmarks",
            kind="mesh",
            mesh_id=viaduct_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm/way/120772579",
            tags=["viaduct", "yizhuang_line"],
        )
    )
    scene.landmarks.append(
        ActorSpec(
            id="rongjing_station",
            category="landmarks",
            kind="mesh",
            mesh_id=station_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm/way/165274259",
            tags=["landmark", "elevated_station", "brick_red"],
        )
    )
    scene.buildings.append(
        ActorSpec(
            id="beijing_etown_offices",
            category="buildings",
            kind="mesh",
            mesh_id=buildings_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="osm",
            tags=["etown_offices", "backdrop"],
        )
    )
    scene.props.append(
        ActorSpec(
            id="beijing_guardrails",
            category="props",
            kind="mesh",
            mesh_id=guardrails_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
            tags=["guardrails", "bike_lane_separator"],
        )
    )
    scene.props.append(
        ActorSpec(
            id="beijing_street_furniture",
            category="props",
            kind="mesh",
            mesh_id=furniture_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
            tags=["signage_gantry", "street_signs", "streetlamps"],
        )
    )
    scene.vegetation.append(
        ActorSpec(
            id="street_trees_rongjing",
            category="vegetation",
            kind="mesh",
            mesh_id=trees_mesh.id,
            position_en_m=[0.0, 0.0, 0.0],
            bearing_deg=90.0,
            source="generated",
            tags=["street_trees", "sightline_gapped"],
        )
    )

    # Opt-in R03 preview. Match the single-tree omission in the forecourt loop.
    tree_level = cfg.get("a1_tree_preview")
    if cfg.get("a1_finish") and tree_level in ("near", "mid"):
        from autosim2.citygen.schema import CustomMeshSpec, MaterialSpec
        from autosim2.citygen.districts.beijing_assets.textures import MaskedMaterialSpec
        from autosim2.citygen.districts.beijing_assets.roads_streetscape import _st_point

        kit = Path(__file__).resolve().parents[4] / "assets/street/A1-tree-v01"
        model = json.loads((kit / "model.json").read_text("utf8"))
        stem = "A1_Scholar_LOD0" if tree_level == "near" else "A1_Scholar_LOD1"
        entry = next(row for row in model["levels"] if row["mesh"] == stem)
        rel = "meshes/" + stem + ".obj"
        shutil.copyfile(kit / (stem + ".obj"), ir_dir / rel)
        sidecar = (kit / (stem + ".mtl")).read_text(encoding="utf8")
        (ir_dir / rel).with_suffix(".mtl").write_text(
            sidecar.replace(" textures/", " ../textures/"), encoding="utf8")
        scene.custom_meshes.append(CustomMeshSpec(stem, rel, "vegetation", materials=entry["materials"]))
        tex_dir = kit / "textures"
        source = json.loads((tex_dir / "source.json").read_text("utf8"))
        for rec in source["files"]:
            tex = tex_dir / rec["name"]
            if hashlib.sha256(tex.read_bytes()).hexdigest() != rec["sha256"]:
                raise ValueError("Changed bark texture: " + tex.name)
            name = "a1_tree_" + rec["channel"].lower()
            dst = "textures/" + tex.name
            shutil.copyfile(tex, ir_dir / dst)
            scene.textures.append(TextureAssetSpec(name, dst, rec["srgb"], source["source"]))
        scene.materials["A1_wood"] = MaterialSpec(
            base_color=[1.0]*3, roughness=0.82, texture_id="a1_tree_diffuse",
            normal_texture_id="a1_tree_nor_dx", roughness_texture_id="a1_tree_rough",
            source=source["source"])
        if tree_level == "mid":
            shutil.copyfile(tex_dir / "A1_frond.png", ir_dir / "textures/A1_frond.png")
            scene.textures.append(TextureAssetSpec("a1_tree_frond", "textures/A1_frond.png", True))
            scene.materials["A1_frond"] = MaskedMaterialSpec(
                base_color=[1.0]*3, roughness=0.78, specular=0.2, two_sided=True,
                texture_id="a1_tree_frond", masked=True)
        for slot in entry["materials"]:
            if slot in ("A1_frond", "A1_wood"):
                continue
            c = model["colors"][slot]
            scene.materials[slot] = MaterialSpec(
                base_color=[int(c[i:i+2],16)/255 for i in (0,2,4)],
                roughness=0.75, specular=0.2, two_sided=True)
        scene.add_actor(ActorSpec(
            id="A1_tree_sw_01", category="vegetation", kind="mesh", mesh_id=stem,
            position_en_m=[*_st_point(-16.0, 33.5), 0.160], bearing_deg=90.0,
            tags=["street_trees", "sw_01"]))

    # Optional Phase-2 urban street life module (`beijing_assets/street_life.py` owned by `bj-street`)
    try:
        from autosim2.citygen.districts.beijing_assets.street_life import build_street_life_mesh
    except ImportError:
        build_street_life_mesh = None

    if build_street_life_mesh is not None:
        street_life_mesh = build_street_life_mesh(cfg, ir_dir)
        scene.custom_meshes.append(street_life_mesh)
        if cfg.get("a1_finish") and cfg.get("a1_cycle_preview"):
            import math
            from autosim2.citygen.schema import CustomMeshSpec, MaterialSpec

            kit = Path(__file__).resolve().parents[4] / "assets/street/A1-cycle-v01"
            group = json.loads((kit / "group_a.json").read_text(encoding="utf-8"))
            for key, params in group["materials"].items():
                p_mat = dict(params)
                if key == "cycle_charcoal":
                    # Prevent shaded inner basket wires from crushing to pure black while preserving dark powder-coat look
                    p_mat["base_color"] = [0.205, 0.245, 0.285]
                    p_mat["roughness"] = 0.33
                    p_mat["metallic"] = 0.34
                scene.materials[key] = MaterialSpec(**p_mat)
            # R03 Batch 2 materials: matte thermoplastic parking paint, brushed 304 stainless stopper rail & grounded contact occlusion
            scene.materials["a1_bike_marking_white"] = MaterialSpec(
                base_color=[0.87, 0.88, 0.86],
                roughness=0.82,
                metallic=0.0,
                specular=0.25,
                gray_value=0.78,
                gray_roughness=0.84,
            )
            scene.materials["a1_stopper_stainless"] = MaterialSpec(
                base_color=[0.79, 0.81, 0.83],
                roughness=0.23,
                metallic=0.92,
                specular=0.55,
                gray_value=0.64,
                gray_roughness=0.45,
            )
            scene.materials["a1_stopper_flange_dark"] = MaterialSpec(
                base_color=[0.16, 0.18, 0.21],
                roughness=0.46,
                metallic=0.62,
                specular=0.45,
                gray_value=0.28,
                gray_roughness=0.70,
            )
            scene.materials["a1_contact_penumbra"] = MaterialSpec(
                base_color=[0.185, 0.190, 0.198],
                roughness=0.93,
                metallic=0.0,
                specular=0.14,
                gray_value=0.24,
                gray_roughness=0.92,
            )
            scene.materials["a1_contact_umbra"] = MaterialSpec(
                base_color=[0.072, 0.076, 0.082],
                roughness=0.96,
                metallic=0.0,
                specular=0.08,
                gray_value=0.12,
                gray_roughness=0.95,
            )
            for mesh in group["custom_meshes"]:
                path = kit / mesh["obj_path"]
                shutil.copyfile(path.with_suffix(".mtl"), ir_dir / "meshes" / path.with_suffix(".mtl").name)
                # Strip Blender OBJ 's ' smoothing-group directives (UE 5.9 Interchange uses explicit vn normals and warns on 's ')
                obj_lines = [
                    ln for ln in path.read_text(encoding="utf-8").splitlines()
                    if not ln.startswith("s ")
                ]
                (ir_dir / "meshes" / path.name).write_text("\n".join(obj_lines) + "\n", encoding="utf-8")
                mesh["obj_path"] = "meshes/" + path.name
                scene.custom_meshes.append(CustomMeshSpec(**mesh))
            close_cams = [
                c["position_en_m"] for c in cfg.get("cameras", [])
                if isinstance(c, dict) and c.get("id") in ("Bike-near", "Bike-row", "C-near", "A1")
            ] or [
                c.position_en_m for c in scene.cameras
                if c.id in ("Bike-near", "Bike-row", "C-near", "A1")
            ]
            cycle_lod_mode = str(cfg.get("a1_cycle_lod_mode", "r03"))
            if cycle_lod_mode == "b2_screensize_lod":
                scene.notes.append("CYCLE_SCREENSIZE_LOD_ENABLED")
            for actor in group["props"]:
                act = dict(actor)
                if cycle_lod_mode == "b2_screensize_lod":
                    # All 10 bikes share SM_A1_Cycle_LOD0 configured with UE automatic ScreenSize LOD0 (25,556) + LOD1 (6,186)
                    act["mesh_id"] = "A1_Cycle_LOD0"
                elif cycle_lod_mode == "b3_route_lod0":
                    # Conservative route-distance fallback: all 10 Group A bikes pass within <= 4.8m along walk_15 frames 0..85
                    act["mesh_id"] = "A1_Cycle_LOD0"
                elif close_cams:
                    pe, pn = float(act["position_en_m"][0]), float(act["position_en_m"][1])
                    min_d = min(math.hypot(pe - float(cp[0]), pn - float(cp[1])) for cp in close_cams)
                    is_near = (min_d <= 6.0) or (cycle_lod_mode == "b1_bike06_only" and act["id"] == "A1_cycle_06")
                    act["mesh_id"] = "A1_Cycle_LOD0" if is_near else "A1_Cycle_LOD1"
                scene.add_actor(ActorSpec(**act))
        scene.props.append(
            ActorSpec(
                id="beijing_street_life",
                category="props",
                kind="mesh",
                mesh_id=street_life_mesh.id,
                position_en_m=[0.0, 0.0, 0.0],
                bearing_deg=90.0,
                source="generated",
                tags=["street_life", "vehicles", "bicycles", "pedestrians"],
            )
        )

    scene.notes.extend(
        [
            "OSM-verified Yizhuang orthogonal grid: Rongjing East St bearing 58.3 deg, Ronghua/Hongda/Yizhuang Line bearing 147.8 deg.",
            "Rongjing East St avenue centerline offset +8.5m NW of EB way/187903275 so View A [-43,-26] sits cleanly inside EB driving lanes.",
            "Viaduct pier span clears full 38m ROW of Rongjing East St (piers at s=-147.5m and s=-102.5m).",
            "Rongjingdongjie Station (122m x 22m) features brick-red modular cladding, deeply recessed dark ribbon windows w/ mullions, open viaduct portals, twin-column under-station colonnade, recessed concourse, and external covered Exit A1/A2 staircases.",
        ]
    )
