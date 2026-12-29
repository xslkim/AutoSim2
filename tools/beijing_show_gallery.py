"""Build an offline comparison page. No network requests or copies of source imagery."""
from beijing_show import *
from collections import Counter
import hashlib

LABELS=['全景','远景','中景','近景']+[f'车载 {i:02}' for i in range(1,11)]
NOTES=[
'从南侧俯瞰丰科路商务区。楼顶设备、地面停车场和街道将近景连到远处的建筑群。',
'沿太阳宫中路向东北看，主路、辅路和凯德商业体分列近处，住宅塔楼在街道尽端。',
'京粮广场蓝色折线、大面积店窗与门前的非机动车带。对照玻璃反射和树影。',
'出租车后侧的低机位。重点看车身反光、顶灯和车轮下的接触阴影。车辆标识为模拟设计。',
'丰科路北行。出租车在左前方，骑手沿右侧慢行带行驶。',
'沿太阳宫中路驶向凯德。近处护栏与车流、深色玻璃幕墙和背景住宅同框。',
'沿田村路向东。中央绿篱、两侧底商和沿街停放的非机动车。',
'沿南苑路北行。蓝色快速公交站台在左侧，前方为过街天桥。',
'上地十街的商业底座、冬季行道树和慢行带。观察机动车与骑手的横向距离。',
'沿阜石路向东。高架投影横过路面，右侧能看到沿街行人和骑行者。',
'外环西路总部基地。园区临街楼群、临停车和红色慢行带。',
'金蝉西路北行。白色厢车、出租车及前方跨街连廊。',
'上地五街。近距离观察两侧建筑退界、路侧车辆和行人。',
'槐房西路新宫站附近。过街斑马线、公交站和路口车辆。']
HTML="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>北京街景 · 双引擎摄影集</title>
<style>
:root{color-scheme:dark;--muted:#a2b1b9;--hl:#acedd2;--line:#303940}
*{box-sizing:border-box}body{margin:0;background:#0d1216;color:#ecf1f4;font:15px/1.65 "Microsoft YaHei UI","Microsoft YaHei",sans-serif}
main{margin:auto;max-width:1610px;padding:20px clamp(15px,3.5vw,68px) 55px}header,.row,.toolbar,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{padding-bottom:14px;border-bottom:1px solid var(--line)}.tag{color:var(--hl);font-size:13px;letter-spacing:2px}button,a{font:inherit;color:inherit;text-decoration:none}
button{border:none;cursor:pointer;padding:7px 13px;background:#232c32;border-radius:5px}button:hover,a:hover{color:var(--hl)}button[aria-pressed=true]{background:var(--hl);color:#10231b}
h1{font-size:clamp(23px,2vw,35px);margin:14px 0 12px;letter-spacing:-.5px}h2{font-size:19px;margin-top:30px}
#tip,small,.info,p{color:var(--muted)}.toolbar{gap:5px}#shot{display:flex;position:relative;isolation:isolate;width:100%;aspect-ratio:16/9;max-height:70vh;background:#121c24;overflow:hidden;border-radius:6px;--p:50%}
#frame{max-width:min(100%,124.44vh);margin:0 auto}#shot img{position:absolute;width:100%;height:100%;object-fit:contain;inset:0;user-select:none;pointer-events:none}
#top{clip-path:inset(0 calc(100% - var(--p)) 0 0)}#shot input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0}
#shot:focus-within{outline:1px solid #acedd2}#line{position:absolute;left:var(--p);top:0;height:100%;background:#fff;width:2px;box-shadow:0 0 4px #12171c}
#line:after{content:"‹  ›";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);white-space:pre;background:#f4f9f7;color:#142321;font:bold 21px/36px Arial;width:36px;text-align:center;border-radius:50%}
.badge{position:absolute;top:12px;left:12px;padding:4px 9px;border-radius:4px;background:#071116c9;font-size:13px}#rt{left:auto;right:12px}
#shot[data-mode=ue] #top,#shot[data-mode=ue] #lt,#shot[data-mode=cy] #rt,#shot:not([data-mode=mix]) #line,#shot:not([data-mode=mix]) input{display:none}
#shot[data-mode=cy] #top{clip-path:none}.info{margin:10px 0 0}.info a,footer a,header a{color:var(--hl)}.info div{display:flex;gap:16px}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(167px,1fr));gap:12px}#grid button{text-align:left;overflow:hidden;border:1px solid var(--line);background:#141c21;padding:0 0 9px}
#grid button[aria-pressed=true]{border-color:var(--hl);color:var(--hl)}#grid img{width:100%;aspect-ratio:16/9;display:block;margin-bottom:5px}#grid span,#grid small{display:block;padding:1px 10px}
#grid small{font-size:12px}video{width:100%;max-width:820px;border-radius:5px;display:block}footer{border-top:1px solid var(--line);margin-top:28px;padding-top:15px;color:var(--muted);font-size:13px}
@media(max-width:650px){#grid{grid-template-columns:repeat(2,1fr)}main{padding:13px}#shot{margin-top:12px}button{font-size:14px;padding:6px 9px}.info{font-size:13px}.badge{font-size:11px}}
</style>
<main><header><strong>北京街景　<span class="tag">BJ13</span></strong><small>海淀　朝阳　丰台　 /　14 组同机位　 /　3200 × 1800</small><nav><a href="#gallery">选机位</a><a href="#movement">交通样片</a></nav></header>
<section id="viewer"><div class="row"><h1 id="title"></h1><div class="toolbar" id="modes"><button data-mode="cy">离线</button><button data-mode="mix">滑动对比</button><button data-mode="ue">UE 5.9</button><button id="prev" aria-label="上一张">←</button><button id="next" aria-label="下一张">→</button></div></div>
<div id="frame"><div id="shot" data-mode="mix"><img id="under" alt="UE 5.9 实景模型渲染"><img id="top" alt="Blender Cycles 离线渲染"><div id="line"></div><span class="badge" id="lt">Cycles</span><span class="badge" id="rt">UE 5.9</span><input type="range" min="0" max="100" value="50" aria-label="左右拖动比较渲染"></div></div>
<div class="row info"><span id="tip"></span><div><a id="a" target="_blank">离线原图 ↗</a><a id="b" target="_blank">UE 原图 ↗</a></div></div>
<div class="row"><small id="spec"></small><small>拖动中线比较光影　·　左右方向键换景</small></div></section>
<h2 id="gallery">全部机位</h2><div id="grid"></div>
<h2 id="movement">丰科路 · 交通运动样片</h2>
<video controls loop muted preload="metadata" playsinline src="traffic.mp4" poster="Cycles/D01.png"></video>
<p>固定车载机位，1.5 秒，24 帧／秒。10 个街段合计新增 128 个交通参与者。样片展示其中丰科路的 16 个，原场景交通保持静态。轨迹只覆盖短时片段。</p>
<footer><span>基于本地街区模型。地块以外的楼群、层高和绿化包含估算。全景为丰科路高空广角，覆盖范围限于该街区及周边。</span><span>© OpenStreetMap contributors · ODbL　<a href="https://www.openstreetmap.org/copyright">数据说明</a></span></footer></main>
<script>
const shots=__JSON__, el=s=>document.getElementById(s);
const view=el('shot'),buttons=[...document.querySelectorAll('#modes [data-mode]')];
let ix=0
function mode(m){view.dataset.mode=m;buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===m))}
buttons.forEach(b=>b.onclick=()=>mode(b.dataset.mode))
view.querySelector('input').oninput=e=>view.style.setProperty('--p',e.target.value+'%')
function select(i,scroll=false){
 ix=(i+shots.length)%shots.length; const s=shots[ix]
 el('title').textContent=s.label+'　'+s.title;el('tip').textContent=s.note
 el('spec').textContent=s.id+'　 /　机位高度 '+s.eye[2]+' m　 /　水平视角 '+s.hfov+'°　 /　太阳高度 '+s.alt+'°'
 el('top').src=el('a').href='Cycles/'+s.id+'.png';el('under').src=el('b').href='UE/'+s.id+'.png'
 Array.from(el('grid').children).forEach((b,k)=>b.setAttribute('aria-pressed',k===ix))
 if(scroll)el('viewer').scrollIntoView({behavior:'smooth'})
}
shots.forEach((s,i)=>{const btn=document.createElement('button')
 btn.innerHTML='<img loading="lazy" src="Cycles/'+s.id+'.png" alt=""><small>'+s.label+'</small><span>'+s.title+'</span>'
 btn.onclick=()=>select(i,true);el('grid').append(btn)})
el('prev').onclick=()=>select(ix-1);el('next').onclick=()=>select(ix+1)
document.addEventListener('keydown',e=>{if(['INPUT','VIDEO'].includes(e.target.tagName))return;if(e.key==='ArrowLeft')select(ix-1);if(e.key==='ArrowRight')select(ix+1)})
mode('mix');select(0)
</script></html>"""

def gallery():
    data=[dict(v,label=l,note=n) for v,l,n in zip(shots(),LABELS,NOTES,strict=True)]
    (OUT/'index.html').write_text(HTML.replace('__JSON__',json.dumps(data,ensure_ascii=False)),'utf8')

def check():
    from PIL import Image, ImageStat
    result=[]
    for v in shots():
        for folder in ['Cycles','UE']:
            p=OUT/folder/(v['id']+'.png')
            meta=read(p.with_suffix('.json'))
            assert v==meta['camera'],(folder,p.stem)
            if folder=='UE':assert {'actors','surround','ego','core'}<=set(meta['parts'])
            with Image.open(p) as im:
                assert im.size==(3200,1800)
                im.load()
                stats=ImageStat.Stat(im.convert('L'))
                mean,dev=stats.mean[0],stats.stddev[0]
                assert 30<mean<240 and dev>16
            result.append(dict(frame=p.relative_to(OUT).as_posix(),renderer=meta['version'],sha256=hashlib.sha256(p.read_bytes()).hexdigest(),luma=round(mean,2),contrast=round(dev,2)))
    assert len(set(x['sha256'] for x in result))==28
    assert (OUT/'traffic.mp4').stat().st_size>10000
    save(OUT/'checks.json',result)
    print(len(result),'unique renders, camera pairs match',flush=True)
if __name__=='__main__':
    gallery()
    if '--check' in sys.argv:check()
