"""Seated winter commuter and electric scooter, baked in one local mesh.

Metres. X forward, Y left, Z up. The origin lies midway between the tyre
contacts. Place at road height and rotate by the same bearing as R06 traffic.
No placement, animation or additional actor is created in this module.
"""
from __future__ import annotations

from math import atan2, cos, degrees, hypot, pi, sin, tau
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as cycle
from . import a1_r14_commuters as human
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r12_clothing import NAVY, SNOW, WEB


MID = "R16_Rider"
BODY, HAT, QUILT = "r16_enamel", "r16_helmet", "r16_quilt"
STRIP, GLOVE = "r16_piping", "r16_mitten"
HIP = (-.291, 0., .823)
PITCH = -8.5
TREAD = .290
HALF_WB = .589


def _part(mb):
    return _Part(mb,(0.,0.),0.,90.)


class _Rolling(_Part):
    """Omit both R13 parking-stand parts while building the running gear."""
    def link(self, mat, start, end, *args, **kw):
        if start != (-.147,0,.289) or end != (-.215,.175,.015):
            if mat==cycle.VINYL and start[2]==end[2]==.286:
                # Include an exact crown vertex at z=.290 below each sole.
                kw["n"]=8
            super().link(mat,start,end,*args,**kw)

    def box(self, x, y, z, *args, **kw):
        if (x,y,z)!=(-.215,.175,0.):
            super().box(x,y,z,*args,**kw)


def _scooter():
    raw=MeshBuilder()
    p=_Rolling(raw,(0.,0.),0.,90.)
    cycle._wheels(p,True,2)
    cycle._moped(p,2)
    # Lengthen only the step-through opening. The rim diameters, fork
    # geometry, seat upholstery and handlebar grip positions stay rigid.
    def stretch(x,y,z):
        return x+.054*max(-1.,min(1.,(x-.03)/.13)),y,z
    vertices=[stretch(*v) for v in raw._verts]
    out=MeshBuilder()
    for mat,faces in raw._faces_by_mat.items():
        for face in faces:
            out.add_triangle(*(vertices[i-1] for i,_,_ in face),BODY if mat==cycle.COAT else mat,
                             uvs=tuple(raw._uvs[t-1] for _,t,_ in face))
    return out


def _pose_limb(out, segment, start, end, length):
    """Orient a local downward sleeve/trouser leg along a measured joint pair."""
    x,y,z=(b-a for a,b in zip(start,end))
    sign=1 if x>=0 else -1
    pitch=degrees(atan2(sign*hypot(x,y),-z))
    yaw=degrees(atan2(sign*y,sign*x))
    scale=hypot(x,y,z)/length
    # Keep fabric thickness unchanged as the sleeve bunches near a joint.
    segment._verts=[(a,b,c*scale) for a,b,c in segment._verts]
    def normal(a,b,c):
        c/=scale
        d=hypot(a,b,c)
        return a/d,b/d,c/d
    segment._normals=[normal(*v) for v in segment._normals]
    human._append(out,segment,start,pitch,yaw)


def _helmet(mb):
    """Open-face shell, rubber welt, insulated liner, short peak and chin webbing."""
    p=_part(mb)
    def row(h,x,rx,ry,drop=0.):
        return [(x+rx*cos(t),ry*sin(t),h-drop*((1.-cos(t))*.5)**.67)
                for t in (i*tau/40 for i in range(40))]
    brim = row(.757,.012,.129,.111,.113)
    mb.add_loft([brim,row(.785,.012,.134,.115,.087),
                 row(.816,.011,.119,.105,.047),row(.845,.008,.091,.082,.018),
                 row(.861,.005,.048,.043,.004),row(.864,.006,.009,.008)],
                HAT,cap_end=True)
    mb.add_loft([row(.751,.012,.105,.094,.108),row(.748,.012,.128,.111,.113),
                 brim],cycle.GRAPHITE)
    mb.add_loft([row(.767,.012,.129,.109,.107),row(.768,.012,.133,.115,.107),
                 row(.778,.012,.135,.116,.105),row(.779,.012,.129,.11,.105)],BODY)
    peak=[]
    for j in range(17):
        a=(j-8)*.114
        x=.011+.129*cos(a)
        y=.111*sin(a)
        lip=.009+.047*cos(a*1.59)
        peak.append([(x-.005,y,.753),(x+lip,y,.741),(x+lip,y,.749),(x-.005,y,.763)])
    mb.add_loft(peak,cycle.GRAPHITE,cap_start=True,cap_end=True)
    for side in (-1,1):
        p.oval(WEB,-.024,.086*side,.66,.043,.017,.062,14)
        p.link(cycle.ALLOY,(-.01,.101*side,.69),(-.01,.116*side,.69),.013,n=12)
        cycle._pipe(p,WEB,[(-.016,.10*side,.679),(.022,.082*side,.619),
                           (.055,.058*side,.575),(.064,0.,.557)],.009,7)
        p.link(cycle.GRAPHITE,(-.062,.098*side,.683),(.031,.075*side,.603),.007)
        for index in (8,12):
            x,y,z=row(.816,.011,.119,.105,.047)[index*side]
            p.oval(cycle.GRAPHITE,x,y,z,.015,.005,.005,10)
    p.oval(STRIP,-.12,0.,.714,.011,.056,.015,16)
    p.shell(WEB,[(.452,.002,0.,.105,.106),(.492,.003,0.,.121,.115),
                 (.54,.007,0.,.105,.097),(.568,.015,0.,.086,.085)],24)


