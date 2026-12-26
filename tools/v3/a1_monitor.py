"""A local file:// status page for the Beijing scene. Does not start UE."""
from pathlib import Path
import argparse
import datetime
import json
import time

OUT=Path(__file__).resolve().parents[2]/"outputs"/"a1"
TEMPLATE=Path(__file__).with_name("a1_monitor.html")
VIEWS=("HongdaBlade","ServiceFleet","SideHall","BladeEdge","StairSide","WestEye","Inlet","CurbTree","BeamLine","ShowCourt","ShowGlass","LotCars","RoadPine","AxisCheck","WestMast","WestTowers","PrivetLight","CrossWear","EntryDetail","ShopWalk","PlateFit","CourtWinter","RongjingAxis","CenterEnd","TurnArrows","CenterTaper","CarWindow","CrossHead","OuterLens","CrossGate","CrossWest","SignGap","RoadGrazing","RefugeLens","CrowdDetail","RefugeGate","RefugeWest","PanelNose","BikeRail","TreeSignal","CornerRider","SharedPier","SharedWest","DeskApproach","TicketFace","CabinTrim","HubDetail","RailApproach","TowerLight","WindHair","PrivetEdge","TreadFace","SaloonSide","LobbyPath","LanePeople","CarriageGlass","StepsFace","CapDetail","HedgeLine","MorningGroup","UnderRail","MallReturn","ShoeLine","CanopyCheck","GateTraveler","DoorLeaf","PlazaEdge","ServiceWindow","TwoCrossings","RailPaint","CourtEnd","WingReturn","CabinEdge","PlazaSightline","BridgeEdge","CoachCab","MallPlaneTree","CycleReturn","TaxiBelt","StationScreen","BackLane","DriversView","CoverApproach","ParcelVan","EvergreenGroup","EnforcementArm","CrossingAngle","Crossers","MallVeil","Whitewash","CycleGuide","RailPortal","ServiceCart","CycleSurface","WinterBed","PierGlass","RailMouth","JunctionRiders","PostSleeves","EyeReflection","LipContact","WinterCoat","RackLife","A1Crosshead","A1Refuge","GlassReturn","SideCommuters","CrossingTrees","BayGround","PhoneGrip","BeamJoint","MallKerb","FlankFront","ParcelShelf","WinterCrown","NoseStudy","BridgeDetail","RoadCourse","EyeLine","StationSkin","KerbSurvey","IslandStone","ShelterLife","DockLine","ServiceBay","ProfileFace","MallSurvey","Pickup","AcrossWorks","CoatBack","MedianDrive","WestCorner","BayStripe","CargoBay","SideWalk","SideWide",
       "TwinCrown","Crossing","HongdaName","A1","Arcade","StationLink","Workday",
       "Refuge","Signal","Avenue","Overlook","WalkDetail","BridgeUnder","SideCourt","GateMatch","A1Walkup","NorthPier","Racks","StationHall","Visitors","LiftCourt","Concourse","Threshold","CycleBridge","MallAcross","EastService","NearStair","HeadStudy","Pair","Axle","BusStop","MallFrame","BridgeLane","MallReach","Worker","BridgeEast","StationCut","PierRail","OuterRacks","StationCorner","SquareLink","TowerPair","WestApproach","Counterflow","Diagonal","PierWide","ScooterStop","ScooterPhone","BridgeTurn","PierFront","IslandBox","BayAcross","BayCurb","EastKerb","Promenade","TurnIn","ByCases","ExitStairs","FacingMall","FacingRoad")
