"""Two small winter moments outside the mall, using the existing A1 cast.

The positions and poses are scenic estimates. Local +X is forward and +Y is
left. R30's head assets already carry the initial gaze and neck pitch. This
pass adds independent pivots, but never adds the new people to a traffic rig.
"""

from math import cos, radians, sin
from pathlib import Path

from . import a1_r12_clothing as cut
from . import a1_r14_commuters as people
from . import a1_r16_ped as tailor
from . import a1_r16_rider as rig
from . import a1_r18_coats as winter
from . import a1_r23_visitors as shop
from .a1_r27_costume import _pipe
from .a1_r33_scooters import _phone
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point


_M = people.MeshBuilder
_GROUND = .16
_GLOVE = rig.GLOVE
# Role, s/r in metres, body turn relative to Rongjing, scale, clothing cut,
# existing head, coat finish, forward lean, and allowable head angle deltas.
_CAST = (
    ("MeetGuest", 30.60, 21.30, 202., .977, 0, "Exit", "r33_r18_brick", -2., (-19, 4), (-5, 7)),
    ("MeetGuide", 29.42, 21.09, 4., 1.045, 2, "Takeaway", "r33_r18_night", -3., (-10, 14), (-6, 4)),
    ("MeetCycle", 60.17, 18.405, -106., .972, 1, "Reader", "r33_r16_sand", -11., (-11, 14), (-6, 6)),
)


def _leg(p, shoe, d, hip, a, b, turn, trouser):
    """A continuous low-resolution trouser from hip to sneaker."""
    x0, y0 = 0., .094*d
    knee = (.051+a*.39, d*.052+b*.52)
    rows = []
    for z, rx, ry, crease in (
        (.108,.046,.053,.004), (.122,.056,.056,.005), (.151,.055,.053,-.005),
        (.179,.051,.052,.005), (.269,.056,.053,.0), (.342,.065,.063,-.009),
        (.431,.063,.064,.003), (.478,.062,.061,-.003), (.499,.064,.064,.006),
        (.528,.067,.065,.0), (.615,.076,.067,-.004), (.742,.085,.077,.0),
        (.846,.091,.085,.0), (hip+.013,.092,.087,.0),
    ):
        above = z > .5
        t = (z-.5)/(hip-.5) if above else (.5-z)/.422
        x = knee[0]*(1.-t) + t*(x0 if above else a)
        y = knee[1]*(1.-t) + t*(y0 if above else b)
        rows.append((z, x+crease, y, rx, ry))
    cut._cloth(p, trouser, rows, n=14)
    people._append(p.mb, shoe, (a, b, .078), yaw=turn)


def _sleeve(p, coat, start, elbow, cuff, trim):
    """Orient two short tapered shells around the actual elbow and wrist."""
    for top, a, b in ((True, start, elbow), (False, elbow, cuff)):
        out = _M()
        arm = shop._part(out)
        length = .305 if top else .259
        sections = (
            ((-.338,.036),(-.324,.051),(-.297,.056),(-.252,.059),
             (-.231,.054),(-.215,.059),(-.164,.062),(-.072,.073),
             (-.025,.074),(.006,.066),(.027,.049),(.042,.023)) if top else
            ((-.244,.043),(-.216,.048),(-.194,.045),(-.168,.052),
             (-.105,.054),(-.056,.055),(-.039,.052),(-.015,.056),
             (.011,.052),(.031,.036),(.04,.019)))
        cut._cloth(arm, coat, [(z, .002*sin(91.*z), 0., r, r*.923) for z,r in sections], n=14)
        if not top:
            cut._cloth(arm, trim, [(-.268,0.,0.,.034,.033),(-.262,0.,0.,.039,.036),
                                   (-.237,0.,0.,.044,.041),(-.232,0.,0.,.043,.041)], n=14)
        rig._pose_limb(p.mb, out, a, b, length)


def _warm_drink(p, x, y, z, side, sleeve):
    """An unbranded paper cup grasped sideways across the corrugated sleeve."""
    shop._cup(p.mb, x, y, z, sleeve)
    palm = (x-.018, y+side*.053, z+.058)
    wrist = (x-.079, y+side*.063, z+.037)
    p.link(_GLOVE, wrist, palm, .032, .037, 10)
    for j in range(4):
        h = z+.032+.017*j
        _pipe(p, _GLOVE, [(x-.021,y+side*.047,h), (x+.014,y+side*.047,h+.003),
                           (x+.039,y+side*.026,h+.005), (x+.045,y+side*.009,h+.008)], .009, 6)
    p.link(_GLOVE, (x-.032, y+side*.041, z+.077), (x-.046, y-side*.013, z+.098), .017, .011, 8)
    return wrist


