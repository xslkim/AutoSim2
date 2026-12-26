"""Compare unmodified daylight replays of one saved level at locked viewpoints."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]/"outputs"/"a1"
VIEWS = {
    "StationCorner":"站房与塔楼", "TwoCrossings":"高架与过街天桥",
    "StationCut":"格栅与站名", "StepsFace":"广场行人", "Counterflow":"来车与绿篱",
    "CarriageGlass":"列车侧窗", "UnderRail":"桥底阴影", "ServiceWindow":"乘客服务窗口",
}
PROFILES = {"final":"原日景", "clear":"晴天侧光", "winter":"冬日低角度光"}


def verify(folder):
    if not re.fullmatch("r[0-9]+", folder.name):
        raise ValueError(folder.name)
    base = None
    records = {}
    for name,label in PROFILES.items():
        path = folder/name
        data = json.loads((path/"camera.json").read_bytes())
        if data["lighting"].get("study","final") != name:
            raise ValueError(f"Incorrect lighting profile in {name}")
        ids = {key:data["cameras"][key] for key in VIEWS}
        scene = (data["map_sha256"],data["scene_sha256"],data["supersample"],ids)
        if base is None:
            base = scene
        if scene != base:
            raise ValueError("Different camera, supersampling, map or scene in "+name)
        record = records[name] = dict(label=label,lighting=data["lighting"],frames={})
        for view in VIEWS:
            frame = path/(view+".png")
            if sha256(frame.read_bytes()).hexdigest() != data["images"][view]:
                raise ValueError(f"Image checksum failed on {frame}")
            with Image.open(frame) as im:
                if im.size != (1920,1080):
                    raise ValueError(frame)
                pix = np.asarray(im.convert("RGB"))
            lum = pix[...,0]*.213+pix[...,1]*.715+pix[...,2]*.072
            record["frames"][view] = dict(
                median=round(float(np.median(lum)),1),
                white_pct=round(100*float((lum>=249.).mean()),3),
                dark_pct=round(100*float((lum<=8.).mean()),3))
    return dict(views=VIEWS,profiles=records,map_sha256=base[0],scene_sha256=base[1])


def write(batch):
    if not re.fullmatch("r[0-9]+", batch):
        raise ValueError(batch)
    folder = ROOT/batch
    summary = verify(folder)
    data = json.dumps(summary,ensure_ascii=False)
    (folder/"daylight.json").write_text(data,"utf8")
    (folder/"daylight.html").write_text(HTML.replace("__DATA__",data),"utf8")
    print(folder/"daylight.html", len(VIEWS)*len(PROFILES), "verified views")


HTML = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>荣京东街 · 日光对照</title>
<style>
*{box-sizing:border-box}body{background:#11181c;color:#f6f4ea;margin:0;font:15px/1.55 system-ui,"Microsoft YaHei",sans-serif}
main{width:min(96%,1640px);margin:auto;padding-bottom:32px}h1{font-size:23px;margin-right:auto}
header,nav,footer{display:flex;align-items:center;gap:9px;flex-wrap:wrap}a{color:#90dbcb}
button,select{font:inherit;color:inherit;background:#25353d;border:1px solid #40535d;border-radius:6px;padding:7px 12px}
button[aria-pressed=true]{background:#a9dfd2;color:#122226}
button,select{cursor:pointer}figure{aspect-ratio:16/9;position:relative;overflow:hidden;margin:14px 0 8px}
figure img{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#split{position:absolute;inset-block:0;width:2px;background:white;box-shadow:0 0 6px #0009}
figure label{position:absolute;top:14px;background:#0e141dcc;padding:6px 11px;border-radius:5px}
#before{left:12px}#after{right:12px}input{flex:1;accent-color:#8be1c8}
p,small{color:#acc1c8}.thumbs{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.thumbs img{width:100%;display:block;margin-bottom:5px}.thumbs div{min-width:0}
@media(max-width:720px){.thumbs{grid-template-columns:1fr}h1{font-size:18px}}
</style></head><body><main>
<header><h1>荣京东街站 A1 口 · 日光对照</h1><a href="index.html">街区全景 ↗</a></header>
<nav id="views" aria-label="拍摄角度"></nav>
<figure><img id="right" alt="右侧日景"><img id="left" alt="左侧日景"><div id="split"></div>
<label id="before"></label><label id="after"></label></figure>
<footer><select id="a" aria-label="左侧光照"></select><input id="slide" type="range" min="0" max="100" value="50" aria-label="对比位置">
<select id="b" aria-label="右侧光照"></select><button id="swap">左右互换</button></footer>
<p>拖动滑杆比较。同一张 UE 地图、相同机位和超采样设置。点缩略图查看 1080p 原帧。</p>
<div class="thumbs" id="all"></div>
<p>近白和近黑指画面中亮度达到 249 或低至 8 的像素占比。天空、文字和深色衣物也计入，比例只用于辅助检查。</p>
</main><script>
const data=__DATA__, $=k=>document.getElementById(k), opts=Object.entries(data.profiles);
let id="StationCorner";
for(const [key,p] of opts){for (const side of ["a","b"]) $(side).add(new Option(p.label,key))}
$("b").value="clear";
for(const [k,n] of Object.entries(data.views)){
 const btn=document.createElement("button");btn.innerText=n;btn.id=k;
 btn.onclick=()=>{id=k;paint()};$("views").appendChild(btn)
}
function slide(){
 const v=$("slide").value;
 $("left").style.clipPath="inset(0 "+(100-v)+"% 0 0)";$("split").style.left=v+"%";
}
function paint(){
 const a=$("a").value,b=$("b").value;
 for(const k of Object.keys(data.views))$(k).setAttribute("aria-pressed",String(k===id));
 $("left").src=a+"/"+id+".png";$("right").src=b+"/"+id+".png";
 $("before").textContent=data.profiles[a].label;$("after").textContent=data.profiles[b].label;
 $("all").replaceChildren();
 for(const [key,p] of opts){
  const url=key+"/"+id+".png",m=p.frames[id],q=p.lighting;
  const box=document.createElement("div"),link=document.createElement("a"),im=new Image();
  im.src=url;im.alt=p.label;link.href=url;link.target="_blank";link.rel="noopener";link.append(im);
  const detail=document.createElement("small");
  detail.innerText="太阳高度 "+q.sun_elevation_deg+"°　方位 "+q.sun_azimuth_deg+"°"+
   "\\n亮度中位值 "+m.median+"　近白 "+m.white_pct+"%　近黑 "+m.dark_pct+"%";
  box.append(link,p.label,document.createElement("br"),detail);$("all").append(box)
 }
 slide();
}
$("swap").onclick=()=>{const temp=$("a").value;$("a").value=$("b").value;$("b").value=temp;paint()};
$("a").onchange=$("b").onchange=paint;$("slide").oninput=slide;paint();
</script></body></html>"""


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    write(parser.parse_args().batch)
