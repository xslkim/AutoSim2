"""Rongjing approach and Hongda street furniture, R04 P01/P02b/P05b and R05 S02.

Road distances in metres. The diagonal markings and posts take the place
of the final 7.5 m of the former raised median. No street imagery is used
as a surface. Sign text and graphics are original, inferred for the demo.
"""
from math import cos, sin, pi, tau
from pathlib import Path

from PIL import Image, ImageDraw
from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r10_hongda import street_edge
from .a1_r11_shelter import _text
from .roads_streetscape import _line_point, RJ_ORIGIN, RJ_BRG, HD_BRG

DARK = "portal_metal_dark"
INOX = "foyer_stainless_interior"
WHITE = "guardrail_white"
STEEL = "metal_silver_clad"
OXIDE = "r19_rubber_red"
REFLECT = "r19_film"
NO_WALK = "r19_no_walk"
STREET = "r19_hongda_name"


def xy(s,r):
    return _line_point(RJ_ORIGIN,RJ_BRG,s,r)


def _signs(scene,folder):
    mats=scene["materials"]
    mats[OXIDE]=dict(mats["lantern_red"],base_color=[.72,.14,.142],roughness=.58,metallic=0.)
    mats[REFLECT]=dict(mats[WHITE],base_color=[.9,.87,.792],roughness=.28,metallic=.23)
    # Double-sided street name at the cycle path. Its diamond terminal is
    # visible across the street beside the yellow van and litter bin.
    name=Image.new("RGB",(1536,512),"#227763")
    pen=ImageDraw.Draw(name)
    pen.rounded_rectangle((23,23,1512,488),62,outline="#faf5d4",width=13)
    for x in (119,1417):
        pen.polygon([(x,172),(x+42,256),(x,340),(x-42,256)],fill="#d5e5c5")
    _text(pen,(768,181),"宏 达 中 路",221,"#fffde9","mm")
    _text(pen,(768,388),"HONGDA  ZHONGLU",83,"#e6f0df","mm",False)
    warning=Image.new("RGB",(640,960),"#1c50a7")
    pen=ImageDraw.Draw(warning)
    pen.rounded_rectangle((11,11,628,948),24,outline="#9fbbeb",width=5)
    pen.ellipse((57,36,583,562),fill="#efeada",outline="#c12f2d",width=32)
    dark="#222e3c"
    pen.ellipse((333,117,399,183),fill=dark)
    for elbow in (((262,257),(316,220),(375,300),(429,310)),
                  ((316,218),(271,352),(363,396),(390,470)),
                  ((267,349),(227,411),(158,437)),((262,256),(220,307))):
        pen.line(elbow,dark,34,joint="curve")
    pen.line((146,111,495,490),"#ba2e28",32)
    _text(pen,(320,653),"行人禁止通行",91,"#f1f0ec","mm")
    _text(pen,(320,773),"请走人行横道",74,"#e1ede9","mm")
    _text(pen,(320,883),"USE CROSSWALK",45,"#bdd6ed","mm",False)
    for key,picture in ((STREET,name),(NO_WALK,warning)):
        rel="textures/"+key+".png"
        picture.save(folder/rel,compress_level=2)
        scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
        mats[key]=dict(mats["r11_stop_name"],texture_id=key,roughness=.355,metallic=.13,
                       specular=.44,emissive_strength=.087)


def _island(mb):
    # Finish the flat R13 median: its end face is at s=144.80.
    for inset,lo,top,mat in ((0.,.018,.163,"stone_paving_flagstone"),
                             (.117,.163,.181,"r13_sandstone")):
        points=[xy(144.8+(1.56-inset)*sin(i*pi/20),(1.56-inset)*cos(i*pi/20))
                for i in range(21)]
        mb.add_extruded_polygon(points,lo,top,mat,uv_scale_m=2.6)
    for i in range(1,10):
        a=pi*i/10
        mb.add_box(*xy(144.8+1.497*sin(a),1.497*cos(a)),.163,.123,.014,.002,
                   "concrete_dark",bearing_deg=RJ_BRG+90.-18.*i)
    paint="r11_worn_paint"
    for sign in (-1,1):
        mb.add_ribbon_strip([xy(144.86,sign*1.641),xy(153.44,sign*1.641)],
                            .116,.019,.026,paint,uv_scale_m=2.3)
    for k in range(5):
        start=146.114+k*1.379
        mb.add_ribbon_strip([xy(start,1.59),xy(start+1.17,-1.59)],.357,.021,.027,paint,
                            uv_scale_m=1.26)
    # Flexible red rubber posts with alternate dirty reflective cuffs, oval
    # anchor feet and a few slight leans. Keep the crosswalk unobstructed.
    for side in (-1,1):
        for i in range(6):
            x,y=145.65+i*1.493,side*1.382
            dx=(.115 if i==3 and side<0 else .016*sin(x*4))
            dy=.026*cos(i*3.76+side)
            mb.add_cylinder(*xy(x,y),.018,.126,.112,.029,OXIDE,segments=16)
            for j in range(3):
                a=tau*j/3.
                mb.add_cylinder(*xy(x+.091*cos(a),y+.091*sin(a)),.047,.012,.012,.009,INOX,segments=6)
            prof=((.047,.073),(.092,.058),(.281,.047),(.369,.046),(.45,.045),(.49,.044),
                  (.551,.044),(.595,.043),(.659,.043),(.693,.042),(.702,.035))
            def ring(z,rad):
                return [(*xy(x+dx*z*z+rad*cos(tau*j/14),y+dy*z+rad*sin(tau*j/14)),z)
                        for j in range(14)]
            for j,(a,b) in enumerate(zip(prof,prof[1:])):
                mb.add_loft([ring(*a),ring(*b)],REFLECT if j in (3,5,7) else OXIDE,
                            cap_end=(j==9))


