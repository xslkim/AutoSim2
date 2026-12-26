"""Hand-registered oblique street views. Bearings and focal lengths are estimates."""
from .a1_r13_mall import _xy

# id, s, r in Rongjing coordinates, eye height, azimuth, pitch, horizontal FOV
ANGLES = (
    ("OuterRacks",119.6,11.94,2.46,121.58,2.50,74.6,"P03b"),
    ("IslandSide",112.76,-10.43,2.52,123.05,2.08,70.9,"P04a"),
    ("LiftReturn",137.54,11.94,2.49,210.61,3.56,89.8,"P04b"),
    ("MallBound",152.73,-14.07,2.345,222.61,-1.56,82.0,"P05b"),
    ("CrossingWide",184.34,-16.71,2.47,191.1,3.9,85.7,"P06"),
    ("PodiumCorner",135.27,-11.41,2.45,168.38,3.74,83.42,"S01"),
    ("NearStair",70.9,11.84,2.46,98.49,1.94,73.6,"S04"),
    ("MallReach",-24.8,-3.51,2.43,87.74,2.57,82.9,"S07"),
    ("EastService",117.7,61.3,1.72,183.2,8.73,81.6,"Station-side garden"),
)


def register_angles(scene):
    base = next(c for c in scene["cameras"] if c["id"]=="NorthPier")
    for uid,x,y,z,b,p,f,ref in ANGLES:
        if any(c['id']==uid for c in scene["cameras"]):
            raise ValueError(uid)
        scene["cameras"].append(dict(base,id=uid,position_en_m=[*_xy(x,y),0.],
            height_above_surface_m=z,bearing_deg=b,pitch_deg=p,hfov_deg=f,
            description=ref+" estimated street angle"))
