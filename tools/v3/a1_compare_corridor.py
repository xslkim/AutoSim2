"""Local-only UE A/B viewer. Only published render outputs, no reference photos."""
from pathlib import Path
from functools import lru_cache
import argparse
import json
import os
from PIL import Image

ROOT=Path(__file__).resolve().parents[2] / "outputs/a1"
LABELS={
    "SideHall":"侧翼首层玻璃返边","ServiceFleet":"服务车与清扫车",
    "HongdaBlade":"宏达中路牌和站前广场","BladeEdge":"路牌包边和铆钉",
    "StairSide":"过街天桥北梯",
    "WestEye":"梁下西侧横道","Inlet":"宏达路缘与雨水箅","CurbTree":"右侧行道树","BeamLine":"高架箱梁腹板",
    "ShowCourt":"展厅立牌与围栏","ShowGlass":"展厅玻璃","LotCars":"院内车辆","RoadPine":"宏达路树列",
    "AxisCheck":"西向路口与天际线","WestMast":"西向信号杆","WestTowers":"荣华路远楼","PrivetLight":"冬季绿篱光照","CrossWear":"过街行人冬装",
    "EntryDetail":"入口门把与地垫","ShopWalk":"商业前庭行人","PlateFit":"斜看车牌","CourtWinter":"花池与冬季枝叶",
    "RongjingAxis":"荣京东街西望","CenterEnd":"分隔栏端头","TurnArrows":"转向标线","CenterTaper":"中央栏与双线",
    "CarWindow":"车窗与灯罩",
    "CrossHead":"停止线与桥下禁行牌","OuterLens":"延伸段岛头信号灯",
    "SignGap":"对街人行道看站名","RoadGrazing":"路面磨损与反光","CrowdDetail":"行人衣领近景","RefugeLens":"分流岛信号灯","CrossGate":"停止线看站口","CrossWest":"停止线看天桥",
    "BikeRail":"站前非机动车护栏","TreeSignal":"路口树干与信号灯","CornerRider":"路口等灯骑车人","RefugeGate":"来车道看站口","RefugeWest":"分流岛与迎面车流","PanelNose":"分流岛端部双排桩",
    "CabinTrim":"车窗与座椅","DeskApproach":"办公楼入口与大堂","TicketFace":"持卡乘客近景","HubDetail":"轮毂与刹车盘","SharedPier":"路口看桥墩","SharedWest":"同一位置转向天桥",
    "WindHair":"站前短发与口罩","PrivetEdge":"路缘冬青细枝","TowerLight":"办公塔楼与裙房","RailApproach":"亦庄线高架与侧窗",
    "TreadFace":"轮胎接地与前轮拱","SaloonSide":"轿车车门及机盖","LobbyPath":"办公楼门前步道","LanePeople":"侧巷行人与座椅",
    "CapDetail":"站口格栅与明窗","HedgeLine":"西段冬青和路缘","StepsFace":"进站擦肩的行人","CarriageGlass":"亦庄线列车客室内外",
    "MorningGroup":"广场同行乘客","UnderRail":"安全岛正对高架桥墩","MallReturn":"大族广场侧墙和转角","ShoeLine":"分隔栏底座和路面修补","CanopyCheck":"树冠和绿篱的阴影",
    "Hall":"荣京东街站 A1 门厅正面",
    "GateTraveler":"乘客的持卡手和脸部","DoorLeaf":"入口玻璃门五金","PlazaEdge":"大族广场侧边步道","ServiceWindow":"乘客服务窗口内部",
    "TwoCrossings":"荣京东街轨道高架和过街天桥","RailPaint":"分隔栏底座和标线","CabinEdge":"顶棚和侧窗立柱","CourtEnd":"侧巷远端办公楼入口","WingReturn":"站口竖条格栅迎光角度",
    "CoachCab":"公交车驾驶室和前排乘客","BridgeEdge":"天桥横肋与侧板","MallPlaneTree":"大族广场冬树","CycleReturn":"站侧单车与长椅","PlazaSightline":"荣京东街车道看商场和电梯塔",
    "TaxiBelt":"荣京东街红黄双色出租车","DriversView":"驾驶员握姿和座舱","StationScreen":"A1站房竖格栅与玻璃内层","BackLane":"站房和商业楼之间的行道树",
    "ParcelVan":"车棚后排厢式货车","EvergreenGroup":"电梯塔侧冬季常绿树群","EnforcementArm":"导流岛交通摄像挑臂","CoverApproach":"宏达中路井盖和过街标线",
    "MallVeil":"大族广场玻璃与街道倒影","Whitewash":"站侧树干刷白与树池","Crossers":"斑马线上双向过街","CycleGuide":"非机动车道短虚线与井盖","CrossingAngle":"路口斜看站房、桥墩和电梯塔",
    "RailPortal":"箱梁上方天窗和门楣玻璃","ServiceCart":"站前黄色售货车","CycleSurface":"慢车道车辙与排水口","WinterBed":"站前石花池冬景",
    "PierGlass":"桥墩后方玻璃转角","RailMouth":"拱形护栏与停车区开口","JunctionRiders":"路口候灯骑手","PostSleeves":"导流斜线与反光柱",
    "EyeReflection":"眼镜与视线","LipContact":"唇线和下颌","WinterCoat":"领口与袖筒","RackLife":"冬季挡风被与车篮",
    "A1Crosshead":"过街信号与站房","A1Refuge":"斑马线和反光柱","GlassReturn":"迎光玻璃与站名","SideCommuters":"侧门通勤者","CrossingTrees":"横道正面的树冠",
    "BayGround":"站侧树池与停车框","PhoneGrip":"候车时握手机的手势","BeamJoint":"桥底接缝和落水管","MallKerb":"大族广场路边花池",
    "FlankFront":"站房侧面与两道门","ParcelShelf":"后窗加热丝与座舱","WinterCrown":"冬枝与站房","NoseStudy":"侧光下的鼻唇轮廓",
    "BridgeDetail":"天桥侧板与栏杆","RoadCourse":"车道轮迹与修补","EyeLine":"眼镜与视线",
    "StationSkin":"红色格栅与支架","KerbSurvey":"宏达中路停车区 · S10","IslandStone":"安全岛边缘与标线","ShelterLife":"候车人的视线和握姿",
    "DockLine":"白拱栏内的自行车锁桩","ServiceBay":"站前环卫车 · P02b","ProfileFace":"候车人面部侧光",
    "MallSurvey":"大族广场 · S06 门头与大屏对位","Pickup":"商场临停区看红门","AcrossWorks":"路口远侧厂房",
    "CoatBack":"站前步行 · 羽绒服背面","MedianDrive":"东段中央绿化带",
    "WestCorner":"西北街角楼 · S09","BayStripe":"路侧停车位 · S10","CargoBay":"商场前配送车 · S06",
    "Promenade":"停车带后侧起步","TurnIn":"沿停车区转向广场","ByCases":"配电箱旁走向门洞","ExitStairs":"首级台阶外",
    "FacingMall":"横移看向大族广场","FacingRoad":"回望路口",
    "PierFront":"站口与蓝牌 · P01","BayAcross":"金栏内侧望站口 · P03b","BayCurb":"停车区前沿 · P03b",
    "EastKerb":"东北转角 · P02a","IslandBox":"隔离岛望桥墩 · S02",
    "BridgeTurn":"天桥外侧右转车道 · S03",
    "PierRail":"隔离栏外看站口 · P03b","StationCorner":"车站与天桥 · P04a","TowerPair":"商场与电梯塔 · P04b",
    "SquareLink":"站房与商场关系 · S01","WestApproach":"车行道西望 · P05b","Counterflow":"沿街东望 · S08",
    "Diagonal":"路口东北侧 · P06","PierWide":"高架与门洞 · P01","StationCut":"侧门与广场 · P02a",
    "ScooterStop":"路边等候","ScooterPhone":"看手机的骑手",
    "MallFrame":"大族广场全景 · S06","BridgeLane":"天桥下机动车道 · S03",
    "OuterRacks":"停车区外围 · P03b","IslandSide":"车站西端 · P04a","LiftReturn":"停车区看商场 · P04b",
    "MallBound":"沿街西望 · P05b","CrossingWide":"路口全貌 · P06","PodiumCorner":"停车区对街 · S01",
    "NearStair":"天桥斜梯 · S04","MallReach":"裙房退界 · S07","EastService":"商场侧墙",
    "CycleBridge":"天桥慢行道 · S03 近似角度","MallAcross":"商场对街 · S06 近似角度",
    "PlazaSteps":"站前首级台阶","Threshold":"入口门槛","Concourse":"站厅与闸机",
    "NorthPier":"路口远眺 · P01 近似角度","Vanishing":"分隔岛 · S02 近似角度",
    "NorthWide":"站前斜视","A1Walkup":"行人视高 · 门前","CourtReturn":"广场向外",
    "GateMatch":"侧立面 · P02a 近似角度","Racks":"白拱栏 · 停放区",
    "LiftCourt":"天桥电梯 · 广场","LiftStreet":"天桥电梯 · 路沿",
    "StationHall":"站厅 · 入口","CafeTable":"咖啡店","Visitors":"商场 · 行人",
    "SideCourt":"大族广场 · 侧向停车区",
    "SideEntrance":"宏达中路 · 侧门","Return":"返程 · 街景",
    "TwinCrown":"站房后方 · 错层塔楼","Service":"站前 · 黄色服务车",
    "Worker":"非机动车道 · 保洁员","HongdaName":"宏达中路 · 街名牌",
    "Refuge":"路口 · 导流带","Workday":"站前 · 侧向全景",
    "Inbound":"进站车头 · 侧前方","Dispatch":"天桥前 · 中巴","Deliveries":"城市配送",
    "SignalDetail":"路口 · 倒计时","Overlook":"高架、车站与入口",
    "Platform":"进站列车 · 车头", "RailLine":"高架 · 沿线", "Trackside":"高架 · 站房开口",
    "Rider":"非机动车道 · 通勤者", "Repaired":"沥青修补近景", "Pair":"站前广场 · 同行者",
    "Crosswalk":"路口 · 步行视角",
    "Lockers":"站前停车区 · 近景", "CornerSun":"站房 · 西侧", "Arcade":"大族广场 · 商业街",
    "Shuttle":"接驳车", "Companions":"站前人流", "Vista":"对街 · 高架",
    "SideWide":"斜向玻璃扶梯厅 · 全貌", "BusStop":"大族广场 · 候车亭",
    "Flyover":"宏达北路 · 沿街展厅", "RoadDetail":"路面与车道线", "HeadStudy":"通勤者 · 脸部近景",
    "SideWalk":"宏达中路 · 玻璃扶梯厅", "SideLong":"宏达中路 · 站房侧面",
    "WestRail":"荣京东街 · 停车区", "StreetFront":"北侧路口 · 站名",
    "A1":"A1 正门", "StepsNear":"站前台阶", "Axle":"车辆近景",
    "WalkDetail":"通勤者", "BridgeEast":"天桥东侧", "MallFront":"大族广场",
    "ShopEntry":"商场红门", "ShopFront":"沿街橱窗", "Signal":"路口信号灯",
    "Island":"路口 · 安全岛", "NorthRoad":"宏达北路", "Avenue":"沿荣京东街望车站",
    "MallReverse":"反向看商业裙房", "BridgeBack":"远看天桥", "BridgeSpan":"天桥主跨",
    "BridgeUnder":"桥下", "StationLink":"高架桥墩", "Crossing":"对街全景",
    "PierGate":"A1 站前广场", "StepOut":"站口向外", "PlazaTower":"电梯塔",
    "EastGate":"东侧站房", "Bike-near":"自行车近景", "Bike-row":"非机动车列",
    "Corner":"站房转角","Reverse":"站口回看","C-near":"入口细节","A-near":"站厅近景",
    "Canopy":"行道树","GlassStair":"原侧方观察点",
}
@lru_cache(None)
def cameras(folder):
    return json.loads((folder/"camera.json").read_text("utf8"))["cameras"]


