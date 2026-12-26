"""Local A1 layered finishes. Connect only the extra pins on versioned PBR parents."""


def _port(group, key):
    # Some registered UE Python enum names split leading acronyms or digits.
    wanted = key.replace("_", "").upper()
    for name in (key, *dir(group)):
        if name.replace("_", "").upper() == wanted and hasattr(group, name):
            return getattr(group, name)
    raise AttributeError(key)


def finish_material(ue, mat, kind, albedo, roughness):
    mel = ue.MaterialEditingLibrary

    def expr(cls, x, y):
        return mel.create_material_expression(mat, cls, x, y)

    def link(node, channel, dest):
        if not mel.connect_material_property(node, channel, _port(ue.MaterialProperty, dest)):
            raise RuntimeError(kind+" material pin unavailable "+dest)

    def scale(node, output, weight, y):
        value = expr(ue.MaterialExpressionMultiply, -56, y)
        value.set_editor_property("const_b", weight)
        if not mel.connect_material_expressions(node, output, value, "A"):
            raise RuntimeError("A1 finish multiplier")
        return value

    def scalar(key, default, dest, y):
        value = expr(ue.MaterialExpressionScalarParameter, 195, y)
        value.set_editor_property("parameter_name",key)
        value.set_editor_property("default_value", default)
        link(value,"",dest)

    if kind == "lacquer":
        mat.set_editor_property("shading_model", _port(ue.MaterialShadingModel, "MSM_CLEAR_COAT"))
        # A thin clear dielectric over a less glossy flake layer. The same
        # wheel spray and grit diminish both highlights in the rocker area.
        scalar("CoatWeight",.69,"MP_CUSTOM_DATA0",740)
        surface = scale(roughness,"R",.823,852)
        link(surface,"","MP_CUSTOM_DATA1")
    elif kind == "enamel":
        mat.set_editor_property("shading_model", _port(ue.MaterialShadingModel, "MSM_CLEAR_COAT"))
        # Packed linear masks. The shared parent already uses R for base roughness.
        link(roughness,"B","MP_CUSTOM_DATA0")
        link(roughness,"G","MP_CUSTOM_DATA1")
    elif kind == "skin":
        mat.set_editor_property("shading_model", _port(ue.MaterialShadingModel, "MSM_SUBSURFACE"))
        # Keep facial features in the transmitted colour. Only a small
        # component passes the dermis so the nostrils do not glow in shadow.
        tint = expr(ue.MaterialExpressionVectorParameter,-180,763)
        tint.set_editor_property("parameter_name","Dermis")
        tint.set_editor_property("default_value",ue.LinearColor(.216,.119,.092,1.))
        scatter = expr(ue.MaterialExpressionMultiply,45,827)
        if not (mel.connect_material_expressions(albedo,"",scatter,"A")
                and mel.connect_material_expressions(tint,"RGB",scatter,"B")):
            raise RuntimeError("A1 skin scattering")
        link(scatter,"","MP_SUBSURFACE_COLOR")
        scalar("SkinOpacity",.861,"MP_OPACITY",976)
    else:
        raise ValueError(kind)
    ue.log("AS2_R25_SURFACE "+kind)
