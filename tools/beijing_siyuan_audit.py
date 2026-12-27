"""Offline Siyuan camera audit for the original BJ04 C03 and C04 releases.

Run python -B tools/beijing_siyuan_audit.py. No scene Python is imported.
The renderer snapshots, local photos and city index must match the pinned inputs.
"""
from contextlib import closing
from hashlib import sha256
from math import atan2, cos, degrees, dist, floor, radians, sin, tan
from pathlib import Path
import json
import sqlite3
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
from shapely.geometry import Point, Polygon, box
from shapely.wkb import loads

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "outputs/beijing_local/versions"
OUT = ROOT / "outputs/beijing_city"
PBF = "7fb359826e040490752102a6660cee3619ff4a5140b6b620154cd7c9ce57cf4b"
RELEASES = {
    "jingmi": "fc3143a7b4064bed33b27dee2b818bcac5cf448a359708b307e41d3eea16498e",
    "syq-ikea": "c77276de727995d9b182baed6595278d8594e0bf857511f0619d2f0c50d49ec5",
}
PHOTO_HASH = {
    "SYQ_01_axis": "3e7d72c2b785d9ed52bf99a4972d19943c97ae6e69443964aed0dc421d8417a8",
    "SYQ_01_closeup": "5597144572ec0e220557684bafd5cf518f857631a531d1531b079e48d466a557",
    "SYQ_01_facade": "5d7c256565939a8153a511250b60f140a1ee502d33b1e617ba064bb0dbd9f84b",
}
CREDIT = "© OpenStreetMap contributors · ODbL · Geofabrik"