def shot(folder,name,output):
    p=folder/(name+".png")
    if not p.is_file():
        return None
    spec=cameras(folder).get(name)
    if not spec: return None
    with Image.open(p) as im:
        assert im.width>=1280
        size=im.size
        im.verify()
    fields=("position_en_m","height_above_surface_m","bearing_deg","pitch_deg","roll_deg","hfov_deg")
    return ([spec.get(k) for k in fields]+[size],Path(os.path.relpath(p,output)).as_posix())


def write(batch,subdir,video):
    output=ROOT/batch
    current=output/subdir
    entries=[]
    for name,label in LABELS.items():
        now=shot(current,name,output)
        if not now: continue
        choices={}
        for old,caption in (("r07/final","R07"),("r08/before","R07"),
            ("r08/retake","R08"),("r09/before","R08"),("r09/retest","R09"),
            ("r10/before","R09"),("r10/final","R10"),("r10/retest","R10"),
            ("r11/before","R10"),("r11/final","R11"),("r12/final","R12"),("r13/final","R13"),("r14/final","R14"),("r15/final","R15"),("r16/final","R16"),("r17/final","R17"),("r18/final","R18"),("r19/final","R19"),("r20/final","R20"),("r21/final","R21"),("r22/final","R22"),("r23/final","R23"),("r24/final","R24"),("r25/final","R25"),("r26/final","R26"),("r27/final","R27"),("r28/final","R28"),("r29/final","R29"),("r30/final","R30"),("r31/final","R31"),("r32/final","R32"),("r33/final","R33"),("r34/final","R34"),("r35/final","R35"),("r36/final","R36"),("r37/final","R37"),("r38/final","R38"),("r39/final","R39"),("r40/final","R40"),("r41/final","R41"),("r42/final","R42"),("r43/final","R43"),("r44/final","R44"),("r45/final","R45"),("r46/final","R46"),("r47/final","R47"),("r48/final","R48"),("r49/final","R49"),("r50/final","R50"),("r51/final","R51"),("r52/final","R52"),("r53/final","R53"),("r54/final","R54"),("r55/final","R55"),("r56/final","R56"),("r57/final","R57"),("r58/final","R58"),("r59/final","R59"),("r60/final","R60"),("r61/final","R61"),("r62/final","R62"),("r63/final","R63"),("r64/final","R64"),("r65/final","R65"),("r66/final","R66"),("r67/final","R67"),("r68/final","R68"),("r69/final","R69"),("r70/final","R70"),("r71/final","R71"),("r72/final","R72"),("r73/final","R73"),("r74/final","R74")):
            folder=ROOT/old
            if folder==current or int(caption[1:])>=int(batch[1:]): continue
            before=shot(folder,name,output)
            if before and before[0]==now[0]:
                choices[caption]=before[1]
        entries.append([name,label,choices,now[1]])
    hero=("Overlook","Crossing","WestRail","StationLink","MallFront","Arcade","Shuttle","A1","Axle","StepsNear",
          "StationCut","MallSurvey","BridgeTurn","KerbSurvey","BusStop")
    entries.sort(key=lambda r:hero.index(r[0]) if r[0] in hero else len(hero))
    assert entries
    link=""
    if video:
        assert (output/video).is_file()
        link=f'<a href="{video}">连续镜头 ↗</a>'
    for route,title in (("entrance","步行进入 A1 口"),("queue","随车刹停与起步"),("forecourt","站前步行与回望"),("portrait","停车区人物跟拍"),
                        ("stop","路口停车与起步"),("street","车棚外侧步行"),("approach","沿宏达中路进站"),
                        ("foredrive","宏达中路跟车"),("junction","路口信号周期"),("drive","车载镜头"),("bridge","经过天桥"),("traffic","对街车流"),("commuter","步行近景")):
        clip=route+"/A1-"+route+".mp4"
        if clip==video:
            link=link.replace("连续镜头",title)
        elif (output/clip).is_file():
            link+=f'<a href="{clip}">{title} ↗</a>'
    if (output/"axis.html").is_file():
        link+='<a href="axis.html">路口过街对照 ↗</a>'
    if (output/f"A1-{batch.upper()}.mp4").is_file() and video != f"A1-{batch.upper()}.mp4":
        link+=f'<a href="A1-{batch.upper()}.mp4">街区短片 ↗</a>'
    game = "perf/gameplay/A1-game.mp4"
    if (output/game).is_file() and (output/"perf/gameplay/game_take.json").is_file():
        link+=f'<a href="{game}">游戏模式跟拍 · 24 帧/秒 ↗</a>'
    if (output/"motion.html").is_file():
        link+='<a href="motion.html">行车对照 ↗</a>'
    if (output/"walk.html").is_file():
        link+='<a href="walk.html">进站对照 ↗</a>'
    html=TEMPLATE.replace("__DATA__",json.dumps(entries,ensure_ascii=False)).replace("__NEW__",batch.upper()).replace("__VIDEO__",link)
    (output/"index.html").write_text(html,encoding="utf8")
    print("Matched",sum(bool(i[2]) for i in entries),"of",len(entries),"views",output/"index.html")


