"""Compare the station and footbridge simultaneously at one fixed road eye."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

BASE = Path(__file__).resolve().parents[2] / "outputs" / "a1"
BATCHES = ("r65", "r66")
PAIRS = {
    "停止线": ("CrossGate", "CrossWest"),
    "中央分隔带": ("SharedPier", "SharedWest"),
    "站前路口": ("StreetFront", "UnderRail"),
    "车流与护栏": ("TwoCrossings", "BridgeLane"),
}


def verify(root):
    reference = None
    for version in BATCHES:
        folder = root / version / "final"
        data = json.loads((folder / "camera.json").read_bytes())
        cameras = {v: data["cameras"][v] for pair in PAIRS.values() for v in pair}
        observed = cameras, data["lighting"], data["supersample"]
        if reference is not None and reference != observed:
            raise ValueError("Different viewing or light settings")
        reference = observed
        for pair in list(PAIRS.values())[:2]:
            a, b = (cameras[key] for key in pair)
            if any(a[k] != b[k] for k in ("position_en_m", "height_above_surface_m")):
                raise ValueError("Paired images must share the same eye")
        for key in cameras:
            frame = folder / (key+".png")
            if sha256(frame.read_bytes()).hexdigest() != data["images"][key]:
                raise ValueError(frame)
            with Image.open(frame) as im:
                if im.size != (1920, 1080):
                    raise ValueError(im.size)
    return len(cameras) * len(BATCHES)


def write(root=BASE):
    count = verify(root)
    html = HTML.replace("__PAIRS__", json.dumps(PAIRS, ensure_ascii=False))
    path = root / BATCHES[-1] / "junction.html"
    path.write_text(html, encoding="utf8")
    print(count, "verified frames", path)


HTML = r"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>荣京东街 · 路口对照</title>
<style>
*{box-sizing:border-box}body{max-width:1900px;margin:auto;padding:clamp(15px,2.7vw,46px);font:15px/1.65 system-ui,"Microsoft YaHei",sans-serif;color:#eaf1f6;background:#10151a}
h1{font-size:clamp(20px,2.1vw,35px);font-weight:650;margin:0;letter-spacing:.025em}
b,button,label,a{font-size:14px}p{margin:.45em 0 1em;color:#abb9c3}nav,header,footer{display:flex;gap:10px;align-items:center;flex-wrap:wrap}header{justify-content:space-between}
button,a{padding:8px 16px;border:1px solid #3c4c58;border-radius:5px;background:#1b252d;color:inherit;cursor:pointer;text-decoration:none}
button.active{border-color:#91d6c7;background:#214840;color:#cdf9f0}
main{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:1em 0}
figure{margin:0;min-width:0}figcaption{display:flex;gap:8px;align-items:center;padding:0 0 6px;color:#c7d4dd}
small{font:12px monospace;color:#9eacb6;margin-left:auto}
section{position:relative;aspect-ratio:16/9;cursor:ew-resize;touch-action:pan-y;overflow:hidden;border-radius:4px;background:#243139}
img{position:absolute;inset:0;width:100%;pointer-events:none}
.after{clip-path:inset(0 0 0 var(--cut))}i{position:absolute;left:var(--cut);top:0;height:100%;width:2px;background:#acf2de;box-shadow:0 0 4px #172122}
input{min-width:140px;flex:1;accent-color:#93dac6}footer{padding:7px 0}footer button{min-width:80px}.sub{color:#9bafbb}
@media(max-width:950px){main{grid-template-columns:1fr}button,a{padding:6px 9px}header{gap:6px}}
</style>
<header><h1>荣京东街站 A1 · 路口对照</h1><nav><a href="index.html">全部机位</a><a href="stopline/A1-stopline.mp4">停止线转向</a><a href="turn/A1-turn.mp4">沿辅道行驶</a></nav></header>
<p>左右拖动任一画面，同时对照两张图。左侧为 R65，右侧为 R66。每组的前后版本使用相同光照与机位。</p>
<nav id="tabs"></nav><main></main>
<footer><button id="old">只看 R65</button><input aria-label="两图分界位置" type="range" min="0" max="100" value="50"><button id="fresh">只看 R66</button><button id="mid">居中</button></footer>
<p id="note"></p>
<div class="sub">图像来自 UE 实机。分流岛向路口延长 13.2 米是根据地标关系做的试拟合，实际距离仍需实测。点击图名旁的版本号可打开原始分辨率图片。</div>
<script>
const pairs=__PAIRS__, $=s=>document.querySelector(s),bar=$("input");
const captions=[["朝向站口","朝向大族广场"],["朝向桥墩","朝向天桥"],["站前人行横道","高架下方"],["站房和商场","天桥下的车道"]];
const hints=["两张图来自停止线上方同一位置。核对蓝牌与桥墩能否分开，以及信号灯和电梯塔的左右次序。","两张图来自中央分隔带旁同一位置。留意车流方向与金色护栏。","从两个位置核对蓝牌、路面标识和骑行空间。","从两个位置检查站房、商场与桥墩之间的相对距离。"];
function cut(x){bar.value=Math.max(0,Math.min(100,x));document.body.style.setProperty("--cut",bar.value+"%")}
function show(n){
 const main=$("main");main.replaceChildren();
 document.querySelectorAll("#tabs button").forEach((b,i)=>{b.classList.toggle("active",i===n);b.setAttribute("aria-pressed",i===n)});
 Object.values(pairs)[n].forEach((v,i)=>{
  const fig=document.createElement("figure"),src=k=>"../"+k+"/final/"+v+".png";
  fig.innerHTML='<figcaption><b>'+captions[n][i]+'</b><a target="_blank" href="'+src("r65")+'">R65</a><a target="_blank" href="'+src("r66")+'">R66</a><small>'+v+'</small></figcaption><section><img alt="R65" src="'+src("r65")+'"><img class="after" alt="R66" src="'+src("r66")+'"><i></i></section>';
  main.append(fig);
  const view=fig.querySelector("section"),move=e=>{const r=view.getBoundingClientRect();cut((e.clientX-r.left)*100/r.width)};
  view.onpointerdown=e=>{view.setPointerCapture(e.pointerId);move(e)};
  view.onpointermove=e=>{if(view.hasPointerCapture(e.pointerId))move(e)};
 });
 $("#note").textContent=hints[n];
}
Object.keys(pairs).forEach((v,i)=>{const b=document.createElement("button");b.textContent=v;b.onclick=()=>show(i);$("#tabs").append(b)});
bar.oninput=()=>cut(bar.value);$("#old").onclick=()=>cut(100);$("#fresh").onclick=()=>cut(0);$("#mid").onclick=()=>cut(50);
show(0);cut(50)
</script></html>"""


if __name__ == "__main__":
    write()
