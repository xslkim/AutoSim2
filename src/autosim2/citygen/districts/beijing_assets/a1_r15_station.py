"""Station-envelope refinement. Run after the clear-pane extraction.

All added metalwork is authored in the existing station frame. The two meshes
retain their original actor IDs. No captured image is read by this module.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r10_side import _Elevation
from .a1_r13_mall import _retain
from .roads_streetscape import ST_BRG, ST_CENTER


SHELL = "rongjing_station"
PANES = "r06_glazing_station"
FIN = "r15_oxide"
BACK = "r15_liner"
FAR = "r15_folded"
FRAME = "r15_frame"
NICKEL = "r15_satin"
NAME = "r15_station_name"
RECESS = "r15_shadowbox"
LINTEL = "r15_lintel"
GALLERY = "r15_corridor"
WINDOW = "r15_window"
DARK = "foyer_gunmetal_dark"
TRIM = "igu_spacer_silver"
STEEL = "foyer_stainless_interior"
LIGHT = "foyer_ceiling_warm"
BLUE = "curtain_wall_silver"
FWD = bearing_unit_en(ST_BRG)
RIGHT = bearing_right_en(ST_BRG)


def _texture(scene,root,key,pixels,srgb=False):
    path = f"textures/{key}.png"
    Image.fromarray(np.clip(np.rint(pixels),0,255).astype(np.uint8)).save(root/path,compress_level=3)
    scene["textures"].append(dict(id=key,path=path,srgb=srgb,source="generated"))
    return key


def _coat(scene,root,key,tone,metal,rough,seed):
    """Vertical runoff, satin grain and lower-edge splash on powder-coated sheets."""
    rng = np.random.default_rng(seed)
    h,w = 1024,512
    y,x = np.mgrid[0:h,0:w].astype(np.float32)
    x /= w
    y /= h
    def noise(rows,cols):
        src = rng.normal(size=(rows,cols)).astype(np.float32)
        return np.asarray(Image.fromarray(src).resize((w,h),Image.Resampling.BICUBIC))
    fine = noise(h,w)
    sheet = noise(5,43)
    stains = noise(14,179)
    wash = np.maximum(0,stains-.88)*(1.3+.58*noise(6,27))
    foot = np.exp(-np.maximum(0,1-y+.012*stains)*27)
    if key in (NICKEL,FRAME):
        # Individual metal pressings take a 2.4 m patch. Satin kick guards
        # carry scuffs and more pronounced dirt toward their bottom edges.
        streak = 2.4*noise(820,8)+.93*noise(200,3)
        pit = np.clip(2.1*fine-3.56,0,1)*foot*35.
        value = 2.52*sheet + streak + 1.33*fine - 3.8*wash + foot*(8+pit)
        relief = .64*streak + .3*fine + .3*stains
    else:
        # Gentle, long colour differences visible at street scale, with fine
        # powder coat texture carried separately by roughness and normals.
        value = 5.82*sheet + 2.9*noise(2,104) + 1.2*fine - 4.5*wash + 8.9*foot
        relief = .71*stains+.26*fine
        if key==FAR:
            phase = (x*40.)%1.
            folds = np.clip((phase-.078)*7.,0.,1.) - np.clip((phase-.47)*5.,0.,1.)
            value += 26.*folds-11.
            relief += 15.*folds
    rgb = tone + value[...,None]*np.array([1.,.887,.806])
    dy,dx = np.gradient(relief)
    norm = np.stack((127.5-.87*dx,127.5+.87*dy,255.-.007*(dx*dx+dy*dy)),axis=2)
    gloss = np.clip(rough+.016*fine+.042*sheet+.066*wash+.11*foot,.18,.82)
    m = scene["materials"]
    m[key] = dict(m["metal_silver_clad"],base_color=[1.,1.,1.],roughness=rough,
                  metallic=metal,specular=.52,uv_scale=[1.,1.],
                  texture_id=_texture(scene,root,key+"_rgb",rgb,True),
                  normal_texture_id=_texture(scene,root,key+"_nrm",norm),
                  roughness_texture_id=_texture(scene,root,key+"_rough",np.repeat(
                      (255*gloss)[...,None],3,axis=2)))


def _materials(scene,root):
    m = scene["materials"]
    for index,(key,tone,metal,rough) in enumerate((
            (FIN,[121,74,62],.32,.447),(BACK,[96,62,54],.19,.535),
            (FAR,[105,68,59],.30,.455),(FRAME,[67,73,77],.49,.373),
            (NICKEL,[153,157,157],.58,.342))):
        _coat(scene,root,key,tone,metal,rough,13147+index)
    m[NAME] = dict(m["sign_channel_blue"],base_color=[.29,.55,.877],
                   emissive_color=[.231,.462,.839],emissive_strength=.403,
                   metallic=.227,specular=.56,roughness=.257)
    m[RECESS] = dict(m["metal_silver_clad"],base_color=[.249,.319,.354],
                     emissive_color=[.205,.276,.298],emissive_strength=.097,
                     metallic=.244,roughness=.428)
    # Low amplitude float-glass curvature, a little stronger by the gasket.
    # Reflect the scene rather than embedding sky, building or tree images.
    y,x = np.mgrid[-1.:1.:512j,-1.:1.:512j]
    dx = .012*x*(1-y*y)+.0024*np.cos(5*np.pi*x+.34*y)
    dy = .013*y*(1-x*x)+.0023*np.sin(4*np.pi*y)
    normal = np.stack((dx,dy,np.sqrt(1.-dx*dx-dy*dy)),axis=2)
    tex = _texture(scene,root,"r15_igu_nrm",127.5*(normal+1.))
    for key,rgb,op,rough,metal in (
            (LINTEL,[.332,.447,.491],.348,.087,.31),
            (WINDOW,[.35,.481,.541],.388,.103,.374),
            (GALLERY,[.464,.609,.701],.438,.094,.431)):
        m[key] = dict(m["arch_glass_clear"],base_color=rgb,opacity=op,roughness=rough,
                      metallic=metal,specular=.872,normal_texture_id=tex)


def _local(mesh):
    # u runs down the line to the southeast. d increases towards Hongda.
    v = np.asarray(mesh._verts)
    return np.column_stack(((v[:,:2]-ST_CENTER)@np.array(FWD),
                             -(v[:,:2]-ST_CENTER)@np.array(RIGHT),v[:,2]))


def _reassign(mesh,local,src,choose,change_uv=False):
    """Rebind selected triangular faces. All unrelated primitives stay intact."""
    faces = mesh._faces_by_mat.pop(src,[])
    for face in faces:
        q = local[[v-1 for v,_,_ in face]]
        dest = choose(*q.mean(axis=0))
        if change_uv and dest!=src:
            # Station-generated OBJ triangles have dedicated UVs at every
            # corner. Project both sides of a fin without stretching its ends.
            for (_,uv,_),(u,d,z) in zip(face,q):
                if dest in (FRAME,NICKEL):
                    mesh._uvs[uv-1] = ((d+.83*u)/2.4,(z-.758)/2.4)
                else:
                    along = d+.61*u if abs(u)>60.5 and abs(d)<10.9 else u+.61*d
                    mesh._uvs[uv-1] = (along/6.4,(z-.751)/15.31)
        mesh._faces_by_mat.setdefault(dest,[]).append(face)


def _separate(opaque,panes):
    local = _local(opaque)
    glass = _local(panes)
    def glaze(u,d,z):
        if abs(u+60.558)<.005 and abs(d)<5.16 and z>4.38:
            return LINTEL
        if abs(d)>11.:
            return GALLERY
        if u< -60.4 or abs(d)>10.2:
            return WINDOW
        return "arch_glass_clear"
    _reassign(panes,glass,"arch_glass_clear",glaze)
    # The R02 luminous backplates were just 12 cm behind the upper wings
    # and 29 cm behind the lintel. Replace them with deep framed cavities.
    opaque._faces_by_mat.pop("glass_frosted_plenum_transom")
    opaque._faces_by_mat.pop("glass_frosted_plenum_wing")
    for tri in opaque._faces_by_mat.pop("arch_glass_wing_frosted"):
        points = [opaque._verts[v-1] for v,_,_ in tri]
        uv = tuple(opaque._uvs[t-1] for _,t,_ in tri)
        key = WINDOW if local[tri[0][0]-1,0]<-60.4 else GALLERY
        panes.add_triangle(*points,key,uvs=uv)
    for src,dest in (("station_louver_red",FIN),("station_louver_red_clean",FIN),
                     ("station_louver_red_far",FAR),("station_louver_red_baffle",BACK),
                     ("brick_red_trim",BACK)):
        _reassign(opaque,local,src,lambda u,d,z:dest,True)
    _reassign(opaque,local,"portal_metal_dark",
              lambda u,d,z:FRAME if u< -58.6 and abs(d)<5.31 else "portal_metal_dark",True)
    _reassign(opaque,local,"foyer_stainless_gate",
              lambda u,d,z:NICKEL if -59.02<u< -58.55 and abs(d)<4.02 else "foyer_stainless_gate",True)
    _reassign(opaque,local,"sign_channel_blue",
              lambda u,d,z:NAME if u< -61.075 and z>13.2 else "sign_channel_blue")


def _head(f):
    """Clerestory, thin pressure bars and visible head-depth construction."""
    box = f.box
    box(-59.19,-59.09,-5.239,5.239,4.343,6.262,RECESS)
    box(-60.479,-59.187,-5.236,5.236,4.329,4.404,FRAME)
    box(-60.475,-59.184,-5.236,5.236,6.173,6.251,DARK,True)
    for d in (-5.205,5.205):
        box(-60.459,-59.108,d-.026,d+.026,4.389,6.221,FRAME)
    # Frame the recess in groups of two overhead lights, without disturbing
    # the original ten glazed apertures, their silver edge beads or door grille.
    for i in range(9):
        d = -4.68+1.17*i
        box(-60.369,-59.763,d-.029,d+.029,4.404,6.183,FRAME)
        if i%2==0:
            box(-59.762,-59.18,d-.054,d+.054,4.41,6.173,TRIM)
        if i%2:
            box(-59.973,-59.68,d-.792,d+.792,6.087,6.175,FRAME,True)
            box(-59.947,-59.845,d-.709,d+.709,6.071,6.092,LIGHT,True)
    for z in (4.597,5.995):
        box(-59.742,-59.637,-5.186,5.186,z,z+.064,TRIM)
    for j in range(11):
        x = -4.94+j*.987
        box(-59.29,-59.194,x-.058,x+.058,4.406,6.154,FRAME)
        if j%3==1:
            for k in range(8):
                box(-59.34,-59.268,x+.135,x+.845,5.36+.064*k,5.394+.064*k,DARK)
    for s in (-1,1):
        # Blue-grey wing backings with shadow seams, some drawn blinds and
        # dark spandrel rails. The original clear tier below 4.26 m is retained.
        a,b = sorted((s*5.237,s*10.909))
        box(-59.944,-59.858,a,b,4.332,12.397,RECESS)
        for z in (4.343,6.257,9.207,12.342):
            box(-60.482,-59.937,a,b,z,z+.056,FRAME,True)
        for j in range(6):
            d = s*(5.246+j*1.13)
            box(-60.421,-59.924,d-.033,d+.033,4.365,12.394,TRIM)
        for j in ((1,4) if s>0 else (0,3)):
            d = s*(5.812+j*1.13)
            for k in range(18):
                z = 9.995+k*.128
                box(-60.174,-60.083,d-.517,d+.517,z,z+.044,NICKEL,True)
        for z in (6.245,9.21):
            box(-60.054,-59.986,a,b,z-.14,z+.178,FRAME)


def _jambs(f):
    """Small hardware limited to the jambs, underside and louver fixings."""
    box = f.box
    for side in (-1,1):
        d = side*4.16
        # Stainless toe protection, drain slots, rubber seal and hinge covers.
        box(-60.695,-60.674,d-.142,d+.142,.773,.954,NICKEL,True)
        for j in range(4):
            e = d-.088+.058*j
            box(-60.699,-60.693,e-.015,e+.015,.799,.814,DARK)
        a,b = sorted((side*3.997,side*4.026))
        box(-60.682,-60.65,a,b,.943,4.085,TRIM)
        for z in (1.064,2.422,3.648):
            box(-58.992,-58.832,a-.011,b+.011,z,z+.133,NICKEL)
        for z in (.847,1.851,2.98,4.011):
            for e in (d-.106,d+.106):
                f.tube((-60.698,e,z),(-60.68,e,z),.011,TRIM)
        # The nearest upright is above the information panels. No face of a
        # sign is covered by a strip, rivet or adhesive mark.
        for j in range(1,46,3):
            d = side*(5.26+j*.122)
            for z in (4.289,6.266,9.226):
                box(-60.853,-60.84,d-.017,d+.017,z-.029,z+.029,BACK)
                f.tube((-60.86,d,z),(-60.849,d,z),.0065,NICKEL)
    # Recessed service access in the soffit, a narrow return on the drip lip
    # and the cable tray running back to the existing security grille.
    for j in range(9):
        d = (j-4)*.906
        box(-60.53,-59.085,d-.006,d+.006,4.08,4.093,TRIM,True)
    for d in (-3.19,3.19):
        box(-60.071,-59.683,d-.238,d+.238,4.066,4.087,DARK,True)
        box(-60.047,-59.697,d-.213,d+.213,4.059,4.073,FRAME,True)
    box(-60.685,-60.632,-4.018,4.018,4.061,4.095,NICKEL,True)
    box(-58.98,-58.847,-3.946,3.946,4.004,4.071,FRAME,True)
    # Tie the existing raised station letters to the metal frieze.
    for d in (-2.48,-.853,.853,2.48):
        for z in (13.53,14.36):
            box(-61.083,-60.912,d-.055,d+.055,z-.041,z+.041,TRIM)


def _east(f,r20=False):
    """Hongda return. Cross braces and pressure strips stop above the awning."""
    box = f.box
    for z in (4.436,8.682):
        box(-57.808,-51.51,10.849,10.922,z,z+.056,BACK)
    for i in range(6):
        a = -57.772+i*1.033
        for sign in (1,-1):
            u,v = (a,a+1.005) if sign>0 else (a+1.005,a)
            d = 10.943+.021*sign
            f.tube((u,d,4.479),(v,d,8.689),.019,NICKEL if i%3==0 else FIN)
    for u in ((-52.308,-38.64) if r20 else (-56.59,-52.308,-38.64)):
        # Door closer brackets, door-edge gaskets and steel kick plates sit
        # within the jambs and clear the R10 handles and awning.
        w = .696 if u<-55. else .997
        box(u-w,u+w,10.593,10.628,1.003,1.091,NICKEL)
        for sign in (-1,1):
            t = u+sign*w*.724
            box(t-.139,t+.139,10.631,10.72,2.903,2.989,FRAME,True)
            f.tube((t,10.706,2.969),(t-sign*.257,10.678,3.034),.008,NICKEL)
            box(u+sign*.05-.012,u+sign*.05+.012,10.623,10.646,1.101,2.971,DARK)
    for j,(u,v) in enumerate(((-33.32,-31.18),(-30.57,-28.52),(-27.02,-25.035),
                              (-23.45,-21.23),(-19.42,-16.98))):
        for k in range(6+j%3):
            z = 2.195-.103*k
            box(u+.078,v-.078,10.083,10.154,z,z+.026,NICKEL,True)
        for t in (u+.157,v-.157):
            box(t-.009,t+.009,10.168,10.187,1.465,3.849,TRIM)


def _corner(f):
    """Smaller fins between the 660 mm primary pilasters on the opposite return."""
    from .station_viaduct import _subtract_intervals
    windows = ((-57.6,-55.3,9.50,14.30),(-53.8,-52.4,7.25,14.30),
               (-51.2,-49.8,7.25,12.05))
    for i in range(19):
        u = -60.8+.66*i
        for shift in (.22,.44):
            t = u+shift
            if t> -48.57:
                continue
            cuts = [(lo-.043,hi+.043) for a,b,lo,hi in windows if a-.052<t<b+.052]
            for a,b in _subtract_intervals(.774,15.655,cuts):
                f.box(t-.021,t+.021,-10.954,-10.804,a,b,FIN)
                for z in (4.261,6.238,9.193,12.377):
                    if a+.1<z<b-.1:
                        f.box(t-.094,t+.094,-10.852,-10.811,z,z+.039,BACK)
                        f.box(t-.022,t+.022,-10.958,-10.952,z+.009,z+.027,FRAME)
        # Folded edge joints on the deeper, original main mullions.
        for z in (4.258,6.235,9.19,12.374):
            if not any(a-.121<u<b+.121 and low<=z<=top for a,b,low,top in windows):
                f.box(u-.121,u+.121,-11.007,-10.989,z,z+.018,BACK)


def _gallery(f,path,height,side=1):
    """Equipment, suspended trays and guard panels behind existing curtain glass."""
    def band(points,lo,hi,z,h,mat):
        a,b = sorted((lo*side,hi*side))
        f.band(points,a,b,z,h,mat)
    def box(u,w,d0,d1,z,h,mat):
        a,b = sorted((d0*side,d1*side))
        f.box(u-w*.5,u+w*.5,a,b,z,z+h,mat,True)
    inner = 11.82 if side<0 else 11.27
    # Smooth, opaque service tray above open passenger level. The inner
    # light strips sit within the real recess, below the top window crossbar.
    band(path,inner,13.37,height-1.063,.095,FRAME)
    band(path,inner+.039,inner+.187,height-1.436,.267,STEEL)
    band(path,13.056,13.168,height-1.186,.118,DARK)
    band(path,12.922,12.983,1.471,.047,NICKEL)
    band(path,12.893,12.952,1.524,.031,FRAME)
    band(path,inner,inner+.07,.423,.238,TRIM)
    if side<0:
        band(path,12.875,12.946,.339,.619,NICKEL)
    for (u,z),(v,t) in zip(path,path[1:]):
        count = round((v-u)/1.14)
        for i in range(count):
            x = u+(v-u)*(i+.5)/count
            low = z+(t-z)*(i+.5)/count
            slope = (t-z)/(v-u)
            run = [(x-.392,low-.392*slope),(x+.392,low+.392*slope)]
            if i%2:
                band(run,13.067,13.155,height-1.223,.051,LIGHT)
            box(x,.047,12.89,12.989,low+.81,.691,NICKEL)
            box(x,.037,inner,13.36,low+height-1.441,.056,FRAME)
            if i%3==1:
                box(x,.156,inner-.082,inner+.11,low+.278,height-1.453,FRAME)
            if not slope and i%5==2:
                box(x,.867,inner+.079,inner+.261,low+.92,1.793,FRAME)
                box(x,.765,inner+.256,inner+.27,low+1.,1.598,BLUE)
                for k in range(6):
                    box(x-.064,.486,inner+.269,inner+.28,low+1.38+.132*k,.033,NICKEL)


def finish_station(scene,folder,r20=False):
    """Replace only the two station mesh paths. Preserve bindings and board IDs."""
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    if FIN in specs[SHELL]["materials"]:
        return
    opaque,panes = MeshBuilder(SHELL),MeshBuilder(PANES)
    for mesh in (opaque,panes):
        _retain(mesh,(root/specs[mesh.name]["obj_path"]).read_text(encoding="utf-8"),Counter())
    _separate(opaque,panes)
    facade = _Elevation(opaque,*ST_CENTER,ST_BRG,FWD,RIGHT)
    _head(facade)
    _jambs(facade)
    _east(facade,r20)
    _corner(facade)
    _gallery(facade,[(-55.66,8.853),(-47.21,8.853)],5.569)
    _gallery(facade,[(-40.63,8.37),(-26.11,8.37),(-13.49,.824),(-9.14,.824)],5.617)
    _gallery(facade,[(-47.70,8.02),(-39.42,8.02)],4.58,-1)
    _gallery(facade,[(-39.,.765),(-32.72,.765),(-20.10,8.02),(-13.82,8.02)],4.58,-1)
    _materials(scene,root)
    if len(opaque.materials_used)>64:
        raise ValueError("Station opaque slots exceed the Nanite material limit")
    for mesh in (opaque,panes):
        if set(mesh.materials_used)-scene["materials"].keys():
            raise ValueError("Unregistered station finish")
        spec = specs[mesh.name]
        spec.update(obj_path=f"meshes/{mesh.name}_r15.obj",materials=mesh.materials_used)
        mesh.export_obj(root/spec["obj_path"])
        ids = scene.setdefault("r15_meshes",[])
        if mesh.name not in ids:
            ids.append(mesh.name)
