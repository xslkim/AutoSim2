# Agent 7 · 上地五街、六街与园区建筑

[返回启动页](start.html) · [第三轮分工](README.md) · [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)

工程根目录为 E:/AutoSim2，分支 main，交接提交 29ee39d。只读查看 git --no-optional-locks status -sb。独占写入 `outputs/beijing_polish/03/agent7/shangdi-five/`。不可覆盖他人的文件。不操作 Git、不改旧交付、不启动 UE、Blender 或其他 Agent。不接旧派单、签名或其他窗口。1 号负责正式组装、道路联检和引擎验收。此单按现有 BJ13 地块范围执行。

## 从哪里接

只改副本 landmark.py 的昊海、高立二千、门岗、五街南侧对街建筑和六街角楼等本地块构件。_build_south_4th_st_tech_complex 及与实创北翼重合范围只读，四街跨地块去重由 1 号处理。禁止改道路、交通、公共植被。

实景清单包含 Q06-GL、N02-GL、N02-WJ、SD_03_axis、SD_03_facade、SD_detail_02、H02-LJ、H02-CX、H02-TC。Q26-GL 是复用，不能当成独立新站。对应 6 号。

上轮为 outputs/beijing_polish/02/agent7/shangdi-five/，最后版本 polish03。读 report.md、handoff.json、requests.md、evidence.md、holdout.json，以及 [最后投影](../../02/agent7/shangdi-five/probes/polish03/index.html)。对照 [第一轮全街双引擎](../../01/agent1/review/index.html) 了解既有树车遮挡，但它和第二轮模型不是同一版本。查看实际道路坐标、有效源码顺序和原始相机。

## 这是一项连续工作

按下表从 P01 一直做到 P16。每个阶段有多个构件或对照实验，按一整晚乃至更长的工作量安排。以实际证据和质量为结束条件，不靠等待、反复空跑或随意添加细节拉长时间。不要每完成一个小组就停下来问用户。某处证据不足、采集未到或单项失败，先记录可复现问题，继续无依赖项，每四项及交接前重新检查。仅当剩余全部工作均有具体障碍，或本单全部完成才收尾。

### P01

按五个独立站位建立灰楼、黄楼、门墙、门岗和对街楼的遮挡顺序。检查 Q26-GL 复用来源，把同站变焦合并。

### P02

围绕昊海西南角取三种退距和弧段组合，沿街两端检查灰楼先出现的边、黄楼西墙露宽与门岗遮挡，不靠缩放相机校正。

### P03

按近、远两个方向修昊海弧形裙房半径、水平窗带、玻璃转角和首层阴影，检查楼身与裙房穿插。

### P04

核对灰楼上段窗洞比例、侧墙深凹、石材分格、入口雨棚与门框，修只在反向能看到的背面。

### P05

复核黄楼西山墙净宽、体块退台、条窗与浅色女儿墙，防止补出实景不存在的竖鳍。

### P06

核验高立二千南立面开间、首层门厅、入口退台、檐口格栅及屋顶构架，远中近三组检查支座和透空率。

### P07

顺街核实黑石字墙、昊海小门、门岗与高立二千的产权和遮挡关系，避免把不同院门拼成同一入口。

### P08

修伸缩门收纳、轮组、岗亭尖角、玻璃和机箱，复核无障碍通行及人行道红线。无法确认的铭牌留白。

### P09

对齐院内坡脚、台阶、铺装分块、挡墙端点和两侧围栏，抽查沿坡标高。明确道路层的停车冲突另交协调端。

### P10

针对 Ref_SD_03_axis 右侧及东望，使用反向图定位五层红砖楼，核对首层店面、围墙退距、建筑体量和缺失植被遮挡。

### P11

复核对街几个连续入口的变化、体块间隙和首层细节。只修有证据的实体围墙，公共树列、信号臂和白栏另记坐标。

### P12

依据 H02-LJ 正反图建六街角楼关系图，复核弘源首著与研华科技的前后遮挡、玻璃楼角和基座高度。

### P13

对自主创新大厦暖色墙、街角退界、入口栏墙端柱与转折体量做侧视校验，区分地块边界和镜头裁切。

### P14

用 H02-CX 和 H02-TC 复核创业路方向的园区入口与街角。实创方向只提交地标和重复几何的坐标，不动跨区楼体。

### P15

沿五街进出与信息路南北向检查连续视差，核对全部原车占地、门岗和道闸的间距以及临界体块的接地，消除近距离漏面。

