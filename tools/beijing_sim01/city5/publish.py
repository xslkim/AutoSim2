from pathlib import Path
from collections import Counter
import json,sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
from city5.world import CAT,World,G,read,MOTORS
from traffic import CODES
names=dict(H03='辉煌国际',F01='南苑路和义南站',H01='实创大厦',H02='上地五街六街',H06='清河站',C09='太阳宫凯德')
notes=dict(H03='主路在斑马线前减速。院内是主要停车区，进出口有转出车辆。',F01='双向各一辆 18 米铰接车。出租车与比亚迪汉在前方，桥面行人和站台候车人分开布置。',H01='三车道与对侧公交停靠区。保留较繁忙车流用于跟车测试。',H02='单向交通。平行泊位与院内停车分开布置，黄网格和出入口留空。',H06='站前接送、出租车临停与对向公交停靠。站区候车者与通行行人分开统计。',C09='辅路间隔停车，主路车流在隔离带另一侧。实景只估计辅路车流，全画面统计还包含主路。')
def stats(c):
 rows=World(c,'survey').items[1:]
 cars=[a for a in rows if a['kind'] in MOTORS]
 return dict(vehicles=len(cars),park=sum(a['role']=='park' for a in cars),fleet=Counter(a['asset'] for a in cars),registration=Counter(a['registration'] for a in cars),people=sum(a['kind']=='person' for a in rows),meshy=sum(a.get('asset') in ('Chen','Lin') for a in rows),twoWheel=sum(a['kind'] in ('cyclist','bicycle','scooter','courier') for a in rows))
survey={c:stats(c) for c in ('H03','F01')}
v=read(G/'visibility.json')
p=read(G/'performance.json')
checks=read(G/'checks.json')
inventory=read(G/'inventory.json')
for c in CODES:
 for k,row in v[c].items():
  for t in ('normal','busy','survey'):
   r=row[t]
   if c=='C09':r['service']=sum(a['role']=='flow' and a['cls'] in MOTORS and abs(a['sd'][1]-6.4)<.2 for a in r['items'])
   r.pop('items');r.pop('projection',None)