TAKES=(("queue","queue/A1-queue.mp4","随车刹停与起步"),
       ("forecourt","forecourt/A1-forecourt.mp4","步行到站并回望"),("turn","turn/A1-turn.mp4","天桥柱岛至站口"),("stop","stop/A1-stop.mp4","停车让行"),("retail","retail/A1-retail.mp4","大族广场沿街回望"),("portrait","portrait/A1-portrait.mp4","停车区跟拍"),("approach","approach/A1-approach.mp4","宏达中路行车"),
       ("entrance","entrance/A1-entrance.mp4","广场走进站厅"),("full","perf/full/A1-loop.mp4","游戏视口"),("foot","foot/A1-crossing.mp4","步行过街"),
       ("junction","junction/A1-junction.mp4","路口信号周期"),("drive","drive/A1-drive.mp4","随车经过站口"))


def read(path):
    try:
        return path.read_text("utf-8-sig")
    except (OSError,UnicodeError):
        return ""


def structured(p):
    try:
        return json.loads(read(p))
    except ValueError:
        return {}


def table(folder,idx):
    # Published frames only. No link into the raw private references.
    render=folder/"final"
    present=[v for v in VIEWS if (render/(v+".png")).is_file()] if (folder/"index.html").is_file() else []
    movies=[]
    for key,rel,title in TAKES:
        check=structured(folder/(key+"QC"+str(idx)+".log"))
        clip=folder/rel
        stream=check.get("stream",{})
        if (check.get("frozen_pairs")!=0 or check.get("decoded")!=int(stream.get("nb_frames",0))
                or not clip.is_file() or not clip.stat().st_size
                or check.get("seam_as_percent_of_peak",0)>120):
            continue
        movies.append([rel,title,round(float(stream["duration"]))])
    perf=structured(folder/"perf/high1/perf.json")
    return dict(batch=idx,views=present,movies=movies,lighting=(folder/"lighting.html").is_file(),review=(folder/"review.md").is_file(),
                perf=[perf.get("median_ms"),perf.get("p95_ms"),perf.get("frames")] if perf else [])


