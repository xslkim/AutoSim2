"""Han's Plaza, the station-facing curtain wall and retail link.

The screen, structural openings and towers retain their original geometry.
Only the podium IGUs change coating. New metalwork is a separate opaque
mesh and does not extend onto the pavement. Dimensions are scenic estimates.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from ...mesh_builder import MeshBuilder
from .a1_r09_curtain import LEVELS, _edges
from .a1_r09_storefront import _Face
from .a1_r13_mall import GLASS, IGU, SEAM, _xy
from .a1_r31_podium import GLASS as WEST_GLASS, FRONT as WEST_LINE
from .roads_streetscape import RJ_ORIGIN, RJ_BRG

BODY = "R42_PodiumMetal"
_BANDS = ("r42_clear", "r42_lowiron", "r42_cool", "r42_ceramic", "r42_storm")
_MATTE = "r42_mullion"
_WASH = "r42_brush"
_EDGE = "r42_bead"
_TEA = "r42_copper"
_LEAF = "r42_graphite"
_CHALK = "r42_ivory"
_ASH = "r42_ash"
_LIGHT = "r42_shelf_lamp"
_TRIM = "r42_glaze_bead"
_ANGLE = np.radians(RJ_BRG)
_BASIS = np.array([[np.sin(_ANGLE), np.cos(_ANGLE)], [np.cos(_ANGLE), -np.sin(_ANGLE)]])


def _materials(scene, folder):
    mats = scene["materials"]
    # Subtle bowed glass. The broad distortion tapers into the pressure
    # rail on all four edges. Each panel has the original full 0-1 UVs.
    axis = (np.arange(128) + .5) * np.pi / 128
    u, v = np.meshgrid(axis, axis)
    norms = []
    for i, (bow, tilt, ripple) in enumerate(((.012, -.003, .0018), (-.009, .004, .0022),
                                               (.0075, -.0065, -.0025), (.018, .001, .003))):
        # Gradients of a smooth, clamped plate. Opposing panels carry
        # slightly different deflections; the reflected scene stays dynamic.
        x = bow*np.sin(2*u)*np.sin(v)**2 + tilt + ripple*np.cos(3*u+v)
        y = bow*.77*np.sin(2*v)*np.sin(u)**2 + ripple*np.sin(2*v-u)
        arr = np.stack((x, y, np.sqrt(1.-x*x-y*y)), axis=2)
        key = f"r42_heat_glass_{i}_nrm"
        rel = f"textures/{key}.png"
        Image.fromarray(np.rint((arr+1.)*127.5).astype(np.uint8)).save(folder/rel)
        scene["textures"].append(dict(id=key, path=rel, srgb=False, source="generated"))
        norms.append(key)
    for key, (color, alpha, metal, rough, spec, normal) in zip(_BANDS, (
        ([.473, .650, .727], .424, .461, .103, .843, 0),
        ([.564, .686, .724], .408, .419, .092, .812, 1),
        ([.363, .543, .666], .467, .482, .128, .865, 2),
        ([.524, .632, .678], .519, .528, .164, .743, 3),
        ([.324, .470, .553], .485, .413, .144, .848, 1),
    )):
        mats[key] = dict(mats[IGU], base_color=color, opacity=alpha, metallic=metal,
                         roughness=rough, specular=spec, normal_texture_id=norms[normal])
    for key, color, metal, rough in (
        (_MATTE, [.124, .169, .191], .47, .322),
        (_WASH, [.428, .476, .492], .74, .269),
        (_EDGE, [.706, .746, .751], .76, .204),
        (_TEA, [.452, .282, .158], .584, .294),
        (_LEAF, [.068, .132, .123], .282, .392),
        (_CHALK, [.766, .743, .664], .272, .376),
        (_ASH, [.301, .185, .126], .097, .49),
        (_TRIM, [.046, .052, .064], .125, .57),
    ):
        mats[key] = dict(mats[SEAM], base_color=color, metallic=metal,
                         roughness=rough, specular=.487)
    mats[_LIGHT] = dict(mats["foyer_ceiling_warm"], base_color=[.98, .92, .796],
                        emissive_color=[1., .882, .664], emissive_strength=1.24)


def _coat(spec, folder):
    """Keep the complete position, winding, normal and UV streams intact."""
    text = (folder/spec["obj_path"]).read_text("utf8")
    head, *chunks = text.split("\nusemtl ")
    groups = dict(c.split("\n", 1) for c in chunks)
    if list(groups) != spec["materials"] or len(chunks) != len(groups):
        raise ValueError("Unexpected glazing slots")
    block = groups[IGU]
    pos = head.split("\nv ", 1)[1].split("\nvt ", 1)[0].replace("\nv ", " ")
    vertices = np.fromstring(pos, sep=" ").reshape((-1, 3)) * .01
    vertices[:, :2] = (vertices[:, :2]-RJ_ORIGIN) @ _BASIS
    lines = block.strip().splitlines()
    faces = np.fromstring(block[2:].replace("\nf ", " ").replace("/", " "),
                          dtype=np.int32, sep=" ").reshape(-1, 2, 3, 3)
    panes = vertices[faces[:,:,:,0]-1]
    if not (np.array_equal(panes[:, 0, 0], panes[:, 1, 0]) and
            np.array_equal(panes[:, 0, 2], panes[:, 1, 1])):
        raise ValueError("Expected paired IGU triangles")
    split = {name: [] for name in (IGU, *_BANDS)}
    for i, pair in enumerate(panes):
        p = pair.reshape((-1, 3))
        s, r, z = .5*(p.min(axis=0)+p.max(axis=0))
        horizontal = np.ptp(p[:, 0]) > .05
        tint = IGU
        if z > 4.42:
            # Wider groups on the main wings, the link one tone darker.
            # The bronze reflection at the centre has a few clear patches.
            zone = 0 if r < 40. else 1 if r < 42. else 2 if r < 45. else 3
            col = round((s if horizontal else r)*.843)
            level = int(np.searchsorted(LEVELS[1:], z))
            pattern = (col*17+level*31+zone*5) % 19
            if zone <= 1 and horizontal:
                plate = (0, 1, 0, 2, 0, 0, 1, 0, 2)[(col//3+level)%9]
                if 35.1 < s < 51.6 and level > 0:
                    plate = 1 if col % 5 else 0
                if pattern in (0, 6, 13):
                    plate = 3 if z > 8.8 else 2
            else:
                plate = (2, 0, 2, 4, 2, 2, 1)[(col//2+zone+level)%7]
                if pattern in (1, 15):
                    plate = 0
            tint = _BANDS[plate]
        split[tint].extend(lines[2*i:2*i+2])
    count = sum(len(split[k])//2 for k in _BANDS)
    expected = 714 if spec["id"] == GLASS else 124
    if count != expected:
        raise ValueError(f"Unexpected IGU count {spec['id']} {count}")
    groups.update({k: "\n".join(rows) for k, rows in split.items()})
    materials = [key for key, data in groups.items() if data]
    out = head + "".join(f"\nusemtl {key}\n{groups[key].rstrip()}" for key in materials)
    path = f"meshes/{spec['id']}_r42.obj"
    (folder/path).write_text(out+"\n", encoding="utf8", newline="\n")
    spec.update(obj_path=path, materials=materials)
    return count


def _cap(f, t, z, top, primary, advance=0.):
    # Extruded folded aluminium. Viewer is at negative depth, so the
    # skin has a bright bevel, a narrow face and a receding dark cheek.
    half, lip = (.037, .085) if primary else (.024, .059)
    def p(x,d,h):
        return (*f.at(t+x,-d-advance), h)
    section = ((-half,.017),(-half,lip-.012),(-half+.012,lip),
               (half-.009,lip),(half,lip-.009),(half,.017))
    for (x,d),(y,e),mat in zip(section,section[1:],(_MATTE,_EDGE,_WASH,_MATTE,_TRIM)):
        f.mb.add_quad(p(y,e,z),p(x,d,z),p(x,d,top),p(y,e,top),mat)


def _tower_feet(mb):
    # Use the inherited panel cuts, including both changes of curtain depth.
    # The caps are behind the screen supports and name rails.
    for line, grid, side in (
        (39.70,_edges(29.,(39.,9),(53.,12),(59.8,6)),False),
        (41.19,_edges(59.8,(62.2,2),(79.8,15),(93.,11)),False),
        (93.,_edges(41.19,(58.,14))[:7],True),
        (43.8,_edges(11.60,(29.,14)),False),
    ):
        f=_Face(mb,_xy,RJ_BRG,line,side)
        low = line == 43.8
        base,top = (4.448,11.745) if low else (5.089,20.571)
        floors=(4.325,8.,11.8) if low else LEVELS
        for i,t in enumerate(grid[1:-1]):
            _cap(f,t,base,top,i%4==2)
        # Spandrel curb with one pressure rail per storey and a thin
        # shadow groove. The low wing already has a raised slab cover.
        for level in floors[:-1]:
            for j in range(0,len(grid)-1,3):
                a,b=grid[j],grid[min(j+3,len(grid)-1)]
                face=(a+b)/2
                width=b-a-.026
                f.box(face,-.039,level+.211,width,.081,.051,_MATTE,True)
                f.box(face,-.086,level+.262,width-.018,.025,.032,_EDGE,True)
                f.box(face,-.025,level+.314,width,.044,.026,_WASH,True)
        # Pair of gaskets at the intermediate IGU joints. Retain the
        # inherited backer, flashings and visible panel aperture.
        for lo, hi in zip(floors, floors[1:]):
            pitch=(hi-lo-.354)/3.
            for row in (1,2):
                z=lo+.335+row*pitch
                a,b=grid[0]+.04,grid[-1]-.04
                f.box((a+b)/2,-.034,z-.021,b-a,.031,.042,_WASH,True)
    f=_Face(mb,_xy,RJ_BRG,WEST_LINE)
    for a,b,count in ((-16.94,-9.44,6),(-9.44,.14,8),(.14,11.526,9)):
        for i in range(1,count):
            _cap(f,a+(b-a)*i/count,4.458,11.725,i%3==0,.023)


def _returns(mb):
    # Edge cassettes return around the offset east and west corners. Join
    # the existing inner parapets rather than stretching a floating fin.
    for line,x,low,top,hand in (
        (41.19,93.,5.083,20.59,1),(41.19,59.8,5.092,20.572,-1),
        (39.70,59.8,5.112,20.592,1),(39.70,29.,5.083,20.592,-1),
        (43.8,11.60,4.463,11.73,-1),(43.8,29.,4.462,11.736,1),
        (WEST_LINE,11.526,4.452,11.743,1),(WEST_LINE,-16.94,4.462,11.753,-1),
    ):
        f = _Face(mb,_xy,RJ_BRG,line)
        f.box(x,-.024,low,.115,.167,top-low,_MATTE,True)
        f.box(x+hand*.026,-.117,low+.023,.087,.046,top-low-.046,_WASH,True)
        f.box(x+hand*.055,-.144,low+.042,.023,.021,top-low-.084,_EDGE,True)
        for z in ((8.025,11.636) if top < 12. else (10.26,15.46,20.479)):
            f.box(x,-.119,z-.034,.149,.063,.068,_MATTE,True)
    # S07: a silver return above the covered coffee shop and a dark soffit.
    # This fills only the previously blank part below the R31 ribbon windows.
    f = _Face(mb,_xy,RJ_BRG,29.,True)
    f.box(41.745,.059,5.088,4.051,.116,6.871,_TRIM,True)
    for i in range(4):
        t=39.72+(i+.5)*1.011
        for j in range(6):
            z=5.102+j*1.138
            f.box(t,.154,z,.993,.09,1.119,_CHALK if j!=4 else _WASH,True)
    for j in range(6):
        f.box(41.742,.208,5.096+j*1.138,4.049,.069,.032,_WASH,True)
    # Sloping blades below the strip window. No new opening in the wall.
    for i in range(5):
        f.box(42.759,.255,10.838+.195*i,1.94,.154,.047,_MATTE,True)
        f.box(42.759,.338,10.862+.195*i,1.918,.031,.029,_EDGE,True)
    for y in (39.788,41.733,43.673):
        f.box(y,.237,5.122,.089,.109,6.765,_WASH,True)
    # Treat the set-back edge at the lower connector as a short reveal.
    f=_Face(mb,_xy,RJ_BRG,11.60,True)
    for i in range(3):
        for j in range(6):
            f.box(44.187+.736*i,.035,4.444+j*1.203,.722,.039,1.18,
                  _WASH if j in (2,5) else _MATTE,True)
    # East-facing service wing. Keep the R22 ribbon openings completely
    # clear. Cast varying, fine vertical shadows into the solid upper band.
    f=_Face(mb,_xy,RJ_BRG,93.,True)
    pitch=(77.-(41.19+6*(58.-41.19)/14.))/18
    for i in range(18):
        y=77.-(i+.5)*pitch
        f.box(y,-.536,20.431,pitch-.016,.148,.096,_WASH,True)
        if i in (3,4,5,12,13):
            for j in range(3):
                t=y+pitch*(j-1)/3
                f.box(t,-.534,15.92,.029,.186,4.457,_WASH,True)
                f.box(t,-.633,15.95,.048,.035,4.408,_EDGE,True)
        else:
            f.box(y+.5*pitch,-.502,15.938,.031,.092,4.434,_MATTE,True)
    f.box(48.468,-.556,5.202,.064,.243,15.201,_WASH,True)
    f.box(48.468,-.692,5.307,.054,.042,14.97,_EDGE,True)


def _store(f, a, b, head, depth, material, count, strip, divider):
    """Store-specific valance, acoustic underside and screened transoms.

    This is glazing in front of display rooms, not an entrance. All
    suspended parts stay above the extant horizontal split at z=3.16 m.
    """
    c, width = (a+b)*.5, b-a
    step = width/count
    box=f.box
    box(c,-.5*depth,head+.014,width-.008,depth+.034,.093,_MATTE,True)
    box(c,-depth-.024,head+.057,width,.054,.299,_TRIM,True)
    box(c,-depth-.058,head+.331,width-.016,.066,.053,_WASH,True)
    for i in range(count):
        x=a+(i+.5)*step
        box(x,-depth-.062,head+.077,step-.016,.041,.239,material,True)
        box(x,-depth-.072,head+.046,step-.017,.036,.025,strip,True)
        for j in range(3):
            t=-.22*depth-j*.273*depth
            box(x,t,head-.019,step-.024,.074,.034,divider if j!=1 else _ASH,True)
        if i%3 == 1:
            box(x,-depth*.332,head-.027,step*.68,.051,.044,_LIGHT,True)
        # Service transoms retain their original pane and dark gaskets.
        if divider==_ASH and i not in (0,count-1):
            for j in range(5):
                box(x,.165,3.219+.116*j,step-.051,.112,.042,_ASH,True)


def _retail(mb):
    link = _Face(mb,_xy,RJ_BRG,43.80)
    west = _Face(mb,_xy,RJ_BRG,WEST_LINE)
    # Stagger head heights and pull-backs at the connector and the bookshop.
    _store(link,11.851,20.272,3.588,.567,_CHALK,6,_TEA,_WASH)
    _store(link,20.871,28.681,3.441,.816,_LEAF,6,_EDGE,_ASH)
    _store(west,.762,11.354,3.523,.663,_TEA,9,_LIGHT,_MATTE)
    _store(west,-16.742,-10.109,3.635,.474,_MATTE,6,_WASH,_TEA)
    # The connector has a thick central pier between two shop windows.
    # Add turned bronze outer corners and a run of narrow timber fingers.
    for t,d,top,mat in ((11.735,-.225,3.853,_CHALK),
                         (20.55,-.229,3.774,_TEA),(28.865,-.221,3.733,_LEAF)):
        width=.434 if t==20.55 else .211
        link.box(t,d,.483,width,.071,top-.483,mat,True)
        link.box(t,d-.004,.398,width+.019,.076,.085,_MATTE,True)
        for j in (-1,0,1):
            link.box(t+j*.32*width,d-.047,.556,.023,.035,top-.725,
                     _ASH if mat==_TEA else _WASH,True)
    # Narrow bronze wedges in the solid corner cladding beside the main
    # red gate. Preserve the service opening, projecting lintel and toe.
    front = _Face(mb,_xy,RJ_BRG,41.45)
    for x in (80.437,81.721,83.005,89.391,90.675,91.959):
        for k in range(3):
            front.box(x-.416+.061*k,-.102,.319,.021,.122,3.587,
                      _WASH if k==1 else _TEA,True)
        front.box(x,-.088,3.888,1.236,.077,.065,_WASH,True)
    for x in (84.435,87.963):
        front.box(x,-.096,.312,.114,.155,3.593,_MATTE,True)
        front.box(x,-.186,.385,.062,.032,3.472,_EDGE,True)
    # A thin metal kick strip on fixed glass bays. Clear of both lobbies.
    for face,a,b,y in ((front,30.001,38.72,-.091),(front,53.37,61.89,-.089),
                       (west,.484,11.392,-.086),(west,-16.701,-9.712,-.084)):
        face.box((a+b)*.5,y,.272,b-a,.104,.057,_MATTE,True)
        face.box((a+b)*.5,y-.058,.314,b-a-.018,.025,.021,_EDGE,True)


def finish_podium(scene, folder):
    if scene.get("r42_podium"):
        return
    root=Path(folder)
    specs = {v["id"]:v for v in scene["custom_meshes"]}
    if BODY in specs:
        raise ValueError("R42 podium actor present")
    _materials(scene,root)
    panes={k:_coat(specs[k],root) for k in (GLASS,WEST_GLASS)}
    mb=MeshBuilder(BODY)
    _tower_feet(mb)
    _returns(mb)
    _retail(mb)
    if len(mb.materials_used)>60 or any(scene["materials"][key]["translucent_glass"]
                                      for key in mb.materials_used):
        raise ValueError("R42 requires opaque trim")
    base=next(v for v in scene["buildings"] if v.get("mesh_id")=="R31_Podium")
    obj=f"meshes/{BODY}.obj"
    mb.export_obj(root/obj)
    scene["custom_meshes"].append(dict(id=BODY, category="building", source="generated",
                                       obj_path=obj, materials=mb.materials_used))
    scene["buildings"].append(dict(base,id=BODY,mesh_id=BODY,tags=["hans_plaza",BODY]))
    for key,seq in (("r42_meshes",(GLASS,WEST_GLASS,BODY)),("nanite_meshes",(BODY,)),
                    ("r09_import_normals",(BODY,))):
        targets=scene.setdefault(key,[])
        targets.extend(n for n in seq if n not in targets)
    scene["r42_podium"]=dict(panes=panes,triangles=mb.triangle_count,store_canopies=4)
