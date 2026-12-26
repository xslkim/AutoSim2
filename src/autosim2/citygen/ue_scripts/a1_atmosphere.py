"""Non-destructive lighting studies for the Beijing station environment."""
PROFILES={
    "glass_control": {},
    "clear": dict(sun_intensity=15.3,sun_azimuth_deg=157.,sun_elevation_deg=21.8,
                  sky_intensity=2.65,fill_intensity=.53,bounce_intensity=.38,
                  exposure_bias=.49,saturation=.96,fog_density=.0205,
                  fog_start_cm=3800.,source_angle=.94),
    "winter": dict(sun_intensity=13.35,sun_azimuth_deg=192.,sun_elevation_deg=22.3,
                   sky_intensity=3.46,fill_intensity=.68,bounce_intensity=.47,
                   exposure_bias=.53,saturation=.921,fog_density=.024,
                   fog_start_cm=2760.,source_angle=1.28),
    "crosslight": dict(sun_intensity=14.2,sun_azimuth_deg=266.,sun_elevation_deg=18.6,
                   sky_intensity=3.24,fill_intensity=.54,bounce_intensity=.52,
                   exposure_bias=.55,saturation=.94,fog_density=.027,
                   fog_start_cm=2290.,source_angle=1.17),
    "haze": dict(sun_intensity=9.2,sun_azimuth_deg=237.,sun_elevation_deg=23.,
                 sky_intensity=2.61,fill_intensity=1.12,bounce_intensity=.82,
                 exposure_bias=.67,saturation=.84,fog_density=.026,
                 fog_start_cm=2180.,source_angle=2.5),
    "late": dict(sun_intensity=12.55,sun_azimuth_deg=139.,sun_elevation_deg=18.5,
                 sky_intensity=2.04,fill_intensity=.91,bounce_intensity=.68,
                 exposure_bias=.49,saturation=.942,fog_density=.020,
                 fog_start_cm=4150.,source_angle=1.55),
}


def apply_study(actors, scene, ue):
    lt=scene["lighting"]
    if not lt.get("study"):
        return
    if lt["study"]=="glass_control":
        # Replay process only. Keep all lamps and virtual-shadow settings fixed.
        world=ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
        option="r.Lumen.TranslucencyReflections.FrontLayer.Allow"
        ue.SystemLibrary.execute_console_command(world,option+" 0")
        observed=ue.SystemLibrary.get_console_variable_int_value(option)
        if observed!=0:
            raise RuntimeError("Front layer control did not take effect")
        ue.log("AS2_FRONT_LAYER_CONTROL "+str(observed))
        return
    angle=lt["sun_azimuth_deg"]
    for actor in actors.get_all_level_actors():
        name=actor.get_actor_label()
        if name=="CityGen_SunLight":
            actor.set_actor_rotation(ue.Rotator(pitch=-lt["sun_elevation_deg"],yaw=angle+90.,roll=0.),False)
            actor.light_component.set_editor_property("light_source_angle",lt["source_angle"])
            actor.light_component.set_intensity(float(lt["sun_intensity"]))
        elif name=="CityGen_SkyLight":
            actor.light_component.set_intensity(lt["sky_intensity"]*1.25)
            actor.light_component.recapture_sky()
        elif name.startswith("CityGen_SkyFillLight_"):
            actor.light_component.set_intensity(float(lt["fill_intensity"]))
            actor.set_actor_rotation(ue.Rotator(pitch=-38.,yaw=angle+(210. if name.endswith("1") else -30.),roll=0.),False)
        elif name=="CityGen_GroundBounceLight":
            actor.light_component.set_intensity(lt["bounce_intensity"])
            actor.set_actor_rotation(ue.Rotator(pitch=68.,yaw=angle+90.,roll=0.),False)
        elif name=="CityGen_HeightFog":
            actor.component.set_start_distance(float(lt["fog_start_cm"]))
            actor.component.set_fog_density(float(lt["fog_density"]))
    ue.log("AS2_LIGHT_STUDY "+lt["study"])
