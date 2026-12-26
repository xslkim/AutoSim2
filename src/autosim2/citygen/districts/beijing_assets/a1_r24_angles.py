"""Street-facing warning assembly and photo-angle review cameras.

Use hand-read landmark bearings as scenic estimates. No panorama pixels or
private file paths are loaded by the generator. Old review angles stay fixed.
"""
from math import sin,cos,radians
from pathlib import Path

from . import a1_r19_frontage as face
from .roads_streetscape import RJ_BRG, _line_point

# Horizontal FOV. A 16:9 output crops more of the road than the source did.
# Keep the view at eye height on the near edge of traffic, away from moving roofs.
ANGLES = (
    ("NorthPier",152.73,-14.07,2.345,149.60,-.13,40.1,"P01 · pier and van"),
    ("Vanishing",140.93,-11.1,2.31,139.415,-.49,55.55,"S02 · island and pier"),
    ("NorthWide",155.98,-12.94,2.43,153.03,1.08,57.3,"A1 under the track"),
    ("A1Walkup",149.48,45.55,1.735,164.65,5.9,74.,"Street level by A1"),
    ("CourtReturn",145.31,46.97,1.77,331.4,-1.4,81.,"Plaza looking north"),
)


def _facing():
    """Swivel the warning panel, saddle straps and post as one welded unit.

    Face across the lanes as seen from both P01 and S02. No change to the
    Hongda street name, median or dustbin. Work in east/north coordinates.
    """
    mb=face.MeshBuilder("R19_Frontage")
    face._island(mb)
    face._posts(mb)
    pivot=face.xy(149.03,10.628)
    new=face.xy(150.117,10.628)
    angle=radians(82.0)
    c,s=cos(angle),sin(angle)
    # De-indexed vertex positions and per-face normals. Do not rotate an
    # adjacent face sharing a normal with the selected post.
    selected=set()
    for i,(x,y,z) in enumerate(mb._verts):
        a,b=x-pivot[0],y-pivot[1]
        if a*a+b*b<.65**2:
            mb._verts[i]=(new[0]+a*c-b*s,new[1]+a*s+b*c,z)
            selected.add(i+1)
    assert len(selected)==636
    normals=set()
    untouched=set()
    for faces in mb._faces_by_mat.values():
        for tri in faces:
            hit=[v in selected for v,_,_ in tri]
            assert all(hit) or not any(hit)
            (normals if hit[0] else untouched).update(i for _,_,i in tri)
    assert not normals & untouched
    for i in normals:
        x,y,z=mb._normals[i-1]
        mb._normals[i-1]=(x*c-y*s,x*s+y*c,z)
    for i in range(6):
        phi=radians(i*60.+12.)
        mb.add_cylinder(*face.xy(150.117+.087*cos(phi),10.628+.087*sin(phi)),
                        .107,.012,.012,.025,face.INOX,segments=6)
    for z in (.424,.607,.79):
        mb.add_cylinder(*new,z,.062,.061,.087,face.OXIDE,segments=18)
    for side in (-1,1):
        for z in (3.56,4.37):
            pos=_line_point(new,RJ_BRG-82.,.064,side*.352)
            mb.add_cylinder(*pos,z-.033,.011,.011,.069,face.STEEL,segments=8)
    return mb


def finish_angles(scene,folder):
    if scene.get("r24_angles"):
        return
    cameras={c["id"]:c for c in scene["cameras"]}
    for name,x,y,z,az,tilt,fov,desc in ANGLES:
        if name in cameras:
            raise ValueError("duplicate angle "+name)
        scene["cameras"].append(dict(cameras["BridgeEast"],id=name,position_en_m=[*face.xy(x,y),0.],
            height_above_surface_m=z,bearing_deg=az,pitch_deg=tilt,hfov_deg=fov,description=desc))
    mesh=_facing()
    spec=next(m for m in scene["custom_meshes"] if m["id"]==mesh.name)
    assert set(spec["materials"])==set(mesh.materials_used)
    path="meshes/R24_Frontage.obj"
    mesh.export_obj(Path(folder)/path)
    spec.update(obj_path=path,materials=mesh.materials_used)
    scene.setdefault("r24_meshes",[]).append(mesh.name)
    scene["r24_angles"]=dict(ids=[c[0] for c in ANGLES],estimated=True,
        sign_bearing=(RJ_BRG-82.)%360.,basis=["P01","P06","S02"])

    # R22 single-world trials on 9 locked cameras. Low SW sun catches the
    # A1 grille and the bridge soffit. Back the sun off the tower reflection.
    scene["lighting"].update(sun_azimuth_deg=259.,sun_elevation_deg=19.9,
        sun_intensity=13.48,source_angle=1.28,sky_intensity=3.22,
        fill_intensity=.601,bounce_intensity=.48,exposure_bias=.498,
        saturation=.932,fog_density=.0247,fog_start_cm=2710.)
