"""R17. Through tracks and open station portals for the A1 approach.

All dimensions below are in the station's (along line, right, up) frame.
Interior construction / wayside equipment is scenic, not a surveyed layout.
"""
from collections import Counter
from pathlib import Path
from shutil import copyfileobj

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r15_rail import _box, _xy
from .a1_r15_station import FWD, RIGHT, SHELL, ST_CENTER, FRAME, NICKEL, RECESS


BRIDGE = "yizhuang_viaduct"
TREES = "beijing_trees"
DARK = "metal_dark"
STEEL = "metal_silver_clad"
BASE = "concrete_dark"
CAST = "concrete_medium"
STRIP = "r09_mall_line"
WARN = "road_marking_yellow"
CENTRE = 2.12
TOR = 8.24
GAUGE = 1.435


def _local(mb):
    p = np.array(mb._verts)
    p[:,:2] = (p[:,:2]-ST_CENTER) @ np.array([FWD,RIGHT]).T
    return np.round(p,4)


def _cut(mb, mat, reject, count):
    faces = mb._faces_by_mat[mat]
    if np.count_nonzero(reject) != count:
        raise ValueError(f"{mb.name} {mat}: geometry no longer matches the R15 portal")
    mb._faces_by_mat[mat] = [f for f,b in zip(faces,reject) if not b]


def _open_station(mb):
    p = _local(mb)
    # Two 450 mm deep closing walls were occluders for an empty shell.
    # Match all ten triangles per wall including the returns, by dimensions.
    t = np.asarray(mb._faces_by_mat[BASE])[:,:,0]-1
    q = np.abs(p[t])
    walls = np.isclose(np.abs(q[:,:,0]-46.5),.225)
    walls &= (q[:,:,1]==5.5) & np.isin(q[:,:,2],(6.3,12.55))
    _cut(mb,BASE,walls.all(axis=1),20)
    # Raise only the bottom corners of the original lintel and false ceiling.
    # Their per-face normals stay axis-aligned. Leave the channel letters alone.
    for z,new_z in ((12.1,12.34),(12.2,12.424)):
        sel = (p[:,2]==z)&(np.abs(p[:,1])==5.5)&(np.abs(p[:,0])>44.)
        for i in np.flatnonzero(sel):
            mb._verts[i] = (*mb._verts[i][:2],new_z)


def _open_bridge(mb):
    p = _local(mb)
    t = np.asarray(mb._faces_by_mat[DARK])[:,:,0]-1
    q = np.abs(p[t])
    # The old cosmetic rail strips ran 80 mm low and off the new alignment.
    old_rails = (q[:,:,2]>=8.02)&(q[:,:,2]<=8.16)&(q[:,:,1]<3.)
    bars = (np.abs(q[:,:,0]-61.11)<.094)&(q[:,:,1]==5.224)
    bars &= np.isin(q[:,:,2],(9.421,9.506))
    _cut(mb,DARK,old_rails.all(axis=1)|bars.all(axis=1),96+24)
    # Terminate both precast coping runs outside the jamb. Only shorten the
    # last straight extrusion. Lower slab and chamfered soffit remain in place.
    faces = np.asarray(mb._faces_by_mat["r15_rail_coping"])[:,:,0]-1
    ends = np.unique(faces[np.abs(p[faces,0])==57.5])
    for i in ends:
        u,d,z = p[i]
        mb._verts[i] = (*_xy(np.copysign(61.157,u),d),z)