def phase(d,n):
    name=str(n)
    viewer=d/("viewer"+name+".log")
    later=[p for p in (d/("junction"+name+".log"),d/("detail"+name+".log"),d/("drive"+name+".log"),d/("entrance"+name+".log")) if p.is_file()
           and viewer.is_file() and p.stat().st_mtime_ns > viewer.stat().st_mtime_ns]
    if later:
        p=max(later,key=lambda x:x.stat().st_mtime_ns)
        if "Traceback" in read(p):
            return "补充视角检查出现错误",False
        if p.name.startswith("entrance"):
            if not (d/("entranceQC"+name+".log")).is_file():
                return "补录进站同路线",False
            if structured(d/("entranceQC"+name+".log")).get("frozen_pairs")!=0:
                return "检查进站视频",False
        if "UE " not in read(p) or " s /Game" not in read(p):
            return ("补录路口信号周期" if p.name.startswith("junction") else "正在核对补充机位"),False
        if p.name.startswith("drive") and not (d/("driveQC"+name+".log")).is_file():
            return "复核行车与虚拟阴影",False
        if p.name.startswith("junction") and not (d/("junctionQC"+name+".log")).is_file():
            return "正在核对路口录像",False
    if "Matched" in read(viewer):
        return "已完成录像检查",True
    logs=sorted((f for f in d.glob("*"+name+".log") if f.is_file()),key=lambda f:f.stat().st_mtime_ns)
    if not logs:
        latest=max((f for f in (d/"cpu.log",d/"fast.log",d/"generate.log",d/("validate"+name+".log")) if f.is_file()),key=lambda f:f.stat().st_mtime_ns,default=None)
        cpu=read(latest) if latest else ""
        if latest and latest.name=="generate.log" and "Traceback" not in cpu:
            if "Validated CPU stage" in cpu and (d/"prepared.json").is_file():
                return "场景已生成，等待 UE",False
            return "正在生成场景与校验资源",False
        if "Traceback" in cpu:
            return "离线检查出现错误",False
        if "True []" in cpu and "total_positions" in cpu and (n<26 or "obstacle_faces" in cpu):
            return "离线检查通过，等待 UE",False
        return ("离线生成与验证" if latest else "准备建模"),False
    p=logs[-1]
    if "Traceback" in read(p) or "RuntimeError" in read(p):
        return "检查出现错误",False
    stage=p.stem[:-len(name)]
    label={"day":"生成场景与渲染日景","compare":"核对同机位","cycle":"检查运动周期",
           "arrival":"核对列车轨迹","probe":"验证游戏回放","perf":"采样游戏帧时间",
           "plaza":"核验站口步行路线","entrance":"录制步行进站","junction":"录制路口","drive":"录制行车","foot":"录制步行过街",
           "stop":"录制路口停车让行","stopUE":"复核路口跟车","attention":"检查候车动作","attentionUE":"核对候车动作","retail":"录制大族广场回望","retailUE":"核对随车视角","approach":"宏达中路随车录制","portrait":"停车区人物跟拍","far":"检查车流衔接","farUE":"核对远处车辆",
           "return":"验证过街往返","north":"核对北行车道","northUE":"核对会车","forecourt":"连续步行到站并回头","forecourtUE":"核对步行实录",
           "queue":"随车刹停与起步","lamps":"核对刹车时序","lampsUE":"核对实录灯光和车身位置",
           "turn":"随车穿过天桥柱岛","turnUE":"核对绕行轨迹","focus":"核对眼部动作",
           "motion":"抽查人物与车辆","arrivalUE":"复核列车进站","full":"录制游戏视口",
           "winter":"对照冬季日照","crosslight":"对照侧逆光","gaze":"检查行人转头",
           "viewer":"检查对照页"}.get(stage,"核对录像")
    jobs=d/"_jobs"
    if stage=="full":
        count=sum(1 for _ in (d/"perf/full").glob("tick_*.png"))
        if count:
            label+=f" · {count} / 1152"
    if jobs.is_dir() and stage in ("junction","drive","foot","entrance","approach","portrait","retail","stop","turn","forecourt","queue","day","winter","crosslight"):
        tag="_day" if stage in ("day","winter","crosslight") else "_walk_15"
        job=max(jobs.glob("*"+tag),default=None)
        if job:
            count=sum(1 for png in job.rglob("*.png") if png.stat().st_size>0)
            if count:
                label+=f" · 已输出 {count} 张"
    return label,False


def snapshot():
    state=[]
    for d in OUT.glob("r[0-9]*"):
        if not d.name[1:].isdigit() or not d.is_dir():
            continue
        n=int(d.name[1:])
        if n<19 or (not (d/"fast.log").is_file() and not (d/"cpu.log").is_file() and not (d/("day"+str(n)+".log")).is_file()):
            continue
        label,done=phase(d,n)
        state.append(dict(table(d,n),label=label,done=done,
            ue=(d/("day"+str(n)+".log")).is_file() and not done,
            ready=(d/"prepared.json").is_file()))
    return sorted(state,key=lambda q:-q["batch"])


def swap(path,text):
    temp=path.with_suffix(path.suffix+".part")
    temp.write_text(text,encoding="utf8")
    temp.replace(path)


def write():
    now=datetime.datetime.now().astimezone()
    data=dict(stamp=now.isoformat(timespec="seconds"),rows=snapshot())
    swap(OUT/"live-data.js","window.A1_STATUS="+json.dumps(data,ensure_ascii=False)+";\n")
    return data["rows"]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--through",type=int)
    ap.add_argument("--max-minutes",type=int,default=120)
    args=ap.parse_args()
    swap(OUT/"live.html",TEMPLATE.read_text("utf8"))
    limit=time.monotonic()+args.max_minutes*60
    while True:
        try:
            rows=write()
            if not args.through or any(v["batch"]==args.through and v["done"] for v in rows):
                break
        except OSError:
            if not args.through:
                raise
        if time.monotonic()>limit:
            break
        time.sleep(12)


if __name__=="__main__":
    main()
