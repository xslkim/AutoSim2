# Agent 2 · 清河站西广场与北枢纽

[返回启动页](start.html) · [第三轮分工](README.md) · [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)

工程根目录为 E:/AutoSim2，分支 main，交接提交 29ee39d。只读查看 git --no-optional-locks status -sb。独占写入 `outputs/beijing_polish/03/agent2/shangdi-hub/`。不可覆盖他人的文件。不操作 Git、不改旧交付、不启动 UE、Blender 或其他 Agent。不接旧派单、签名或其他窗口。1 号负责正式组装、道路联检和引擎验收。此单按现有 BJ13 地块范围执行。

## 从哪里接

只改副本内的站房、西广场、_build_north_qinghe_transit_hub、_build_hub_distant_skyline_and_south_overpass 中有证据的建筑，以及 _bus_stop_shelter 和 build_greenery 的站亭附属构件。保留 build_road、build_traffic、build_context、树列与道路标线。桥体、白栏若属于路层，给坐标和建议，不在楼层重建。核查 blocks 与 greenery 两批次。

实景清单包含 Q26-QH-F/R、Q26-MT-F/R 已到。配合 H06-QH、H06-GJ、H06-ZY、H06-SN、H06-CY 的正反向。对应 6 号。

上轮为 outputs/beijing_polish/02/agent2/shangdi-hub/，最后版本 detail03。读 report.md、handoff.json、requests.md、evidence.md、holdout.json，以及 [最后投影](../../02/agent2/shangdi-hub/probes/detail03/index.html)。对照 [第一轮全街双引擎](../../01/agent1/review/index.html) 了解既有树车遮挡，但它和第二轮模型不是同一版本。查看实际道路坐标、有效源码顺序和原始相机。

## 这是一项连续工作

按下表从 P01 一直做到 P16。每个阶段有多个构件或对照实验，按一整晚乃至更长的工作量安排。以实际证据和质量为结束条件，不靠等待、反复空跑或随意添加细节拉长时间。不要每完成一个小组就停下来问用户。某处证据不足、采集未到或单项失败，先记录可复现问题，继续无依赖项，每四项及交接前重新检查。仅当剩余全部工作均有具体障碍，或本单全部完成才收尾。

### P01

逐张看 Q26-QH、Q26-MT，画路幅、桥墩、站亭、双挑灯杆、两处竖碑的沿路顺序图。区分道路东侧与西侧，不把“东缘只见一亭”外推到对侧。

### P02

复算 Review_H06_GJ_R、Review_H06_QH_F 和两台 WestLane，沿两条车道各取近、中、远三个眼位，解释中央白栏在镜头前后发生的变化。

### P03

将 d=353 和 d=468 两个候车亭的端板投影到四张新图，独立核查位置与方向。若西侧缺证保留并明确列疑点，不凭数量删亭。

### P04

修路缘与站亭的退距、站牌和垃圾箱基座，检查顶棚与站碑、树池、信号杆的穿插，比较两个方向端板宽度。

### P05

核对双广告箱、中间站牌、棚顶悬臂、背柱、坐凳与南北灯杆。按可见分格做厚度和连接，检查站亭背面。

### P06

由 G7 中央桥孔的双柱与两端竖碑反推站房主檐高度、柱间节奏和翼端挑出，排查用大屋顶掩盖投影错误的情况。

### P07

重做可见斜柱脚、檐底分段、梁柱交接与檐口厚薄。用南北斜视检查上下层横线是在桥前还是桥后。

### P08

用 Q26-MT 两视角穿过桥孔看首层，区分桥底阴影与门廊。修薄雨篷、门廊内退、玻璃门组与暗墙，无法数清的门扇列范围。

### P09

拆解站房中段幕墙的竖梃、横梁、层间带、室内遮光与背板。检查反面漏空、重复玻璃、发光面与站房外墙的关系。

### P10

核对南北竖碑、矮石墙、主入口台阶、花池、通行缺口与缘石。保持广场行人通道，不杜撰字样。

### P11

转向 H06-SN，按桥墩定位北枢纽下层公交开口、坡道旁的立面、雨篷和柱列，排查平层入口被上层坡道吞没。

### P12

核查北枢纽上层檐带、转角玻璃、后方带竖鳍高楼的站位、宽度与冠部。用远侧看站房时的天际线约束。

### P13

用 H06-ZY、H06-CY 和 BJ12_H06_01 比较南侧引桥与研发楼的前后遮挡。只调建筑动线外的有证据细部。

### P14

南北各取一段固定车道，沿线每隔约 10–20 米复查站房、站亭和竖碑的出现顺序，记录柱跨跳变和重复体量并修复。

