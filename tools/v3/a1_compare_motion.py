"""Build a local player for frame-matched, verified A1 game takes."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2] / "outputs" / "a1"


PASSES = {
    "entrance": (0, 504, 72.), "traffic": (0, 504, 72.), "turn": (0, 504, 87.6),
    "shopwalk": (0, 312, 72.), "axis": (648, 864, 65.7046),
    "westwalk": (648, 864, 77.4386), "foredrive": (0, 240, 84.),
}


def clips(batch):
    if not re.fullmatch("r[0-9]+", batch):
        raise ValueError("Expected a local A1 output version")
    version = int(batch[1:])
    items = []
    for number in range(max(54, version-7), version+1):
        for key in ("gameplay", "AA3"):
            run = ROOT/f"r{number}"/"perf"/key
            note, clip = run/"game_take.json", run/"A1-game.mp4"
            if not note.is_file() or not clip.is_file():
                continue
            m = json.loads(note.read_bytes())
            s = m["stream"]
            if m["skipped"] != 72 or (s["width"], s["height"], s["avg_frame_rate"],
                                      int(s["nb_read_frames"])) != (1920, 1080, "24/1", 360):
                continue
            if hashlib.sha256(clip.read_bytes()).hexdigest() != m["video_sha256"]:
                raise ValueError(f"Changed video {run.name} in R{number}")
            aa = re.search(r"sg\.AntiAliasingQuality (\d+)", m["settings"])
            label = f"R{number}  ·  AA {aa[1]}" if aa else f"R{number}"
            items.append(dict(label=label, file=f"../r{number}/perf/{key}/A1-game.mp4",
                              map=m["map_sha256"][:10], standard=key=="gameplay"))
    if len(items)<2 or not any(k["file"].startswith(f"../{batch}/") for k in items):
        raise ValueError("Need the current game take and a matching comparison")
    return items


def route_clips(batch, mode):
    """Pair only matching, full camera passes with verified MP4 contents."""
    if not re.fullmatch("r[0-9]+", batch):
        raise ValueError(batch)
    if mode not in PASSES:
        raise ValueError(mode)
    start, end, fov = PASSES[mode]
    span = f"{start:04d}_{end-1:04d}"
    current = int(batch[1:])
    items = []
    reference = None
    for n in range(current, 25, -1):
        folder = ROOT/f"r{n}"/mode
        manifest = folder/"manifest.json"
        clip = folder/(f"A1-{mode}_{span}.mp4" if start else f"A1-{mode}.mp4")
        route = folder/f"walk_15_route_{span}.json"
        if not manifest.exists() or not clip.exists() or not route.exists():
            continue
        m = json.loads(manifest.read_bytes())
        w = m["walk"]
        spec = tuple(w[k] for k in ("start_frame", "end_frame_exclusive", "frame_count",
                                   "fps", "hfov_deg", "resolution"))
        if spec != (start, end, end-start, 24, fov, [1920, 1080]):
            continue
        signature = (w["route_sha256"], hashlib.sha256(route.read_bytes()).digest())
        if reference is None:
            reference = signature
        if signature != reference:
            continue
        if hashlib.sha256(clip.read_bytes()).hexdigest() != w["video_sha256"]:
            raise ValueError(f"Changed {mode} take in R{n}")
        items.append(dict(label=f"R{n}", file=f"../r{n}/{mode}/{clip.name}",
                          map=m["map_sha256"][:10]))
        if len(items) == 10:
            break
    if len(items)<2 or items[0]["label"]!=f"R{current}":
        raise ValueError(f"Need two complete takes on this {mode} route")
    return items[::-1]


def entrance_clips(batch):
    return route_clips(batch, "entrance")


def write(batch, entrance=False, traffic=False, route=None):
    if sum((entrance, traffic, bool(route))) > 1:
        raise ValueError("Choose one route at a time")
    if route:
        items, target = route_clips(batch, route), ROOT/batch/f"{route}.html"
        title, highlights = {
            "shopwalk": ("大族广场门厅", [("门头", 128, "41% 28%"), ("服务台", 215, "68% 37%"), ("室内", 302, "64% 42%")]),
            "axis": ("东侧斑马线", [("梁底", 8, "51% 30%"), ("行人交会", 100, "50% 67%"), ("信号", 187, "61% 39%")]),
            "westwalk": ("高架下的西侧横道", [("过街", 31, "59% 56%"), ("横道中央", 77, "44% 56%"), ("北梯", 174, "60% 46%")]),
            "foredrive": ("宏达中路南行", [("树池", 44, "82% 60%"), ("展厅", 77, "22% 47%"), ("站房", 225, "63% 45%")]),
            "turn": ("天桥至站口", [("天桥", 144, "58% 32%"), ("站前广场", 286, "71% 49%"), ("桥墩", 356, "52% 48%")]),
        }[route]
        start, end, _ = PASSES[route]
        cfg = dict(count=end-start, title=title, mode="UE 机位对照",
                   points=[[1,"50% 50%"]] + [[2, p] for _, _, p in highlights],
                   names=["全景"] + [name+" × 2" for name, _, _ in highlights],
                   marks=[["全景",0,0]] + [[label, f, i+1] for i, (label, f, _) in enumerate(highlights)])
    elif traffic:
        items, target = route_clips(batch, "traffic"), ROOT/batch/"traffic.html"
        cfg = dict(count=504, title="车流对照", mode="UE 道路跟拍",
                   points=[[1,"50% 50%"],[2,"71% 76%"],[2,"30% 72%"],[3,"50% 49%"]],
                   names=["全景","黑色轿车 × 2","红色轿车 × 2","站口 × 3"],
                   marks=[["起步",0,0],["前轮与轮拱",103,1],["车门与机盖",181,2],["站口与高架",413,3]])
    elif entrance:
        items, target = entrance_clips(batch), ROOT/batch/"walk.html"
        cfg = dict(count=504, title="进站对照", mode="UE 步行镜头",
                   points=[[1,"50% 50%"],[3,"32% 47%"],[3,"82% 61%"],[2,"29% 53%"]],
                   names=["全景","持卡乘客 × 3","服务窗口 × 3","玻璃门 × 2"],
                   marks=[["站前广场",62,0],["玻璃门",329,3],["持卡乘客",413,1],["服务窗口",495,2]])
    else:
        items, target = clips(batch), ROOT/batch/"motion.html"
        cfg = dict(count=360, title="行车对照", mode="UE 游戏模式",
                   points=[[1,"50% 50%"],[4,"54% 45%"],[2,"34% 82%"],[3,"42% 44%"]],
                   names=["全景","格栅 × 4","车窗 × 2","站名 × 3"],
                   marks=[["出租车驶过",37,2],["公交车进站",115,0],["观察格栅",312,1]])
    html = TEMPLATE.replace("__CLIPS__", json.dumps(items, ensure_ascii=False))
    html = html.replace("__CONFIG__", json.dumps(cfg, ensure_ascii=False))
    html = html.replace("__TITLE__", cfg["title"]).replace("__MODE__", cfg["mode"])
    target.write_text(html, "utf8")
    print(f"{len(items)} verified clips", target)


TEMPLATE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>荣京东街 · 动态对照</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#10161a;color:#ecf0ee;font:15px/1.5 system-ui,"Microsoft YaHei",sans-serif}
main{width:min(95vw,1560px);margin:2vh auto}
header,nav,footer,section{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
h1{font-size:clamp(20px,2vw,30px);font-weight:590;margin:0 auto 0 0}
nav,section{margin:14px 0}a{color:#95dbcd;text-underline-offset:4px}
button,select{border-radius:6px;border:1px solid #415059;background:#212c32;color:inherit;font:inherit;padding:6px 12px;cursor:pointer}
button:hover,select:hover{border-color:#99dace}#play{background:#9adccb;color:#0a1a16;min-width:6em}
figure{position:relative;overflow:hidden;margin:0;aspect-ratio:16/9;--edge:50%;--pos:50% 50%;--size:1;background:#20262c;cursor:ew-resize;touch-action:pan-y;user-select:none}
video,figure div{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
video{transform-origin:var(--pos);transform:scale(var(--size))}
#mask{clip-path:inset(0 calc(100% - var(--edge)) 0 0)}
figure i{position:absolute;left:var(--edge);inset-block:0;width:2px;background:white;box-shadow:0 0 5px #000}
figure b{position:absolute;top:10px;left:12px;padding:4px 10px;background:#0e151cda;border-radius:5px;font-weight:500}
figure b:last-child{left:auto;right:12px}
input{min-width:110px;accent-color:#97ddcc}#time{flex:1}
small,p{font-size:13px;color:#b2c0c8}p{margin:10px 0}
#info{color:#a2ded2;margin-left:auto}output{font-variant-numeric:tabular-nums}
@media(max-width:700px){#time{order:1;flex-basis:100%}nav{gap:5px}select,button{padding:5px 8px}#info{margin-left:0}}
</style></head>
<body><main>
<header><h1>荣京东街站 A1 口 · __TITLE__</h1><small>__MODE__　1920 × 1080　24 帧/秒</small><a href="index.html">静态对比 ↗</a></header>
<nav><select id="left" aria-label="左侧版本"></select>
<button id="swap">交换</button><select id="right" aria-label="右侧版本"></select>
<select id="focus" aria-label="观察位置"></select>
<input type="range" id="edge" min="0" max="100" value="50" aria-label="分界线"><small id="info"></small></nav>
<figure id="view"><video muted playsinline preload="auto" id="b"></video>
<div id="mask"><video muted playsinline preload="auto" id="a"></video></div><i></i><b id="one"></b><b id="two"></b></figure>
<section><button id="play">播放</button><button id="prev" aria-label="上帧">−1 帧</button><button id="next" aria-label="下帧">+1 帧</button>
<input type="range" min="0" id="time" value="0" aria-label="当前帧">
<output id="stamp"></output><select id="rate" aria-label="播放速度"><option value="1">正常速度</option><option value=".5">半速</option><option value=".25">四分之一速</option></select></section>
<footer><button id="taxi"></button><button id="bus"></button><button id="screen"></button><button id="counter" hidden></button>
<a id="srcA">左片原件 ↗</a><a id="srcB">右片原件 ↗</a></footer>
<p>拖动分界线或时间轴查看变化。空格播放或暂停，左右方向键逐帧检查。录像按固定步长录制，播放速度与游戏帧率分开。<span id="aa">AA 表示 UE 抗锯齿质量档位。</span></p>
</main><script>
const clips=__CLIPS__, $=id=>document.getElementById(id), A=$("a"), B=$("b"), pair=[A,B], left=$("left"),right=$("right");
const cfg=__CONFIG__, last=cfg.count-1;
$("time").max=last;$("aa").hidden=cfg.count!==360;
cfg.names.forEach((name,i)=>$("focus").add(new Option(name,i)));
for(const sel of [left,right])clips.forEach((c,i)=>sel.add(new Option(c.label,i)));
left.selectedIndex=clips.length-2;right.selectedIndex=clips.length-1;
let frame=0, playing=false, serial=0;
function display(f){
 frame=Math.max(0,Math.min(last,f));$("time").value=frame;
 $("stamp").textContent=(frame/24).toFixed(2)+" s　"+(frame+1)+" / "+cfg.count;
}
function stop(){
 playing=false;serial++;pair.forEach(v=>v.pause());$("play").textContent="播放";
}
function seek(f){
 stop();display(f);
 for(const v of pair)if(v.readyState>=1)v.currentTime=(frame+.25)/24;
}
function loadPair(){
 stop(); const i=left.selectedIndex,j=right.selectedIndex;
 [[A,i,"one","srcA"],[B,j,"two","srcB"]].forEach(([v,k,tag,src])=>{
    $(tag).textContent=clips[k].label;
    v.onloadedmetadata=()=>{v.currentTime=(frame+.25)/24};
    v.src=$(src).href=clips[k].file;
 });
 $("info").textContent=i===j?"同一段录像":clips[i].map===clips[j].map?"同一地图 · 对照渲染档位":"同一路线 · 不同版本";
}
function tick(token){
 if(!playing||token!==serial)return;
 const t=B.currentTime;
 display(Math.floor(24*t));
 if(B.ended||A.ended||t>=cfg.count/24-.001){seek(last);return}
 if(!A.seeking&&!B.seeking&&Math.abs(A.currentTime-t)>.05)A.currentTime=t;
 requestAnimationFrame(()=>tick(token));
}
async function toggle(){
 if(playing){seek(Math.floor(B.currentTime*24));return}
 if(frame===last)seek(0);
 const token=++serial;playing=true;$("play").textContent="暂停";
 try{await Promise.all(pair.map(v=>v.play()));tick(token)}
 catch(e){if(token===serial){stop();$("info").textContent="请检查本地录像是否可播放"}}
}
function zoom(i){
 const [size,point]=cfg.points[i];
 $("focus").selectedIndex=i;$("view").style.setProperty("--size",size);$("view").style.setProperty("--pos",point);
}
function split(value){
 $("edge").value=Math.min(100,Math.max(0,value));
 $("view").style.setProperty("--edge",$("edge").value+"%");
}
function drag(e){const box=$("view").getBoundingClientRect();split((e.clientX-box.left)/box.width*100)}
$("view").onpointerdown=e=>{$("view").setPointerCapture(e.pointerId);drag(e)};
$("view").onpointermove=e=>{if($("view").hasPointerCapture(e.pointerId))drag(e)};
$("edge").oninput=e=>split(e.target.value);$("time").oninput=e=>seek(+e.target.value);
$("focus").onchange=e=>zoom(e.target.selectedIndex);
$("play").onclick=toggle;$("prev").onclick=()=>seek(frame-1);$("next").onclick=()=>seek(frame+1);
$("rate").onchange=e=>pair.forEach(v=>v.playbackRate=+e.target.value);
left.onchange=right.onchange=loadPair;
$("swap").onclick=()=>{[left.selectedIndex,right.selectedIndex]=[right.selectedIndex,left.selectedIndex];loadPair()};
cfg.marks.forEach(([name,f,z],i)=>{
 const b=$(["taxi","bus","screen","counter"][i]);
 b.hidden=false;b.textContent=name;b.onclick=()=>{seek(f);zoom(z)};
});
document.onkeydown=e=>{
 if(["INPUT","SELECT"].includes(e.target.tagName))return;
 if(e.code==="Space"){e.preventDefault();toggle()}
 if(e.key==="ArrowRight")seek(frame+1);if(e.key==="ArrowLeft")seek(frame-1);
};
display(0);loadPair();
</script></body></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--entrance", action="store_true", help="Match the 21 second walk into A1")
    group.add_argument("--traffic", action="store_true", help="Match the 21 second traffic pass")
    group.add_argument("--route", choices=sorted(PASSES.keys() - {"entrance", "traffic"}))
    args = parser.parse_args()
    write(args.batch, args.entrance, args.traffic, args.route)
