"""Read-only comparison of the B02/B03 G6 approach and OSM road topology.

Run python -B tools/beijing_g6_seam.py after preparing the local city SQLite.
No model, survey inventory or spatial index is edited. XY units are project metres.
"""
import ast
from contextlib import closing
import json
from math import atan2, cos, degrees, dist, radians, sin
from pathlib import Path
import sqlite3

from shapely.geometry import LineString, box
from shapely.wkb import loads


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/beijing_city"
Y = 10000.
WINDOW = (-8016., 9866., -7828., 10086.)
ATTRIBUTION = "© OpenStreetMap contributors · ODbL · Geofabrik"
CUT = LineString([(WINDOW[0], Y), (WINDOW[2], Y)])
EAST = ["w1268099019", "w1055449628", "w1383257628"]
WEST = ["w161453432", "w242789365", "w48051223"]
BRIDGE = ["w121399153", "w121399150"]


def read_network():
    sql = """SELECT osm,subtype,tags,geom FROM features JOIN spatial USING(id)
             WHERE kind='road' AND x1>=? AND x0<=? AND y1>=? AND y0<=?
             AND subtype IN ('primary','secondary','motorway','motorway_link','primary_link')
             ORDER BY osm"""
    x0,y0,x1,y1 = WINDOW
    with closing(sqlite3.connect((OUT/"source.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        return {osm:(kind,json.loads(tags),loads(geom)) for osm,kind,tags,geom in
                db.execute(sql,(x0,x1,y0,y1))}


def frame(job):
    """Read the actual assembly placement. Do not import a scene builder."""
    folder = ROOT / "districts/beijing" / job
    tree = ast.parse((folder/"build.py").read_text("utf8"))
    call, = [e for e in ast.walk(tree) if isinstance(e,ast.Call) and
             isinstance(e.func,ast.Name) and e.func.id=="assemble"]
    args = {k.arg:ast.literal_eval(k.value) for k in call.keywords
            if k.arg in ("origin","rotation_deg")}
    road = ast.parse((folder/"road.py").read_text("utf8"))
    shift = 0.
    angle = args["rotation_deg"]
    for stmt in road.body:
        if isinstance(stmt,ast.Assign) and isinstance(stmt.targets[0],ast.Name):
            name = stmt.targets[0].id
            if name == "EAST_SHIFT":
                shift = ast.literal_eval(stmt.value)
            elif name == "YAW_COR":
                angle += ast.literal_eval(stmt.value.args[0])
    return args["origin"], angle, shift


def point(origin, angle, u, s):
    c, t = cos(radians(angle)), sin(radians(angle))
    return [origin[0]+c*u-t*s, origin[1]+t*u+c*s]


def axis(origin, angle, u, s_end, z, limit):
    """s_end refers to the physical model end nearest the common boundary."""
    at_zero = point(origin,angle,u,0.)
    x = at_zero[0] - (Y-at_zero[1])*sin(radians(angle))/cos(radians(angle))
    end = point(origin,angle,u,s_end)
    return dict(local_u=u, end_s=s_end, end_xy=end, end_z=z, seam_x=x,
                gap_to_seam_y_m=abs(Y-end[1]), inside_xy=point(origin,angle,u,limit))


def model_axes():
    # Local section offsets and limits from the two road.py definitions.
    # B03 asphalt spans u=-10.5..6.55, using nominal kerb +6.5 as in the plan.
    # Its rendered upper strip describes only the eastern edge of the deck.
    a, yaw, shift = frame("g6-beishatan")
    b, byaw, _ = frame("g6-east")
    # B03's west clip truncates its northwestern extremity.
    limit = (58.45 - 2.*cos(radians(byaw)))/sin(radians(byaw))
    return {
        "B02": dict(origin=a, heading_deg=360-yaw, east_shift=shift,
                    east_service=axis(a,yaw,22.+shift,206.5,-2.60,-86.5),
                    median=axis(a,yaw,1.10+shift,205.,0.,-85.),
                    east_deck_edge=axis(a,yaw,14.50+shift,206.,0.,-86.),
                    transverse_deck=[point(a,yaw,u,198.) for u in (-30.6,37.4)]),
        "B03": dict(origin=b, heading_deg=360-byaw,
                    east_service=axis(b,byaw,-2.,-30.,0.,min(210.,limit)),
                    east_deck_edge=axis(b,byaw,-10.53,-25.,2.85+2.5*1.6/130.-.54,105.),
                    median=None),
    }


def crossings(roads):
    rows = {}
    for osm in (WEST[-1], *BRIDGE, EAST[-1]):
        kind,tags,line = roads[osm]
        hit = CUT.intersection(line)
        if hit.geom_type!="Point" or hit.is_empty:
            raise ValueError(f"Recheck the crossing of {osm}")
        d = line.project(hit)
        a,b = line.interpolate(d-2),line.interpolate(d+2)
        rows[osm] = dict(name=tags.get("name"), highway=kind, ref=tags.get("ref"),
                         seam_x=hit.x, heading_deg=degrees(atan2(b.x-a.x,b.y-a.y))%360,
                         bridge=tags.get("bridge"), layer=tags.get("layer"),
                         lanes=tags.get("lanes"), oneway=tags.get("oneway"))
    return rows


def audit(roads):
    models = model_axes()
    crossing = crossings(roads)
    ways = [roads[key] for key in EAST]
    # A common XY endpoint, not a geometric crossing with the raised freeway.
    ends = [list(geom.coords[-1]) for _,_,geom in ways[:-1]]
    connected = all(end==list(w[2].coords[0]) for end,w in zip(ends,ways[1:]))
    north = all(t.get("oneway")=="yes" and g.coords[-1][1]>g.coords[0][1]
                and t.get("ref")=="S216" for _,t,g in ways)
    if not connected or not north or not all(crossing[w]["bridge"]=="yes" for w in BRIDGE):
        raise ValueError("The indexed service road or bridge has changed. Recheck the route.")
    a,b = [v["east_service"] for v in models.values()]
    east_x = crossing[EAST[-1]]["seam_x"]
    transverse = LineString(models["B02"]["transverse_deck"])
    cross_streets = [key for key, (kind, _, line) in roads.items()
                     if kind=="secondary" and line.intersects(transverse)]
    for axis_record in (a,b):
        axis_record["east_service_residual_x_m"] = axis_record["seam_x"]-east_x
    return dict(
        seam_y=Y, source="source.sqlite / road", units="project ENU m", attribution=ATTRIBUTION,
        svg="g6_seam.svg", status="unresolved", merged=False, models=models,
        osm_crossings=crossing, east_service_path=EAST, shared_endpoints_xy=ends,
        continuous_northbound_osm_service=connected and north,
        east_service_dx_m=b["seam_x"]-a["seam_x"], east_service_dz_m=b["end_z"]-a["end_z"],
        heading_delta_deg=models["B03"]["heading_deg"]-models["B02"]["heading_deg"],
        model_endpoint_distance_xy_m=dist(a["end_xy"],b["end_xy"]),
        deck_edge_dx_m=models["B03"]["east_deck_edge"]["seam_x"]-models["B02"]["east_deck_edge"]["seam_x"],
        crossroad_intersections_at_b02_deck=cross_streets,
        calibrated=False,
        summary="OSM 东辅路沿 S216 单向北行穿过桥下路口，三段折线首尾相接。两模型意图表现同一走廊，现有路面未相接。",
        limits="模型按核心路面端点直线外推，未采用预览补景。B03 只有主路东侧边带，无完整中轴。OSM 记录道路中心线及桥层关系，不能证明实测高程、车道宽度或同年路况。",
        measures=[
            "按东辅路、双向高架和桥下横街分别建控制线。不可按最近距离把辅路吸到主桥。",
            "先以桥东两个路口端点、挡墙和商场入口复核两段横向位置及切线。按统一高程重建桥下路口、主路坡段与墙脚，保留匝道缺口。",
            "核对 B02 远端横桥是否存在。它与图中沿 G6 纵向跨越东西横街的北沙滩桥不能直接视为同一结构。"],
        capture=dict(area="北沙滩桥东侧，京藏高速东辅路与大屯路交叉口北出口",
                     anchor_xy=ends[-1],
                     directions=["从桥东南侧沿辅路向北拍，带入两幅横街、东挡墙起点与路缘。",
                                 "越过北出口靠近辅路分流口，再向南回看同一桥墩、挡墙接缝和路缘。"],
                     needs="另需可靠标高控制。照片只核对坡向、遮挡和分合流位置。"))


def svg(data, roads):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 812" width="1140" height="812" role="img">',
           '<title>北沙滩桥东辅路接缝核对</title>',
           '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;fill:#18303c}'
           '.mark{paint-order:stroke;stroke:#f6f7f2;stroke-width:5;stroke-linejoin:round}</style>',
           '<rect width="1140" height="812" fill="#fafbf8"/>',
           '<rect x="24" y="78" width="583" height="682" rx="9" fill="#eef1e9"/>']
    def text(x,y,body,size=16,bold=False,mark=False):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" class="{"mark" if mark else ""}">{body}</text>')
    def xy(p):
        return (24+(p[0]-WINDOW[0])*3.1,78+(WINDOW[3]-p[1])*3.1)
    def line(pts,color,width=3,dash=""):
        coords = " ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
        out.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="{width}" fill="none" stroke-dasharray="{dash or "none"}"/>')
    def dot(p,color,r=6):
        x,y = xy(p)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')
    def segment(p,q,*style):
        g=LineString([p,q]).intersection(box(*WINDOW))
        if not g.is_empty:
            line([xy(pt) for pt in g.coords],*style)

    text(25,39,"北沙滩桥 · 东辅路接缝复核",27,True)
    text(25,63,"B02 北沙滩段  /  B03 京藏高速东辅路      北向上 · 所有距离为项目平面估算",15)
    green,blue,orange,red = "#007660","#39627e","#cf531c","#8448a0"
    for osm,(kind,tags,g) in sorted(roads.items(),key=lambda k:k[1][0]=="motorway"):
        color,width = ((green,5) if osm in EAST else (blue,6) if kind=="motorway"
                       else ("#849a8c",4) if osm in WEST else ("#b0b8b2",3))
        clipped = g.intersection(box(*WINDOW))
        for part in getattr(clipped,"geoms",[clipped]):
            if not part.is_empty and part.geom_type=="LineString":
                line([xy(p) for p in part.coords],color,width)
    seam=xy((0,Y))[1]
    line([(24,seam),(607,seam)],"#51655b",1.6,"5 4")
    text(37,seam-10,"共界 Y = 10000",15,True,True)
    for key,model in data["models"].items():
        color = orange if key=="B02" else red
        for field in ("east_service","east_deck_edge"):
            a=model[field]
            segment(a["inside_xy"],a["end_xy"],color,4 if field=="east_service" else 1.8)
            segment(a["end_xy"],(a["seam_x"],Y),color,3 if field=="east_service" else 1.5,"6 4")
            if field=="east_service":
                dot(a["end_xy"],color)
                dot((a["seam_x"],Y),color,5)
    segment(*data["models"]["B02"]["transverse_deck"],orange,2)
    dot((data["osm_crossings"][EAST[-1]]["seam_x"],Y),green)
    dot(data["capture"]["anchor_xy"],"#cc7904",8)
    text(44,119,"↑ 北",19,True)
    line([(204,136),(302,136)],red,1.4)
    text(309,142,"B03 东辅路",16,True,True)
    line([(457,663),(521,634)],orange,1.4)
    text(482,623,"B02 东辅路",16,True,True)
    text(39,482,"清华东路",15,False,True)
    text(515,461,"大屯路",15,False,True)
    text(420,438,"补拍北出口",15,True,True)
    text(45,627,"B02 远端横桥待核",14,False,True)
    line([(175,623),(286,623)],orange,1.4)
    line([(45,732),(200,732)],"#36444c",3)
    text(45,722,"50 米",14)
    text(635,110,"同一条东辅路，现有模型未接通",23,True)
    text(635,143,"实线表示已建范围，虚线表示外推。细线为主路东缘。",15)
    for i,(color,label) in enumerate(((orange,"B02 模型"),(red,"B03 模型"),(green,"OSM 东辅路"),(blue,"OSM 主线"))):
        x=635+120*i
        line([(x,172),(x+22,172)],color,4)
        text(x+28,177,label,14)
    text(635,221,"共界截面   /   项目 X 坐标（米）",18,True)
    text(635,254,"对象",15); text(824,254,"横坐标",15); text(974,254,"相对东辅路",15)
    ref=data["osm_crossings"][EAST[-1]]["seam_x"]
    entries=[("OSM 东辅路",ref)]
    entries += [(k+" 模型外推",v["east_service"]["seam_x"]) for k,v in data["models"].items()]
    entries += [("OSM 主桥"+d,data["osm_crossings"][w]["seam_x"]) for d,w in zip(("南行","北行"),BRIDGE)]
    for i,(label,x) in enumerate(entries):
        y=284+i*30
        text(635,y,label); text(824,y,f"{x:.2f}"); text(974,y,"参照" if i==0 else f"偏西 {ref-x:.2f}")
    line([(635,425),(1104,425)],"#b7c4bc",1)
    text(635,462,f'横差 {data["east_service_dx_m"]:.2f} m　高差 {data["east_service_dz_m"]:.2f} m　方向差 {data["heading_delta_deg"]:.2f}°',18,True)
    text(635,493,f'两端点相距 {data["model_endpoint_distance_xy_m"]:.1f} 米。主路东缘外推横差 {data["deck_edge_dx_m"]:.2f} 米。')
    text(635,522,"B03 仅建上层东缘。按最近距离会把辅路错接到主桥。")
    if not data["crossroad_intersections_at_b02_deck"]:
        text(635,551,"OSM 在 B02 横桥位置未记载对应的次干路横街。")
    text(635,598,"优先补拍  /  大屯路与东辅路交叉口北出口",18,True)
    text(635,632,"向北看挡墙起点，过路口向南回看桥墩和路缘。")
    text(635,661,"先分开校正主桥、辅路与桥下横街，再核对坡向。")
    text(635,706,"OSM 中心线只作平面参照。高差来自模型基准，",15)
    text(635,730,"尚无实测标高。地图未表达全部车道和出入口。",15)
    text(25,792,ATTRIBUTION+"　｜　离线数据比对 · 未修改任何道路模型",14)
    return "\n".join(out+["</svg>"])


if __name__ == "__main__":
    roads = read_network()
    data = audit(roads)
    drawing = svg(data, roads)
    (OUT/"g6_seam.json").write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),"utf8")
    (OUT/"g6_seam.svg").write_text(drawing,"utf8")
    print(OUT/"g6_seam.svg")
