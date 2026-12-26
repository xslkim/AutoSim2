"""Replace one Hongda/Rongjing corner at the R39 road alignment.

The pier count, paired bands, earth-coloured podium, corner glazing and
screened roof edge follow the public bj_92237741 and views S09/S05.
Footprint and height retain bj_nw_hero_grid_viaduct. Window/storey pitch,
sash dimensions, blinds, equipment, plinth recesses and unseen walls are
scenic estimates. No photo is read, projected, traced or distributed here.
"""
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import OPAQUE, _retain, _xy
from .buildings import _add_nw_grid_terracotta_building
from .roads_streetscape import RJ_BRG

NAME = "R42_CornerBlock"
FRAME = "r42_cb_stone"
SIDE = "r42_cb_ash"
TRAY = "r42_cb_tray"
DARK = "r42_cb_gasket"
TIN = "r42_cb_flashing"
RUST = "r42_cb_umber"
RUSSET = "r42_cb_fired"
IGU = "r42_cb_windows"
FAN = "r42_cb_screen"
BOX = "r42_cb_louvres"
LOBBY = "r42_cb_lobby"
BASE = 17.20
HEAD = 67.03
ROWS = 19
BAYS = (13, 6, 13, 6)


def _original():
    old = MeshBuilder()
    _add_nw_grid_terracotta_building(old, "bj_nw_hero_grid_viaduct", *_xy(94., -62.),
                                     44., 28., 68., RJ_BRG, atrium_corner_u=1.)
    pts = [None] + [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in old._verts]
    return Counter((slot, *(pts[i] for i,_,_ in tri))
                   for slot, faces in old._faces_by_mat.items() for tri in faces)


def _windows():
    """An opaque inset atlas behind the projecting outer aluminium frame.

    Each cell is one bay, with independently lit rooms, partially drawn
    linen curtains, a shadow below the upper reveal and a soft sill stain.
    """
    rng = np.random.default_rng(424711)
    w,h,pad = 244,116,6
    v,u = np.mgrid[0:h,0:w]
    u,v = (u+.5)/w, (v+.5)/h
    atlas = np.empty((8*(h+2*pad),8*(w+2*pad),3), dtype="uint8")
    for j in range(8):
        for i in range(8):
            ambient = rng.uniform(.61,1.12)
            sky = np.array([32.,48.,58.]) + np.array([18.,23.,21.])*(1.-v[:,:,None])
            room = rng.choice([[67.,74.,76.],[99.,98.,90.],[84.,93.,89.],[115.,108.,91.]])
            lum = rng.uniform(.34,.88)
            cloth = (.63+.16*np.cos(u*125.+v*.84)+.17*np.sin(u*52.3+.3*v))
            value = np.broadcast_to(.13+(1.-v)*.18,u.shape).copy()
            if j in (1,2,4,7):
                left = rng.uniform(-.03,.5)
                right = rng.uniform(.5,1.08)
                cloth_zone = ((u<left+.05*v) | (u>right-.06*v))
                value[cloth_zone] = cloth[cloth_zone]
            if j in (0,3,5):
                stop = rng.uniform(.22,.95)
                value[v<stop] = (.65+.12*np.sin(v*183.))[v<stop]
            if j==6:
                value[abs(u-.29)<.064] *= .53
                value[(v>.46)&(v<.78)&(u>.27)&(u<.56)] += .34
            rgb = ambient*sky+value[:,:,None]*room*lum
            rgb *= (1.-.24*np.exp(-v*17.)-.19*np.exp(-(1.-v)*36.))[:,:,None]
            rgb += rng.normal(0.,1.4,(h,w,1))
            rgb *= (1.-.11*np.exp(-np.minimum(u,1.-u)*27.))[:,:,None]
            # A lower intake ledge and the rubber sash all round the bay.
            edge = (u<.012)|(u>.988)|(v<.016)|(v>.974)
            rgb[edge] = (30.,36.,41.)
            x,y = i*(w+2*pad),j*(h+2*pad)
            cell = np.clip(rgb,0,255).astype("uint8")
            atlas[y:y+h+2*pad,x:x+w+2*pad] = np.pad(cell,((pad,pad),(pad,pad),(0,0)),mode="edge")
    return Image.fromarray(atlas)


