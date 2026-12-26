"""Sun and sky selected from in-engine passes around the station and mall."""


def finish_daylight(scene, folder):
    if scene.get("r44_daylight"):
        return
    # The 233-degree position keeps the channel faces out of direct glare
    # and catches the stair enclosure, parked cars and the edge of the canopy.
    light = scene["lighting"]
    light.update(sun_azimuth_deg=233., sun_elevation_deg=28.3,
                 sun_intensity=16.76, sky_intensity=3.14, fill_intensity=.58,
                 bounce_intensity=.38, exposure_bias=.51, saturation=.943,
                 fog_density=.0275, fog_start_cm=3140., source_angle=1.28)
    materials = scene["materials"]
    # Powder-coated blue edge. The older material on the other portal and
    # pavement signs stays independent. Avoid a white fringe at walking range.
    materials["r15_station_name"].update(specular=.167, roughness=.557)
    if scene.get("r33_letters", {}).get("vector"):
        materials["r33_channel_trim"].update(base_color=[.153, .307, .529],
                                             metallic=.345, roughness=.438, specular=.261)
        materials["r33_painted_return"].update(roughness=.472, specular=.259)
    scene["r44_daylight"] = dict(azimuth_deg=light["sun_azimuth_deg"],
                                 elevation_deg=light["sun_elevation_deg"],
                                 measured=False)
