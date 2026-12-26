"""R25 street traffic palette, silhouettes and an unbranded city cab.

The assignment was selected at 24 Hz over the R18 48-second itinerary.
Priority goes to cars sharing a direction within 10 m, then 20 and 30 m.
The three priority lanes in drive 300-400 are (13, 10, 32). At 0 and 58
the white estate in the near lane is also 13. Preserve it and the #06
axle test car. No change of chassis, clearance, travel or registration.
"""
from collections import Counter
from math import hypot
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r12_trim import PAINT, PLATE
from .a1_r13_mall import _retain
from .a1_r22_traffic import _Car


# R22 drive mesh variants share a wheelbase. Sedans have a three-box,
# fastback or long-roof body. SUVs have a utility, crossover or sport roof.
# Keep original paint wherever there is no close colour conflict.
_TRIMS = {4:2, 8:1, 12:2, 26:0, 32:0, 36:2}
_PAINTS = {
    2:"garnet", 3:"blue", 8:"sand", 11:"black", 16:"teal", 18:"white",
    20:"white", 24:"black", 26:"sand", 27:"garnet", 32:"blue",
    34:"slate", 36:"teal",
}
_QUEUE = {1:"sand", 2:"garnet"}
_CAB = "R08_Car_Sedan_R12_Cab_Drive1"
_BASE = "R08_Car_Sedan_R12_Drive1"


def _roof_lamp(mb):
    """Small ivory taxi light on four rubber pads, clear of the rear aerial."""
    roof = _Car(mb,1)
    dark,amber,opal = "r22_satin_black","r19_service_amber","metal_silver_clad"
    centre = -.254
    for x in (centre-.071,centre+.071):
        for y in (-.221,.221):
            width = roof.roof_point(x,1.)[1]
            z = roof.roof_point(x,y/width)[2]-.005
            mb.add_cylinder(x,y,z,.031,.024,1.493-z,"r05_rubber",segments=12)
    # Rounded ends and slight roof taper, with a black gasket below.
    def section(x,half,wide,cut,z):
        return [(x+u,y,z) for u,y in (
            (half,-wide+cut),(half,wide-cut),(half-cut,wide),
            (-half+cut,wide),(-half,wide-cut),(-half,-wide+cut),
            (-half+cut,-wide),(half-cut,-wide))]
    def shell(rows,mat):
        mb.add_loft([section(centre,*row) for row in rows],mat,
                    cap_start=True,cap_end=True,uv_scale_m=.5)
    shell(((.115,.309,.042,1.488),(.131,.331,.047,1.501),
           (.128,.328,.048,1.519)),dark)
    shell(((.124,.32,.043,1.516),(.117,.317,.045,1.542),
           (.083,.261,.029,1.634),(.067,.243,.025,1.645)),opal)
    # Narrow amber ends with a central unbranded white lens. The same trim
    # appears at each end of the trip and from both sides of the road.
    for sign in (-1,1):
        for y in (-.216,.216):
            mb.add_quad((centre+sign*.12,y-.022,1.542),
                        (centre+sign*.12,y+.022,1.542),
                        (centre+sign*.09,y+.02,1.624),
                        (centre+sign*.09,y-.02,1.624),amber,flip=sign<0)
        mb.add_quad((centre+sign*.122,-.18,1.539),
                    (centre+sign*.122,.18,1.539),
                    (centre+sign*.091,.166,1.622),
                    (centre+sign*.091,-.166,1.622),"r08_auto_led",flip=sign<0)
        # Simple lettering on the sloped lamp face, in the car-local basis.
        strokes = (
            ((0,1,1,1),(.5,1,.5,0)),
            ((0,0,.38,1),(.38,1,.62,1),(.62,1,1,0),(.19,.4,.81,.4)),
            ((0,0,1,1),(0,1,1,0)),
            ((.5,0,.5,1),(.14,0,.86,0),(.14,1,.86,1)))
        for i,letter in enumerate(strokes):
            for u,v,r,s in letter:
                a = -.115+i*.061
                du,dv = .043*(r-u),.059*(s-v)
                k = .0055/hypot(du,dv)
                def point(t,w):
                    h = .059*v+t*dv+w*du*k
                    return centre+sign*(.122-h*.373),sign*(a+u*.043+t*du-w*dv*k),1.551+h
                mb.add_quad(point(0,-1),point(1,-1),point(1,1),point(0,1),dark)