def _guest(p):
    # A weighted right arm with the bag in the gravity frame. The left
    # hand already has a drink, avoiding a second arm pointing in reply.
    cup = _warm_drink(p, .358, .119, 1.183, 1, winter.PAPER)
    parcel = _M()
    craft = shop._part(parcel)
    winter._bag(craft)
    # Folded cuff and crimped lower gusset. Keep the broad faces unprinted.
    for d in (-1, 1):
        for y0, z0, y1, z1 in ((.055, -.319, .053, -.298), (.073, -.588, .072, -.58)):
            x, y = .026, -.225
            sheet = [(x+dx, y+d*dy, z) for dx,dy,z in (
                (-.161,y0,z0), (.161,y0,z0), (.161,y1,z1), (-.161,y1,z1))]
            parcel.add_quad(*sheet, winter.SEAM, flip=d>0)
    people._append(p.mb, parcel, (.04, -.074, .941))
    palm = (.067, -.3, .746)
    wrist = (.042, -.282, .806)
    p.link(_GLOVE, wrist, palm, .034, .032, 10)
    for j in range(4):
        x = .039+j*.017
        _pipe(p, _GLOVE, [(x,-.312,.754), (x,-.31,.728), (x,-.294,.721),
                           (x,-.285,.736)], .009, 6)
    p.link(_GLOVE, (.087,-.289,.773), (.102,-.284,.736), .015, .011, 8)
    return ((.074, .245, 1.102), cup), ((-.011, -.248, 1.076), wrist)


def _guide(p):
    # A low open hand indicating the bus stop, in front of the companion.
    # Follow the line of the forearm instead of bending at a right angle.
    wrist = (.449,.412,1.365)
    palm = (.522,.445,1.399)
    p.link(_GLOVE, wrist, palm, .032, .036, 10)
    for i in range(4):
        x, y, z = palm
        dy = (i-1.5)*.016
        length = (.064,.079,.087,.073)[i]
        _pipe(p, _GLOVE, [(x-.019, y+dy, z-.013), (x+.014, y+dy, z+.003),
                           (x+length*.69,y+dy*1.19+.011,z+.023),
                           (x+length,y+dy*1.38+.013,z+.025-i*.002)], .0095, 6)
    p.link(_GLOVE, (.493,.421,1.384), (.53,.392,1.429), .016, .011, 8)
    # Other hand touching the opposite bag strap.
    p.oval(_GLOVE, .163,-.071,1.196,.038,.044,.042,10)
    p.link(_GLOVE, (.191,-.141,1.151), (.164,-.08,1.188), .034,.037,10)
    return ((.207,.352,1.211), wrist), ((.108,-.223,1.106), (.192,-.138,1.157))


def _cycle(p, s, r, turn, scale):
    # Centre of the exposed outer grip on the existing yellow R17_Curb_2_6.
    # The bike's own transform and the painted parking box remain untouched.
    a = radians(turn)
    ds, dr = 59.926-s, 18.001-r
    x = (ds*cos(a)+dr*sin(a))/scale
    y = (ds*sin(a)-dr*cos(a))/scale
    z = (1.168-_GROUND)/scale
    # Follow the outer grip's sweep back towards the saddle. Keep the glove
    # outside the rubber, with contact along the curved pads of four fingers.
    def at(t, u, h):
        return (x+.669*t+.743*u, y+.743*t-.669*u, z-.012*t+h)

    palm = at(0., -.017, .055)
    wrist = x-.081, y+.021, z+.059
    p.link(_GLOVE, wrist, palm, .033,.032,10)
    for i in range(4):
        t = (i-1.5)*.017
        _pipe(p, _GLOVE, [at(t,-.018,.042), at(t,.007,.031),
                           at(t,.024,.019), at(t,.03,.003), at(t,.028,-.011)], .0092, 6)
    p.link(_GLOVE, at(-.016,-.028,.04), at(-.034,-.034,-.008), .013,.011,8)
    # Phone in the other hand. Use the R33 case, thumb and original wrist
    # frame with a higher presentation angle for a standing user.
    device = _M()
    contact = _phone(device)
    shift = (.281, .01, .072)
    people._append(p.mb, device, shift)
    right = tuple(x+y for x,y in zip(contact, shift))
    return ((.174,.251,1.091), wrist), ((.17,-.25,1.112), right)


