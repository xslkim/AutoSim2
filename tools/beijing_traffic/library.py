"""Build the local browser index and conservative lookup table from Blender measurements."""
from pathlib import Path
import json,math,ast,hashlib,collections
D=Path(__file__).resolve().parent
ROOT=D.parents[4]
read=lambda p:json.loads(p.read_bytes())
def dump(p,s):
 p.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8')
cfg={n.targets[0].id:ast.literal_eval(n.value)for n in ast.parse((ROOT/'tools/beijing_show_actors.py').read_text('utf8')).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('ENVELOPE','SPEED')}
labels={
'jing-taxi':('京城出租','乘用车','taxi','蓝黄车身、双侧中文字与独立顶灯。按北京街头配色制作的虚构车辆，已加坐姿司机和虚构号牌。'),
'family-sedan':('家用轿车','乘用车','car','车门、引擎盖、后备厢和前轮转向节点分离。可用作普通社会车辆。'),
'suv':('城市 SUV','乘用车','suv','用于校验较高车身的视线遮挡。中远景优先使用较低精度。'),
'hatchback':('紧凑两厢车','乘用车','car','短轴车身，适用于支路与停车位。'),
'estate-car':('旅行轿车','乘用车','car','车顶与车尾轮廓较长，建议控制出现比例。'),
'family-minivan':('家庭 MPV','乘用车','suv','长度超过现有 SUV 的安全外廓，需另验通行空间。'),
'city-bus':('低地板公交','公共交通','bus','通用底模。保留右侧上下客空间，须按实景重做线路牌、涂装和车门。现有四组轨迹中无公交。'),
'delivery-van':('厢式货车','公共交通','car','尺寸超出轿车安全外廓，后续需要独立货车类别和路径。'),
'courier':('配送骑手','两轮车','scooter','头盔骑手与白色踏板车组合。按握把、坐垫和脚踏板重新摆姿，保留原车轮组。骑行服、尾箱和风挡仍需本地化。'),
'commuter':('骑行组合','两轮车','bike','下调车座并用双关节逆运动学匹配手脚。踏板一圈对应车轮两圈。人物着运动装，较适合中景。'),
'city-bicycle':('带篮通勤车','两轮车','bike','前后轮、脚踏和曲柄分离。空车可停放，骑行需匹配握把和踏频。'),
'delivery-scooter':('配送踏板车','两轮车','scooter','有独立尾箱和车轮。通用踏板车与北京外卖电动车在车架和轮径上有差别。'),
'motor-scooter':('轻型踏板车','两轮车','scooter','汽油踏板车型，适合做两轮车转动和停放测试。'),
'casual-walker':('卫衣行人','行人','walk','步态与根节点分开控制。适合校验沿街步行和路口等待。'),
'dog-walker':('戴帽行人','行人','walk','带帽外套，单人模型。可用作人行道中远景。'),
'hiker':('背包行人','行人','walk','带日用背包，适合园区和公交站周边。'),
'road-worker':('道路工人','行人','walk','反光工作服。仅在有养护场景时选用。'),
'cyclist':('戴盔行人','行人','walk','原资产名为 Cyclist，动作只有步行、环顾、挥手和站立，未与车辆绑定。'),
'yellow-taxi':('黄车对照样本','乘用车','taxi','车长超限，棋盘纹和全黄外观不适合北京街景。仅保留作对照。')}
def build():
 src=read(D/'catalogue.json')
 checked=read(D/'verified-models.json')
 assert set(labels)==set(checked)
 records=[]
 for id,(label,cat,kind,note) in labels.items():
  levels=checked[id]
  assert len(levels)==3
  for t in levels:assert hashlib.sha256((D/t['file']).read_bytes()).hexdigest()==t['sha256']
  v=levels[0];is_person=kind=='walk'
  def dims(v):
   w,l,h=v['clips']['walk']['size'] if is_person else [b-a for a,b in zip(v['low'],v['high'])]
   return [l,w,h]
  fit=all(all(x<=y for x,y in zip(dims(t),cfg['ENVELOPE'][kind])) for t in levels)
  status='轨迹候选'if fit else '仅供参考'
  if kind in ('bike','scooter'):status='待配骑手'
  if id in ('commuter','courier'):status='骑乘样件'
  if kind=='bus':status='待本地化'
  item=src[{'jing-taxi':'family-sedan','commuter':'city-bicycle','courier':'delivery-scooter'}.get(id,id)]
  records.append(dict(id=id,name=label,cat=cat,kind=kind,info=note,status=status,fit=fit,dim=[round(x,3)for x in dims(v)],url=item['url'],source=item['slug'],speed=cfg['SPEED'][kind],lods=levels))
 dump(D/'library.json',records)
 (D/'library.js').write_text('window.library='+json.dumps(records,ensure_ascii=False)+';','utf8')
 print(len(records),collections.Counter(r['status']for r in records))
if __name__=='__main__':build()
