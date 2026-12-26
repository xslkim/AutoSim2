"""CityIR schema dataclasses and JSON serialization."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class LightingSpec:
    """Scene lighting and exposure settings."""

    sun_azimuth_deg: float = 140.0  # Compass bearing of sun position in sky (SE=135)
    sun_elevation_deg: float = 38.0  # Altitude above horizon in degrees
    sun_intensity: float = 8.0
    sun_color_rgb: list[float] = field(default_factory=lambda: [1.0, 0.96, 0.90])
    sky_intensity: float = 1.15
    sky_tint_rgb: list[float] = field(default_factory=lambda: [0.88, 0.94, 1.0])
    fog_density: float = 0.008
    fog_height_falloff: float = 0.25
    fog_color_rgb: list[float] = field(default_factory=lambda: [0.72, 0.80, 0.90])
    exposure_bias: float = 0.0
    gray_exposure_bias: float = 0.0
    saturation: float = 1.02


@dataclass
class TextureAssetSpec:
    """Generated or external PNG texture referenced by materials."""

    id: str
    path: str  # Absolute or scene-dir-relative PNG path
    srgb: bool = True
    source: str = "generated"


@dataclass
class MaterialSpec:
    """Dual-look material specification (supports --look gray and --look final)."""

    base_color: list[float] = field(default_factory=lambda: [0.6, 0.6, 0.6])  # sRGB 0..1
    roughness: float = 0.65
    metallic: float = 0.0
    specular: float = 0.5
    emissive_color: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    emissive_strength: float = 0.0
    texture_id: str | None = None
    normal_texture_id: str | None = None
    roughness_texture_id: str | None = None
    texture_tint_linear: list[float] = field(default_factory=lambda: [1.0, 1.0, 1.0])
    emissive_textured: bool = False
    translucent_glass: bool = False
    opacity: float = 1.0
    fresnel_exponent: float = 4.0
    uv_scale: list[float] = field(default_factory=lambda: [1.0, 1.0])
    two_sided: bool = False
    gray_value: float = 0.52  # Clay/gray albedo luminance (0..1) in --look gray
    gray_roughness: float = 0.80
    source: str = "generated"


@dataclass
class CustomMeshSpec:
    """Custom multi-material OBJ mesh exported in ENU meters or local forward-right-up meters."""

    id: str
    obj_path: str  # Absolute or scene-dir-relative OBJ path
    category: str = "landmark"
    source: str = "generated"
    materials: list[str] = field(default_factory=list)  # Expected material slot names


@dataclass
class ActorSpec:
    """Single placed 3D object in local ENU meters.

    Positioning convention:
    - For `kind == "mesh"`: `position_en_m` is mesh origin in ENU meters;
      `size_m` is uniform/axis scale multiplier (default [1, 1, 1]);
      `bearing_deg = 90.0` means ZERO UE yaw rotation (mesh authored directly in world ENU).
      For a mesh authored in local (+X forward, +Y right, +Z up), set `bearing_deg` to desired compass heading.
    - For primitives (`box`, `cylinder`, `plane`, `sphere`, `cone`):
      `position_en_m` is the BOTTOM-CENTER `(east_m, north_m, base_z_m)`;
      `size_m` is `[length_along_bearing_m, width_perp_m, height_m]`;
      `bearing_deg` aligns `length_along_bearing_m` along that compass bearing.
    """

    id: str
    category: str  # roads | waterways | landmarks | buildings | props | vegetation
    kind: str = "box"  # mesh | box | cylinder | plane | sphere | cone
    position_en_m: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    size_m: list[float] = field(default_factory=lambda: [1.0, 1.0, 1.0])
    bearing_deg: float = 90.0
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    mesh_id: str | None = None
    material: str = "concrete_light"
    material_overrides: dict[str, str] = field(default_factory=dict)
    cast_shadow: bool = True
    source: str = "generated"
    tags: list[str] = field(default_factory=list)


@dataclass
class CameraSpec:
    """Explicit camera specification (focus_id is informational only, never auto-aims)."""

    id: str
    kind: str = "street"  # landmark | street | road | pedestrian | detail
    position_en_m: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    height_above_surface_m: float = 1.6
    bearing_deg: float = 0.0
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    hfov_deg: float = 80.0
    focus_id: str | None = None
    description: str = ""

    def eye_en_m(self) -> tuple[float, float, float]:
        """Return camera eye position (east_m, north_m, up_m)."""
        e = float(self.position_en_m[0])
        n = float(self.position_en_m[1])
        base_z = float(self.position_en_m[2]) if len(self.position_en_m) >= 3 else 0.0
        return (e, n, base_z + float(self.height_above_surface_m))


@dataclass
class CityIRScene:
    """Complete CityIR scene written to outputs/city_ir/<city_id>/<tile_id>/scene.json."""

    city_id: str
    tile_id: str
    level_name: str
    origin_wgs84: dict[str, float]
    size_m: list[float]
    seed: int = 42
    style: str = "default_day"
    schema_version: str = "1.0"
    lighting: LightingSpec = field(default_factory=LightingSpec)
    textures: list[TextureAssetSpec] = field(default_factory=list)
    materials: dict[str, MaterialSpec] = field(default_factory=dict)
    custom_meshes: list[CustomMeshSpec] = field(default_factory=list)
    roads: list[ActorSpec] = field(default_factory=list)
    waterways: list[ActorSpec] = field(default_factory=list)
    landmarks: list[ActorSpec] = field(default_factory=list)
    buildings: list[ActorSpec] = field(default_factory=list)
    props: list[ActorSpec] = field(default_factory=list)
    vegetation: list[ActorSpec] = field(default_factory=list)
    cameras: list[CameraSpec] = field(default_factory=list)
    references: list[dict[str, Any]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def all_actors(self) -> list[ActorSpec]:
        return (
            list(self.roads)
            + list(self.waterways)
            + list(self.landmarks)
            + list(self.buildings)
            + list(self.props)
            + list(self.vegetation)
        )

    def add_actor(self, actor: ActorSpec) -> None:
        cat_map = {
            "roads": self.roads,
            "road": self.roads,
            "ground": self.roads,
            "waterways": self.waterways,
            "waterway": self.waterways,
            "landmarks": self.landmarks,
            "landmark": self.landmarks,
            "buildings": self.buildings,
            "building": self.buildings,
            "props": self.props,
            "prop": self.props,
            "vegetation": self.vegetation,
        }
        target = cat_map.get(actor.category)
        if target is None:
            raise ValueError(f"Unknown actor category: {actor.category!r}")
        target.append(actor)

    def validate(self) -> list[str]:
        """Validate scene integrity and return list of errors (empty if valid)."""
        errors: list[str] = []
        seen_ids: set[str] = set()
        mesh_ids = {m.id for m in self.custom_meshes}
        tex_ids = {t.id for t in self.textures}

        for mat_id, mat in self.materials.items():
            for attr in ("texture_id", "normal_texture_id", "roughness_texture_id"):
                ref = getattr(mat, attr)
                if ref and ref not in tex_ids:
                    errors.append(f"Material {mat_id!r} references missing texture {ref!r}")

        for actor in self.all_actors():
            if not actor.id:
                errors.append("Actor missing id")
            elif actor.id in seen_ids:
                errors.append(f"Duplicate actor id: {actor.id!r}")
            seen_ids.add(actor.id)
            if actor.kind == "mesh":
                if not actor.mesh_id or actor.mesh_id not in mesh_ids:
                    errors.append(f"Actor {actor.id!r} references missing mesh_id {actor.mesh_id!r}")

        seen_cams: set[str] = set()
        for cam in self.cameras:
            if cam.id in seen_cams:
                errors.append(f"Duplicate camera id: {cam.id!r}")
            seen_cams.add(cam.id)

        if not self.cameras:
            errors.append("Scene has no cameras defined")
        return errors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
