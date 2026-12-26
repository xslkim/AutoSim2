"""A second look along the cycle marking with the crossing traffic retained."""

from .a1_r13_mall import _xy


def finish_curblens(scene, folder):
    if scene.get("r54_curblens") or not scene.get("r53_guides"):
        return
    origin = next(c for c in scene["cameras"] if c["id"] == "CycleGuide")
    scene["cameras"].append(
        dict(
            origin,
            id="CoverApproach",
            position_en_m=[*_xy(160.25, -9.46), 0.0],
            height_above_surface_m=1.84,
            bearing_deg=117.6,
            pitch_deg=-10.0,
            hfov_deg=96.82,
            description="Near Hongda lane, approaching saloon, crossing marks and A1",
        )
    )
    # Match the three Lumen properties already set in render_views on all
    # saved game cameras. Keep the underlying lighting and exposure fixed.
    scene["r54_curblens"] = dict(
        lumen_scene_view_distance=42000.0,
        lumen_reflection_quality=2.0,
        lumen_scene_lighting_quality=2.0,
    )
