"""Station-side commercial return. Depth is estimated from S01/S02 and P04a.

The existing west wall, storefronts, main tower and the entrance court are
unchanged. Model folded seams and actual recesses rather than a decal. The
old forecourt trees and three planters inside the footprint are omitted by
roads_streetscape when this layout is active.
"""
from pathlib import Path
from random import Random
from .a1_r09_storefront import _Face, DARK, STEEL, STRIP, SLATE
from .a1_r13_mall import _xy, WALL, SEAM, EDGE, COAT
from .a1_r22_mall import _FLASH, _PANEL, _SMOKE, _BLUE
from .roads_streetscape import RJ_BRG
from autosim2.citygen.mesh_builder import MeshBuilder

NAME = "R28_EastReturn"
_FROST = "r28_ito_grey"
_GLAZE = "r28_covered_blue"
_X0, _X1, _Y0, _Y1 = 83.50, 103.65, 77.12, 153.56


def _facade(face, start, count, pitch, short=False):
    """Window ribbons and sealant joints follow the existing upper level datums."""
    end = start+pitch*count
    rng = Random(928228+count)
    b = face.box
    for z in (4.63, 10.76, 15.84, 20.58):
        b((start+end)/2, .01, z, end-start, .54, .145, EDGE, True)
        b((start+end)/2, -.284, z-.023, end-start, .045, .068, _FLASH)
    levels = [4.774,6.15,8.11,9.91,10.761,11.66,13.10,14.64,15.84,17.04,18.23,19.42,20.596]
    for i in range(count):
        t = start+(i+.5)*pitch
        low = (i%11<8 and i < count-2) if not short else i<5
        high = (i%14 in (0,1,2,3,7,8,9,10) and i < count-1) if not short else 1<i<7
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            if (low and j in (1,2)) or (high and j in (5,6)):
                continue
            mat = _FROST if j in (3,4) or rng.random()<.14 else _PANEL if rng.random()<.37 else WALL
            b(t,.026,lo+.016,pitch-.021,.323,hi-lo-.033,mat,True)
        for enabled,lo,hi in ((low,6.15,9.91),(high,11.66,14.64)):
            if not enabled:
                continue
            b(t,.078,lo,pitch,.146,hi-lo,rng.choice([_SMOKE,_GLAZE,_GLAZE,_BLUE]))
            b(t-pitch/2+.014,-.04,lo,.056,.111,hi-lo,SEAM)
            b(t-pitch/2+.014,-.10,lo,.029,.026,hi-lo,_FLASH)
            b(t,-.037,hi-.597,pitch,.111,.048,DARK)
            for z in (lo,hi):
                b(t,-.048,z-.043,pitch,.419,.09,EDGE,True)
            if high and (0<i%9<=2):
                for j in range(8):
                    b(t,-.012,hi-.708-j*.122,pitch-.056,.026,.048,_FLASH)
        if i%5==0:
            b(t-.285*pitch,.07,.139,.674,.628,4.459,_FLASH)
            b(t-.285*pitch,.01,.142,.729,.689,.6,SLATE)
            b(t-.285*pitch,.027,4.292,.831,.704,.308,EDGE,True)
        b(t,-.29,4.278,pitch-.019,1.257,.256,DARK,True)
        b(t,-.891,4.47,pitch-.007,.082,.128,_FLASH)
        if i%3!=1:
            b(t,-.54,4.255,.683,.092,.029,STRIP,True)
        # Set back the glazed retail band so reflections alternate with concrete piers.
        b(t,.369,.271,pitch,.131,3.255,COAT if i%8 not in (0,1) else _SMOKE)
        b(t,.26,.156,pitch,.234,.281,EDGE)
        b(t,.27,3.401,pitch,.24,.915,DARK)
        b(t-pitch*.5,.236,.381,.062,.165,3.126,STEEL)
        b(t,.248,2.685,pitch,.121,.061,SEAM)
        if i%8 in (0,1):
            b(t,.288,1.564,pitch,.079,.064,_FLASH)
            b(t+(.43 if i%8==0 else -.43),.192,.98,.041,.078,.604,STEEL)
        if i%12 in (3,4,5):
            for j in range(5):
                b(t,.116,3.646+j*.099,pitch-.038,.081,.034,_FLASH,True)
    for t in (start,end):
        b(t,.023,4.586,.16,.393,16.14,EDGE,True)