TEMPLATE="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>荣京东街 · 机位对照</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#11161a;color:#f2f5f4;font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}
main{max-width:1536px;width:94vw;margin:2vh auto}header,footer,nav{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
h1{font-size:clamp(20px,2vw,30px);margin:0 auto 0 0;font-weight:590}a{color:#96dcce;text-underline-offset:4px}
header span,footer span,p{font-size:13px;color:#a8b8bd}select,button{background:#232c32;color:inherit;font:inherit;border:1px solid #39454a;border-radius:6px;padding:6px 11px;cursor:pointer}
nav{margin:16px 0}#compare{color:#96dcce}figure.single :is(#a,#was,i){display:none}figure.single{cursor:auto}#pos:disabled,#orig[hidden]{display:none}nav span{margin-left:auto;font-variant-numeric:tabular-nums}
figure{margin:0;position:relative;aspect-ratio:16/9;cursor:ew-resize;overflow:hidden;touch-action:pan-y;background:#242a2d;user-select:none;--line:50%}
img{width:100%;height:100%;position:absolute;inset:0;pointer-events:none}#a{clip-path:inset(0 calc(100% - var(--line)) 0 0)}
i{position:absolute;left:var(--line);inset-block:0;width:2px;background:#e2efeb;box-shadow:0 0 4px #000}
b{position:absolute;top:14px;left:14px;background:#101517db;border-radius:5px;padding:5px 12px;font-size:14px}b:last-child{left:auto;right:14px}
footer{margin-top:12px}input{flex:1;min-width:120px;accent-color:#83ceb9}p{margin:12px 0}
</style>
<main><header><h1>荣京东街站 A1 口至大族广场</h1><span>UE 5.9　/　__NEW__</span>__VIDEO__</header>
<nav><button id="prev" aria-label="上一机位">←</button><select id="shot" aria-label="机位"></select><button id="next" aria-label="下一机位">→</button><select id="compare" aria-label="选择对比版本"></select><span id="count"></span></nav>
<figure id="frame"><img id="z" alt="新版"><img id="a" alt="旧版"><i></i><b id="was"></b><b>__NEW__</b></figure>
<footer><a id="orig">旧版原图</a><input type="range" min="0" max="100" value="50" id="pos" aria-label="对照分界线"><a id="latest">新版原图</a></footer>
<p>可选择历史版本，拖动分界线查看变化。左右方向键切换机位。首次拍摄的机位仅显示新版。画面均来自 UE，街区尺度与室内布局为目测估算。</p></main>
<script>
const rows=__DATA__, $=id=>document.getElementById(id), menu=$("shot")
rows.forEach(r=>menu.add(new Option(r[1],r[0])))
let at=0,base='previous'
function show(n){at=(n+rows.length)%rows.length
 const [id,desc,choices,right]=rows[at]
 menu.selectedIndex=at
 const keys=Object.keys(choices),select=$("compare")
 select.replaceChildren(new Option(keys.length?"对比上一版":"本轮新增","previous"))
 for(const k of keys)select.add(new Option("对比 "+k,k))
 select.add(new Option("仅看新版","solo"))
 select.value=choices[base] || base==="solo" ? base : "previous"
 const old=select.value==="previous" ? keys.at(-1) : select.value
 const single=!choices[old]
 $("frame").classList.toggle("single",single)
 $("pos").disabled=single
 $("orig").hidden=single
 if(!single)$("a").src=$("orig").href=choices[old]
 $("z").src=$("latest").href=right
 $("was").textContent=old||""
 $("count").textContent=(at+1)+" / "+rows.length
 location.hash=id
}
function split(n){$("pos").value=n; $("frame").style.setProperty("--line",$("pos").value+"%")}
$("pos").oninput=e=>split(e.target.value)
function move(e){let rect=$("frame").getBoundingClientRect();split(100*(e.clientX-rect.left)/rect.width)}
$("frame").onpointerdown=e=>{$("frame").setPointerCapture(e.pointerId);move(e)}
$("frame").onpointermove=e=>{if($("frame").hasPointerCapture(e.pointerId))move(e)}
$("prev").onclick=()=>show(at-1)
$("next").onclick=()=>show(at+1)
menu.onchange=()=>show(menu.selectedIndex)
$("compare").onchange=e=>{base=e.target.value;show(at)}
document.onkeydown=e=>{if(["INPUT","SELECT"].includes(e.target.tagName))return
 if(e.key==="ArrowRight")show(at+1)
 if(e.key==="ArrowLeft")show(at-1)}
show(Math.max(0,rows.findIndex(r=>r[0]===location.hash.slice(1))))
</script></html>"""

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("batch")
    ap.add_argument("subdir",default="final",nargs="?")
    ap.add_argument("--video")
    args=ap.parse_args()
    write(args.batch,args.subdir,args.video)