def _fan():
    """An inset grille in each compressor cabinet, modelled at street LOD."""
    v,u = np.mgrid[0:96,0:144].astype(float)
    r = np.hypot(u-52.,v-48.)
    a = np.arctan2(v-48.,u-52.)
    q = np.full(r.shape,171.)-v*.17
    q[r<41.] = 45.
    q[(r<39.)&(r>11.)&(np.sin(5*a+.09*r)>.12)] = 63.
    q[(r<39.)&((np.mod(r,6.)<1.2)|(abs(np.sin(5*a))*r<2.3))] = 117.
    q[(r<10.)|(abs(r-41.)<1.6)] = 140.
    q[(u>104.)&(u<137.)&(v>8.)&(v<83.)&(v%5<2)] = 103.
    q[abs(u-99)<1.6] = 93.
    img = Image.fromarray((q[:,:,None]*[1.,1.,.965]).astype("uint8"))
    return img.resize((128,128),Image.Resampling.LANCZOS)


def _materials(scene, root):
    values = {
        FRAME: ((.565,.559,.526),.62,.05),
        SIDE: ((.438,.441,.426),.67,.04),
        TRAY: ((.352,.360,.363),.54,.37),
        DARK: ((.157,.172,.173),.46,.36),
        TIN: ((.642,.635,.601),.35,.58),
        RUST: ((.372,.232,.191),.71,.04),
        RUSSET: ((.434,.266,.212),.65,.05),
        IGU: ((1.,1.,1.),.245,.316),
        LOBBY: ((.214,.317,.351),.22,.42),
        BOX: ((.672,.651,.614),.64,.20),
        FAN: ((1.,1.,1.),.53,.18),
    }
    mats = scene["materials"]
    for slot,(tone,rough,metal) in values.items():
        mats[slot] = dict(mats["office_facade_light"],base_color=list(tone),
                          roughness=rough,metallic=metal,specular=.52)
    for slot,image in ((IGU,_windows()),(FAN,_fan())):
        rel = f"textures/{slot}.png"
        image.save(root/rel)
        scene["textures"].append(dict(id=slot,path=rel,source="generated",srgb=True))
        mats[slot]["texture_id"] = slot


class _Facade:
    """Local t runs to viewer right, n runs outwards toward the viewer."""

    def __init__(self, mesh, side):
        self.mb = mesh
        self.side = side
        self.angle = RJ_BRG-90.*side
        self.half = 14. if side%2 else 22.
        self.n = 22. if side%2 else 14.

    def xy(self, t, n):
        a,b = ((t,n),(n,-t),(-t,-n),(-n,t))[self.side]
        return _xy(94.+a,-62.+b)

    def box(self,t,n,z,width,depth,height,slot):
        self.mb.add_box(*self.xy(t,n),z,width,depth,height,slot,
                        bearing_deg=self.angle,bottom=True)

    def pane(self,t,n,z,width,height,slot,cell=None):
        u0,u1,v0,v1 = 0.,1.,0.,1.
        if cell is not None:
            x,y = cell%8,cell//8
            u0,u1 = (x+6./256.)/8.,(x+250./256.)/8.
            v0,v1 = 1.-(y+122./128.)/8.,1.-(y+6./128.)/8.
        pts = [(*self.xy(t+width*i,n),z+height*j)
               for i,j in ((-.5,0),(.5,0),(.5,1),(-.5,1))]
        self.mb.add_quad(*pts, slot, uvs=((u0,v0),(u1,v0),(u1,v1),(u0,v1)))


def _condenser(f, t, z):
    # The cabinet meets the inner window sill. Two outriggers run
    # through the recess and into the spandrel, under the cabinet.
    n = f.n
    for off in (-.295,.295):
        f.box(t+off,n-.024,z-.068,.062,.51,.082,TRAY)
    f.box(t,n+.026,z,.895,.407,.579,BOX)
    f.pane(t,n+.233,z+.023,.851,.54,FAN)
    f.box(t,n+.216,z+.559,.92,.079,.047,TIN)


