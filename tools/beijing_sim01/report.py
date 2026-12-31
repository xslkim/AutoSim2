"""Produce an evidence-linked, reproducible local report from measured results."""
from publish import *
def table(cols,rows):
 return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in (cols,['---']*len(cols),*rows))
def render():
 db=collect()
 lighting=R(D/'lighting.json')
 movie=R(D/'movie.json')
 stat=R(D/'statistics.json')
 reg=R(D/'regression.json')
 prior=R(D/'originals.json')
 assert prior=={'count':2233,'changed':[],'missing':[]}
 assert movie['frames']==1860 and sum(v['duplicates'] for v in movie['sections'].values())==0
 assert all(all(x['identical'].values()) and x['output']['ordered'] for x in stat.values())
 assert all(not r[k] for v in reg.values() for r in v.values() for k in ('collision','low','offroad','unmapped'))
 assert all(not v[k] for v in R(D/'variation.json') for k in ('collision','low','offroad','unmapped'))
 def li(c):return lighting[c]['front']
 def ma(a,k):return a.get(k,{}).get('mae','—')
 rows=[];vis=[];poses=[]
 normal=sum(v['normal']['n'] for s in db.values() for v in s['views'])
 frontcount=sum(s['counts'][1] for s in db.values())
 matched=sum(v['lo']<=v['normal']['n']<=v['hi'] for s in db.values() for v in s['views'])
 for c,s in db.items():
  for v in s['views']:
   k=v['k'];q=v['field']
   rows.append([c+' '+q[0]]+[ma(v['pairs'],i) for i in ['gi','explicit','repeat','reflection','vsm','hw','swRepeat']])
   vis.append([c+' '+q[0],str(v['lo'])+'–'+str(v['hi']),v['old'],v['normal']['n'],v['busy']['n'],f"{v['busy']['n']-v['old']:+d}",'/'.join(map(str,v['busy']['groups']))])
   poses.append([c+' '+k,', '.join(f'{x:.2f}' for x in v['eye']),v['hfov'],' × '.join(map(str,v['dims'])),q[1]])
 perf=[];motion=[];imgs=[]
 for c,s in db.items():
  g=s['motion'];r=s['reg']
  motion.append([c,s['secs'],r['egoMeters'],r['egoMean'],' / '.join(map(str,s['counts'])),g['minGap'],g['medianHeadway'],str(g['maxStopped'])+' / '+str(g['maxQueue'])])
  for k,label in [('bench','仅渲染'),('stream','同步读回'),('pipe','异步读回'),('film','逐帧 PNG')]:
   t=s['perf'][k]
   perf.append([c+' '+label,t['count'],t['seconds'],t['fps'],t['p50'],t['p95'],t['late'],t['peakMiB'],t['medianGPU']])
  imgs+=list(s['samples'].values())
 covered=[v for i in imgs for v in i['instances'] if v['pixels']>=100]
 projected=[v for i in imgs for v in i['projected']]
 assert min(v['inside'] for v in projected)>.99
 rate=sum(v['depthConsistent'] for v in covered)/sum(v['pixels'] for v in covered)
 weak=sum(v['depthConsistent']<.5*v['pixels'] for v in covered)
 def interval(k,l):
  ns=[s['perf'][k][l] for s in db.values()]
  return f'{min(ns)}–{max(ns)}'
 def ls(rows):return '\n'.join(rows)
 line=lambda v,k:', '.join(str(ma(li(v),'step'+str(i))) for i in range(1,k+1))
 body=f"""# 北京六段道路仿真 01

[本机实景与 UE 对照](index.html)　[无提示播放](blind.html)　[六段 MP4](drive.mp4)　[H03 原片](H03.mp4)　[F01 原片](F01.mp4)　[启动与复现](../../../tools/beijing_sim01/README.md)

UE 5.9 实际前视输出共 1,860 帧，1920 × 1080，以 30 帧/秒播放，合计 62 秒。两条样板各有连续 450 帧。六段空间独立，只在路段边界直接接续，没有虚构连接、时间拉伸、补帧、叠字或视频调色。模拟时钟按每步 1/30 秒推进。真人三秒盲辨待测。当前可用于输入管线联调、可复现跟车与遮挡场景，画面仍有明显建模痕迹。尚未完成真实分布或自动驾驶安全验证。

在 E:/AutoSim2 双击 [start.cmd](../../../tools/beijing_sim01/start.cmd) 打开 H03，或运行下方命令。UE 以独立进程加载临时关卡，窗口显示真实 SceneCapture2D 结果。首次预热约需数十秒，默认交互宽度为 960。完整复现顺序、导入依赖、参数、文件协议和回退方式见[操作说明](../../../tools/beijing_sim01/README.md)。

~~~powershell
Set-Location E:/AutoSim2
python -B tools/beijing_sim01/live.py H03 --density busy --seed 5901
python -B tools/beijing_sim01/live.py F01 --density normal --width 1920
python -B tools/beijing_sim01/run.py pipe H03 --hw --out lab/new-run --warm 96
~~~

## 1　真实基线与相机

已解码旧片 540 帧，核对[逐镜时长](old-film.json)、[首中尾及遮挡帧](lab/old.jpg)、旧拍摄脚本和交通轨迹。旧视频为 Cycles 的 1600 × 900、24 fps、22.5 秒八镜。H01 两镜和 H06 为静态交通。H02、C09、F01、H03 四段五镜把 1.5 秒轨迹延长到 3 秒或 2.5 秒。51 人车次来自四套轨迹，旧片与本次登记帧是两个不同口径。

用第五轮正式 after 的 14 个登记机位重建 UE 现状。页面保存原位置引用，可分别看百度水印原图、原 Cycles、原 UE、此次重建的基线与新动态场景。H03 双塔回望未用于分步调材质，作反向复核。站位表记录仿真相机与估计观察范围。实景沿用旧版配准，H03 相机为估计值，缺少各全景的独立测量外参和拍摄时段，无法给出精确位移误差。保留原画幅比例，统一宽 1280 做可见性与光照试验。地图 UI、箭头和水印不计入数量。原图不上传、不进入视频。

{table(['机位','ENU 眼点 m','水平视角 °','原登记画幅','实景目测范围'],poses)}

## 2　全局光照究竟在哪里生效

**现状 SceneCapture2D 已运行软件 Lumen。** 原配置未开硬件追踪，旧脚本显式指定了 GI 和反射。仅把 GI 从现状再设为 Lumen 差异很小，关掉 GI 后同一视角出现明显变化。新版本在传感器、出片、吞吐测试和交互中使用同一前视捕获函数，硬件 Lumen GI 与反射开启，直接阴影保留 VSM。主编辑器视口另做开关截图验证，不向算法交付该视口图。

[运行日志](logs/)　[全部配对与差分图](lighting.json)　[基线参数](ab/H03-View_H03_SJ_F-base.json)　[硬件对照](hardware/H03-View_H03_SJ_F-hw.json)　[传感器实参](film/H03/camera.json)

表中数值为 8 位 RGB 所有通道平均绝对差。GI 比较 NONE 与 LUMEN，显开比较现状与显式 LUMEN，复拍为两次现状。反射、虚拟阴影分别只关对应项。硬件组在同一支持光追的进程中保持组件允许追踪，仅切换 r.Lumen.HardwareRayTracing，并再回软件复拍。横线是未测项。绝对差图放大 6 倍只用于诊断。

{table(['机位','GI','显开','复拍','反射','VSM','软硬','软件复拍'],rows)}

{table(['前视','传感器 GI','传感器复拍','反射','默认视口 GI','默认复拍','锁曝光视口 GI','锁曝光复拍'],[[c]+[ma(li(c),k) for k in ('sensor_off','sensor_repeat','sensor_refOff','viewport_off','viewport_repeat','lock_off','lock_repeat')] for c in ['H03','F01']])}

默认编辑器视口的复拍误差过大。复测增加临时无限范围 PostProcessVolume，锁定曝光，预热 96 次，固定姿态分开切换 r.Lumen.DiffuseIndirect.Allow，数值与截图在 [mainview](mainview/)。复拍波动降到 H03 的 2.11 和 F01 的 0.95。该视口使用编辑器取景与高分辨率截图，FOV 和历史缓存未与传感器逐像素校准。传感器则用组件自己的后处理 GI 方法开关。差异证明路径起作用，不能把它当作真实度分数，也未逐射线统计屏幕命中与硬件命中的比例。

- D3D12、SM6、延迟渲染，GI、反射、阴影、后处理、特效、抗锯齿组均为 3，屏幕百分比 100。动态 GI、反射、距离场、VSM 均为 1。硬件启动临时打开 r.RayTracing 和 SkinCache 编译，再打开 Lumen 硬件追踪及组件 use_ray_tracing_if_enabled。保留屏幕追踪。物理阴影页上限 8192，r.RayTracing.Shadows 最终为 0。
- 原脚本复用 SCS_FINAL_TONE_CURVE_HDR 和 RGBA8 sRGB、持续渲染状态、手动逐帧。原始 Show Flags 覆盖数组为空。UE 5.9 本机 SceneCaptureComponent.cpp 默认禁用 TemporalAA，因此仅看抗锯齿 CVar 4 不充分。新组件显式开 TemporalAA、ContactShadows、SkyLighting、GI、Lumen 反射等，关闭运动模糊。实际覆盖列表写在 camera.json。已录制组件参数，未获取渲染线程合并后的逐像素 Show Flags。
- 所有配对沿用同一太阳方位 161°、高度 29°、强度 15.9。天空重新捕获，实际强度 3.0625，静态天空，基础曝光上下限均为 1，偏移 +0.4 EV。保留原有雾和饱和度。基线预热 64 帧，硬件比较 80 帧，出片 96 帧。camera.json 的 light 是输入配方，实际补光和反弹灯降到 0.09，太阳接触阴影长度为 0.012。
- 真实感不足主要集中在表面和几何。部分合批包围盒接近一公里，开启距离场生成也不能保证薄墙和远墙的精度。原 facade_glass 走实体双面材质，普通 glass 走 ArchGlass，极浅标线、平涂树皮和补光使物体显得悬浮。调整幕墙粗糙度至 0.145–0.24、金属度 0.33，调整玻璃透明度与前层反射，把捕获表面缓存分辨率比例由默认 0.5 提至 1，分别调沥青纹理、标线、桥面、人行铺装和树皮。保留主体网格和原法线，未重建建筑距离场或补造透明室内。
- [逐步复拍](check/) 中 H03 固定双塔、F01 固定桥下来向，同一静止交通时刻依次改变捕获标志组、表面缓存与前层反射、玻璃、灯光接地、沥青、光追阴影、街道材质、恢复 VSM。相邻帧平均差 H03 依次为 {line('H03',8)}，F01 为 {line('F01',8)}。材质与标志组内多参数共同调整，无法逐一归因。桥下和轮下有阴影，前景玻璃保留亮暗变化。光追阴影没有补足场景几何，因此沿用 VSM。树枝细线仍会闪动，近车和步行动作仍有时域拖影。


## 3　交通标定与可见密度

[逐类手工读数](../../../tools/beijing_sim01/field.json)　[逐实例像素和分组](visibility.json)　[布局配置](../../../tools/beijing_sim01/routes.py)

只按给定视野内可辨轮廓计数。百度估计是分项上下限的合计，路边停车单列。位置、车辆种类和被遮挡部分有不确定性。单张街景无法辨认的出租、厢货、配送职业、停车原因与速度记为未知。候车含路边等人。车道内停车也可能在排队。两档分别选择车道、停车位和站台位置，再加入少量车型变化，未按街景推断小时流量。

原版 UE 交通为合批网格，没有对象编号。以灰白掩码与光轴深度反投至 ENU，用 5 cm 俯视栅格上的相连足迹估计对象。原掩码约 2%–16% 像素无法归属，有相邻车合并、零件误拆风险。新层只数通过遮挡后仍有至少 100 像素的独立实例，过滤非调色板像素。玻璃轮廓按实心遮挡。口径均排除自车。14 个登记视野的计数之和从约 129 到平峰 {normal}、繁忙 239，增幅约 {normal/129-1:.1%} 与 85%。不同机位会看到相同对象，不能解释成唯一参与者总数。

{table(['段与站位','百度估计','原约','平峰','繁忙','繁忙差','繁忙分项'],vis)}

分项依次为车道内机动车、路边或院内汽车、公交、自行车、电动两轮、步行者、等候者。页面可看出租、货车和配送的子集。H03 首层保留院内车列和骑手，出口不堆车。F01 来向仍会被站棚和公交遮挡。H01 和 H06 有意提供高负荷拥挤情景。C09 辅路旧版已有很多停车，新版该机位繁忙总数持平，平峰低于旧版，不能以总数宣称每个视野都增加。站台近景繁忙档可见 10 名等候者，比实景估计 1–3 名多。二次校准前，F01 桥下来向平峰只有 5 个可见对象，站台侧向有 6 个。按原桥面高度 5.88 m 增加四名桥上行人，增补南向车并调减站内候车，C09 同步修正近处泊车和路边行人。[旧结果](lab/normal-before/visibility.json) 与 [桥面动态复拍](check/F01-bridge-t140.png) 分开保留。校准后平峰有 {matched}/14 个机位的总数落在手工范围内。**日常比对优先选平峰，交付视频为繁忙档**。高峰设定尚缺同小时车流实测，未实现全类别的实景一一匹配。

## 4　交通模型与交互

- 正式道路三角面、标线和低矮障碍栅格化后手工定义局部车道和冲突路径。保留核心、补景和坐标。只隐藏原合批交通，重新布置有效泊位和动态对象。每段实例在预热前就位，不中途生成或删除。有限路段采用边界停车约束，远端会排队或变空。H02 只建同向交通，回望只作观察。C09 路口为停车工况，未实现周期信号。新控制器按同车道净距、前车速度和停车边界算目标速度，限加减速。在 UE 编辑器 tick 中由固定时钟驱动运动学模型，未启用 Chaos 刚体撞击和路线搜索。
- H03 行人在 s=19.7 m 过街，按方向分别放行。车头在约束有效时距 16.12 m 和 23.5 m 停止边界最少 0.65 m。两次栅格触线提示在第 186 和 393 帧，前缘经过时分别已在第 143 和 347 帧解除约束并越过边界。出口车辆先查对向与两轮空隙，再以约 6.3 m 半径右转，转向轮偏转 21°。C09 停车边界最小余量 1.00 m。未对所有道路法规实现通用判定。
- F01 北、南向公交中心分别停在 s=48 和 43 m，计划停留 4 和 5 秒，按速度低于 0.1 m/s 实测 {reg['F01']['busy-drive']['dwell']['brtN']} 和 {reg['F01']['busy-drive']['dwell']['brtS']} 秒，随后驶离。桥下没有虚构横道。H06 接送 SUV、出租实际低速停留 {reg['H06']['busy-drive']['dwell']['pickup']} 和 {reg['H06']['busy-drive']['dwell']['taxi']} 秒。候车人没有上下车动作，H01 路侧公交为静态。
- [车辆资产清单](vehicles/fleet.json) 与 [UE 分件和包围盒](vehicles/ue.json) 来自已有授权库的 15 种模型，7 种机动车使用 LOD0，其余为 LOD1。车轮保持独立枢轴，转角由路程与半径确定，步行和骑行按路程取 16 个姿态，步行最低鞋底对齐局部地面。车尾灯跟随制动状态。通用客车长 12.4 m，未还原当地铰接车、集电杆和线路牌。司机与虚构号牌有重复。配送骑手上身姿势、服装、候车动作仍需替换，乘员与非机动车无法作精细姿态训练真值。复用[本机授权记录](../../beijing_polish/05/agent1/traffic-library/licenses/NOTICE.txt)，未采购、未上传街景。

{table(['路段','秒','行程 m','均速 km/h','车载首帧 原/平/忙','最小净距 m','时距中位 s','最长队列 辆/m'],motion)}

统计按繁忙档同车道前后机动车，车头时距为车头间距离除以后车速，后车速大于 2 m/s 且净距小于 35 m。排队要求车速低于 0.5 m/s、相邻净距不大于 6 m，包含单辆停靠。分车道另列 s 为 0–100 m 的车身长度平均占用与峰值车数，见[分道统计](statistics.json)。车载六个首帧可见数合计约 52、{frontcount}、95。首帧与全程平均值含义不同。

**对自车的响应**　两条样板同种子同初态重新运行 UE，前 61 个状态完全一致。t=2 s 开始给自车 −3.4 m/s² 制动指令，自车速度第 61 帧开始分化，后车第 62 帧改变。其余车道未因此联动。表中是末帧后车速度、行程和停车工况全程最小自后车净距。

{table(['路段','正常 m/s','制动 m/s','正常 m','制动 m','净距 m'],[[c,*[round(stat[c]['response']['final'][m][q],3) for q in ['v','travel'] for m in ['drive','stop']],reg[c]['busy-stop']['minRearGap']] for c in ['H03','F01']])}

[H03 正常](film/H03/frames.jsonl)　[H03 制动](stop/H03/frames.jsonl)　[F01 正常](film/F01/frames.jsonl)　[F01 制动](stop/F01/frames.jsonl)　[控制往返测试](live-test.json)　[三工况回归](regression.json)　[种子与反向测试](variation.json)

交互客户端实测暂停、单步、复位、制动、恢复、退出。响应范围为纵向减速与恢复、跟车和场景专用让行。未接入任意方向盘轨迹、变道博弈、碰撞解算或端到端驾驶策略。重放单独读取轨迹，不能拿它验证控制响应。

## 5　算法数据与性能

[读取示例](../../../tools/beijing_sim01/dataset.py)　[相机参数](film/H03/camera.json)　[40 个样本与误差](samples.json)　[行人与近车](replay/H03/00080-boxes.png)　[配送骑手](replay/H02/00140-boxes.png)　[公交](replay/F01/00140-boxes.png)

- film/路段/数字.png 对应 frames.jsonl 同一 n，时间 t=n/30 秒。每段从零开始。ENU 东、北、上，单位米，车体包围盒底面中心为 enu，yaw 为东向零、朝北为正的弧度。v 为非负速率 m/s，acc 为切向加速度 m/s²，box 为长宽高，sd 为局部纵横位置，travel 为累计路程。id 在段内稳定，跨段用路段加 ID。车轮由主体驱动，ego 只保留状态和外参，不渲染车身。俯仰随坡的小幅变化在 OBB 中忽略。
- 固定前视安装为自车中心前 0.70 m、横移 0、高 1.47 m、俯角 1.3°。H03 水平 FOV 96°，其余 89°。针孔零畸变，主点 (960,540)，fx=fy 分别为 {R(D/'film/H03/camera.json')['K'][0][0]:.3f} 和 {R(D/'film/F01/camera.json')['K'][0][0]:.3f} px。cam.eye 和 cam.target 记录每帧外参，投影为右、下、前。相对场景原点转换到 UE 使用厘米并反转北向 Y。
- 在 UE 按同一状态重放额外取 {len(imgs)} 帧。深度来自 SCS_SCENE_DEPTH 的 RGBA32F EXR 红通道，单位 cm，沿光轴，天空极值不作有效距离。读取器用 -depth-m.npy 的 float32 米值副本，非正值、非有限值和 ≥100 km 的极值为 NaN，避免调用方已导入 OpenCV 时 EXR 解码器未启用。实例使用单独的 SCS_BASE_COLOR 平涂通道，-instance.png 是实例值，-category.png 为类别编号，0 表示未分类背景。-semantic.png 和 -depth.png 仅供查看。重放样本与原 RGB 的平均绝对差为 {min(v['mae'] for v in imgs)}–{max(v['mae'] for v in imgs)}。轨迹一致，光照历史不同。
- 将 OBB 八角投回正式 RGB。可见像素 ≥100 且八角都在相机前方的 {len(projected)} 个实例帧中，最小框内像素比例 {min(v['inside'] for v in projected):.1%}，边界放宽 2 px。这个量无法证明轮廓准确。进一步把深度反投回相应 OBB，容差 20 cm。{len(covered)} 个可见实例帧的像素加权一致率为 {rate:.2%}，有 {weak} 个实例帧低于一半，集中在远处停放两轮车及遮挡边缘。玻璃在颜色和深度通道写入规则不同。保留原始样本，-valid.png 的白色像素通过深度检查。建议只将其用于联调。当前没有逐帧全景语义、光流、雷达数据或真实相机畸变模型。

RTX 5090，32,607 MiB，驱动 610.88，Core Ultra 7 265K，Windows 11，UE 5.9.0-61469031。下表是实际前视相机每步更新、提交和等待的墙钟时间。单位为毫秒。吞吐按帧数除整段耗时，含末帧 GPU 同步落盘，不含地图载入、96 帧预热、轨迹序列化与编码。逐步 P50/P95 不计单次末帧同步。显存为 nvidia-smi 约 0.5 秒采样的整卡用量峰值，包含其他程序，GPU 列是利用率中位百分数。单次短测不能代表长时间稳定性。

{table(['1080p 模式','帧','秒','fps','P50','P95','超 33.33 ms','MiB','GPU %'],perf)}

仅渲染 {interval('bench','fps')} fps，逐帧 PNG {interval('film','fps')} fps，落盘共 {sum(s['perf']['film']['seconds'] for s in db.values()):.2f} 秒。原片按仿真时间播放。同步读回 BMP 与状态为 {interval('stream','fps')} fps。为减少阻塞，另做最多三个在途任务的异步发布，六段各测前 180 帧，吞吐 {interval('pipe','fps')} fps，1,080 帧发布顺序完整。异步带来排队，**不能把吞吐当闭环延迟**。以开始该帧更新至状态与图像可读计时，未计外部程序读取、推理及控制计算。轮换缓冲不保证慢消费者能收到每一帧。

{table(['异步输出','延迟 P50 ms','延迟 P95 ms','三张交付图与原片最大 MAE'],[[c,t['output']['latencyP50'],t['output']['latencyP95'],max(x['mae'] for x in t['output']['proof'])] for c,t in stat.items()])}

## 6　核验与已知缺口

1. [视频核验](movie.json) 逐帧比较六段与合片解码，1,860 个 PTS 最大误差 {movie['max_pts_error']:.3g} 秒，段内缩小图相邻重复为 0。逐帧与原 PNG 的最大平均绝对差 {max(x['maxError'] for x in movie['sections'].values())}。编码采用 H.264 CRF 15、4:2:0，算法优先读取 PNG。[五时刻抽帧](contact.jpg) 独立于无提示视频。UE 导出曾在 IEND 后多写缓冲尾部，引发 FFmpeg 警告，清除尾部后重编码并完成核验，未改像素。
2. 六段出片、独立重算及 UE 复跑状态逐帧相同，未发现缺帧、近距离新生、车流沿反方向运动或 ID 消失。平峰、繁忙、制动共 18 组，逐步以有向矩形和每对象 35 个地面采样点检查，5 cm 栅格内未发现相交、未覆盖地面或机动车离开通行面。站台另排除平台自身高度，检测 0.39–2.21 m 的障碍。最大单步位移 {max(r['busy-drive']['maxJump'] for r in reg.values())} m。离散检查不覆盖所有连续扫掠、上部悬挑和细小穿插。种子 5902 曾在 H06 对向车道缩窄处检出 SUV 贴隔离带，已限制该位置车宽并以 5902、5090 和五段反向工况复测。[故障留档](lab/variation-before.json)。
3. [引擎日志](logs/film-20261230-213924-engine.log) 载入时仍有一次非 Nanite 虚拟阴影标记队列溢出。早期硬件试跑触发一次 MeshPassProcessor 断言，增加交通装配后等待并复跑成功，未证实根因。交通包关闭 Nanite，修复部分 UV 退化，导入仍有近零切线和副切线提示。最初同步输出误用了 async 属性，已按本机 async_ 修正并重测。
4. H03 后半段和 H06 远景仍显空，塔楼幕墙重复、路树与灯杆节奏机械，车身和乘员缺乏磨损与服饰变化，部分路牌缺字。未为补远景突破建模边界。优先补做本地公交、冬装骑手及自然站姿人物，并在现有范围内细化窗内层、枝梢和店招。商业资产需另行评估授权和价格，本轮没有付费。
5. 仓库 main，以 1e295ba 为基准。旧版 [2,233 个登记哈希](originals.json) 复核一致。未修改旧版验收、启动地图、正式建模范围和全局配置。正式新增网格为 /Game/CityGen/BJ13Sim01/Vehicles，运行时生成独立临时场景。lab、fleet、models 与早期导入目录是试验留档。所有完整运行命令、日志、采样 CSV 在 [logs](logs/)，自动网页核验在 [webtest.json](webtest.json)。
"""
 (D/'report.md').write_text(body,'utf8')
if __name__=='__main__':render()
