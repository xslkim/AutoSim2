"""Display stock in the Hongda showroom forecourt facing the S11 street.

The low, mostly pale row is observed. Exact colours, trim, position in
each marked bay and model mix are scenic estimates. The two cars inside,
the driveway, fence, four-wheel pivots and sample artwork are independent.
"""
from math import atan2, degrees, hypot
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r08_cars import AXLE, TRACK
from .a1_r11_showroom import _xy
from .a1_r12_trim import PAINT, PLATE
from .a1_r13_mall import _retain
from .a1_r69_platefit import _carrier, _original
from .roads_streetscape import HD_BRG, _line_point


# Bay offsets (forward in the street frame, then toward the fence), heading
# from Hongda, R22 roof and alloy variants, lacquer, wheel finish, glazing.
# Keep the empty visitor bays at t=-71.60 and -62.30 open.
_ROW = (
    ("R11_Dealer_00", -.023,  .054, 90.29, 0, 0, "pearl",  "turned",  "light"),
    ("R11_Dealer_01",  .035, -.023, 88.34, 1, 1, "ink",    "smoked",  "cool"),
    ("R11_Dealer_02", -.025,  .054, 90.83, 2, 2, "silver", "turned",  "neutral"),
    ("R11_Dealer_03",  .075,  .009, 89.60, 1, 2, "white",  "smoked",  "cool"),
    ("R11_Dealer_04", -.055, -.034, 91.30, 0, 0, "slate",  "satin",   "cool"),
    ("R11_Dealer_05",  .035, -.027, 90.15, 2, 1, "ivory",  "satin",   "light"),
    ("R11_Dealer_06", -.008,  .034, 88.92, 1, 0, "white",  "smoked",  "neutral"),
    ("R38_Park_00",    .037, -.017, 91.90, 0, 1, "claret", "turned",  "cool"),
    ("R11_Dealer_07", -.029, -.078, 89.57, 1, 0, "steel",  "satin",   "light"),
)


def _finishes(mats):
    # Preserve the flake normals and roughness masks from the traffic fleet.
    for key, source, tint in (
        ("ivory", "pearl", (1.017, .976, .868)),
        ("ink", "black", (.731, .836, .927)),
        ("steel", "silver", (.758, .87, .939)),
        ("claret", "garnet", (.808, .815, .892)),
    ):
        mats["r71_lot_"+key] = dict(mats["r22_r12_auto_"+source],
                                     texture_tint_linear=list(tint))
    for label, cast, inside, edge in (
        ("turned", (1.02, 1.03, 1.03), (.62, .69, .82), (.947, 1., 1.04)),
        ("smoked", (.268, .289, .315), (.349, .387, .432), (.736, .784, .838)),
        ("satin", (.596, .543, .498), (.692, .621, .584), (.93, .891, .828)),
    ):
        for key, tone in (("cast", cast), ("inlay", inside), ("edge", edge)):
            mats["r71_"+label+"_"+key] = dict(
                mats["r63_rim_"+key], texture_tint_linear=list(tone))
    # Modify the existing glass response, keeping the interior legible.
    # Do not stack an opaque reflection card over the passenger windows.
    for label, tone, density, rough in (
        ("light", (.927, 1.01, .956), .912, .029),
        ("cool", (.817, .901, 1.017), 1.061, .024),
    ):
        for source in ("r14_side", "r14_smoke", "r08_auto_glass"):
            glass = mats[source]
            if not glass["translucent_glass"]:
                raise ValueError("Expected automotive glazing on "+source)
            colour = [a*b for a, b in zip(glass["base_color"], tone)]
            mats["r71_"+label+"_"+source] = dict(
                glass, base_color=colour, roughness=rough, opacity=glass["opacity"]*density)


def _display_body(scene, root, donor, original):
    # Only split a parked prototype when it needs real plate backing work.
    # No write to a shared file or to a global R08 mesh specification.
    name = "R71_Lot_"+donor["id"].removeprefix("R08_Car_")
    m = MeshBuilder(name)
    remove = original.copy()
    _retain(m, (root/donor["obj_path"]).read_text("utf8"), remove)
    if any(remove.values()) or PLATE in m._faces_by_mat:
        raise ValueError("Unexpected plate on "+donor["id"])
    for end in (1, -1):
        _carrier(m, end, False, None)
    if set(m.materials_used) != set(donor["materials"]):
        raise ValueError("Changed parked trim slots on "+name)
    m._faces_by_mat = {k:m._faces_by_mat[k] for k in donor["materials"]}
    rel = "meshes/"+name+".obj"
    m.export_obj(root/rel)
    spec = dict(donor, id=name, obj_path=rel)
    scene["custom_meshes"].append(spec)
    for key in ("r71_meshes", "r09_import_normals"):
        scene.setdefault(key, []).append(name)
    return spec


