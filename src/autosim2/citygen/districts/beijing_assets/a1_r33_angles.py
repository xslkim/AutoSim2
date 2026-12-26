"""Oblique street matches and interior/exterior light balance for A1.

Intrinsics and metric coordinates are inferences from scene landmarks.
Keep earlier reference cameras intact to distinguish framing from asset changes.
"""
from math import dist

from .a1_r13_mall import _xy

# camera, along street, lateral offset, height, bearing, elevation, HFOV, purpose.
ANGLES = (
    ("PierRail",116.56,9.25,2.46,103.43,1.08,73.7,"P03b"),
    ("StationCorner",106.13,-12.85,2.4,113.1,.5,93.,"P04a"),
    ("TowerPair",138.82,9.28,2.44,212.2,3.9,73.8,"P04b"),
    ("SquareLink",150.1,-12.83,2.47,188.95,.3,107.5,"S01"),
    ("WestApproach",136.46,6.19,2.46,230.65,1.99,69.,"P05b"),
    ("Counterflow",-58.52,-3.3,2.35,61.,2.,79.,"S08"),
    ("Diagonal",193.28,-6.47,2.47,195.5,3.1,87.3,"P06"),
    ("PierWide",158.3,-8.69,2.42,161.5,-.49,68.42,"P01"),
    ("ScooterStop",162.45,16.91,1.71,183.,-9.16,53.4,"Standing, cycle lane"),
    ("ScooterPhone",162.57,22.18,1.71,190.,-8.82,54.4,"Phone, cycle lane"),
    ("StationCut",178.65,26.98,2.46,196.49,-1.34,77.53,"P02a"),
)


def finish_angles(scene,folder):
    if scene.get("r33_angles"):
        return
    base = next(c for c in scene["cameras"] if c["id"]=="NorthPier")
    for uid,x,y,z,b,p,f,ref in ANGLES:
        if any(c["id"]==uid for c in scene["cameras"]):
            raise ValueError(uid)
        scene["cameras"].append(dict(base,id=uid,position_en_m=[*_xy(x,y),0.],
            height_above_surface_m=z,bearing_deg=b,pitch_deg=p,hfov_deg=f,
            description=ref+" estimated oblique view"))
    # Derived from locked R28 winter day replays. Attenuate ceiling points in
    # the gate only. Leave station signage and street/retail lights untouched.
    scene["lighting"].update(sun_intensity=15.76,sun_azimuth_deg=244.,
        sun_elevation_deg=25.6,sky_intensity=3.39,fill_intensity=.404,
        bounce_intensity=.343,exposure_bias=.546,saturation=.928,
        fog_density=.0303,fog_start_cm=2240.,source_angle=1.14)
    adjusted=0
    key_lights=set()
    for lum in scene.get("r09_local_lights",[]):
        if dist(lum["position_en_m"][:2],_xy(147.5,57.9))<6.15:
            lum["lumens"]=round(.44*lum["lumens"],3)
            adjusted+=1
    # The two gateside passengers sit under independent rectangular fixtures.
    # Restrict moving shadows to the nearest ceiling light for each of them.
    for w in scene["r30_waiters"]:
        if w["role"] in ("Exit","Reader"):
            x,y,_=w["pivot_en_m"]
            i,lum=min(enumerate(scene["r09_local_lights"]),
                      key=lambda item: dist(item[1]["position_en_m"][:2],(x,y)))
            if dist(lum["position_en_m"][:2],(x,y))<1.45:
                lum["r33_cast"]=True
                key_lights.add(i)
    if len(key_lights)!=2:
        raise ValueError("A1 ticket and gate light coverage changed")
    scene["r30_waiters"].extend(scene["r33_scooters"])
    scene["r33_angles"]=dict(count=len(ANGLES),attenuated=adjusted,shadow_lights=sorted(key_lights))
