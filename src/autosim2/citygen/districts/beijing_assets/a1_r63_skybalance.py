"""Late winter, facing the sun from the station corner.

R62 clear and winter replays use one saved map. Keep the clear azimuth
and long shadows, but restore more of the winter sky on unlit faces.
"""
def finish_skybalance(scene,folder):
    if scene.get("r63_skybalance") or not scene.get("r62_coping"):
        return
    light=scene["lighting"]
    values=dict(sun_azimuth_deg=157.0,sun_elevation_deg=21.8,
                sun_intensity=15.32, sky_intensity=3.61,fill_intensity=.804,
                bounce_intensity=.547,exposure_bias=.614,saturation=.948,
                fog_density=.0229,fog_start_cm=3190.,source_angle=1.14)
    scene["r63_skybalance"]=dict(prior={k:light[k] for k in values},
                                 profile="low winter sun",estimated=True)
    light.update(values)