def _make(role, s, r, turn, scale, style, lean):
    # Reuse the existing R14 coat and shoes. Omit the dense face, hair and
    # walking limbs. The three heads already exist in the R30 library.
    parts = people._parts(style, neck_fit=True)
    torso = parts["torso"]
    torso._faces_by_mat = {m:v for m,v in torso._faces_by_mat.items() if not m.startswith("r14_")}
    tailor._jacket(torso, style)
    people.share_smooth_vertices(torso)
    tailor._compact(torso)
    body, extra = _M(), _M()
    p = shop._part(extra)
    hip = .929 if role == "MeetCycle" else .936
    people._append(body, torso, (0., 0., hip), pitch=lean)
    if role == "MeetGuest":
        hands = _guest(p)
        feet = ((.093, .108, 6.), (-.063, -.152, -17.))
    elif role == "MeetGuide":
        hands = _guide(p)
        feet = ((-.104,.135,23.), (.123,-.111,-7.))
        # A soft standing collar tucked beneath the tilted jaw.
        cut._cloth(p, cut.RED, [(1.395,.019,0.,.115,.108),
                                (1.431,.018,0.,.104,.099),
                                (1.453,.018,0.,.098,.094),
                                (1.47,.013,0.,.093,.09),
                                (1.483,.011,0.,.077,.076)], n=18)
    else:
        hands = _cycle(p, s, r, turn, scale)
        feet = ((.129,.11,11.), (-.073,-.079,-5.))
    a = radians(lean)
    for (name,d), (elbow,wrist), foot in zip(shop.SIDES, hands, feet):
        start = (-.453*sin(a), d*.201, hip+.453*cos(a))
        _sleeve(p, tailor.COATS[style], start, elbow, wrist, cut.WEB)
        _leg(p, parts["shoe"+name], d, hip, *foot, cut.DENIM if style==0 else cut.JEANS)
    people.rig._smooth(extra)
    people.share_smooth_vertices(extra)
    people._append(body, extra, (0.,0.,0.))
    # Compact unused face UVs without disturbing the continuous coat charts.
    uv, order = [], {}
    for group in body._faces_by_mat.values():
        for i, tri in enumerate(group):
            for _,t,_ in tri:
                if t not in order:
                    uv.append(body._uvs[t-1])
                    order[t] = len(uv)
            group[i] = tuple((v,order[t],n) for v,t,n in tri)
    body._uvs = uv
    return body, [-.535*sin(a), 0., hip+.535*cos(a)]


def finish_meeting(scene, folder):
    """Install three bodies and independently rotatable R30 head instances."""
    if scene.get("r36_meeting"):
        return
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    records = []
    for role, s, r, turn, scale, style, source, dye, lean, yaw, pitch in _CAST:
        body, pivot = _make(role, s, r, turn, scale, style, lean)
        uid = "R36_"+role
        body.name = uid
        rel = f"meshes/{uid}.obj"
        slots = body.materials_used
        if len(slots)>60 or not set(slots) <= mats.keys():
            raise ValueError(f"Invalid R36 clothing slots for {role}")
        body.export_obj(Path(folder)/rel)
        scene["custom_meshes"].append(dict(id=uid, category="prop", obj_path=rel,
                                           source="generated", materials=slots))
        for key in ("r36_meshes", "r09_import_normals"):
            scene.setdefault(key, []).append(uid)
        bearing = (RJ_BRG+turn) % 360.
        origin = [*_line_point(RJ_ORIGIN, RJ_BRG, s, r), _GROUND]
        x, y, z = [q*scale for q in pivot]
        point = [*_line_point(origin[:2], bearing, x, -y), origin[2]+z]
        common = dict(category="props", kind="mesh", bearing_deg=bearing, pitch_deg=0.,
                      roll_deg=0., size_m=[scale]*3, cast_shadow=True, source="generated")
        clothing = {m:"r33_"+m for m in slots if "r33_"+m in mats}
        clothing[tailor.COATS[style]] = dye
        scene["props"].append(dict(common, id=uid, mesh_id=uid, position_en_m=origin,
                                   material=slots[0], material_overrides=clothing, tags=["R36_Meet"]))
        head = f"R30_{source}_head"
        head_slots = specs[head]["materials"]
        change = {f"r14_face_{style}": f"r33_dermis_{style}"}
        if role == "MeetGuest":
            change.update(r18_rust="r33_r18_spruce", r18_oat="r33_r18_night")
        elif role == "MeetCycle":
            change.update(r18_oat="r33_r18_rust")
        if not change.keys() <= set(head_slots) or not set(change.values()) <= mats.keys():
            raise ValueError(f"Invalid R30 neck binding on {role}")
        head_id = uid+"_head"
        scene["props"].append(dict(common, id=head_id, mesh_id=head, position_en_m=point,
                                   material=head_slots[0], material_overrides=change, tags=["R36_Head"]))
        records.append(dict(id=uid, body_id=uid, head_id=head_id, role=role,
                            pivot_en_m=point, pivot_local_m=pivot, scale=scale,
                            bearing_deg=bearing, pitch_deg=0., roll_deg=0.,
                            yaw_range_deg=list(yaw), pitch_range_deg=list(pitch)))
    scene["r36_meeting"] = records
    scene["r30_waiters"].extend(records)
