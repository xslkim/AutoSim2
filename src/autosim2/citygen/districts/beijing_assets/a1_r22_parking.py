"""S02 commercial side court. Vehicle spacing and extents are inferred.

Add parked vehicles only after any changes to the vehicle family. They sit on
the existing 160 mm paving. The two traffic streams keep their own surfaces.
"""
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point
from .a1_r12_trim import _draw_sample, PAINT, PLATE
from .a1_r08_cars import AXLE, TRACK

_ROWS=((112.80,36.50,(0,2,1,None,3,4)),)
_GROUND=.16


def _xy(s,r):
    return _line_point(RJ_ORIGIN,RJ_BRG,s,r)


def _stops(mb,s,y):
    """Pale bay lines, individual wheel stops and recesses for bolt heads."""
    def block(x,r,h,l,w,z,m):
        mb.add_box(*_xy(x,r),h,l,w,z,m,bearing_deg=RJ_BRG,bottom=True)
    for sign in (-1,1):
        block(s+sign*2.51,y,.161,.092,2.72,.004,"road_marking_white")
        r=y+sign*.79
        u=s-1.82
        def rim(z,b,c):
            return [(*_xy(u+du,r+dv),z) for du,dv in ((-b,c),(b,c),(b,-c),(-b,-c))]
        mb.add_loft([rim(.16,.085,.308),rim(.207,.084,.303),
                     rim(.277,.048,.291)],"r05_rubber",cap_end=True)
        for side in (-1,1):
            q=r+side*.159
            block(u,q,.277,.089,.109,.004,"road_marking_yellow")
            block(u+.073,q,.183,.026,.109,.063,"road_marking_yellow")
            mb.add_cylinder(*_xy(u,r+.244*side),.276,.019,.017,.006,"metal_dark",segments=8)


def finish_parking(scene,folder):
    if scene.get("r22_parking"):
        return
    folder=Path(folder)
    props=scene["props"]
    source={p["id"]:p for p in props}
    colors=("slate","pearl","black","blue","sand")
    rng=Random(22569)
    mb=MeshBuilder("R22_SideCourt")
    count=0
    for x,first,assign in _ROWS:
        for j in range(len(assign)+1):
            mb.add_box(*_xy(x,first+(j-.5)*2.9),.161,5.12,.084,.004,
                       "road_marking_white",bearing_deg=RJ_BRG,bottom=True)
        for j,model in enumerate(assign):
            y=first+j*2.9
            _stops(mb,x,y)
            if model is None:
                continue
            parking_id=f"R22_Park_{count:02d}"
            template=f"R10_Park_{model:02d}"
            car=source[template]
            # R12 generates small fictional registration samples. Never copy
            # an actual plate from a reference photo or duplicate a parked one.
            slot=f"r22_visitor_{count:02d}"
            rel="textures/"+slot+".png"
            _draw_sample(140+count).save(folder/rel)
            scene["textures"].append(dict(id=slot,path=rel,srgb=True,source="generated"))
            scene["materials"][slot]=dict(scene["materials"][PLATE],texture_id=slot)
            overrides=dict(car["material_overrides"])
            overrides[PLATE]=slot
            color="r12_auto_"+colors[count]
            overrides[PAINT]="r22_"+color if "r22_"+color in scene["materials"] else color
            p=_xy(x+rng.uniform(.052,.193),y+rng.uniform(-.105,.105))
            yaw=(RJ_BRG+(180. if count in (1,4) else 0.)+rng.uniform(-1.6,1.6))%360.
            props.append(dict(car,id=parking_id,bearing_deg=yaw,material_overrides=overrides,
                              position_en_m=[*p,_GROUND],tags=["R22_Parking"]))
            for side in ("L","R"):
                for pos in ("F","B"):
                    ref=source[template+"_"+pos+side]
                    xy=_line_point(p,yaw,AXLE if pos=="F" else -AXLE,-TRACK if side=="L" else TRACK)
                    h=_GROUND+ref["position_en_m"][2]-car["position_en_m"][2]
                    props.append(dict(ref,id=parking_id+"_"+pos+side,bearing_deg=yaw,
                                      position_en_m=[*xy,h],tags=["R22_Parking"]))
            count+=1
    path="meshes/"+mb.name+".obj"
    mb.export_obj(folder/path)
    scene["custom_meshes"].append(dict(id=mb.name,obj_path=path,materials=mb.materials_used,
                                       category="prop",source="generated"))
    props.append(dict(source["beijing_street_life"],id=mb.name,mesh_id=mb.name,tags=["R22_Bays"]))
    for k in ("nanite_meshes","r09_import_normals","r22_meshes"):
        scene.setdefault(k,[]).append(mb.name)
    # A repeatable view back towards the station, with the towers and
    # parking aisles in profile. This is a modelling diagnostic only.
    cam=next(cam for cam in scene['cameras'] if cam['id']=='StationLink')
    scene["cameras"].append(dict(cam,id="SideCourt",position_en_m=[*_xy(121.42,30.3),0.],
        bearing_deg=RJ_BRG+118.,pitch_deg=4.,hfov_deg=86.,height_above_surface_m=1.73,
        description="Station side court, looking along the aisle towards the side elevation."))
    scene["r22_parking"]=count