def _portals(mb):
    # Deep shadow pockets on each side, a folded lintel, narrow bright edges
    # and bolted steel cover plates. No member across the vehicle envelope.
    for e in (-1,1):
        _box(mb,e*60.925,0.,12.327,.602,10.438,.125,FRAME)
        _box(mb,e*61.239,0.,12.398,.043,10.452,.048,NICKEL)
        _box(mb,e*61.204,0.,12.302,.069,9.36,.031,DARK)
        for x in range(-4,5):
            _box(mb,e*61.232,x*1.066,12.329,.016,.014,.067,DARK)
        for side in (-1,1):
            # The jamb overlaps the cut end of the parapet by 19 mm.
            _box(mb,e*60.835,side*4.92,7.881,.682,.558,4.502,FRAME)
            _box(mb,e*61.189,side*4.977,9.441,.056,.421,2.891,NICKEL)
            _box(mb,e*61.237,side*5.154,9.452,.057,.038,2.904,STEEL)
            _box(mb,e*61.171,side*4.706,9.448,.042,.107,2.906,DARK)
            _box(mb,e*61.152,side*4.918,9.396,.214,.603,.081,FRAME)
            for z in (9.59,10.493,11.397,12.21):
                _box(mb,e*61.224,side*4.972,z,.023,.422,.029,FRAME)
            _box(mb,e*58.952,side*4.785,8.015,3.109,.391,4.362,DARK)
            for k in range(4):
                _box(mb,e*(57.818+k*.749),side*4.57,8.018,.086,.139,4.353,FRAME)
            for z in (9.081,9.22,11.922):
                _box(mb,e*58.999,side*4.487,z,3.139,.052,.044,NICKEL)
            # Tapered steps of an inspection refuge outside the platform.
            for j in range(7):
                _box(mb,e*(59.59-j*.298),side*4.176,8.016,.296,.757,
                     (j+1)*.191,CAST)
                _box(mb,e*(59.714-j*.298),side*4.17,8.011+(j+1)*.191,
                     .055,.716,.014,WARN)


def _track(mb):
    # Extend the approach slab over the station concourse. Both original ends
    # are at +/-57.5 m. Rail head width 70 mm, gauge measured between faces.
    _box(mb,0.,0.,7.04,115.,9.752,.861,CAST)
    _box(mb,0.,0.,7.901,115.,9.1,.119,BASE)
    for side in (-1,1):
        d = side*CENTRE
        for i in range(770):
            u = -289.75+i*.6493
            _box(mb,u,d,8.019,.248,2.334,.062,CAST)
        for sign in (-1,1):
            rail = d+sign*(GAUGE*.5+.035)
            # Shorter runs avoid thin needle triangles on imported rails.
            for j in range(25):
                u = -280.+20*j
                _box(mb,u,rail,8.08,20.,.144,.025,DARK)
                _box(mb,u,rail,8.105,20.,.024,.09,FRAME)
                _box(mb,u,rail,TOR-.045,20.,.07,.045,NICKEL)
        # Centre cable channel and the lateral maintenance walkway.
        _box(mb,-40.,side*.218,8.022,500.,.402,.186,DARK)
        _box(mb,-40.,side*.229,8.208,500.,.393,.023,NICKEL)
        for a,b in ((-290.,-60.23),(60.23,210.)):
            _box(mb,(a+b)*.5,side*4.214,8.02,b-a,.821,.23,CAST)
            _box(mb,(a+b)*.5,side*3.852,8.25,b-a,.056,.013,WARN)
            _box(mb,(a+b)*.5,side*4.601,8.588,b-a,.19,.103,DARK)
            _box(mb,(a+b)*.5,side*4.579,8.69,b-a,.218,.031,STEEL)
            for u in np.arange(a+1.47,b,4.2):
                _box(mb,u,side*4.569,8.343,.078,.225,.261,FRAME)
                _box(mb,u,side*4.214,8.248,.028,.689,.009,BASE)


def _interior(mb):
    # A continuous, opaque interior lining terminates views through the side
    # galleries. The tunnel stays open end-to-end, including the far portal.
    _box(mb,0.,0.,12.492,88.402,10.111,.31,BASE)
    for side in (-1,1):
        _box(mb,0.,side*4.922,7.894,114.996,.189,4.669,RECESS)
        _box(mb,0.,side*4.309,8.02,115.006,1.231,1.321,BASE)
        _box(mb,0.,side*4.29,9.341,115.004,1.221,.093,CAST)
        _box(mb,0.,side*3.788,9.434,114.98,.094,.011,WARN)
        _box(mb,0.,side*4.133,11.972,114.914,.366,.447,FRAME)
        _box(mb,0.,side*4.725,9.531,114.975,.195,.182,NICKEL)
        _box(mb,0.,side*4.717,11.684,114.971,.192,.224,FRAME)
        for k in range(24):
            u = (k-11.5)*4.787
            _box(mb,u,side*4.135,11.921,3.611,.156,.052,STRIP)
            _box(mb,u,side*4.708,9.702,.168,.246,2.484,FRAME)
            _box(mb,u,side*4.569,9.701,.073,.042,2.397,NICKEL)
            if k%4==1:
                _box(mb,u+1.,side*4.722,10.412,1.044,.236,.54,DARK)
                _box(mb,u+1.,side*4.59,10.713,.911,.025,.074,STEEL)
    for k in range(-10,11):
        _box(mb,k*5.62,0.,12.317,.228,9.59,.179,FRAME)