def _glove(p, side, gx):
    gy=side*.233
    # Cuffed insulated mitts articulate around the 42 mm grips. The thumb
    # curls underneath the stem side of each grip, clear of the brake lever.
    p.shell(GLOVE,[(.978,gx+.008,gy,.026,.036),(.993,gx+.002,gy,.043,.046),
                   (1.019,gx-.013,gy,.060,.049),(1.047,gx-.022,gy,.058,.048),
                   (1.065,gx-.027,gy,.042,.039),(1.07,gx-.03,gy,.027,.027)],16)
    p.link(GLOVE,(gx-.024,gy-.037*side,1.031),(gx+.014,gy-.044*side,.994),.022,.017,10)
    p.link(WEB,(gx-.102,gy,1.028),(gx-.054,gy,1.025),.048,.043,16)
    p.link(cycle.VINYL,(gx-.089,gy,1.029),(gx-.081,gy,1.028),.049,n=16)
    for j in (-1,0,1):
        y=gy+j*.021
        cycle._pipe(p,WEB,[(gx+.041,y,.994),(gx+.043,y,1.017),
                            (gx+.031,y,1.045),(gx+.018,y,1.055)],.0023,5)


def _apron(p):
    """Quilted wind apron arches over the knees and folds around the shins."""
    # Each longitudinal station gives crown, half width and hanging hem.
    rows=[(-.191,.991,.205,.697),(-.119,.947,.239,.623),(-.025,.927,.253,.507),
          (.097,.909,.257,.424),(.163,.895,.257,.403),(.222,.876,.246,.412),
          (.27,.866,.231,.467),(.302,.87,.203,.608)]
    def cross(x,z,w,hem,t,fill=0.):
        a=abs(t)
        d=-1 if t<0 else 1
        # Roll over the outside of the knee before falling nearly vertically.
        if a<=.56:
            y=w*1.573*a
            height=z-.022*(a/.56)**2
        else:
            u=(a-.56)/.44
            y=w*(.881+.119*sin(min(1.,u*3.5)*pi/2))
            height=(z-.022)+(hem-z+.022)*u**1.26
        puff=.0062*fill*sin(pi*(.17+.73*a))
        ripple=.0034*cos(x*54.+3.*t)*sin(a*pi)
        trailing=max(0.,(a-.59)/.41)**1.4
        return (x-.026*trailing, (y+puff*a)*d,
                height+ripple+puff*(1.-a)+trailing*(.009*sin(45*x+t)-.011*d))
    strips=[]
    for i,r in enumerate(rows[:-1]):
        for k in range(4):
            x,z,w,h=(a+(b-a)*k/4 for a,b in zip(r,rows[i+1]))
            strips.append([cross(x,z,w,h,j/20.,sin(k*pi/4)) for j in range(-20,21)])
    strips.append([cross(*rows[-1],j/20.) for j in range(-20,21)])
    for i,(a,b) in enumerate(zip(strips,strips[1:])):
        for j in range(40):
            q=a[j],b[j],b[j+1],a[j+1]
            uv=((i/16,j/14),((i+1)/16,j/14),((i+1)/16,(j+1)/14),(i/16,(j+1)/14))
            p.mb.add_quad(*q,QUILT,uvs=uv)
    for line in (strips[0],strips[-1],[row[0] for row in strips],[row[-1] for row in strips]):
        cycle._pipe(p,WEB,line,.0065,7)
    for i in (4,8,12,16,20,24):
        cycle._pipe(p,WEB,strips[i],.00175,5)
    for side in (-1,1):
        for j in (2,9):
            cycle._pipe(p,STRIP if j==2 else WEB,[row[j if side<0 else -1-j]
                        for row in strips],.0041 if j==2 else .0017,6)
        cycle._pipe(p,WEB,[(.268,.188*side,.85),(.291,.177*side,.909),
                            (.301,.173*side,1.007)],.012,8)


