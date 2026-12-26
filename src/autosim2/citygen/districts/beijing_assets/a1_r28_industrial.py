"""Low workshops on the far side of Hongda, in Rongjing-local metres.

The low light-coloured parapets and upper strip windows follow the profiles
in P03a/b and S02. The yard, bays and secondary roof equipment are inferred.
Keep the north showroom in S11, both streets and the main plaza unchanged.
"""
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r15_district import far_tree
from .a1_r18_skyline import _Frame
from .a1_r25_citywall import _Face
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, bearing_unit_en, bearing_right_en


_ID = "R28_HongdaWorks"
_TREES = "R28_YardTrees"
_BASE = "beijing_etown_buildings"
_PALE, _WARM = "r28_panel", "r16_limestone"
_ZINC, _CAP = "r22_hans_flash", "metal_silver_clad"
_DARK, _SILL = "portal_metal_dark", "r16_basalt"
_STRIP, _BRONZE = "r23_workshop_glass", "r23_bronze_igu"
_PLAIN = "white_plaster_aged"

# Selection boxes enclose complete original parcels, including canopies,
# curtain walls and roof hardware. No material-only or face-index selection.
# The existing showroom roof reaches r=-113, but extends west of s=217.
# Test whole triangles so its edge and the long approach strips survive.
_PARCELS = (
    (187,249,34.3,117), (187,191,81,130), (250,292,29,66),
    (259,318,130,164),
    (295,336,71,124), (240,279,163,219), (249,296,232,284),
    (222,266,291,346), (191.61,249,350,398),
    (217,255,-166,-110.2), (255,316,-86,-42),
    (320,383,141,195), (337,377,43,106),
)
_CUT = {
    _BASE: range(len(_PARCELS)),
    "R16_Campus": (0,2,3),
    "R16_Campus_Glass": (0,2,3),
    "R18_Skyline": (4,6),
    "R25_Citywall": (8,10,12),
}


def _trim(spec, root):
    """Compact the kept OBJ, preserving original normals, UVs and slot order."""
    name = spec["id"]
    header, *groups = (root/spec["obj_path"]).read_text("utf8").split("\nusemtl ")
    raw = header[header.index("\nv "):].split("\nvt ", 1)[0]
    pts = np.fromstring(raw.replace("\nv ", " "), sep=" ").reshape(-1,3)
    axes = np.array([bearing_unit_en(RJ_BRG), bearing_right_en(RJ_BRG)])
    s, r = ((pts[:,:2]*.01 - RJ_ORIGIN) @ axes.T).T
    # A vertex can belong to both parts of the L-shaped planting strip.
    inside = np.zeros(len(s), dtype=np.uint32)
    for k in _CUT[name]:
        a,b,c,d = _PARCELS[k]
        inside[(s>a)&(s<b)&(r>c)&(r<d)] |= 1<<k
    retained = [header]
    removed = 0
    for group in groups:
        mat, body = group.split("\n",1)
        lines = body.splitlines()
        faces = np.fromstring(body.replace("f ", " ").replace("/", " "),
                              dtype=np.int32, sep=" ").reshape(-1,3,3)[:,:,0]-1
        if len(lines)!=len(faces):
            raise ValueError("Expected triangular MeshBuilder OBJ: "+name)
        drop = np.bitwise_and.reduce(inside[faces], axis=1)!=0
        if drop.any() and mat in ("asphalt_road","road_marking_white","road_marking_yellow"):
            raise ValueError("Street crossed the workshop selection")
        removed += int(drop.sum())
        if not drop.all():
            retained.append(mat+"\n"+"\n".join(l for l,cut in zip(lines,drop) if not cut))
    if not removed:
        raise ValueError("Missing former campus geometry in "+name)
    mesh = MeshBuilder(name)
    _retain(mesh, "\nusemtl ".join(retained), Counter())
    path = "meshes/"+name+"_r28.obj"
    mesh.export_obj(root/path)
    spec.update(obj_path=path, materials=mesh.materials_used)


