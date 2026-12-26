"""R26 automotive laminated glass. Keep the moving body's original pane normals.

The common UE glass shader adds a Fresnel edge to BaseOpacity. Screen and
door glass therefore need separate tints, but no second transparent shell.
The R20/R22 models already contain their frit, rubber reveals and wiper arms.
"""
from pathlib import Path

from PIL import Image


_NORMAL = "r26_laminate_flat_nrm"

# sRGB tint, face-on opacity control, roughness. Preserve cabin visibility in
# the lighter front screens, including the yellow service van and the R25 cab.
_PANES = {
    "r08_auto_glass":     ((.154, .216, .224), .318, .023),
    "r14_side":           ((.128, .192, .207), .443, .028),
    "r14_smoke":          ((.096, .147, .163), .648, .027),
    "r22_canopy":         ((.088, .138, .157), .748, .031),
    "r20_transit_screen": ((.158, .222, .237), .364, .021),
    "r20_transit_side":   ((.126, .191, .207), .556, .019),
}


def finish_autoglass(scene, folder):
    """Update only the six car and bus MIs, leaving architecture and paint intact."""
    if scene.get("r26_autoglass"):
        return
    materials = scene["materials"]
    for slot in _PANES:
        if not materials.get(slot, {}).get("translucent_glass"):
            raise ValueError(f"Expected a translucent R25 vehicle material for {slot}")

    # The glass master always samples NormalTexture. An unset override on a
    # reused MI can keep its previous map. Bind one explicit, linear flat
    # normal so the tangent charts cannot imprint noise on the reflection.
    path = Path("textures") / (_NORMAL+".png")
    target = Path(folder) / path
    target.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (16, 16), (128, 128, 255)).save(target)
    scene["textures"].append(dict(id=_NORMAL, path=path.as_posix(),
                                  source="generated", srgb=False))
    for slot, (rgb, opacity, roughness) in _PANES.items():
        # Clear dielectric, approximately 4% reflection at normal incidence.
        # Use each pane's existing smooth curvature, including the screen bow.
        materials[slot].update(base_color=list(rgb), opacity=opacity,
                               metallic=0., specular=.5, roughness=roughness,
                               normal_texture_id=_NORMAL)
    scene["r26_autoglass"] = sorted(_PANES)