def repeater(mb,actors):
    """Intermediate light on the refuge. Share all signal timing channels."""
    from .a1_r18_signals import _frame, _optic, COLOURS
    pos=xy(144.11,0.)
    for z,r,r2,h in ((.181,.185,.17,.052),(.233,.083,.063,4.28)):
        mb.add_cylinder(*pos,z,r,r2,h,STEEL,segments=20)
    for j in range(6):
        a=tau*j/6
        mb.add_cylinder(*xy(144.11+.135*cos(a),.135*sin(a)),.233,.017,.017,.035,DARK,segments=6)
    mb.add_box(*xy(144.259,0.),3.354,.25,.398,1.133,DARK,bearing_deg=RJ_BRG,bottom=True)
    for i,c in enumerate(COLOURS):
        z=4.268-i*.35
        _optic(mb,actors,_frame(144.259-169.,0.,z,1.,0.),.129,.141,"RJ_"+c)
        for d in (-1,1):
            mb.add_box(*xy(144.455,d*.166),z-.06,.18,.022,.219,DARK,bearing_deg=RJ_BRG)
        mb.add_box(*xy(144.455,0.),z+.159,.207,.354,.022,DARK,bearing_deg=RJ_BRG,bottom=True)


def _posts(mb):
    # The blue sign is clamped on a post immediately behind the end of
    # the gold divider. Leave clearance to the moving cycle and car rigs.
    base=xy(149.03,10.628)
    for z,a,b,h in ((.018,.131,.112,.089),(.107,.06,.045,4.54)):
        mb.add_cylinder(*base,z,a,b,h,STEEL,segments=16)
    for z in (3.56,4.37):
        mb.add_box(*xy(149.109,10.628),z,.066,.803,.039,INOX,bearing_deg=RJ_BRG)
        mb.add_cylinder(*base,z-.028,.066,.066,.097,INOX,segments=14)
    mb.add_textured_panel(*xy(149.184,10.628),3.985,.89,1.335,RJ_BRG,NO_WALK,STEEL,.069)
    # Hongda has a bend: the ground point follows the R10 tessellated kerb.
    sign=street_edge(25.08,1.,.79)
    for z,a,b,h,mat in ((.16,.128,.097,.059,INOX),(.219,.053,.043,2.945,"r13_ochre"),
                         (3.164,.053,.027,.047,INOX)):
        mb.add_cylinder(*sign,z,a,b,h,mat,segments=18)
    for side in (-1,1):
        facing=HD_BRG-side*90.-5.
        mb.add_textured_panel(*_line_point(sign,facing,.075),2.905,1.508,.502,
                              facing,STREET,INOX,.054)
    # Sheet-metal combined bin. A short closed liner under a hood, plus
    # individual latches, opening bevels and a shadow gap at the plinth.
    org=street_edge(30.31,1.,.719)
    def box(a,b,h,l,w,d,mat):
        mb.add_box(*_line_point(org,HD_BRG-8.,a,b),h,l,w,d,mat,
                   bearing_deg=HD_BRG-8.,bottom=True)
    box(0.,0.,.16,.728,.313,.076,DARK)
    box(0.,0.,.236,.778,.339,.648,INOX)
    box(0.,0.,.884,.753,.256,.169,DARK)
    box(0.,0.,1.053,.836,.396,.073,STEEL)
    for i in (-1,0,1):
        box(i*.373,0.,.881,.043,.362,.176,INOX)
    for i in (-1,1):
        box(i*.19,-.174,.286,.361,.018,.551,STEEL)
        box(i*.19,-.19,.654,.087,.017,.037,DARK)
        box(i*.19,-.183,.837,.337,.023,.034,"sign_blue" if i>0 else "r13_ochre")


def finish_frontage(scene,folder):
    if any(p["id"]=="R19_Frontage" for p in scene["props"]):
        return
    folder=Path(folder)
    _signs(scene,folder)
    mb=MeshBuilder("R19_Frontage")
    _island(mb)
    _posts(mb)
    path="meshes/"+mb.name+".obj"
    mb.export_obj(folder/path)
    scene["custom_meshes"].append(dict(id=mb.name,obj_path=path,category="prop",
        source="generated",materials=mb.materials_used))
    actor=next(p for p in scene["props"] if p["mesh_id"]=="beijing_guardrails")
    scene["props"].append(dict(actor,id=mb.name,mesh_id=mb.name,source="generated",
                               tags=["R19","Rongjing","Hongda"]))
    assert any(m["id"]=="R19_Sweeper" for m in scene["custom_meshes"])
    scene["props"].append(dict(actor,id="R19_Sweeper",mesh_id="R19_Sweeper",
        position_en_m=[*street_edge(32.,1.,-1.1),.015],bearing_deg=HD_BRG+188.,
        tags=["R19","Hongda","cycle_lane","stopped"],source="generated"))
    for mid in (mb.name,"beijing_street_furniture","R18_Signal_Lenses",
                *("R18_Signal_RJ_"+key for key in ("red","amber","green"))):
        if mid not in scene["r19_meshes"]:
            scene["r19_meshes"].append(mid)
    scene["nanite_meshes"].append(mb.name)
