"""R31. Fill the central commercial gallery and west end wall, using the
existing pier axes and floor slabs. Tenants, displays and finishes are original
scene dressing. The images used for camera registration never enter the scene.
"""
from math import sin,cos,pi
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image,ImageDraw
from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_curtain import LEVELS, ALLOY, LAMP
from .a1_r09_storefront import _Face, PALE, STEEL, DARK, SILVER, SLATE, WOOD, BRASS
from .a1_r11_shelter import _text
from .a1_r13_mall import _xy, _panel, EDGE, SEAM, COAT, IGU
from .roads_streetscape import RJ_BRG


ART=("r31_gallery_pottery","r31_gallery_jazz","r31_gallery_linen")
MID="R31_UpperStores"


def _poster(style):
    pale=(244,236,219)
    tone=((175,69,39),(38,78,94),(204,183,145))[style]
    dark=(42,52,51)
    paper=pale if style==1 else tone
    ink=tone if style==1 else pale if style==0 else dark
    im=Image.new("RGB",(720,1080),paper)
    d=ImageDraw.Draw(im)
    _text(d,(46,68),("CERAMICS","LIVE  IN  THE  CITY","WINTER  STUDIO")[style],30,ink)
    _text(d,(666,68),"0"+str(style+1),30,ink,"rm")
    d.line((48,116,674,116),ink,4)
    _text(d,(40,238),("手作陶器","城市爵士","冬日衣橱")[style],126,ink)
    if style==0:
        for x,z,scale,color in ((447,837,1.12,pale),(248,927,.86,dark)):
            def point(y,r):
                return (x+scale*r,z+scale*y)
            profile=[(-432,58),(-421,61),(-419,53),(-385,51),(-353,96),(-310,141),
                     (-286,153),(-248,161),(-205,159),(-94,124),(-22,69),(0,68)]
            d.polygon([point(y,r) for y,r in profile]+[point(y,-r) for y,r in profile[::-1]],color)
            for y,r in profile[6:9]:
                d.line((point(y,-r*.96),point(y,r*.96)),tone,4)
    if style==1:
        for i in range(10):
            x=70+62*i
            h=81+168*(.5+.5*sin(i*1.83))
            d.rounded_rectangle((x,622-h,x+37,622+h),18,(184,68,42) if i<5 else tone)
        d.ellipse((257,510,469,722),pale)
        d.ellipse((282,535,444,697),tone)
        d.ellipse((349,602,377,630),pale)
    if style==2:
        d.polygon(((106,422),(289,366),(350,432),(411,366),(604,422),
                   (688,718),(593,734),(515,543),(543,896),(179,896),(187,543),(107,734),(28,718)),pale)
        for i in range(15):
            d.line((190,582+16*i,521,582+16*i),dark,6)
        d.line(((289,366),(350,432),(411,366)),dark,12)
    _text(d,(46,986),("器物与生活","周末现场","自然织物")[style],44,ink)
    _text(d,(672,988),"亦庄",34,ink,"rm")
    return im


def _printwork(scene,root):
    mats=scene["materials"]
    for i,key in enumerate(ART):
        path=f"textures/{key}.png"
        _poster(i).save(root/path)
        scene["textures"].append(dict(id=key,path=path,srgb=True,source="generated"))
        mats[key]=dict(mats["r28_area"],texture_id=key,emissive_textured=True,
            emissive_color=[1.,.937,.84],emissive_strength=(.58,.33,.42)[i],roughness=.49)
    # Give the upper floors some transmitted light even in the backlit view.
    mats[IGU].update(opacity=.436,roughness=.112,specular=.89,metallic=.46)
    mats["r31_brick"]=dict(mats[WOOD],texture_id=None,normal_texture_id=None,
        roughness_texture_id=None,base_color=[.5,.215,.165],roughness=.57,
        metallic=.125,emissive_strength=0.)
    mats["r31_cream"]=dict(mats[PALE],texture_id=None,normal_texture_id=None,
        roughness_texture_id=None,base_color=[.847,.771,.652],metallic=.14,
        roughness=.44,emissive_strength=0.)


class _Return(_Face):
    def __init__(self,mb):
        super().__init__(mb,_xy,RJ_BRG-90.,29.)
    def at(self,t,d):
        return _xy(self.line+d,-t)


def _west(mb):
    f=_Return(mb)
    box=f.box
    # The upper grey infill facing the bridge link. The last 1.6 m before
    # the service core stays opaque. Slats end just short of the top coping.
    box(-49.65,-.038,11.986,19.912,.061,8.664,SEAM,True)
    for i in range(17):
        r=39.718+(i+.5)*1.166
        for z,h in ((11.998,.963),(12.976,1.165),(14.157,1.25),(15.422,1.129),
                    (16.565,1.349),(17.929,1.276),(19.22,1.38)):
            window=i<14 and z in (12.976,14.157,16.565,17.929)
            box(-r,-.092,z,1.153,.073,h,"r22_hans_reveal" if window else "r22_hans_aluminium")
            if window:
                box(-r,-.141,z+.044,1.096,.056,h-.094,"r22_hans_strip")
        if i<15:
            for k in (-1,1):
                box(-r+k*.568,-.207,12.897,.028,.223,6.369,EDGE,True)
        if 3<=i<8:
            for j in (-1,0,1):
                box(-r+j*.365,-.285,12.97,.037,.271,6.236,SILVER,True)
    for z in (12.905,15.371,16.513,19.159,20.583):
        box(-49.65,-.217,z,20.,.329,.077,"r22_hans_flash",True)
    # Shadow gap, solid end cap and rain ledge on the long front parapet.
    for i in range(22):
        s=29.118+i*2.91
        line=39.7 if s<59.8 else 41.19
        if s<59.8<s+2.895:
            continue
        mb.add_box(*_xy(s+1.444,line-.047),20.63,2.886,.211,.078,EDGE,
                   bearing_deg=RJ_BRG,bottom=True)


