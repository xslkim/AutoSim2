"""Switchable Hongda / Rongjing lamps in world ENU coordinates.

Keep the three existing types of mast, backing, hoods and cabling. The
unlit optics remain mounted when a luminous group moves below grade.
"""
from math import cos, radians, sin, tau
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import HD_BRG, INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _line_point


TRIM = "portal_metal_dark"
BLANK = "r18_signal_dark"
COLOURS = ("red","amber","green")
SEGMENTS = "abcdefg"
ON = {"RJ_green","HD_red","PED_red","T_b","T_c","U_a","U_b","U_c"}


def _materials(scene):
    m = scene["materials"]
    m[BLANK] = dict(m[TRIM],base_color=[.028,.037,.042],metallic=.224,
                    roughness=.28,specular=.63)
    for colour,tone in (("red",[1.,.029,.012]),("amber",[1.,.36,.007]),
                        ("green",[.015,.889,.288])):
        key = "r18_signal_"+colour
        m[key] = dict(m["traffic_light_green"],base_color=tone,emissive_color=tone,
                      emissive_strength=3.34 if colour!="green" else 2.89,
                      metallic=.047,roughness=.226,specular=.59)
        m[key+"_edge"] = dict(m[key],emissive_strength=1.38,roughness=.174)


def _frame(s,r,z,u,v):
    """Viewer's right, up and forward from a face with outward normal (u,v)."""
    def point(x,y,q):
        en = _line_point(RJ_ORIGIN,RJ_BRG,INT_HONGDA_S+s+u*q+v*x,r+v*q-u*x)
        return (*en,z+y)
    return point


def _circle(p,x,y,q,r,n=24):
    return [p(x+r*cos(i*tau/n),y+r*sin(i*tau/n),q) for i in range(n)]


def _optic(mount,actors,p,front,radius,key):
    """Rolled rim, recessed permanent dark lens and shallow convex lamp."""
    def row(d,f):
        return _circle(p,0.,0.,front+d,radius*f)
    mount.add_loft([row(-.003,1.095),row(.009,1.064),row(.012,1.031),
                    row(.011,.954),row(.004,.938)],TRIM)
    mount.add_loft([row(.003,.946),row(.006,.812)],BLANK,cap_end=True)
    if key.startswith("PED"):
        return
    mat = "r18_signal_"+key.split("_")[1]
    mb = actors[key]
    mb.add_loft([row(.007,.929),row(.012,.854)],mat+"_edge")
    mb.add_loft([row(.012,.854),row(.017,.612),row(.019,.307)],mat,cap_end=True)


def _polygon(mb,mat,points):
    # Points are counterclockwise on a convex, outward-facing light surface.
    for j in range(1,len(points)-1):
        mb.add_triangle(points[0],points[j],points[j+1],mat)


def _figure(mb,p,walk):
    """Standing stop figure or a side-on walking figure on the lower head."""
    mat = "r18_signal_green" if walk else "r18_signal_red"
    _polygon(mb,mat,_circle(p,.022 if walk else 0.,.092,.314,.026,16))
    def stroke(a,b,w,q):
        dx,dy = b[0]-a[0],b[1]-a[1]
        scale = w*.5/(dx*dx+dy*dy)**.5
        x,y = -dy*scale,dx*scale
        _polygon(mb,mat,[p(a[0]-x,a[1]-y,q),p(b[0]-x,b[1]-y,q),
                         p(b[0]+x,b[1]+y,q),p(a[0]+x,a[1]+y,q)])
    if walk:
        stroke((-.016,-.027),(.014,.062),.044,.312)
        for a,b,c,y in (((.02,.043),(.052,.012),(.09,.031),.021),
                        ((-.002,.042),(-.058,.016),(-.074,-.027),.021),
                        ((-.008,-.017),(.037,-.049),(.063,-.105),.028),
                        ((-.017,-.022),(-.04,-.072),(-.088,-.091),.028)):
            stroke(a,b,y,.313)
            stroke(b,c,y,.315)
    else:
        stroke((0.,-.028),(0.,.061),.067,.31)
        stroke((-.047,.045),(.047,.045),.031,.312)
        for d in (-1,1):
            stroke((d*.021,-.019),(d*.021,-.111),.027,.312)
            stroke((d*.05,.049),(d*.05,-.029),.018,.314)


