"""Local page build. No telemetry, HTTP requests or embedding of source imagery."""
from sources import *
from traffic import SECONDS
from run import BASE
from PIL import Image
NAMES=dict(zip(VIEWS,'辉煌国际 南苑路和义南站 实创大厦 上地五街六街 清河站 太阳宫凯德'.split()))
EVENTS=dict(zip(VIEWS,['横道让行、对向排队与园区出口右转','中央公交站双向停靠与三车道通行','弧形立面前的直行车流与站边等候','单向通行、路侧泊位与骑手','站前接送、出租停靠与公交减速','商场路侧停车与路口排队']))
def path(f):
 assert f.is_file(),f
 return os.path.relpath(f,D).replace('\\','/')
def summary(d,total):
 z=d['classes']
 def n(*a):return sum(z.get(k,0) for k in a)
 groups=[n('car','taxi','van'),n('park_car'),n('bus','park_bus'),n('cyclist','park_bicycle'),n('courier','park_scooter'),n('person'),n('wait_person')]
 assert sum(groups)==d['visible'],z
 return dict(n=d['visible'],types=[n(k) for k in ('taxi','van','courier')],groups=groups,pct=round(100*d['maskPixels']/total,2))
def collect():
 db={}
 field=R(BASE/'field.json');light=R(D/'lighting.json')
 vis=R(D/'visibility.json');reg=R(D/'regression.json')
 stats=R(D/'statistics.json');samples=R(D/'samples.json')['samples']
 for c in VIEWS:
  old=vis[c]
  cam=R(D/'film'/c/'camera.json')
  motion=stats[c]['traffic'];perf=stats[c]['perf']
  s=db[c]=dict(name=NAMES[c],secs=SECONDS[c],views=[],event=EVENTS[c],reg=reg[c]['busy-drive'],motion=motion,perf=perf,output=stats[c]['output'],
   hfov=cam['capture']['fov_angle'],front={k:v for k,v in light[c].get('front',{}).items() if k!='key'},samples=samples[c],response=stats[c].get('response'),
   counts=[r['visible'] for r in old['front'].values()])
  for i,(k,ref,cy,ue) in enumerate(views(c)):
   fields=field[c][i];v=old[k];p=D/'ab'/(c+'-'+k+'-base')
   with Image.open(p.with_suffix('.png')) as im:total=im.width*im.height
   meta=R(p.with_suffix('.json'))['v']
   limits=[x.split('–') for x in fields[2:9]]
   s['views'].append(dict(k=k,ref=path(ref),cycles=path(cy),oldUE=path(ue),field=fields,lo=sum(int(x[0]) for x in limits),hi=sum(int(x[-1]) for x in limits),
    old=v['legacy']['visible'],normal=summary(v['normal'],total),busy=summary(v['busy'],total),hfov=meta['hfov'],eye=meta['eye'],dims=meta['frame_wh'],
    pairs={n:z for n,z in light[c][k].items() if n!='key'}))
 return db
def main():
 db=collect()
 (D/'index.html').write_text((BASE/'review.html').read_text('utf8').replace('__DATA__',json.dumps(db,ensure_ascii=False,separators=(',',':'))),'utf8')
 (D/'blind.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>行驶视频</title>
 <style>body{margin:0;background:black;display:grid;place-items:center;height:100dvh}video{width:100%;height:100%;object-fit:contain;min-height:0}</style>
 <video controls playsinline preload="auto" src="drive.mp4"></video></html>''','utf8')
if __name__=='__main__':main()