def _stores(f,spans,depth,offset):
    # Build the counters behind the existing gallery balustrade and blinds.
    box=f.box
    rng=Random(31003+offset)
    for floor,(lo,hi) in enumerate(zip(LEVELS,LEVELS[1:])):
        for j,(a,b) in enumerate(zip(spans,spans[1:])):
            t=(a+b)/2.
            w=b-a
            style=(j+offset+floor*2)%3
            if floor==2 and offset==0:
                continue  # behind the real LED housing
            if j%3==1 and floor in (1,2):
                # A quiet, unlit bay with a lowered cellular blind.
                for i in range(30):
                    box(t,depth-1.11,lo+.19+i*.117,w*.666,.072,.108,SLATE,True)
                continue
            sign=-1 if floor==1 else 1
            x=t+sign*.204*w
            box(x,depth-1.194,lo+.73,1.973,.153,2.934,DARK,True)
            _panel(f,x,depth-1.279,lo+.761,1.907,2.869,ART[style])
            # Split the fore- and background into physically separate planes.
            q=t-.132*w*sign
            d=depth-2.02
            box(q,d,lo+.19,w*.277,.28,2.697,("r31_brick",SEAM,WOOD)[style])
            for k in range(4):
                z=lo+.414+k*.59
                box(q,d-.251,z,w*.31,.426,.069,("r31_cream",BRASS,PALE)[style],True)
                if style==0:
                    for i in (-1,0,1):
                        x=q+i*.084*w
                        h=rng.uniform(.164,.326)
                        r=rng.uniform(.072,.156)
                        f.drum(x,d-.328,z+.067,r*.79,r,h*.56,"r31_cream")
                        f.drum(x,d-.328,z+.067+h*.56,r,r*.43,h*.44,"r31_cream")
                elif style==1:
                    for i in range(6):
                        box(q+(i-2.5)*w*.047,d-.27,z+.071,w*.042,.201,rng.uniform(.22,.409),
                            rng.choice([WOOD,PALE,"r31_brick",SEAM,BRASS]))
                else:
                    for i in (-1,1):
                        for l in range(3):
                            box(q+i*.066*w,d-.262,z+.076+l*.096,w*.116,.261,.092,
                                rng.choice(["r31_brick",SEAM,"r31_cream",PALE]))
            box(t,depth-1.561,hi-.981,w*.74,1.035,.194,STEEL,True)
            for i in (-1,1):
                box(t+i*w*.162,depth-1.967,hi-1.,w*.244,.074,.029,LAMP,True)
            if (j+floor+offset)%3==1:
                for i in (-1,0,1):
                    h=.43+.39*rng.random()
                    x=t+.576*i
                    f.drum(x,2.704,hi-h-.194,.012,.012,h-.058,DARK,8)
                    f.drum(x,2.704,hi-h-.36,.211,.06,.172,BRASS)
                    f.drum(x,2.704,hi-h-.405,.101,.128,.054,LAMP)
            # independent hanging wayfinding panel at the inside of one bay
            if (j+offset*2+floor)%4==0:
                for i in (-1,1):
                    box(t+i*.421,1.294,hi-1.781,.018,.021,1.54,DARK)
                box(t,1.294,hi-3.642,1.205,.077,1.884,DARK,True)
                _panel(f,t,1.247,hi-3.603,1.167,1.8,ART[(style+1)%3])


def finish_gallery(scene,folder):
    root=Path(folder)
    ids=scene.setdefault("r31_meshes",[])
    if MID in ids:
        return
    mb=MeshBuilder(MID)
    _printwork(scene,root)
    _west(mb)
    _stores(_Face(mb,_xy,RJ_BRG,39.7),(30.5,39.,46.,53.,59.39),7.8,0)
    _stores(_Face(mb,_xy,RJ_BRG,41.19),(62.2,71.,79.8,87.42),6.31,1)
    rel=f"meshes/{MID}.obj"
    mb.export_obj(root/rel)
    actor=next(a for a in scene["buildings"] if a.get("mesh_id")=="R14_Hans")
    scene["buildings"].append(dict(actor,id=MID,mesh_id=MID,tags=["hans_plaza",MID]))
    spec=next(m for m in scene["custom_meshes"] if m["id"]=="R14_Hans")
    scene["custom_meshes"].append(dict(spec,id=MID,obj_path=rel,materials=mb.materials_used))
    ids.append(MID)
    scene["nanite_meshes"].append(MID)