def _digits(actors,p):
    """Two chamfered, front-only seven-segment displays. T is viewer left."""
    for prefix,offset in (("T",-.116),("U",.116)):
        for part in SEGMENTS:
            vertical = part in "bcef"
            x = offset+(.079 if part in "bc" else -.079 if part in "ef" else 0.)
            y = {"a":.16,"d":-.16,"g":0.}.get(part,.08 if part in "bf" else -.08)
            outline = ((-.074,0.),(-.059,-.016),(.059,-.016),
                       (.074,0.),(.059,.016),(-.059,.016))
            pts = [p(x-b,y+a,.146) if vertical else p(x+a,y+b,.146) for a,b in outline]
            _polygon(actors[prefix+"_"+part],"r18_signal_green",pts)


def _signals():
    keys = [road+"_"+tone for road in ("RJ","HD") for tone in COLOURS]
    keys.extend(("PED_red","PED_green"))
    keys.extend(prefix+"_"+part for prefix in ("T","U") for part in SEGMENTS)
    actors = {k:MeshBuilder("R18_Signal_"+k) for k in keys}
    mount = MeshBuilder("R18_Signal_Lenses")
    for side in (-1,1):
        # RJ heads are inset inside the existing rectangular visors. Their
        # box primitives were defined by bottom height, not lens centre.
        s = side*16.2
        for arm in (3.2,5.8,8.3):
            for i,tone in enumerate(COLOURS):
                p = _frame(s,side*(14.95-arm),6.675-.35*i,-side,0.)
                _optic(mount,actors,p,.19,.097,"RJ_"+tone)
        _digits(actors,_frame(s,side*10.45,6.33,-side,0.))
        # Hongda heads and walking buttons use the local RJ perpendicular.
        r = side*20.64
        base = r*sin(radians(RJ_BRG+90.-HD_BRG))-side*10.91
        for arm in (5.48,8.84):
            for i,tone in enumerate(COLOURS):
                p = _frame(base+side*arm,r,6.142-i*.349,0.,-side)
                _optic(mount,actors,p,.175,.135,"HD_"+tone)
        for edge in (-1,1):
            for colour,z in (("red",3.025),("green",2.64)):
                p = _frame(edge*15.48,side*14.96,z,0.,-side)
                key = "PED_"+colour
                _optic(mount,actors,p,.295,.14,key)
                _figure(actors[key],p,colour=="green")
    return mount,actors


def finish_signals(scene,folder,refuge=False):
    """Retain the static RJ green, HD red, pedestrian red, 17-second state."""
    if scene.get("r18_signals"):
        return
    _materials(scene)
    mount,actors = _signals()
    if refuge:
        from .a1_r19_frontage import repeater
        repeater(mount,actors)
    # The mast mesh loses the baked aspects in this revision. Give it the
    # same cache suffix as the switchable heads so old digits cannot linger.
    ids = scene.setdefault("r18_meshes",[])
    if "beijing_street_furniture" not in ids:
        ids.append("beijing_street_furniture")
    for key,mb in [("Lenses",mount),*actors.items()]:
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(Path(folder)/path)
        scene["custom_meshes"].append(dict(id=mb.name,obj_path=path,category="prop",
                                          source="generated",materials=mb.materials_used))
        z = 0. if mb is mount or key in ON else -40.
        scene["props"].append(dict(id=mb.name,mesh_id=mb.name,category="props",kind="mesh",
                                   material=mb.materials_used[0],material_overrides={},
                                   position_en_m=[0.,0.,z],bearing_deg=90.,size_m=[1.,1.,1.],
                                   pitch_deg=0.,roll_deg=0.,cast_shadow=mb is mount,
                                   source="generated",tags=["R18_Optics" if mb is mount else "R18_Signal"]))
        ids.append(mb.name)
    scene["r18_signals"] = {k:m.name for k,m in actors.items()}