data=dict(names=names,notes=notes,inventory=inventory,checks=checks,visibility=v,light=read(G/'lighting.json'),media=read(G/'media.json'),performance=p,survey=survey)
(G/'index.html').write_text((Z/'panel.html').read_text('utf8').replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'))),'utf8')
(G/'inventory-survey.json').write_text(json.dumps(survey,ensure_ascii=False,indent=1),'utf8')
print(survey)
def write_report():
 lines=['# 北京六段 UE 实车流验证','',
 '独立版本 City5，种子 5901，UE 5.9.0-61469031，DirectX 12，RTX 5090。入口从 Entry 临时组装第五轮道路、建筑和本轮交通。新车体保存在 /Game/CityGen/BJ13Sim01/City5S01 与 City5S02，复用本专项 CoachStudy03 与 Fleet4V02、V03 中的车漆、车牌母材质及三种车型。未切换工程默认地图。','',
 '[同机位实景](index.html) · [无提示六段](blind.html) · [采样与原始标注](sensors.html) · [交通明细](checks.json) · [整段性能](performance.json)','',
 '## 行驶原片与场景规模','',
 '两个样板另录了按街景时点布车的连续 15 秒原片。六段连播采用较繁忙档，仅按段直接连接同规格视频码流，不虚构段间道路。前视相机高 1.47 米，前伸 0.7 米，俯角 1.3°，辉煌国际水平视场 96°，其他路段 89°。固定步长 1/30 秒。每段从第 0 帧开始，直接按时钟编码，无跳帧、变速、插帧、后期调色或画面贴字。','',
 '|路段与配置|机动车总数|其中停放|新能源小客车|出租车|公交|两轮含停放|行人含候车|自车均速 km/h|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for mode,cnt in [('survey',survey),('busy',inventory)]:
  for c,r in cnt.items():
   t=r['registration']
   vals=['['+names[c]+(' 街景时点](survey-' if mode=='survey' else ' 较繁忙](')+c+'.mp4)',r['vehicles'],r['park'],t.get('green',0),t.get('cab',0),t.get('bus',0),r['twoWheel'],r['people'],checks[c][mode+'-drive']['egoMean']]
   lines.append('|'+'|'.join(map(str,vals))+'|')
 lines+=['','六段较繁忙档共 '+str(sum(r['vehicles'] for r in inventory.values()))+' 个非自车机动车实例，包括停车、远端来车、公交和转出车辆。全部接入腾讯来源车体。旧模型名保留在 model 供初始化，asset 字段为实际渲染车型。两轮车继续复用原有专项资产。起始分布由现场可见区间、车道和停车位决定。颜色以白、灰、黑为主，按约 18% 场景配额分配国产新能源小客车并按车位约束取整。照片不能可靠区分动力类型、品牌或小时流量，这些是仿真假设。','',
 '腾讯 TAD Sim 的车型包括大众、红旗 H7 和 HS5、哈弗 H7、五菱、比亚迪汉 EV、荣威 Marvel X、仰望 U8 及中车客车。大众出租车基础网格拆成普通轿车和京 B 双色版本。公交由腾讯 12 米车体裁切并重组前车、后车、折棚和三轴，按中央站台调整门侧。车长含牌框约 18.02 米。两款北京车型均为外观适配，未取得特定运营企业的原厂车身、门控或电气数据。车牌为合成样本。出租车玻璃、灯组、轮眉和远处室内细节仍可见简化。','',
 '两名成年人由 Meshy 文字生成并绑定骨骼，耗用 30 + 30 + 5 + 5 = 70 积分，任务完成后余额 216。未发送百度图片。步行循环在 Blender 采样 24 个姿态加一个站姿，按行程推进。角色会重复，尚无独立人群避让、开门或上下客动画。','',
 '## 同机位数量','',
 '固定宽 1280 像素，保留原登记相机纵横比。实例遮罩可见像素至少 100 才计数。原版是第五轮画面估算，上一版是本专项旧车库，三档使用当前模型。最后三列为街景时点档，斜杠后为人工估计。凯德按辅路统计并保留全画面数据。','',
 '|机位|原版总计|上一版总计|普通|较繁忙|街景时点|行驶机动车 / 实景|停车 / 实景|公交 / 实景|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for c in CODES:
  for k,x in v[c].items():
   if 'field' not in x:continue
   f=x['field'];q=x['survey']
   vals=[c+' '+f[0],x['original'],x['before'],x['normal']['visible'],x['busy']['visible'],q['visible'],str(q.get('service',q['flow']))+' / '+f[2],str(q['parked'])+' / '+f[3],str(q['bus'])+' / '+f[4]]
   lines.append('|'+'|'.join(map(str,vals))+'|')
 lines+=['','凯德两方向全画面行驶机动车为 7 和 3 辆，辅路为 2 和 1 辆。辉煌国际双塔来向在较繁忙档只看到 3 辆停车，街景档利用现有院内位后为 5 辆。南苑路站棚侧视能看到 4 名候车者，略多于实景估计的 1–3 名。北京公交出入站、车辆颜色、型号占比和停车时长均为情景设定。照片拍摄时间不同，单帧计数吻合不能推出全天交通分布。','',
 '## 性能','',
 '以下每项均为 1920×1080，测量含交通更新。渲染与异步 RGB 各测 180 步。中位数和 P95 是每步时长，发布延迟由开始该步至文件可读计算，整段帧率包含末尾排空。显存为设备总用量。录制同时写完整 BMP，部分录制时上一段正在编码，I/O 竞争可能影响耗时。','',
 '|路段|纯渲染 fps|中位 / P95 ms|RGB fps|中位 / P95 ms|RGB 发布延迟 P95 ms|录盘 fps|录盘秒|录盘丢帧|峰值 MiB|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for c in CODES:
  b=p[c]['bench'];r=p[c]['pipe'];m=p[c]['drives']
  vals=[c,b['fps'],str(b['median'])+' / '+str(b['p95']),r['fps'],str(r['median'])+' / '+str(r['p95']),r['latencyP95'],m['fps'],m['seconds'],len(m['skipped']),max(x['peakMiB'] for x in p[c].values())]
  lines.append('|'+'|'.join(map(str,vals))+'|')
 lines+=['','另录的街景时点视频在辉煌国际为 19.00 fps、南苑路为 11.51 fps，两段各保存 450 帧，均无漏帧。短时 RGB 发布吞吐超过 30 fps。多帧在途会带来延迟，不能据此推断控制环能在 33 毫秒内得到反馈。全分辨率逐帧留盘低于实时。视频时间戳检查见 [media.json](media.json)，独立片段还逐帧对照原始 BMP。','',
 '## 画面和光照','',
 '记录路径是实际 UE SceneCapture2D。r.RayTracing、r.Lumen.HardwareRayTracing、r.Shadow.Virtual.Enable 均为 1。全局光照和反射在组件后处理里均明确为 Lumen，阴影用虚拟阴影贴图，r.RayTracing.Shadows 为 0。固定曝光与机位，RGB 平均绝对差按 8 位值计算。辉煌国际关闭 GI 差 19.11、关闭反射差 1.73、重复拍摄差 0.30。南苑路依次为 8.66、1.48、0.29。车身问题主要来自原车体结构简化、贴图分区、牌框位置和透明表面，提升 GI 无法消除这些缺陷。修订前后见网页近景。','',
 '## 交通、传感器和边界','',
 '六段各运行较繁忙驾驶、普通驾驶、较繁忙制动、街景驾驶和街景制动共 30 组。逐帧有向包围盒和采样地表未检出参与者重叠、低障碍相交或驶出已登记路面。六段较繁忙驾驶同种子复跑及 UE 逐帧状态均一致，两段街景时点原片也与主机仿真逐帧一致。自车制动后同车道后车按车距降速，六段制动测试中最小后车间距见 checks.json。行人按路径穿越，车辆按方向让行，出口车辆等待间隙，公交按站点减速、停靠、再起步。没有自由换道、全路网信号控制或完整碰撞物理。辉煌国际第 186 帧路面标线启发式检查有提示，对应自车在横道上沿本车道直行，保留原始记录。','',
 '南苑路北向和南向最大折角分别 1.08°、2.25°，停稳约 3.8 和 4.83 秒，按 5 厘米栅格估计车身侧面与低障碍最小间隙约 0.45 和 0.70 米，未模拟精确靠台登乘。离线 16 米半径转弯只检查后轴约束，最大折角 14.74°，后轴向内偏移 0.53 米。没有在地图上增设弯道。','',
 '较繁忙档 62 个重放采样帧含 RGB、厘米深度 EXR、类别、实例和框。600 个符合条件的机动车投影样本在两像素容差下覆盖对应可见掩码。玻璃按车身整体标记，交通参与者以外场景归入背景。铰接公交另给两节车体与折棚的三维框。真人三秒辨识待测。该验证不证明自动驾驶安全。','',
 '## 来源与复现','',
 '[腾讯源库](https://github.com/Tencent/TAD_Sim/tree/d9437bd130e55e087e8933d31dc53a36d68e3577/simcore/sensors/display/Content/Art/Library/Vehicle) · [项目许可原文](raw/TAD_LICENSE.txt) · [Meshy 绑定](https://docs.meshy.ai/en/api/v2/rigging) · [北京公交车型参考](https://www.chinabuses.com/buses/2017/0308/article_77326.html) · [北京交通统计](https://www.beijing.gov.cn/renwen/bjgk/csjs/jtys/202603/t20260327_4567488.html)。原图保留在本机原路径。未核验外部再分发或商业交付所需的全部单项授权。','',
 '在 E:/AutoSim2 的 PowerShell 中执行。已导入资产无需联网或再次生成。输出目录可另取新名。回到旧版可去掉 --city5 并使用原先的 normal 或 busy 配置。','',
 '```powershell',
 'python -B tools/beijing_sim01/live.py F01 --city5 --seed 5901 --density survey --width 1280',
 'python -B tools/beijing_sim01/city5/verify5.py',
 'python -B tools/beijing_sim01/run.py pipe H03 F01 --city5 --hw --density survey --warm 96 --record --out lab/city5/repeat-survey',
 'python -B tools/beijing_sim01/run.py pipe --city5 --hw --warm 96 --record --out lab/city5/repeat-six',
 'python -B tools/beijing_sim01/run.py check --city5 --hw --width 1280 --warm 84 --out lab/city5/repeat-check',
 'python -B tools/beijing_sim01/run.py check --city5 --hw --width 1280 --density survey --warm 64 --out lab/city5/repeat-check',
 'python -B tools/beijing_sim01/run.py bench --city5 --hw --warm 96 --frames 180 --out lab/city5/repeat-bench',
 'python -B tools/beijing_sim01/run.py pipe --city5 --hw --warm 96 --frames 180 --out lab/city5/repeat-rgb',
 'python -B tools/beijing_sim01/run.py replay --city5 --hw --warm 96 --out lab/city5/repeat-replay',
 'python -B tools/beijing_sim01/run.py city-review F01 H03 --city5 --hw --warm 54 --out lab/city5/repeat-detail',
 '```','',
 '交互控制可暂停、单步、复位、制动、恢复。实机记录见 [辉煌国际](live-test-H03.json) 和 [南苑路](live-test-F01.json)。轨迹回放读取本版 drives 目录的逐帧 JSONL，需使用一致的种子与较繁忙档。重新导入已生成的本地 GLB 可运行 run.py city-import --city5 --hw --out lab/city5/install-check。车型分配和各时点的槽位在 tools/beijing_sim01/city5/world.py，原角色运动逻辑在 traffic.py。']
 (G/'report.md').write_text('\n'.join(lines)+'\n','utf8')
write_report()
