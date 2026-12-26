"""Build an offline set of verified relighting comparisons for the A1 map."""
from pathlib import Path
from hashlib import sha256
import json
import sys

OUT=Path(__file__).resolve().parents[2]/"outputs/a1"
PRESETS=(("final","原日照"),("winter","冬日逆光"),("crosslight","西侧斜光"))
SHOTS={"Workday":"站房转角","A1":"A1 入口","TwinCrown":"路口与高架",
       "Arcade":"大族广场","StreetFront":"宏达中路","StationLink":"站前停车区",
       "Avenue":"荣京东街","Crossing":"对面人行道","HongdaName":"街名牌"}


def verify(root):
    cams={}
    ids=set()
    modes=[]
    for folder,label in PRESETS:
        meta=json.loads((root/folder/"camera.json").read_text("utf-8"))
        manifest=json.loads((root/folder/"manifest.json").read_text("utf-8"))
        ids.add(meta["map_sha256"])
        for name in SHOTS:
            cam=meta["cameras"][name]
            assert cams.setdefault(name,cam)==cam, name
            data=(root/folder/(name+".png")).read_bytes()
            assert sha256(data).hexdigest()==manifest["images"][name]["sha256"],name
        light=meta["lighting"]
        modes.append([folder,label,light["sun_azimuth_deg"],light["sun_elevation_deg"]])
    assert len(ids)==1
    return modes


HTML="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>荣京东街 · 日照对照</title><style>
*{box-sizing:border-box}body{background:#121618;color:#e5e8ea;margin:auto;padding:18px 3vw 40px;max-width:1650px;font:15px/1.55 system-ui,'Microsoft YaHei',sans-serif}
header,nav,.opts{display:flex;gap:8px;flex-wrap:wrap;align-items:center}header{justify-content:space-between}
aside,small{color:#a5b5ba}h1{font-size:clamp(20px,3vw,28px);margin:0}nav{margin:15px 0 12px}
button{background:#242c30;border:1px solid #333e43;color:#e1e8eb;padding:7px 13px;border-radius:6px;cursor:pointer;font:inherit}
button:hover{border-color:#cbdccc}button[aria-pressed=true]{background:#e2b56f;color:#171310;border-color:transparent}
main{position:relative;aspect-ratio:16/9;background:#1b2224;overflow:hidden;touch-action:pan-y;cursor:ew-resize}
img{display:block;position:absolute;width:100%;inset:0}#b{clip-path:inset(0 0 0 var(--cut))}#edge{position:absolute;left:var(--cut);background:white;width:2px;height:100%;box-shadow:0 0 3px #0006}
.mark{position:absolute;bottom:12px;background:#0b1015de;border-radius:4px;padding:4px 10px}#left{left:10px}#right{right:10px}
input{width:100%;accent-color:#e2b56f;margin:10px 0}.opts{justify-content:center}a{color:#e2b56f;text-decoration:none}
aside{margin:14px auto}#stats{color:#c1ccd1;margin:0 auto 8px;text-align:center}
</style><header><h1>荣京东街 · 同机位日照对照</h1><a href="index.html">返回街区对照 ↗</a></header>
<small>__VERSION__ · UE 实机静帧　/　九个机位　/　同一关卡与车辆位置</small>
<nav id="angles"></nav><main id="stage" style="--cut:50%"><img id="a" alt="初始日照"><img id="b" alt="另一组日照"><div id="edge"></div>
<span class="mark" id="left"></span><span class="mark" id="right"></span></main>
<input id="range" aria-label="拖动分界线" type="range" value="50" min="0" max="100" step=".1">
<div id="stats"></div><div class="opts" id="modes"></div>
<aside>左右拖动画面查看同一位置的光照、阴影和玻璃反射。切换机位时分界线保持不变。方向、光强、天空光、雾与曝光一起变化。时间与太阳角度采用美术设定。</aside>
<script>
const data=__DATA__,find=id=>document.getElementById(id),entries=Object.entries(data.shots),lights=data.modes;
let key=entries[0][0],pair=[0,2];
function refresh(){
 const [l,r]=pair.map(i=>lights[i]);
 find("a").src=l[0]+"/"+key+".png";find("b").src=r[0]+"/"+key+".png";
 for(const [id,s] of [["left",l],["right",r]])find(id).textContent=s[1]+" · "+s[2]+"°";
 find("stats").textContent="太阳高度角　"+l[3]+"°　/　"+r[3]+"°";
 for(const x of find('angles').children)x.setAttribute("aria-pressed",x.value===key);
 for(const x of find('modes').children)x.setAttribute("aria-pressed",x.value===pair.join(','));
}
function add(to,k,text,action){let btn=document.createElement('button');btn.value=k;btn.textContent=text;btn.onclick=()=>{action();refresh()};find(to).append(btn)}
for(const [k,v] of entries)add("angles",k,v,()=>key=k);
for(const [i,j] of [[0,2],[0,1],[1,2]])add("modes",i+","+j,lights[i][1]+" / "+lights[j][1],()=>pair=[i,j]);
const range=find("range"),stage=find("stage");
range.oninput=()=>stage.style.setProperty("--cut",range.value+"%");
function drag(e){const rect=stage.getBoundingClientRect();range.value=100*(e.clientX-rect.left)/rect.width;range.oninput()}
stage.ondragstart=()=>false;stage.onpointerdown=e=>{stage.setPointerCapture(e.pointerId);drag(e)};
stage.onpointermove=e=>{if(stage.hasPointerCapture(e.pointerId))drag(e)};
refresh()</script></html>"""


if __name__=="__main__":
    name=sys.argv[1] if len(sys.argv)>1 else "r22"
    assert name.startswith("r") and name[1:].isdigit()
    root=OUT/name
    settings=verify(root)
    path=root/"lighting.html"
    path.write_text(HTML.replace("__DATA__",json.dumps(dict(shots=SHOTS,modes=settings),ensure_ascii=False))
                    .replace("__VERSION__",name.upper()),encoding="utf-8")
    print(path,len(SHOTS)*len(settings))
