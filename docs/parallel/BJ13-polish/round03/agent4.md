# Agent 4 · 和义农场 BRT 与南苑路沿街

[返回启动页](start.html) · [第三轮分工](README.md) · [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)

工程根目录为 E:/AutoSim2，分支 main，交接提交 29ee39d。只读查看 git --no-optional-locks status -sb。独占写入 `outputs/beijing_polish/03/agent4/nanyuan-brt/`。不可覆盖他人的文件。不操作 Git、不改旧交付、不启动 UE、Blender 或其他 Agent。不接旧派单、签名或其他窗口。1 号负责正式组装、道路联检和引擎验收。此单按现有 BJ13 地块范围执行。

## 从哪里接

只改副本 landmark.py 内岛站、天桥及附属栏杆、候车设施、接触线、沿街墙楼和道口可见设施。不要改道路分幅、路面、交通、信号逻辑及现有车流。天桥北侧静态横杆由本模块核验，确认不与街道层重复。

实景清单包含 先用新到 Q25-BR-F/R，交叉核对 Q01-F01、F01-BR、S16_axis、F01-JM、F01-BK、F01-TL，后到 Q25-BK。对应 5 号。注意同名 BK 工单和旧库 BK 所指内容可能不同。

上轮为 outputs/beijing_polish/02/agent4/nanyuan-brt/，最后版本 detail03。读 report.md、handoff.json、requests.md、evidence.md、holdout.json，以及 [最后投影](../../02/agent4/nanyuan-brt/probes/detail03/index.html)。对照 [第一轮全街双引擎](../../01/agent1/review/index.html) 了解既有树车遮挡，但它和第二轮模型不是同一版本。查看实际道路坐标、有效源码顺序和原始相机。

## 这是一项连续工作

按下表从 P01 一直做到 P16。每个阶段有多个构件或对照实验，按一整晚乃至更长的工作量安排。以实际证据和质量为结束条件，不靠等待、反复空跑或随意添加细节拉长时间。不要每完成一个小组就停下来问用户。某处证据不足、采集未到或单项失败，先记录可复现问题，继续无依赖项，每四项及交接前重新检查。仅当剩余全部工作均有具体障碍，或本单全部完成才收尾。

### P01

按 Q25-BR-F/R 逐一标出西侧主辅路分隔带、封闭公交车道、中央梯、桥墩、白栏、岗亭与桥前横杆，绘制同一坐标下的俯视图。

### P02

将旧 Review_Q01_F01_R 和 WestMain 估位与新两站交叉投影，验证南行和回望北向的遮挡反转，不镜像站台。

### P03

核对中央圆柱、盖梁、箱梁底、桥面扶栏和泄水管。取三种主跨进深试值，以回望柱心与楼梯落点定方案。

### P04

重看西侧桥梯和辅路坡道的上下行方向、平台高度、折返段及支墩。检查接地、净空和电车线关系。

### P05

核验中央梯深灰实墙、蓝栏、管理岗亭、站厅北喉道的最小间距，区分天桥设施和售票亭。

### P06

用桥北信号横杆、灯头、路名牌下缘与桥梁共同定位，修可见杆件、悬臂和连接。保留动态信号和交通控制。

### P07

分开开放段和有顶段，重看蓝色站门、站台起终点、岛头坡道、轮椅入口及行人通道的顺序和坡脚。

### P08

按可见跨数修蓝色圆柱、双坡屋面、檐口、斜撑与设备背面。远视保持蓝色轮廓，近视消除浮空连接。

### P09

针对售票亭西背面和入口朝向复核 Q25-BK，未见窗洞时不凿窗。核实闸机间距、岗亭退距及门扇与栏杆关系。

### P10

核对半高屏蔽门、隔板、灯箱、长凳和蓝白导流栏分段。沿平台两面检查是否有门被封住或出现穿插。

### P11

用逆向和沿线视角核验接触线吊点、桥下穿越、悬臂与杆位，输出模型最小净空及未能判断的车道对应关系。

### P12

复核 F01-JM 段粉墙、铁艺开口及粉砖住宅的前后层次，对比临街商铺开间、窗墙和入口高度，保持三处橱窗。

### P13

复核 F01-BK 段浅色墙面、深基座、门洞转折与入口导向牌。分清连续墙身和背后建筑。

### P14

复核 F01-TL 西侧道口、栅栏门、警示柱、跨线视觉顺序及附近楼群。保留既有轨道路面与车辆。

### P15