def finish_return(scene,folder):
    if any(m["id"]==NAME for m in scene["custom_meshes"]):
        raise ValueError(NAME+" already present")
    mats=scene["materials"]
    # At a grazing angle the previous blue caps became white under direct sun.
    mats["r15_station_name"].update(base_color=[.142,.393,.726],metallic=.096,specular=.277,
                  roughness=.432,emissive_color=[.145,.341,.719],emissive_strength=.284)
    mats[_FROST]=dict(mats[WALL],base_color=[.544,.578,.603],roughness=.386,metallic=.373)
    mats[_GLAZE]=dict(mats[_BLUE],base_color=[.167,.248,.301],roughness=.216,metallic=.309)
    mb=MeshBuilder(NAME)
    def block(x0,x1,y0,y1,z,h,mat):
        mb.add_box(*_xy((x0+x1)*.5,(y0+y1)*.5),z,x1-x0,y1-y0,h,mat,
                   bearing_deg=RJ_BRG,bottom=True,uv_scale_m=3.6)
    block(_X0,_X1-.435,_Y0+.448,_Y1,.125,4.341,SLATE)
    block(_X0,_X1-.194,_Y0+.194,_Y1,4.423,16.283,SEAM)
    block(_X0-.109,_X1+.26,_Y0-.04,_Y1+.127,20.676,.205,_FLASH)
    block(_X0+.184,_X1-.21,_Y0+.228,_Y1-.172,20.856,.059,SLATE)
    _facade(_Face(mb,_xy,RJ_BRG,_X1,True),_Y0,52,(_Y1-_Y0)/52.)
    _facade(_Face(mb,_xy,RJ_BRG,_Y0),93.57,7,(_X1-93.57)/7.,True)
    # Step into the existing podium. Leave a movement joint at the roof seam.
    block(_X0,93.66,76.981,77.633,5.13,15.536,EDGE)
    block(_X0,93.48,77.021,77.642,.099,4.998,DARK)
    block(93.56,93.766,77.029,77.645,.12,4.453,STEEL)
    # Return corners, service doors, parapet vents and rooftop plant.
    for z in (4.642,10.78,15.845,20.62):
        block(_X0-.062,_X1+.107,_Y1-.061,_Y1+.162,z,.151,_FLASH)
        block(_X0-.12,_X0+.138,_Y0+.077,_Y1+.141,z,.156,EDGE)
    for i in range(13):
        r=_Y0+3.2+i*5.76
        block(_X0-.128,_X0+.031,r-.103,r+.103,.14,20.497,_FLASH)
    for i in range(14):
        x=_X0+.86+1.402*i
        block(x-.687,x+.687,_Y1-.017,_Y1+.114,4.894,15.681,_FROST if i%7==1 else _PANEL)
        if i in (1,2,10,11):
            block(x-.658,x+.658,_Y1+.098,_Y1+.221,6.278,3.84,_SMOKE)
        if i in (3,4,6,7):
            block(x-.68,x+.68,_Y1-.01,_Y1+.16,.159,3.284,EDGE)
    for r,span in ((92.,7.2),(118.,11.3),(142.2,6.5)):
        block(87.71,97.59,r-span*.5,r+span*.5,20.91,2.152,_FROST)
        for k in range(9):
            block(97.54,97.79,r-span*.416,r+span*.416,21.24+.159*k,.064,DARK)
        for k in (-1,1):
            mb.add_cylinder(*_xy(92.48,r+span*.216*k),23.06,1.14,1.1,.318,EDGE,segments=18)
            mb.add_cylinder(*_xy(92.48,r+span*.216*k),23.377,1.022,1.022,.044,DARK,segments=18)
    assert set(mb.materials_used)<=mats.keys()
    rel=f"meshes/{NAME}.obj"
    mb.export_obj(Path(folder)/rel)
    scene["custom_meshes"].append(dict(id=NAME,category="building",source="generated",
                                      obj_path=rel,materials=mb.materials_used))
    scene["buildings"].append(dict(id=NAME,mesh_id=NAME,kind="mesh",category="buildings",
        position_en_m=[0.,0.,0.],bearing_deg=90.,size_m=[1.,1.,1.],pitch_deg=0.,roll_deg=0.,
        material="concrete_light",tags=["mall"],cast_shadow=True,source="generated",material_overrides={}))
    for field in ("nanite_meshes","r09_import_normals","r28_meshes"):
        scene.setdefault(field,[]).append(NAME)
    for name in ("beijing_trees","beijing_roads"):
        if name not in scene["r28_meshes"]:
            scene["r28_meshes"].append(name)