def _cab(scene, folder, specs):
    # Retain the complete indexed body, shoulders, hands, CC0 head, windows,
    # UVs and both plate panels. Only the new roof light adds material faces.
    mb = MeshBuilder(_CAB)
    path = folder/specs[_BASE]["obj_path"]
    _retain(mb,path.read_text(encoding="utf8"),Counter())
    _roof_lamp(mb)
    if set(mb.materials_used)-scene["materials"].keys():
        raise ValueError("Missing R25 rooflight materials")
    rel = "meshes/"+_CAB+".obj"
    mb.export_obj(folder/rel)
    spec = dict(id=_CAB,category="prop",source="generated",obj_path=rel,
                materials=mb.materials_used)
    scene["custom_meshes"].append(spec)
    specs[_CAB] = spec
    for group in ("r25_meshes","r09_import_normals"):
        scene.setdefault(group,[]).append(_CAB)


def finish_fleet(scene,folder):
    """Apply the matched body and rim sets to R22 vehicles, once."""
    if scene.get("r25_fleet"):
        return
    actors = {p["id"]:p for p in scene["props"]}
    specs = {v["id"]:v for v in scene["custom_meshes"]}
    wheels = {w["id"]:w for w in scene["r08_wheels"]}
    _cab(scene,Path(folder),specs)
    changed = []
    for traffic in scene["r06_traffic"]:
        uid = traffic["id"]
        if not uid.startswith(("R06_Traffic_","R12_Queue_")):
            continue
        i = int(uid.rsplit("_",1)[-1])
        queue = uid.startswith("R12_Queue_")
        paint = (_QUEUE if queue else _PAINTS).get(i)
        variant = None if queue else _TRIMS.get(i)
        taxi = not queue and i==31
        if not paint and variant is None and not taxi:
            continue
        car = actors[uid]
        overrides = dict(car["material_overrides"])
        source = car["mesh_id"]
        if not source.startswith(("R08_Car_Sedan_R12_Drive","R08_Car_SUV_R12_Drive")):
            raise ValueError(f"R25 expected a moving R22 passenger car at {uid}")
        if not overrides[PLATE].startswith("r12_sample_"):
            raise ValueError(f"Unexpected plate at {uid}")
        if paint:
            overrides[PAINT] = "r22_r12_auto_"+paint
        target = source
        if variant is not None:
            target = source[:-1]+str(variant)
            suv = "_SUV_" in source
            radius = .361 if suv else .337
            kind = "SUV" if suv else "Sedan"
            # Both sides need the correct handed wheel insert. Never move
            # an axle or change the radius used by analytic wheel rotation.
            for code in ("FL","FR","BL","BR"):
                key = f"R08_Wheel_{i:02}_{code}"
                entry = wheels[key]
                if entry["car"]!=uid or abs(entry["radius_m"]-radius)>.00001:
                    raise ValueError(f"R25 incompatible wheel binding at {key}")
                rim = (f"R22_Rim_{kind}_{variant}_{code[1]}" if variant else
                       f"R08_Rim_{kind}_{code[1]}")
                if rim not in specs:
                    raise ValueError(f"R25 missing rim {rim}")
                actors[key]["mesh_id"] = rim
        elif taxi:
            if source!=_BASE:
                raise ValueError("R25 cab requires the fastback body")
            target = _CAB
        if (not set(overrides)<=set(specs[target]["materials"]) or
                not set(overrides.values())<=scene["materials"].keys()):
            raise ValueError(f"R25 incompatible material assignments for {uid}")
        car.update(mesh_id=target,material_overrides=overrides)
        changed.append(uid)
    scene["r25_fleet"] = dict(changed=sorted(changed),cab="R06_Traffic_31",
                             lead_group=["R06_Traffic_13","R06_Traffic_10","R06_Traffic_32"])