def read(p):
    return json.loads(p.read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def snapshot(job):
    # The queue keeps the superseded snapshot alongside the staging directory.
    choices = [VERSIONS/"bj04-c-final"/job, *sorted(VERSIONS.glob(f"bj04-stage-*/{job}-previous"))]
    folder = next((p for p in choices if (p/"receipt.json").is_file() and
                   read(p/"receipt.json")["release"] == RELEASES[job]), None)
    require(folder is not None, "Cannot locate pinned release for " + job)
    paths = [Path(k) for k in ("ready.md", "assignment.json", "views.json", "shop_checks.json")]
    for part in ("core", "context"):
        desc = Path(part)/"section.json"
        paths.append(desc)
        paths.extend(Path(part)/b["file"] for b in read(folder/desc)["batches"])
    digest = sha256()
    for rel in paths:
        require((folder/rel).resolve().is_relative_to(folder.resolve()), "Bad IR path")
        digest.update(rel.as_posix().encode())
        digest.update(sha256((folder/rel).read_bytes()).digest())
    require(digest.hexdigest() == RELEASES[job], "Frozen CPU inputs changed for " + job)
    ticket = read(folder/"assignment.json")
    views = {v["id"]: v for v in read(folder/"views.json")}
    shots = {s["camera"]["id"]: s["camera"] for s in read(folder/"render-all.json")}
    require(shots == views and ticket["id"] == job, "Render cameras differ from the release")
    for ref in ticket["reference_views"]:
        key = ref["id"]
        cam = views["Ref_" + key]
        pic = ROOT/ref["file"]
        require(sha256(pic.read_bytes()).hexdigest() == PHOTO_HASH[key], "Street photo changed")
        with Image.open(pic) as im:
            require(list(im.size) == cam["frame_wh"], "Frame mismatch")
            im.verify()
        require(cam["eye"][:2] == ref["enu_from_guomao_v6_m"]
                and abs(heading(cam) - ref["heading_deg"]) < 1e-6
                and cam["hfov"] == ref["est_hfov_deg"], "Registration mismatch")
    a, b = views["Main"], next(v for v in views.values() if v.get("reference") and not v["closeup"])
    info = dict(job=job, release_sha256=RELEASES[job], cell=ticket["cell"], cameras=views,
                folder=folder.relative_to(ROOT).as_posix(), references=ticket["reference_views"],
                main_to_reference_m=dist(a["eye"][:2], b["eye"][:2]),
                preview_margin_m=ticket["read_margin_m"], bounds=ticket["bounds_xy_m"])
    return folder, info


def batch(folder, name, part="core"):
    meta = read(folder/part/"section.json")
    row, = [b for b in meta["batches"] if b["name"] == name]
    with np.load(folder/part/row["file"], allow_pickle=False) as data:
        v = data["verts"].reshape(-1, 3).astype(float)
        loops, start, n = data["loops"], data["loop_starts"], data["loop_totals"]
        m = np.array([r["name"] for r in meta["materials"]])[data["mat_indices"]]

    def select(material, lo=0, hi=None):
        ids = np.arange(len(n))[lo:hi]
        ids = ids[m[ids] == material]
        require(len(ids), "Missing IR geometry " + material)
        return np.concatenate([v[loops[start[i]:start[i]+n[i]]] for i in ids])
    return select


def center(points):
    return ((points.min(axis=0)+points.max(axis=0))*.5).tolist()


def bearing(origin, target):
    return degrees(atan2(target[0]-origin[0], target[1]-origin[1])) % 360


def heading(camera):
    return bearing(camera["eye"], camera["target"])


def project(camera, point):
    """Azimuth-only perspective. No vertical projection, visibility or terrain test."""
    az = bearing(camera["eye"], point)
    delta = (az-heading(camera)+180) % 360-180
    u = .5+.5*tan(radians(delta))/tan(radians(camera["hfov"]*.5)) if abs(delta)<90 else None
    return dict(heading_deg=heading(camera), bearing_deg=az, signed_angle_deg=delta,
                inside_horizontal_fov=abs(delta)<=camera["hfov"]*.5, frame_x_fraction=u,
                forward_m=dist(camera["eye"][:2], point[:2])*cos(radians(delta)))


def osm():
    with closing(sqlite3.connect((OUT/"source.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        require(db.execute("select hash from meta").fetchone()[0]==PBF, "City extract changed")
        features = {}
        for key in ("w996319871", "w1126504779", "w1394170211"):
            row, = db.execute("select tags,geom from features where osm=?", (key,)).fetchall()
            features[key] = (json.loads(row[0]), loads(row[1]))
    return features


def tile(p):
    return [floor(x/1000) for x in p[:2]]


def audit(features):
    jp, j = snapshot("jingmi")
    ip, i = snapshot("syq-ikea")
    jmain, jref = j["cameras"]["Main"], j["cameras"]["Ref_SYQ_01_axis"]
    imain, iref = i["cameras"]["Main"], i["cameras"]["Ref_SYQ_01_facade"]
    require(jref["eye"] == j["cameras"]["Ref_SYQ_01_closeup"]["eye"], "Same-station check")
    # Face ranges are specific to the hash-pinned meshes, not live scene definitions.
    store = batch(ip, "syq-ikea_landmark")
    blue = Polygon(store("SYQIKEA_LM_ikea_blue",674,675)[:,:2])
    yellow = center(store("SYQIKEA_LM_ikea_yellow",9519,9616))
    shop = features["w996319871"][1]
    if shop.geom_type == "MultiPolygon":
        shop, = shop.geoms
    owner = tile(shop.representative_point().coords[0])
    shares = {code:shop.intersection(box(*d["bounds"])).area/shop.area for code,d in (("C03",j),("C04",i))}
    require(owner==j["cell"] and shares["C03"]>.99, "Re-check footprint ownership")
    old = [b[:2] for b in blue.exterior.coords[:-1]]
    new = [b[:2] for b in shop.exterior.coords[:-1]]
    i.update(
        observation="原图左侧宜家蓝墙黄字，右侧分层跨桥与梯道。首版 Main 可见宜家，登记镜头缺失。",
        release_mesh="core/syq-ikea_landmark · 蓝色主体顶面 674，黄色英文字面 9519–9615（面序从 0 开始）",
        blue_box_xy=old, yellow_logo_center_xyz=yellow, logo_main=project(imain,yellow),
        logo_reference=project(iref,yellow), blue_corners_reference=[project(iref,p) for p in old],
        osm_id="w996319871", osm_owner=owner, footprint_fraction=shares, osm_xy=new,
        osm_centroid_xy=list(shop.centroid.coords[0]), centroid_reference=project(iref,shop.centroid.coords[0]),
        centroid_shift_m=dist(shop.centroid.coords[0],blue.centroid.coords[0]),
        east_overrun_beyond_preview_m=shop.bounds[2]-i["bounds"][2]-i["preview_margin_m"],
        next_step="C03 [0,7] 持有整栋跨界建筑，C04 [-1,7] 保留机位并引用同一对象。先校西南立面与停车区，再验桥、梯道和树的遮挡。不可整栋平移来替代尺度校正。")
    env = batch(jp, "jingmi_env")
    plate = center(env("JM_E_SignBlue",122,128))
    foot = center(env("JM_E_Galv",0,1))
    movement = np.subtract(jref["eye"],jmain["eye"])
    projected, pole = [(p+movement).tolist() for p in (plate,foot)]
    line = features["w1126504779"][1]
    soffits = {}
    for part,b,mat in (("core","jingmi_street","JM_V_ViaductSoffit"),
                       ("context","jingmi_surroundings","JM_CV_ViaductSoffit")):
        pts=batch(jp,b,part)(mat)
        xy=pts[pts[:,2]>7,:2]
        soffits[part] = dict(material=mat, max_x=float(xy[:,0].max()),
                             max_forward_from_reference_m=max(project(jref,p)["forward_m"] for p in xy))
    j.update(
        observation="原图右前方蓝色里程牌，高架向远处延续。首版 Main 有牌，登记镜头看不到同一块牌。特写与广角同点。",
        release_mesh="core/jingmi_env · JM_E_SignBlue 面 122–127，JM_E_Galv 杆基底面 0。梁底取 z > 7 m 的顶点。",
        sign_center_xyz=plate, post_base_xyz=foot, sign_main=project(jmain,plate),
        sign_reference=project(jref,plate), viaduct_soffit=soffits,
        road_id="w1126504779", ground_road_distance_m={v["id"]:line.distance(Point(v["eye"][:2])) for v in (jmain,jref)},
        alternative_overhead_road="w1394170211", main_to_reference_delta=movement.tolist(),
        trial=dict(post_base_xyz=pole, sign_center_xyz=projected, post_owner=tile(pole),
                   sign_center_cell=tile(projected), projection=project(jref,projected),
                   method="仅以 Main 到登记机位的平移量反推一处候选支撑点。未经实景定位，不写回模型。"),
        next_step="核实杆基和主辅路关系，按杆基归属单格。候选在 [1,7]，牌面跨到 [0,7]，路、桥要跨格连续。不要据此平移整个地块。")
    require(not i["logo_reference"]["inside_horizontal_fov"] and i["centroid_reference"]["inside_horizontal_fov"]
            and j["sign_reference"]["forward_m"]<0 and j["trial"]["projection"]["inside_horizontal_fov"],
            "Projection did not reproduce the first review")
    return dict(status="unresolved", merged=False, calibrated=False, source="outputs/beijing_city/source.sqlite",
                osm_pbf_sha256=PBF, attribution=CREDIT, photo_sha256=PHOTO_HASH, C03=j,C04=i,
                svg="siyuan_audit.svg", units="Project ENU metres. Y north. Clockwise azimuth; positive right.",
                limits="实景只作原片目视。投影为水平夹角与归一化横坐标，未检测遮挡。地图轮廓不等于实测立面或招牌，地图与 2023 年影像非同一时相。")


def svg(data, features):
    blue, green, red, grey, amber = "#17689b","#007963","#c74e26","#68818a","#976209"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="894" viewBox="0 0 1300 894" role="img">',
           '<title>四元桥两处跨格机位复核</title>',
           '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#16323e}'
           '.label{paint-order:stroke;stroke:#f2f7f5;stroke-width:5;stroke-linejoin:round}</style>',
           '<rect width="1300" height="894" fill="#f8faf9"/>']

    def label(x,y,body,size=16,bold=False,mark=False):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{700 if bold else 400}" class="{"label" if mark else ""}">{body}</text>')

    def path(points,color,width=2,dash="none",fill="none",opacity=1):
        pts=" ".join(f"{x:.2f},{y:.2f}" for x,y in points)
        out.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" fill="{fill}" fill-opacity="{opacity}"/>')

    def circle(p,color,r=6):
        out.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')

    label(30,43,"四元桥 · 两处跨格机位复核",27,True)
    label(30,72,"BJ04 C 组首版    |    北向上，项目平面米制坐标    |    各图独立比例，浅蓝扇形为登记相机水平视野",16)
    for n,(color,txt) in enumerate([(blue,"登记机位"),(grey,"Main"),(red,"当前物体"),(green,"OSM"),(amber,"估计")]):
        circle((750+109*n,41),color)
        label(763+109*n,46,txt,15)
    for code,offset,x0,y0,scale,seam in (("C04",30,-184,7080,1.50,0),("C03",664,783,6998,1.62,1000)):
        d = data[code]
        title = "C04   宜家家居 · 蓝墙和招牌" if seam==0 else "C03   京密路 · 里程牌和高架"
        label(offset,119,title,21,True)
        top,w,h = 140,606,462
        x1,y1 = x0+w/scale,y0+h/scale
        rect=f'<rect x="{offset}" y="{top}" width="{w}" height="{h}" rx="9"/>'
        out.extend([f'<clipPath id="{code}">{rect}</clipPath>',f'<g clip-path="url(#{code})">',f'<g fill="#eef2ed">{rect}</g>'])

        def xy(p):
            return offset+(p[0]-x0)*scale,top+h-(p[1]-y0)*scale

        def loc(p,dx,dy,txt):
            x,y=xy(p)
            label(x+dx,y+dy,txt,15,True,True)

        def ray(eye,deg,m):
            return xy([eye[0]+m*sin(radians(deg)),eye[1]+m*cos(radians(deg))])

        cams=d["cameras"]
        ref=cams["Ref_SYQ_01_facade" if seam==0 else "Ref_SYQ_01_axis"]
        eye=ref["eye"]
        main=cams["Main"]["eye"]
        head=heading(ref)
        outline = [xy(eye), *[ray(eye,deg,600) for deg in np.linspace(head-ref["hfov"]/2,head+ref["hfov"]/2,64)],xy(eye)]
        path(outline,"#84b6d1",1.4,"none","#bfddef",.50)
        path([xy(eye),ray(eye,head,600)],blue,2,"8 7")
        path([xy((seam,y0)),xy((seam,y1))],grey,2,"6 4")
        path([xy(main),xy(eye)],grey,2,"4 5")
        if seam==0:
            poly=d["osm_xy"]
            old=d["blue_box_xy"]
            center_pt=d["osm_centroid_xy"]
            logo=d["yellow_logo_center_xyz"]
            path([xy(p) for p in poly+[poly[0]]],green,2,"none","#a8d9c8",.75)
            path([xy(p) for p in old+[old[0]]],red,2,"none","#ecb297",.8)
            path([xy(eye),xy(center_pt)],green,2)
            path([xy(eye),xy(logo)],red,2)
            path([xy(main),xy(logo)],grey,2)
            path([xy((80,y0)),xy((80,y1))],amber,1.5,"3 5")
            circle(xy(logo),red)
            circle(xy(center_pt),green)
            loc(center_pt,11,-5,"宜家轮廓质心")
            loc(logo,-85,-32,"首版招牌")
            loc((80,7110),9,0,"补景东界 X = 80")
            loc(main,-50,25,"Main")
            loc(eye,-111,17,"登记机位")
            foot=[
                f'两机位相距 {d["main_to_reference_m"]:.2f} m，同向约 67°。登记镜头水平半视角为 43°。',
                f'首版黄字偏左 {abs(d["logo_reference"]["signed_angle_deg"]):.2f}°，落在镜外。地图楼体质心偏左 {abs(d["centroid_reference"]["signed_angle_deg"]):.2f}°。',
                f'宜家 w996319871 有 {100*d["footprint_fraction"]["C03"]:.2f}% 面积在 [0,7]，东端超补景边界 {d["east_overrun_beyond_preview_m"]:.2f} m。',
                '由 [0,7] 持有整栋对象，[-1,7] 联合加载。重核西南立面和桥梯遮挡。']
        else:
            g = features[d["road_id"]][1].intersection(box(x0,y0,x1,y1))
            for piece in getattr(g,"geoms",[g]):
                path([xy(p) for p in piece.coords],green,5)
            plate=d["sign_center_xyz"]
            trial=d["trial"]["post_base_xyz"]
            path([xy(eye),xy(plate)],red,2,"4 4")
            circle(xy(plate),red)
            circle(xy(trial),amber)
            loc(main,-60,23,"Main")
            loc(plate,16,9,"首版蓝牌")
            loc(eye,-86,-11,"登记机位")
            loc(trial,13,7,"候选杆基")
            loc((908,7110),-144,0,"京密路 w1126504779")
            foot=[
                f'两机位相距 {d["main_to_reference_m"]:.2f} m，均朝 40.23°。蓝牌在登记相机后方 {-d["sign_reference"]["forward_m"]:.2f} m。',
                f'正式梁底向前仅 {d["viaduct_soffit"]["core"]["max_forward_from_reference_m"]:.2f} m，预览补景延长至 {d["viaduct_soffit"]["context"]["max_forward_from_reference_m"]:.2f} m。',
                f'按 Main 画面平移试算，杆基 X = {trial[0]:.2f}，牌心 X = {d["trial"]["sign_center_xyz"][0]:.2f}。',
                '支撑点若确认则由 [1,7] 持有整牌，[0,7] 联合加载。桥和道路须共同续接。']
        circle(xy(main),grey)
        circle(xy(eye),blue)
        label(offset+14,top+26,"↑ 北",16,True,True)
        loc((seam,y1),-83,26,"[-1,7]" if seam==0 else "[0,7]")
        loc((seam,y1),12,26,"[0,7]" if seam==0 else "[1,7]")
        loc((seam,y0),9,-15,f"X = {seam}")
        path([(offset+18,top+h-18),(offset+18+scale*50,top+h-18)],grey,4)
        label(offset+18,top+h-30,"50 m",14,True,True)
        out.append("</g>")
        for n,txt in enumerate(foot):
            label(offset+3,636+34*n,txt,16,n==3)
    path([(30,770),(1270,770)],"#cdd9d9",1)
    label(30,802,"原图 2023-01  ·  SYQ_01_facade / SYQ_01_axis    |    冻结版 bj04-c-final    |    蓝牌候选只用于投影验证，尚未定位或合并。",16)
    label(30,833,"水平视角不能证实遮挡或真实高程。地图为不同时相资料，质心和牌面并非同一控制点。",15)
    label(30,864,CREDIT+"    ·    w996319871 / w1126504779    ·    机位和几何来源见 siyuan_audit.json",15)
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    network = osm()
    data = audit(network)
    graphic = svg(data,network)
    ET.fromstring(graphic)
    payload = json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)
    (OUT/"siyuan_audit.svg").write_text(graphic,"utf8")
    (OUT/"siyuan_audit.json").write_text(payload+"\n","utf8")
    print("C04 logo delta %.2f deg, OSM owner %s, C03 sign forward %.2f m" % (
        data["C04"]["logo_reference"]["signed_angle_deg"],data["C04"]["osm_owner"],data["C03"]["sign_reference"]["forward_m"]))