def _build():
    parts=human._parts(0,neck_fit=True)
    out=MeshBuilder(MID)
    human._append(out,parts["torso"],HIP,PITCH)
    accessories=_scooter()
    p=_part(accessories)
    _apron(p)
    helmet=MeshBuilder()
    _helmet(helmet)
    for suffix,d in (("_l",1),("_r",-1)):
        hip=(HIP[0],d*.094,HIP[2])
        knee=(.123,d*.151,.764)
        ankle=(-.011,d*.086,TREAD+.078)
        _pose_limb(out,parts["thigh"+suffix],hip,knee,.435)
        _pose_limb(out,parts["shin"+suffix],knee,ankle,.43)
        human._append(out,parts["shoe"+suffix],ankle)
        shoulder=(HIP[0]+.067,d*.205,HIP[2]+.448)
        elbow=(-.025-.011*d,d*.26,1.046)
        gx=.219-.016*d+.0075+.054
        wrist=(gx-.075,.213*d,1.026)
        _pose_limb(out,parts["upper"+suffix],shoulder,elbow,.305)
        forearm=parts["lower"+suffix]
        # Omit the relaxed fingers. All exposed surfaces are now glove fabric.
        for name in ("r14_skin_0","r14_nail_0"):
            forearm._faces_by_mat.pop(name,None)
        _pose_limb(out,forearm,elbow,wrist,.257)
        _glove(p,d,gx)
    for mesh,origin,pitch in ((accessories,(0.,0.,0.),0.),(helmet,HIP,PITCH)):
        _smooth(mesh)
        share_smooth_vertices(mesh)
        human._append(out,mesh,origin,pitch)
    # Strip unused vertices of the omitted open hands before OBJ export.
    share_smooth_vertices(out)
    return out


def finish_rider(scene,folder):
    """Register a local mesh and alternative slot overrides for the motion pass."""
    if any(spec["id"]==MID for spec in scene["custom_meshes"]):
        return
    mats=scene["materials"]
    mats[BODY]=dict(mats["r13_indigo"],base_color=[.128,.244,.32])
    mats[HAT]=dict(mats["r13_pearl"],base_color=[.868,.852,.785],roughness=.29)
    mats[QUILT]=dict(mats[SNOW],texture_tint_linear=[.138,.172,.212],two_sided=True)
    mats["r16_moss"]=dict(mats[QUILT],texture_tint_linear=[.155,.223,.156])
    mats[GLOVE]=dict(mats[WEB],texture_tint_linear=[.73,.76,.794])
    mats[STRIP]=dict(mats["guardrail_white"],base_color=[.648,.658,.631],roughness=.45)
    mesh=_build()
    variants=[{}, {NAVY:"r12_wool", QUILT:"r16_moss", BODY:"r13_garnet", HAT:"r13_ink"}]
    missing=(set(mesh.materials_used)|set(variants[1].values()))-mats.keys()
    if missing:
        raise ValueError(f"R16 requires the R13 cycles and R14 commuter materials: {missing}")
    rel=f"meshes/{MID}.obj"
    mesh.export_obj(Path(folder)/rel)
    scene["custom_meshes"].append(dict(id=MID,obj_path=rel,category="prop",
                                       materials=mesh.materials_used,source="generated"))
    scene["r16_rider"]=dict(mesh_id=MID,variants=variants,wheelbase_m=2*HALF_WB,
                            tyre_radius_m=.222,footboard_m=TREAD)
    for key in ("r16_meshes","r09_import_normals"):
        index=scene.setdefault(key,[])
        if MID not in index:
            index.append(MID)