def _wall(f, rng):
    n,half = f.n,f.half
    count = BAYS[f.side]
    pitch = 2.*(half-1.)/count
    step = (HEAD-BASE)/ROWS
    box = f.box
    # Return the corner stone around the shaft; the rear web is dark.
    for k in range(count+1):
        t = -half+1.+pitch*k
        core = (k == 4 and f.side in (0,2))
        size = .68 if core else .238
        box(t,n-.006,BASE-.03,size,.52,HEAD-BASE+1.51,SIDE if core else FRAME)
        box(t+.018,n+.251,BASE+.04,.097,.085,HEAD-BASE+1.62,TRAY)
        if core:
            for j in range(ROWS):
                box(t,n+.256,BASE+.35+step*j,.458,.024,.032,DARK)
        if k==count:
            continue
        centre = t+.5*pitch
        # Secondary mullions sit inside the vertical reveals, crossing
        # behind the solid, deeper spandrels between floors.
        for sign in (-1,1):
            box(centre+sign*pitch*.162,n-.196,BASE+.12,.053,.114,
                HEAD-BASE-.16,TIN if k%3 else TRAY)
    for j in range(ROWS):
        lo = BASE+j*step
        slab = .480 if j%2==0 else .323
        box(0,n-.108,lo,2.*half-1.70,.34,slab,SIDE if j%2==0 else TRAY)
        box(0,n+.074,lo+slab-.07,2.*half-1.82,.118,.088,TIN)
        if j%2==0:
            box(0,n+.113,lo-.042,2.*half-1.774,.095,.083,DARK)
        box(0,n-.173,lo+step-.60,2.*half-1.79,.129,.058,TRAY)
        for k in range(count):
            t = -half+1.+(k+.5)*pitch
            f.pane(t,n-.213,lo+slab-.006,pitch-.088,step-slab+.025,IGU,rng.randrange(64))
            if (k+f.side)%4==1 and rng.random()<.34 and 1<=j<ROWS-1:
                _condenser(f,t+.245*pitch,lo+slab+.056)
    return count*ROWS

def _podium(mesh):
    f = _Facade(mesh,0)
    b = f.box
    # Cap the storefront below a set-back clay rainscreen. Clip the
    # curtain-wall box into the inclined viewpoint side of the lobby.
    b(0,0,.002,47.60,31.16,4.58,DARK)
    b(0,0,4.48,48.42,32.03,12.62,RUST)
    b(0,0,17.03,48.97,32.66,.19,TRAY)
    for i in range(4):
        fr = _Facade(mesh,i)
        width,n = (31.94,24.19) if i%2 else (48.04,15.99)
        count = 10 if i%2 else 15
        pitch = width/count
        for j in range(count):
            t = (j+.5)*pitch-width*.5
            fr.box(t,n+.101,4.59,pitch-.031,.243,10.16,
                   RUSSET if (j+2*i)%7 in (1,4) else RUST)
            fr.box(t,n+.015,14.63,pitch-.024,.061,2.47,TRAY)
            fr.pane(t,n+.056,14.78,pitch-.23,1.764,IGU,38+(j*7+i*3)%24)
            fr.box(t,n+.056,14.72,.079,.116,1.97,TIN)
            fr.box(t,n-.282,.02,pitch-.035,.37,4.52,LOBBY)
            fr.box(t,n-.091,.063,.074,.11,4.453,TRAY)
            fr.box(t-pitch/2.,n-.06,.01,.409,.827,4.66,RUST)
        for z in (7.92,11.24,14.59,16.86):
            fr.box(0,n+.09,z,width+.236,.395,.093,DARK)
        fr.box(0,n-.018,3.34,width+.06,.23,.114,TRAY)
        fr.box(0,n+.13,4.42,width+.414,.434,.223,TRAY)
        fr.box(0,n-.12,.018,width+.322,.97,.313,SIDE)

    # Four storeys of blue-green lobby glass below the darker tower.
    # The panes remain opaque at this distance; mullions and jambs cast.
    b(11.12,16.72,.028,11.27,2.83,15.41,LOBBY)
    for i in range(10):
        b(5.51+i*1.246,18.148,.04,.103,.203,15.368,TRAY)
    for end in (5.47,16.77):
        b(end,17.187,.04,.112,2.302,15.34,TRAY)
    for z in (3.92,7.68,11.44,15.20):
        b(11.12,18.131,z,11.376,.172,.217,DARK)
    b(11.12,17.205,15.36,11.672,2.26,.276,TIN)
    b(11.12,18.919,3.40,7.384,1.93,.21,TRAY)
    for t in (7.63,14.61):
        b(t,19.632,.015,.198,.197,3.459,TRAY)
    for j in range(5):
        b(8.60+j*1.26,18.248,.02,.079,.112,3.436,TIN)


