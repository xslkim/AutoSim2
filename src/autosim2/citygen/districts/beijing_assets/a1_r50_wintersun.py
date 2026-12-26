"""Street key selected by replay with the same sun, fog and camera exposure
for the entire corridor. Do not force an exposure per camera.
"""


def finish_wintersun(scene, folder):
    if scene.get("r50_wintersun") or not scene.get("r49_crosshead"):
        return
    # R48 high_sky separates the gold fence shadows and catches the portal.
    # Leave a small amount of headroom on the west-facing glass and hands.
    scene["lighting"].update(
        sun_intensity=17.62, sun_azimuth_deg=246.5, sun_elevation_deg=28.8,
        sky_intensity=3.60, fill_intensity=.57, bounce_intensity=.405,
        exposure_bias=.555, saturation=.928, fog_density=.0287,
        fog_start_cm=2270., source_angle=1.34,
    )
    scene["r50_wintersun"] = dict(source="R48 high_sky replay", fixed_exposure=True)