def _works(mb, s, r, length, width, height, phase, near=False):
    """Two-storey work bays with strip glazing high above the loading apron."""
    f = _Frame(mb,s,r,RJ_BRG)
    skin = (_PALE, _PLAIN, _WARM, _PALE)[phase%4]
    f.box(0,0,-.064,length+2.4,width+2.4,.214,"curb_granite")
    f.box(0,0,.15,length-.54,width-.54,height-.15,skin)
    f.box(0,0,height,length+.11,width+.11,.174,_ZINC)
    f.box(0,0,height+.174,length+.23,width+.23,.094,_CAP)
    # Two landmark elevations face the intersection. Returns stay quieter.
    for side in range(4):
        wall = _Face(f,side,length,width)
        t = wall.span
        box = wall.box
        front = side==1 or side==(2 if r>0 else 0)
        n = max(2,round(t/6.45))
        pitch = (t-.64)/n
        box(0,-.103,.15,t-.04,.34,.581,_SILL)
        box(0,-.12,height-.874,t+.029,.33,.871,skin)
        if not front:
            box(0,-.12,.731,t-.054,.33,height-1.61,skin)
            for j in range(1,n):
                box(t*(j/n-.5),.036,.73,.24,.16,height-1.6,_PLAIN)
            continue
        # Each long wall has a clerestory and a lower run of smaller lights.
        low = 1.52+.19*(phase%3)
        high = height-2.47-.16*(phase%2)
        box(0,-.14,.73,t-.052,.375,low-.73,skin)
        box(0,-.136,low+1.28,t-.047,.372,high-low-1.28,skin)
        box(0,-.046,high-.111,t-.017,.284,.108,_CAP)
        for x in (-t*.5+.16,t*.5-.16):
            box(x,-.128,.712,.325,.355,height-1.58,skin)
        for j in range(n):
            x = -.5*t+.32+(j+.5)*pitch
            a,b = x-.5*pitch+.148,x+.5*pitch-.148
            box(x-.5*pitch,-.073,.707,.298,.424,height-1.52,skin)
            wall.glass(a,b,-.091,high,height-.87,
                       _BRONZE if (phase+side)%3 else _STRIP,1,phase+3*j)
            for k in range(1,4 if near else 2):
                z = a+(b-a)*k/(4 if near else 2)
                box(z,-.037,high,.066,.192,height-.87-high,_CAP)
            # Industrial clear wall bays alternate with utility openings.
            door = near and side==1 and j==(phase+1)%n
            if door:
                box(x,.085,.154,3.97,.147,4.019,_DARK)
                box(x,.155,.189,3.57,.073,3.759,_ZINC)
                for k in range(14):
                    box(x,.196,.348+.251*k,3.56,.046,.032,_CAP)
                for sign in (-1,1):
                    box(x+sign*1.907,.188,.146,.171,.298,4.045,_SILL)
                box(x,.815,4.179,4.681,1.862,.169,_ZINC)
                box(x,1.738,4.242,4.712,.095,.153,_CAP)
                for k in range(3):
                    box(x+(k-1)*.94,.205,2.016,.787,.05,.346,_DARK)
            elif (j+phase+side)%4!=1:
                wall.glass(a,b,-.105,low,low+1.28,_STRIP,1,phase+5*j)
                box(x,-.022,low-.067,b-a+.092,.301,.074,_ZINC)
                if near:
                    for k in range(1,4):
                        box(a+(b-a)*k/4,-.055,low,.058,.177,1.28,_DARK)
            else:
                box(x,-.141,low,b-a,.373,1.28,skin)
                if near:
                    box(x,.065,low+.068,1.66,.096,.942,_DARK)
                    for k in range(7):
                        box(x,.121,low+.131+k*.131,1.685,.134,.051,_ZINC)
            if near and (j+side)%3==1:
                px=x-.5*pitch
                mb.add_cylinder(*wall.point(px,.245,.27),.073,.073,height-.241,_ZINC,segments=8)
                for z in (.52,3.89,high-.237):
                    box(px,.174,z,.188,.326,.057,_CAP)
        box(.5*t-.342,-.073,.707,.277,.426,height-1.52,skin)
    # Low parapet, narrow ridge lights and roof plant set back from the edge.
    if phase%3!=1:
        f.plant(.186*length,.16*width,height+.268,7.56,4.18,1.68,_ZINC)
    for k in range(2+phase%2):
        y=width*(.21*k-.27)
        f.box(-.201*length,y,height+.268,.343*length,1.74,.394,_ZINC)
        f.box(-.201*length,y,height+.662,.343*length+.1,1.81,.086,"r16_office_coat")


def _rear(mb,s,r,length,width,n,phase):
    """Retain a smaller, staggered second line of research offices."""
    f = _Frame(mb,s,r,RJ_BRG)
    h=4.45+3.81*n
    f.box(0,0,-.061,length+.28,width+.28,4.511,_SILL)
    f.box(0,0,4.45,length-.71,width-.71,h-4.45,_WARM)
    for side in range(4):
        wall = _Face(f,side,length,width)
        a = wall.span*.5
        skin = (_WARM,_PLAIN,_ZINC)[phase%3]
        for x in (-a+.371,a-.371):
            wall.box(x,-.068,4.45,.775,.578,h-4.43,skin)
        wall.glass(-a+.748,a-.748,-.12,4.45,h,"r23_smoked_igu" if phase%2 else
                   "r25_green_igu",n,phase*3+side)
        for j in range(n):
            wall.box(0,-.063,4.45+3.81*j,a*2-.17,.496,.798,skin)
        wall.box((.34 if side%2 else -.24)*a,-.027,.0,1.474,.661,h+.113,_ZINC)
    f.box(0,0,h,length+.331,width+.331,.532,_PLAIN)
    f.plant(.17*length,.09*width,h+.532,8.6,4.5,2.06,_ZINC)