在主辅路各自正确行向做连续视角，检出过桥突变、坡道穿插、近端遮挡和横杆浮空；有问题在所辖模块内修复重拍。

### P16

复测模型接地、头部净空、天桥柱脚、站台两面和橱窗。交付西幅相机建议、待 1 号核验的绿岛与车流问题，列出未证假设。

## 开始和中断恢复

以下命令均在工程根目录执行。start 只在缺少源码时复制归档，会核对第二轮哈希。先读 status，检查 overlay/landmark.py、steps 与 probes。存在编辑就继续，不能用零回放覆盖修改。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool status 4
python -B -X utf8 $tool start 4
```

在尚未改动的首次启动做一次 zero，打开 index.html 核实 changed 为空。若已有成功 zero 则跳过。如果中断只留下不完整的目录，用 zero02 等新名字。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 4 zero
```

在 holdout.json 用数组登记至少两个新留验相机，每个含 id、eye、target、hfov、frame_wh。坐标使用本地块原世界 ENU。新眼位与原相机、02 的留验以及新诊断相机各相隔至少 1 米，建议 5–10 米以上。不渲染、不调模，交给 1 号留验。实测或估算诊断机位另存 diagnostic.json 数组，id 以 Test03_ 起头，字段同上，可额外填 reference 为已合格且同地块的补拍编号。reuse 指向原编号。不能用留验角度改名充诊断。

## 每项的工作与保存

1. 先从私有图库和采集端清单逐张打开实景。对照 E:/AutoSim2-input/BJ03/polish/ 下的 01、01-agent6、02-agent5 和 03-agent5。每个主要构件至少核对两个独立站位，用画宽、画高占比或遮挡次序记录三个可重复定位的固定物。比较正反向、拍摄方向、季节、站位、视场及临时遮挡。严禁用原图作贴图或训练。补拍页面仍在写入时跳过这一条，过几项再看。
2. 先修会改变建筑识别的轮廓与门廊进深，再做材料分组与小件。争议体量做不同参数试样并保留相同相机，不靠移镜头、挡树、删车换取改善。至少一组从不同车道连续行驶的相机用同一高度和视角。对看不清的部位列参数适用范围，避免编造商标和店名。
3. 有改动就用唯一英文或数字修订名跑 probe。比较最差反向、主视图和受影响的近景，打开原尺寸图。每个 probes/<修订>/ 中都保留完整源码、两套投影、checks.json 和页面，先验后选。出现退步就用上个合格快照制作新修订，保留失败样本。摄像机或新增证据变化后重拍。CPU 投影不含完整树车与透明效果，不能宣称正式验收通过。
4. 每项结束在 evidence.md 追加该项读数、图号、假设、淘汰方案、选择理由和最差视角；未核实项写 requests.md。用 mark 保存一个不可覆盖的阶段记录。adopt 表示本项有可见改进，keep 表示复测后有理由保留，blocked 写具体阻塞并继续。未修改时可引用最近一次与当前源码一致的合格修订。禁止用 16 个无内容的 mark 代替建模。下列命令仅示范格式，请替换修订、阶段码和观察。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 4 p03a
python -B -X utf8 $tool mark 4 P03 p03a adopt "填入实际对照图号、量值、改善和剩余偏差"
python -B -X utf8 $tool status 4
```

5. 发现中断时，先看 status 中的 remaining、last_probe、matching 和 incomplete。优先检查未保存的工作，不重做已完成阶段，不删除旧目录。若之前 blocked 的项后来得到证据，追加带时间的补验和新修订，保留原记录，在交接里注明已解决。

## 交付

复查所有原图和反向图、路径覆盖、误差和碰撞，把最后选定源码保存在 overlay/landmark.py。最后一次探针要覆盖全部正式、诊断和新增相机。保留 evidence.md、requests.md（无需求也写明）、report.md、handoff.json。报告包括每项结果、未解决问题、耗时和真人辨识待测。handoff.json 至少含 job 为 nanyuan-brt，agent 为 4，revision 为最终探针名，candidate_sha256 为当前源码摘要，以及函数、受影响批次、实景来源、诊断、留验、疑点和重跑命令。以下用 final01 示范。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 4 final01
python -B -X utf8 $tool status 4
python -B -X utf8 $tool finish 4 final01
```

用最后的 SHA 填好 handoff.json 再执行 finish。程序主要验证记录、哈希、留验隔离及相机。交付自行检查肉眼结果和性能。验证完成才写 ready.md。若仍阻塞则写 blocked.md 并指明已完成与未完成项。只给用户一次汇总，不派下一批。