### P16

以最差回看视角重新筛选方案，保留两栋楼的可辨间隔，记录五街 gate 试线静态车命中与跨四街去重建议。

## 开始和中断恢复

以下命令均在工程根目录执行。start 只在缺少源码时复制归档，会核对第二轮哈希。先读 status，检查 overlay/landmark.py、steps 与 probes。存在编辑就继续，不能用零回放覆盖修改。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool status 7
python -B -X utf8 $tool start 7
```

在尚未改动的首次启动做一次 zero，打开 index.html 核实 changed 为空。若已有成功 zero 则跳过。如果中断只留下不完整的目录，用 zero02 等新名字。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 7 zero
```

在 holdout.json 用数组登记至少两个新留验相机，每个含 id、eye、target、hfov、frame_wh。坐标使用本地块原世界 ENU。新眼位与原相机、02 的留验以及新诊断相机各相隔至少 1 米，建议 5–10 米以上。不渲染、不调模，交给 1 号留验。实测或估算诊断机位另存 diagnostic.json 数组，id 以 Test03_ 起头，字段同上，可额外填 reference 为已合格且同地块的补拍编号。reuse 指向原编号。不能用留验角度改名充诊断。

## 每项的工作与保存

1. 先从私有图库和采集端清单逐张打开实景。对照 E:/AutoSim2-input/BJ03/polish/ 下的 01、01-agent6、02-agent6 和 03-agent6。每个主要构件至少核对两个独立站位，用画宽、画高占比或遮挡次序记录三个可重复定位的固定物。比较正反向、拍摄方向、季节、站位、视场及临时遮挡。严禁用原图作贴图或训练。补拍页面仍在写入时跳过这一条，过几项再看。
2. 先修会改变建筑识别的轮廓与门廊进深，再做材料分组与小件。争议体量做不同参数试样并保留相同相机，不靠移镜头、挡树、删车换取改善。至少一组从不同车道连续行驶的相机用同一高度和视角。对看不清的部位列参数适用范围，避免编造商标和店名。
3. 有改动就用唯一英文或数字修订名跑 probe。比较最差反向、主视图和受影响的近景，打开原尺寸图。每个 probes/<修订>/ 中都保留完整源码、两套投影、checks.json 和页面，先验后选。出现退步就用上个合格快照制作新修订，保留失败样本。摄像机或新增证据变化后重拍。CPU 投影不含完整树车与透明效果，不能宣称正式验收通过。
4. 每项结束在 evidence.md 追加该项读数、图号、假设、淘汰方案、选择理由和最差视角；未核实项写 requests.md。用 mark 保存一个不可覆盖的阶段记录。adopt 表示本项有可见改进，keep 表示复测后有理由保留，blocked 写具体阻塞并继续。未修改时可引用最近一次与当前源码一致的合格修订。禁止用 16 个无内容的 mark 代替建模。下列命令仅示范格式，请替换修订、阶段码和观察。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 7 p03a
python -B -X utf8 $tool mark 7 P03 p03a adopt "填入实际对照图号、量值、改善和剩余偏差"
python -B -X utf8 $tool status 7
```

5. 发现中断时，先看 status 中的 remaining、last_probe、matching 和 incomplete。优先检查未保存的工作，不重做已完成阶段，不删除旧目录。若之前 blocked 的项后来得到证据，追加带时间的补验和新修订，保留原记录，在交接里注明已解决。

## 交付

复查所有原图和反向图、路径覆盖、误差和碰撞，把最后选定源码保存在 overlay/landmark.py。最后一次探针要覆盖全部正式、诊断和新增相机。保留 evidence.md、requests.md（无需求也写明）、report.md、handoff.json。报告包括每项结果、未解决问题、耗时和真人辨识待测。handoff.json 至少含 job 为 shangdi-five，agent 为 7，revision 为最终探针名，candidate_sha256 为当前源码摘要，以及函数、受影响批次、实景来源、诊断、留验、疑点和重跑命令。以下用 final01 示范。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 7 final01
python -B -X utf8 $tool status 7
python -B -X utf8 $tool finish 7 final01
```

用最后的 SHA 填好 handoff.json 再执行 finish。程序主要验证记录、哈希、留验隔离及相机。交付自行检查肉眼结果和性能。验证完成才写 ready.md。若仍阻塞则写 blocked.md 并指明已完成与未完成项。只给用户一次汇总，不派下一批。