def _yard(mb,trees):
    """Boundary on the existing tree-lined sidewalk, with two service gates."""
    f = _Frame(mb,0.,0.,RJ_BRG)
    f.box(194.816,78.42,-.061,10.97,81.8,.182,"sidewalk_paver")
    f.box(222.71,74.87,-.063,44.81,15.31,.189,"asphalt_road")
    for lo,hi in ((37.9,69.1),(78.4,101.1),(101.1,113.6),(120.4,129.)):
        n = round((hi-lo)/3.12)
        step=(hi-lo)/n
        for j in range(n):
            y = lo+step*(j+.5)
            f.box(189.58,y,-.06,.49,step-.01,.672,"concrete_light")
            f.box(189.58,y,.612,.55,step-.01,.092,_SILL)
            f.box(189.58,y-step/2,-.068,.491,.387,2.023,_PALE)
            f.box(189.58,y-step/2,1.955,.528,.429,.092,_ZINC)
            if hi>110:
                f.box(189.58,y,.704,.303,step-.19,.822,_PLAIN)
            else:
                for z in (.783,1.702):
                    f.box(189.58,y,z,.091,step-.171,.067,_ZINC)
                for k in range(1,12):
                    f.box(189.58,y+step*(k/12-.5),.801,.049,.046,.942,_CAP)
        if hi!=101.1:  # The next wall section shares the corner post.
            f.box(189.58,hi,-.068,.492,.347,2.021,_PALE)
    # Gate return, inset window and small cantilever over the watch room.
    f.box(193.3,80.38,.12,4.01,3.62,1.119,_SILL)
    f.box(193.3,80.38,1.239,3.92,3.48,1.468,"r16_office_coat")
    for r in (78.62,79.78,80.94,82.10):
        f.box(191.32,r,1.239,.139,.084,1.468,_CAP)
    f.box(193.3,80.38,2.707,4.86,4.39,.308,_PALE)
    f.box(193.3,80.38,3.015,4.94,4.51,.069,_ZINC)
    rng = Random(28251)
    for s,r in ((194.,43.8),(193.7,54.8),(194.6,64.5),(194.,88.3),(193.5,99.2),
                (194.,110.8),(210.,66.),(237.,65.),(254.,70.),(253.,92.),(248.,111.),
                (234.,-96.),(242.,-106.),(239.,-75.),(236.,-58.5),(252.,-53.)):
        far_tree(trees,*f.point(s,r,.12 if s<196 else -.063),
                 rng.uniform(8.83,14.2),rng.uniform(2.43,3.31))


def finish_industrial(scene,folder):
    root = Path(folder)
    specs = {item["id"]:item for item in scene["custom_meshes"]}
    if _ID in specs:
        return
    mb,trees = MeshBuilder(_ID),MeshBuilder(_TREES)
    for i,plot in enumerate(((224.,51.8,46.,20.,8.78),(221.,99.,42.,32.,8.03),
                             (274.,50.2,34.,25.,9.45),(290.,148.,45.,20.,10.38),
                             (315.,96.,29.,36.,10.87),(258.,192.,27.,38.,9.37),
                             (234.,-140.,27.,39.,9.18),(282.,-66.,42.,23.,10.03))):
        _works(mb,*plot,i,near=i<2)
    for i,plot in enumerate(((274.,258.,29.,32.,5),(244.,318.,23.,41.,3),
                             (222.,373.,37.,24.,4),(350.,170.,38.,31.,4),
                             (358.,72.,24.,43.,6))):
        _rear(mb,*plot,i)
    _yard(mb,trees)
    mats=scene["materials"]
    mats[_PALE]=dict(mats[_WARM],texture_tint_linear=[1.15,1.19,1.25],roughness=.673)
    changed=scene.setdefault("r28_meshes",[])
    for name in _CUT:
        _trim(specs[name],root)
        changed.append(name)
    for mesh,group,source in ((mb,"buildings",_BASE),(trees,"vegetation","beijing_trees")):
        if set(mesh.materials_used)-mats.keys() or len(mesh.materials_used)>60:
            raise ValueError("Invalid Hongda material slots")
        path = "meshes/"+mesh.name+".obj"
        mesh.export_obj(root/path)
        scene["custom_meshes"].append(dict(id=mesh.name,obj_path=path,category=specs[source]["category"],
                                           materials=mesh.materials_used,source="generated"))
        actor=next(a for a in scene[group] if a["mesh_id"]==source)
        scene[group].append(dict(actor,id=mesh.name,mesh_id=mesh.name,material_overrides={},
                                 source="generated",tags=["hongda_works"]))
        changed.append(mesh.name)
        scene.setdefault("r09_import_normals",[]).append(mesh.name)
    scene.setdefault("nanite_meshes",[]).append(_ID)