### P15

复测净空、地面支撑、站亭柱脚到路缘距离和旧树车冲突，输出中央白栏疑似断口及站房两批次给 1 号联检。

### P16

在相同固定相机复查最差反向、近景侧视与北枢纽远眺。消除只在一张图有效的改动，复拍并整理整段交付。

## 开始和中断恢复

以下命令均在工程根目录执行。start 只在缺少源码时复制归档，会核对第二轮哈希。先读 status，检查 overlay/model.py、steps 与 probes。存在编辑就继续，不能用零回放覆盖修改。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool status 2
python -B -X utf8 $tool start 2
```

在尚未改动的首次启动做一次 zero，打开 index.html 核实 changed 为空。若已有成功 zero 则跳过。如果中断只留下不完整的目录，用 zero02 等新名字。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 2 zero
```

在 holdout.json 用数组登记至少两个新留验相机，每个含 id、eye、target、hfov、frame_wh。坐标使用本地块原世界 ENU。新眼位与原相机、02 的留验以及新诊断相机各相隔至少 1 米，建议 5–10 米以上。不渲染、不调模，交给 1 号留验。实测或估算诊断机位另存 diagnostic.json 数组，id 以 Test03_ 起头，字段同上，可额外填 reference 为已合格且同地块的补拍编号。reuse 指向原编号。不能用留验角度改名充诊断。

## 每项的工作与保存

1. 先从私有图库和采集端清单逐张打开实景。对照 E:/AutoSim2-input/BJ03/polish/ 下的 01、01-agent6、02-agent6 和 03-agent6。每个主要构件至少核对两个独立站位，用画宽、画高占比或遮挡次序记录三个可重复定位的固定物。比较正反向、拍摄方向、季节、站位、视场及临时遮挡。严禁用原图作贴图或训练。补拍页面仍在写入时跳过这一条，过几项再看。
2. 先修会改变建筑识别的轮廓与门廊进深，再做材料分组与小件。争议体量做不同参数试样并保留相同相机，不靠移镜头、挡树、删车换取改善。至少一组从不同车道连续行驶的相机用同一高度和视角。对看不清的部位列参数适用范围，避免编造商标和店名。
3. 有改动就用唯一英文或数字修订名跑 probe。比较最差反向、主视图和受影响的近景，打开原尺寸图。每个 probes/<修订>/ 中都保留完整源码、两套投影、checks.json 和页面，先验后选。出现退步就用上个合格快照制作新修订，保留失败样本。摄像机或新增证据变化后重拍。CPU 投影不含完整树车与透明效果，不能宣称正式验收通过。
4. 每项结束在 evidence.md 追加该项读数、图号、假设、淘汰方案、选择理由和最差视角；未核实项写 requests.md。用 mark 保存一个不可覆盖的阶段记录。adopt 表示本项有可见改进，keep 表示复测后有理由保留，blocked 写具体阻塞并继续。未修改时可引用最近一次与当前源码一致的合格修订。禁止用 16 个无内容的 mark 代替建模。下列命令仅示范格式，请替换修订、阶段码和观察。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 2 p03a
python -B -X utf8 $tool mark 2 P03 p03a adopt "填入实际对照图号、量值、改善和剩余偏差"
python -B -X utf8 $tool status 2
```

5. 发现中断时，先看 status 中的 remaining、last_probe、matching 和 incomplete。优先检查未保存的工作，不重做已完成阶段，不删除旧目录。若之前 blocked 的项后来得到证据，追加带时间的补验和新修订，保留原记录，在交接里注明已解决。

## 交付

复查所有原图和反向图、路径覆盖、误差和碰撞，把最后选定源码保存在 overlay/model.py。最后一次探针要覆盖全部正式、诊断和新增相机。保留 evidence.md、requests.md（无需求也写明）、report.md、handoff.json。报告包括每项结果、未解决问题、耗时和真人辨识待测。handoff.json 至少含 job 为 shangdi-hub，agent 为 2，revision 为最终探针名，candidate_sha256 为当前源码摘要，以及函数、受影响批次、实景来源、诊断、留验、疑点和重跑命令。以下用 final01 示范。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 2 final01
python -B -X utf8 $tool status 2
python -B -X utf8 $tool finish 2 final01
```

用最后的 SHA 填好 handoff.json 再执行 finish。程序主要验证记录、哈希、留验隔离及相机。交付自行检查肉眼结果和性能。验证完成才写 ready.md。若仍阻塞则写 blocked.md 并指明已完成与未完成项。只给用户一次汇总，不派下一批。