def _equipment(mb):
    # Inspection and signal cabinets, raised conduit bends and small route
    # indicators. Keep the old high mast lights and sightline to the sign.
    for side in (-1,1):
        for k,u in enumerate((-260.,-222.,-192.,-157.,-116.5,-81.8,-65.9,74.,118.,169.)):
            u += side*.712
            _box(mb,u,side*4.449,8.249,.64,.389,1.124,FRAME)
            _box(mb,u,side*4.444,9.366,.68,.427,.054,NICKEL)
            _box(mb,u,side*4.226,8.33,.542,.061,.907,NICKEL)
            for j in range(5):
                _box(mb,u,side*4.181,8.48+j*.061,.399,.035,.022,DARK)
            if k not in (2,4,6,7):
                continue
            _box(mb,u,side*4.471,9.42,.094,.107,1.178,STEEL)
            _box(mb,u,side*4.432,10.198,.199,.443,.812,DARK)
            _box(mb,u-side*.013,side*4.432,11.009,.475,.496,.046,FRAME)
            for j in range(2):
                _box(mb,u-side*.111,side*4.434,10.329+j*.339,.053,.206,.182,
                     "traffic_light_green" if j==0 else "traffic_light_red_off")


def _prune(src,dst):
    """Lower just the isolated centre tree crown below the deck soffit.

    Copy all other vertices, vertex order, normals, UVs and faces verbatim,
    including the two nearby trees outside the footprint of this crown.
    """
    e,n = _xy(-154.75)
    # The source uses centimetres. Select the approximate EN strip cheaply
    # before the more precise test in track coordinates.
    prefixes = tuple(f"v {i}".encode() for i in range(int(e-5),int(e+6)))
    for row in src:
        if row.startswith(b"vt "):
            dst.write(row)
            copyfileobj(src,dst)
            return
        if row.startswith(prefixes):
            token,x,y,z = row.split()
            x0,y0,z0 = float(x)*.01-e,float(y)*.01-n,float(z)*.01
            if (z0>2. and abs(x0*FWD[0]+y0*FWD[1])<3.25 and
                    abs(x0*RIGHT[0]+y0*RIGHT[1])<2.61):
                z1 = 2.+(z0-2.)*.536
                row = b" ".join((token,x,y,b"%.3f\n"%(100*z1)))
        dst.write(row)


def _check(mb):
    # A conservative triangle AABB check over both swept train volumes.
    # Add 140 mm lateral and 290 mm vertical clearance to the nominal body.
    p = _local(mb)
    for mat,faces in mb._faces_by_mat.items():
        q = p[np.asarray(faces)[:,:,0]-1]
        lo,hi = q.min(1),q.max(1)
        for d in (-CENTRE,CENTRE):
            if np.any(np.all(hi>=[-290.,d-1.54,TOR+.0001],axis=1)&
                      np.all(lo<=[57.,d+1.54,12.28],axis=1)):
                raise ValueError(f"{mb.name} {mat} intersects the R17 swept volume")


def finish_portal(scene,folder):
    """Rebind R16 meshes in place. Keep the original OBJ files and actor IDs."""
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    folder = Path(folder)
    ids = scene.setdefault("r17_meshes",[])
    if BRIDGE in ids and SHELL in ids:
        return
    for name in (SHELL,BRIDGE):
        spec = specs[name]
        mb = MeshBuilder(name)
        _retain(mb,(folder/spec["obj_path"]).read_text(encoding="utf-8"),Counter())
        if name==SHELL:
            _open_station(mb)
        else:
            _open_bridge(mb)
            _track(mb)
            _portals(mb)
            _interior(mb)
            _equipment(mb)
        _check(mb)
        if len(mb.materials_used)>60 or set(mb.materials_used)-scene["materials"].keys():
            raise ValueError(f"Invalid R17 material slots for {name}")
        path = f"meshes/{name}_r17.obj"
        mb.export_obj(folder/path)
        spec.update(obj_path=path,materials=mb.materials_used)
        if name not in ids:
            ids.append(name)
    if TREES in specs:
        spec = specs[TREES]
        path = "meshes/beijing_trees_r17.obj"
        with (folder/spec["obj_path"]).open("rb") as src,(folder/path).open("wb") as dst:
            _prune(src,dst)
        spec["obj_path"] = path
        if TREES not in ids:
            ids.append(TREES)