def _shaft(mesh):
    rng = Random(425701)
    f = _Facade(mesh,0)
    b = f.box
    b(0.,0.,BASE-.064,43.54,27.54,HEAD-BASE+.07,DARK)
    b(0.,0.,HEAD-.074,44.26,28.26,1.223,SIDE)
    b(0.,0.,HEAD+1.073,44.458,28.458,.139,TRAY)
    for x in (-21.6,21.6):
        for y in (-13.6,13.6):
            b(x,y,BASE-.075,1.216,1.216,HEAD-BASE+1.371,FRAME)
    bays = sum(_wall(_Facade(mesh,i),rng) for i in range(4))
    b(0,0,68.168,21.12,12.88,3.415,SIDE)
    b(0,0,71.511,21.61,13.245,.201,TRAY)
    for y in (-6.525,6.525):
        b(0,y,68.5,17.219,.194,2.272,DARK)
        for k in range(11):
            b(0,y+np.sign(y)*.103,68.69+.18*k,17.34,.125,.064,TRAY)
    # Short service screen sitting on the far parapet shelf visible in
    # the oblique public view. Each rail runs back into its verticals.
    for j in range(7):
        b(23.52,-15.61+j*1.33,17.15,.082,.082,3.72,DARK)
    for z in (17.39,18.96,20.761):
        b(23.536,-11.62,z,.091,8.057,.053,DARK)
    for j in range(35):
        b(23.525,-15.486+.226*j,17.366,.045,.03,3.422,TRAY)
    return bays


def finish_cornerblock(scene, folder):
    if scene.get("r42_cornerblock"):
        return
    root = Path(folder)
    tower = next(m for m in scene["custom_meshes"] if m["id"]==OPAQUE)
    owner = next(p for p in scene["buildings"] if p["mesh_id"]==OPAQUE)
    if owner["position_en_m"] != [0.,0.,0.] or owner["bearing_deg"]!=90.:
        raise ValueError("Corner lot origin has changed")
    if any(m["id"]==NAME for m in scene["custom_meshes"]):
        raise ValueError("Corner mesh already in use")
    # Delete only the pre-existing lot, by original material and ordered
    # triangle positions. No mask or bounding-box clipping on adjacent lots.
    remove = _original()
    count = sum(remove.values())
    city = MeshBuilder(OPAQUE)
    _retain(city,(root/tower["obj_path"]).read_text("utf8"),remove)
    if count!=510 or sum(remove.values()) or city.materials_used!=tower["materials"]:
        raise ValueError("R42 expected the original corner and the existing city section order")
    _materials(scene, root)
    mesh = MeshBuilder(NAME)
    _podium(mesh)
    bays = _shaft(mesh)
    if len(mesh.materials_used)>48 or set(mesh.materials_used)-scene["materials"].keys():
        raise ValueError("Invalid corner materials")
    for mb in (city,mesh):
        path = f"meshes/{mb.name}_r42.obj"
        mb.export_obj(root/path)
        if mb is city:
            tower.update(obj_path=path)
        else:
            scene["custom_meshes"].append(dict(tower,id=NAME,source="generated",obj_path=path,
                                              materials=mesh.materials_used))
            scene["buildings"].append(dict(owner,id=NAME,mesh_id=NAME,source="generated",
                                           material=FRAME,tags=["R42_corner"]))
        for group in ("r42_meshes","nanite_meshes","r09_import_normals"):
            ids = scene.setdefault(group,[])
            if mb.name not in ids:
                ids.append(mb.name)
    seed = next(c for c in scene["cameras"] if c["id"]=="StationCut")
    if any(c["id"]=="WestCorner" for c in scene["cameras"]):
        raise ValueError("WestCorner camera already in use")
    scene["cameras"].append(dict(seed,id="WestCorner",bearing_deg=284.48,
         pitch_deg=15.93,hfov_deg=74.,focus_id=NAME,
         description="Oblique grid and podium check from StationCut, estimated from bj_92237741"))
    scene["r42_cornerblock"] = dict(lot="bj_nw_hero_grid_viaduct",estimated=True,
        removed=count,triangles=mesh.triangle_count,bays=bays,rows=ROWS,plan=list(BAYS),
        camera="WestCorner")
