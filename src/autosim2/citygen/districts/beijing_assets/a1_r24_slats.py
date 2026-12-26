"""R24. Refit the A1 envelope without moving either station actor.

The forward return, slat direction and proportions follow P02a and P02b.
P03a/P04a constrain the southwest window recesses. Window subdivision, paint,
reflectance and camera pose are visual estimates. No image is used at runtime.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r10_side import GLASS, SATIN, ALU, TRIM, _Elevation
from .a1_r13_mall import _retain
from .a1_r15_station import (
    SHELL, PANES, FIN, FAR, BACK, FRAME, NICKEL, RECESS, GALLERY, WINDOW,
    ST_BRG, ST_CENTER, FWD, RIGHT, _east, _gallery, _local,
)
from .a1_r17_portal import _check
from .a1_r20_gate import GateElevation

_COAT = "r24_anodised"
_SKY = "r24_window_reveal"
_ARGS = (*ST_CENTER, ST_BRG, FWD, RIGHT)
_OBSOLETE = {
    "station_louver_red_clean": FIN, "station_louver_red_baffle": BACK,
    "station_louver_red_far": FAR,
}


def _original():
    """Replay only the changed R10/R15 pieces to select exact OBJ triangles.

    Exclude R15 door hardware below the braces. R20 already located the
    shutter, sign, awning, handrails and plinth. All remain where they are.
    """
    old = MeshBuilder()
    f = GateElevation(old, *_ARGS)
    f.screen(-61.,61.,4.076,8.8,[])
    f.screen(-61.,-46.21,8.8,15.624,[(-59.31,-57.21,False)])
    f.hanging([(-55.66,8.853,8),(-47.21,8.853,0)],5.569)
    _gallery(f,[(-55.66,8.853),(-47.21,8.853)],5.569)
    ties = MeshBuilder()
    _east(_Elevation(ties, *_ARGS), True)
    counts = {SHELL: Counter(), PANES: Counter()}
    for mesh in (old,ties):
        points = [None] + [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}"
                           for x,y,z in mesh._verts]
        local = _local(mesh)
        for mat, group in mesh._faces_by_mat.items():
            for tri in group:
                ids = [i for i,_,_ in tri]
                if mesh is ties and local[ids[0]-1,2] < 4.4:
                    continue
                key = _OBSOLETE.get(mat,mat)
                name = SHELL
                if key == GLASS:
                    name = PANES
                    key = GALLERY if local[np.array(ids)-1,1].mean()>11. else WINDOW
                counts[name][key,*(points[i] for i in ids)] += 1
    return counts


class _Return(_Elevation):
    """The side faces +d, towards Hongda. More negative u is nearer A1."""
    def screen_strip(self, a, b, low, high, pitch=.166):
        self.box(a,b,10.446,10.713,low,high,BACK)
        n = max(1, round((b-a)/pitch))
        for i in range(n):
            u = a+(b-a)*(i+.5)/n
            w = .031 if i%5 else .042
            self.box(u-w,u+w,10.709,10.871 if i%5 else 10.894,low,high,FIN)
        for z in (low+.072,high-.1):
            self.box(a,b,10.717,10.77,z,z+.033,FRAME)

    def angled(self):
        # The direction is unambiguous in P02a: all top tips lean back
        # towards the corner. The bright narrow edge is folded aluminium.
        z0,z1 = 4.151,7.785
        a,b = -59.39,-53.42
        self.box(a,b,10.417,10.485,4.074,7.846,RECESS)
        for i in range(5):
            x,y = a+i*(b-a)/5,a+(i+1)*(b-a)/5
            self.pane(x,y,10.672,z0,z0,0.,z1-z0)
            self.box(x-.023,x+.024,10.532,10.694,z0,z1,FRAME)
        for z in (4.076,7.764):
            self.box(a,b,10.468,10.889,z,z+.076,BACK,True)
        self.box(a,b,10.558,10.732,5.863,5.914,FRAME)
        for j in range(27):
            bottom = -58.752+j*.201
            top = bottom-.584
            for near,far,w,mat in ((10.717,10.885,.044,FIN),
                                   (10.883,10.898,.022,_COAT if j%3==1 else BACK)):
                rings = [[self.p(x+du,d,z) for du,d in
                          ((-w,near),(w,near),(w,far),(-w,far))]
                         for x,z in ((bottom,z0),(top,z1))]
                self.mesh.add_loft(rings,mat,cap_start=True,cap_end=True)
        # Short clipped blades at both ends finish flush to the jamb line.
        for i in (1,2):
            fraction = i*.201/.584
            for (u,z),(v,h) in (
                ((-58.752-i*.201,z0),(-59.336,z1-fraction*(z1-z0))),
                ((-53.526,z0+fraction*(z1-z0)),(-54.11+i*.201,z1))):
                rings = [[self.p(x+du,d,t) for du,d in
                          ((-.043,10.716),(.043,10.716),(.043,10.884),(-.043,10.884))]
                         for x,t in ((u,z),(v,h))]
                self.mesh.add_loft(rings,FIN,cap_start=True,cap_end=True)

    def upper(self):
        windows = ((-59.63,-58.74,14.868),(-58.124,-57.055,14.491),
                   (-55.707,-54.182,14.357),(-53.443,-52.534,14.142),
                   (-51.785,-50.916,14.142))
        x = -61.
        for i,(a,b,cap) in enumerate(windows):
            self.screen_strip(x,a,7.847,15.624)
            self.screen_strip(a,b,cap,15.624)
            # High and low lights are separated by a dark spandrel at the
            # slab. A silver spacer at each edge catches grazing light.
            lo = 7.847
            self.box(a,b,10.103,10.184,lo,cap,_SKY if i%3!=1 else RECESS)
            self.box(a,b,10.136,10.844,lo,lo+.077,FRAME)
            self.box(a,b,10.136,10.823,cap-.124,cap,FRAME,True)
            for u in (a+.033,b-.033):
                self.box(u-.033,u+.033,10.184,10.817,lo,cap,FRAME)
                self.box(u-.014,u+.014,10.817,10.842,lo+.064,cap-.105,NICKEL)
            for z,t in ((lo+.077,9.714),(10.199,12.508),(12.55,cap-.122)):
                self.pane(a+.064,b-.064,10.701,z,z,0.,t-z)
            self.box(a,b,10.35,10.729,9.714,10.199,FRAME,True)
            self.box(a,b,10.417,10.779,12.508,12.55,NICKEL)
            if i==2:
                self.box(a+.748,a+.789,10.613,10.767,lo+.074,cap-.12,FRAME)
            x = b
        self.screen_strip(x,-46.21,7.847,15.624)
        # Cover the old 0.50 m silver side of the head box with a folded
        # return. It stops short of the poster and leaves the glass exposed.
        self.box(-60.481,-59.813,10.908,10.946,4.304,12.422,BACK)
        for u in (-60.421,-60.242,-60.063,-59.884):
            self.box(u-.028,u+.028,10.945,10.993,4.309,12.412,FIN)
        for z in (4.305,7.795,9.711,12.35):
            self.box(-60.476,-59.826,10.947,10.981,z,z+.038,FRAME)

    def fit(self):
        self.screen_strip(-61.,-59.39,4.076,7.847)
        self.angled()
        self.screen_strip(-53.42,-46.21,4.076,7.847)
        self.upper()
        # On the receding wall the R15 filtered fold map carries the fine
        # frequency. Only every fourth fin needs a physical shadow here.
        self.box(-46.21,61.,10.441,10.708,4.076,8.8,BACK)
        for i in range(17):
            a,b = -46.21+107.21*i/17,-46.21+107.21*(i+1)/17
            self.mesh.add_quad(self.p(a,10.714,4.076),self.p(b,10.714,4.076),
                               self.p(b,10.714,8.8),self.p(a,10.714,8.8),
                               FAR,uvs=((0.,.21),(1.,.21),(1.,.52),(0.,.52)),flip=True)
        for j in range(170):
            u = -46.21+107.21*(j+.5)/170
            if any(abs(u-t)<.55 for t in (-44.4,-39.98,-38.45,-26.48,-22.14)):
                continue
            self.box(u-.024,u+.024,10.707,10.842,4.076,8.8,FIN)
        # The first suspended volume is behind the gate in P02a. Leave
        # daylight under the soffit and preserve the separate stair flight.
        path = [(-49.96,7.593),(-43.458,7.593)]
        self.hanging([(*path[0],7),(*path[1],0)],4.727)
        _gallery(self,path,4.727)
        for i in range(7):
            a = -49.96+6.502*i/7
            b = a+6.502/7
            self.box(a+.017,b-.017,12.291,12.346,8.982,11.21,
                     _SKY if i not in (2,5) else RECESS)
        # Visible bent soffit, opaque blades above the glass and a low rail.
        self.box(-49.986,-43.432,13.492,13.705,7.553,7.616,NICKEL,True)
        self.box(-49.974,-43.445,13.546,13.713,12.286,12.371,FRAME,True)
        self.box(-49.87,-43.541,13.173,13.244,8.383,8.446,NICKEL,True)

    def shutter(self):
        # R20 already models the rolling profiles, grips, guides and board.
        # Five paired inspection lights follow existing curtain interlocks.
        for i in range(5):
            x = -56.58+(i-2)*.786
            self.box(x-.307,x+.307,10.152,10.179,1.651,2.144,FRAME)
            for j in (-1,1):
                c = x+j*.145
                self.box(c-.129,c+.129,10.177,10.19,1.696,2.099,
                         RECESS if (i+j)%3 else _SKY)
            for z in (1.733,1.914,2.095):
                self.box(x-.299,x+.299,10.189,10.201,z,z+.017,NICKEL)
        for j in range(4):
            x = -56.58+(j-1.5)*.786
            self.box(x-.015,x+.015,10.157,10.17,.874,2.981,NICKEL)
        self.box(-58.648,-54.51,10.551,10.581,3.677,3.869,_COAT)
        for k in range(7):
            x = -58.473+.629*k
            self.box(x-.008,x+.008,10.581,10.587,3.687,3.864,FRAME)


def _metalwork(mesh):
    """Lighten only the exposed shutter folds and southwest high windows."""
    local = _local(mesh).round(4)
    for source,target in ((SATIN,_COAT),("window_dark_glass",_SKY)):
        faces = mesh._faces_by_mat[source]
        q = local[np.asarray(faces)[:,:,0]-1]
        lo,hi = q.min(1),q.max(1)
        if source==SATIN:
            selected = (lo[:,0]>=-58.68)&(hi[:,0]<=-54.48)&(lo[:,1]>=10.152)
            selected &= (hi[:,1]<=10.158)&(lo[:,2]>=.854)&(hi[:,2]<=3.045)
        else:
            selected = (lo[:,0]>=-58.)&(hi[:,0]<-49.)&(lo[:,1]>-10.53)
            selected &= (hi[:,1]<-10.31)&(lo[:,2]>=7.25)
        if not selected.any():
            raise ValueError(f"R24 could not match {source} in the A1 shell")
        mesh._faces_by_mat[source] = [face for face,k in zip(faces,selected) if not k]
        mesh._faces_by_mat.setdefault(target,[]).extend(
            face for face,k in zip(faces,selected) if k)


def _split(shell, glass):
    """Separate the new transparent panes without disturbing the old UVs."""
    for face in shell._faces_by_mat.pop(GLASS):
        points = [shell._verts[v-1] for v,_,_ in face]
        uv = tuple(shell._uvs[t-1] for _,t,_ in face)
        centre = np.mean(points,0)
        outside = -(centre[:2]-ST_CENTER)@RIGHT
        glass.add_triangle(*points,GALLERY if outside>11. else WINDOW,uvs=uv)


def _finish_paint(mats):
    # In diffuse winter light the old copper folds were almost black on
    # the return. Reduce the difference between shaded webs and fin tips.
    for key, tint, metal in (
        (FIN,[1.44,1.29,1.29],.216), (BACK,[1.61,1.44,1.40],.143),
        (FAR,[1.46,1.34,1.31],.213),
    ):
        mats[key] = dict(mats[key],texture_tint_linear=tint,metallic=metal)
    mats[_COAT] = dict(mats["metal_silver_clad"],base_color=[.618,.623,.607],
                       metallic=.232,roughness=.411,specular=.521)
    mats[_SKY] = dict(mats["curtain_wall_silver"],base_color=[.462,.588,.681],
                      normal_texture_id=mats[GALLERY]["normal_texture_id"],
                      metallic=.292,roughness=.162,specular=.714)
    mats[GALLERY] = dict(mats[GALLERY],base_color=[.531,.654,.703],
                         opacity=.492,metallic=.357,roughness=.113)
    mats[WINDOW] = dict(mats[WINDOW],base_color=[.386,.478,.532],
                        metallic=.289,roughness=.146)


def _camera(scene):
    if any(c["id"]=="GateMatch" for c in scene["cameras"]):
        return
    # P02a estimated from corner, portal jambs, shutter head and notice.
    # Adjust pitch for the widescreen review while keeping the horizontal fit.
    u = -74.25+scene["r20_station"]["offset_u_m"]
    e,n = np.asarray(ST_CENTER)+u*np.asarray(FWD)-32.24*np.asarray(RIGHT)
    scene["cameras"].append(dict(id="GateMatch",kind="detail",
        position_en_m=[float(e),float(n),0.],height_above_surface_m=2.12,
        bearing_deg=210.65,pitch_deg=5.6,roll_deg=0.,hfov_deg=64.23,
        focus_id=SHELL,description="A1 Hongda corner, approximate P02a viewpoint"))


def finish_slats(scene, folder):
    """Export new station OBJ paths. Actor transforms and light data are read-only."""
    root = Path(folder)
    specs = {s["id"]:s for s in scene["custom_meshes"]}
    if _COAT in specs[SHELL]["materials"]:
        return
    shell, glass = MeshBuilder(SHELL), MeshBuilder(PANES)
    remove = _original()
    for mesh in (shell,glass):
        source = root/specs[mesh.name]["obj_path"]
        _retain(mesh,source.read_text(encoding="utf8"),remove[mesh.name])
        if any(remove[mesh.name].values()):
            raise ValueError(f"Changed R20 station geometry in {mesh.name}")
    _metalwork(shell)
    side = _Return(shell,*_ARGS)
    side.fit()
    side.shutter()
    _split(shell,glass)
    _finish_paint(scene["materials"])
    for mesh in (shell,glass):
        _check(mesh)
        if len(mesh.materials_used)>60 or set(mesh.materials_used)-scene["materials"].keys():
            raise ValueError(f"Invalid R24 material slots for {mesh.name}")
        rel = f"meshes/{mesh.name}_r24.obj"
        mesh.export_obj(root/rel)
        specs[mesh.name].update(obj_path=rel,materials=mesh.materials_used)
        scene.setdefault("r24_meshes",[]).append(mesh.name)
    _camera(scene)