def _set_actor(actor, spec, point, bearing, changes, mats):
    overrides = {**actor["material_overrides"], **changes}
    if (not overrides.keys() <= set(spec["materials"])
            or not (set(spec["materials"])|set(overrides.values())) <= mats.keys()):
        raise ValueError("Unbound display trim on "+actor["id"])
    actor.update(mesh_id=spec["id"], bearing_deg=bearing,
                 position_en_m=[*point, actor["position_en_m"][2]],
                 material_overrides=overrides)


def finish_lotcars(scene, folder):
    if scene.get("r71_lotcars") or not scene.get("r70_crosswear"):
        return
    if any(c["id"]=="LotCars" for c in scene["cameras"]):
        raise ValueError("Duplicate LotCars camera")
    root = Path(folder)
    props = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    _finishes(mats)
    original = _original()
    display, parked = {}, []
    for uid, dt, dd, aim, roof, wheel, paint, finish, glass in _ROW:
        body = props[uid]
        family = "SUV" if "_SUV_" in body["mesh_id"] else "Sedan"
        prefix = "R08_Car_"+family+"_R12_Park"
        if (not body["mesh_id"].startswith(prefix)
                or PLATE not in body["material_overrides"]
                or abs(body["position_en_m"][2]-.166)>1.e-5):
            raise ValueError("Expected parked plate and original chassis on "+uid)
        source = prefix+("_"+str(roof) if roof else "")
        if source not in display:
            display[source] = _display_body(scene, root, specs[source], original)
        spec = display[source]
        centre = _line_point(body["position_en_m"][:2], HD_BRG, dt, dd)
        yaw = (HD_BRG+aim)%360.
        tint = "r71_lot_"+paint
        trim = {PAINT:tint if tint in mats else "r22_r12_auto_"+paint}
        if glass != "neutral":
            for slot in ("r14_side", "r14_smoke", "r08_auto_glass"):
                trim[slot] = "r71_"+glass+"_"+slot
        _set_actor(body, spec, centre, yaw, trim, mats)
        for end, x in (("F", AXLE), ("B", -AXLE)):
            for side, y in (("L", -TRACK), ("R", TRACK)):
                rim = props[uid+"_"+end+side]
                rim_id = (f"R22_Rim_{family}_{wheel}_{side}" if wheel
                          else f"R08_Rim_{family}_{side}")
                wheel_spec = specs[rim_id]
                radius = .361 if family=="SUV" else .337
                if abs(rim["position_en_m"][2]-body["position_en_m"][2]-radius)>1.e-5:
                    raise ValueError("Unexpected tyre contact height on "+rim["id"])
                accent = {"r63_rim_edge":"edge"}
                if wheel:
                    accent.update(r63_rim_cast="cast", r63_rim_inlay="inlay")
                else:
                    accent.update(r63_metal_silver_clad_wheel="cast",
                                  r63_metal_dark_wheel="inlay", r63_rim_inlay="inlay")
                colour = {slot:"r71_"+finish+"_"+detail for slot, detail in accent.items()}
                point = _line_point(centre, yaw, x, y)
                _set_actor(rim, wheel_spec, point, yaw, colour, mats)
        parked.append(dict(id=uid, body=spec["id"], plate=body["material_overrides"][PLATE],
                           offset_td_m=[dt,dd], heading_deg=aim, paint=paint, rim=wheel))
    if len({a["plate"] for a in parked}) != len(parked):
        raise ValueError("Duplicate dealer plate")
    eye = _xy(-72.19, -27.72)
    target = _xy(-66.35, -21.66)
    e, n = target[0]-eye[0], target[1]-eye[1]
    ref = next(c for c in scene["cameras"] if c["id"]=="SaloonSide")
    scene["cameras"].append(dict(
        ref, id="LotCars", position_en_m=[*eye, 0.], height_above_surface_m=1.74,
        bearing_deg=degrees(atan2(e,n))%360., pitch_deg=degrees(atan2(-.726, hypot(e,n))),
        hfov_deg=69., focus_id="R11_Dealer_04",
        description="Hongda display row, rear trim and the open visitor bay from the aisle",
    ))
    scene["r71_lotcars"] = dict(estimated=True, cars=parked,
                                 meshes=[m["id"] for m in display.values()])
