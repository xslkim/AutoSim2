# Agent 3 · 太阳宫凯德与周边楼群

[返回启动页](start.html) · [第三轮分工](README.md) · [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)

工程根目录为 E:/AutoSim2，分支 main，交接提交 29ee39d。只读查看 git --no-optional-locks status -sb。独占写入 `outputs/beijing_polish/03/agent3/taiyanggong/`。不可覆盖他人的文件。不操作 Git、不改旧交付、不启动 UE、Blender 或其他 Agent。不接旧派单、签名或其他窗口。1 号负责正式组装、道路联检和引擎验收。此单按现有 BJ13 地块范围执行。

## 从哪里接

只改副本 landmark.py 内凯德、后塔、地铁出入口、沿街商业、蓝色退台翼、周边楼群。不动 street、env_traffic、车辆和地块边界。保持所有橱窗检查标记与父模块接口。

实景清单包含 TYG_02_axis、TYG_02_facade、C09-KD、Q01-C09、C09-NE，Q25-KD-F/R 已到，继续补读 Q25-YJ。C09-BY 和 C09-HK 是 2019 年图，须区分 2022 年变化。对应 5 号。

上轮为 outputs/beijing_polish/02/agent3/taiyanggong/，最后版本 detail03。读 report.md、handoff.json、requests.md、evidence.md、holdout.json，以及 [最后投影](../../02/agent3/taiyanggong/probes/detail03/index.html)。对照 [第一轮全街双引擎](../../01/agent1/review/index.html) 了解既有树车遮挡，但它和第二轮模型不是同一版本。查看实际道路坐标、有效源码顺序和原始相机。

## 这是一项连续工作

按下表从 P01 一直做到 P16。每个阶段有多个构件或对照实验，按一整晚乃至更长的工作量安排。以实际证据和质量为结束条件，不靠等待、反复空跑或随意添加细节拉长时间。不要每完成一个小组就停下来问用户。某处证据不足、采集未到或单项失败，先记录可复现问题，继续无依赖项，每四项及交接前重新检查。仅当剩余全部工作均有具体障碍，或本单全部完成才收尾。

### P01

复核路口斜切角两端、屏幕下角、地铁口、辅路缘石与两座后塔的相对位置。按年份分开地标与临时广告。

### P02

比较登记 86° 和估算约 101.5° 的投影差，同站只分离焦距误差。核对 Review_C09_KD_R 避车机位偏移和 Q01-C09 的换站关系。

### P03

对东翼、北翼、主裙房与两塔做至少三组独立参数试验，记录天空缝、屋顶露头和转角宽度，反向图优先淘汰不符组合。

### P04

处理东北写字楼顶冠与主楼切角接缝，在低眼位、辅路远端、过街回望检查顶冠露头，保留不能确定的进深区间。

### P05

沿街核验斜切角跨数、挑檐底部、转折收口和退台缝，消掉与直段幕墙重复面。恢复材质分区和支撑结构。

### P06

用近距离及远端侧视对照大屏箱体进深、边条、角部和下方维护暗槽。只做原创几何和低亮示意，记录引擎复核项。

### P07

先看 Q25-KD-R。以三根通高石柱为假设复核屏下两跨，区分东北侧落地橱窗和中间主门厅，核验石柱外皮至双组玻璃门的实际退深与深色吊顶。

### P08

先看 Q25-KD-F。按现场台阶、次入口、两台配电箱、横纹方柱和折板雨篷找侧门。再逐跨修南翼店铺与内退后墙，shop_check 复测全部六处橱窗，尤其第六处。

### P09

按新证据比较北翼入口、主入口与侧门的透空比例、换层横梁和店招带宽。保留非营业空白面。

### P10

核验 C 口玻璃亭与商场柱廊、前场台阶和公交站位关系。修地下出口遮挡与顶棚厚度，交通调整留给 1 号。

### P11

沿 C09-NE 复核蓝色退台翼与东向石材基座、写字楼角窗、玻璃肋和后退塔体，用路口盲侧防止穿模。

### P12

复核南侧酒店底座和高楼，从南看与向南回看分别拟合露出量。年代不一致时只继承稳定体量。

### P13

沿北侧街墙核验联通灰楼、临街开口、围合拐角和后方住宅窗墙节奏。检查边界楼背面与相邻地块是否重复。

### P14

用旧公交与绿篱轮廓做只读遮挡推演，分别记录 509 公交、停止线、门廊和屏幕关系，保持固定车辆。

### P15

从主路和辅路各做一条连续相机序列，检查转角跳变、背板漏光、招牌悬空、近大远小和首层被遮挡。

### P16

复核最差逆向图与街角近景，回退只改善单角度的方案。核验边界、重复面、玻璃、橱窗和画面面数开销，交付材质与交通疑点。

## 开始和中断恢复

以下命令均在工程根目录执行。start 只在缺少源码时复制归档，会核对第二轮哈希。先读 status，检查 overlay/landmark.py、steps 与 probes。存在编辑就继续，不能用零回放覆盖修改。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool status 3
python -B -X utf8 $tool start 3
```

在尚未改动的首次启动做一次 zero，打开 index.html 核实 changed 为空。若已有成功 zero 则跳过。如果中断只留下不完整的目录，用 zero02 等新名字。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 3 zero
```

在 holdout.json 用数组登记至少两个新留验相机，每个含 id、eye、target、hfov、frame_wh。坐标使用本地块原世界 ENU。新眼位与原相机、02 的留验以及新诊断相机各相隔至少 1 米，建议 5–10 米以上。不渲染、不调模，交给 1 号留验。实测或估算诊断机位另存 diagnostic.json 数组，id 以 Test03_ 起头，字段同上，可额外填 reference 为已合格且同地块的补拍编号。reuse 指向原编号。不能用留验角度改名充诊断。

## 每项的工作与保存

1. 先从私有图库和采集端清单逐张打开实景。对照 E:/AutoSim2-input/BJ03/polish/ 下的 01、01-agent6、02-agent5 和 03-agent5。每个主要构件至少核对两个独立站位，用画宽、画高占比或遮挡次序记录三个可重复定位的固定物。比较正反向、拍摄方向、季节、站位、视场及临时遮挡。严禁用原图作贴图或训练。补拍页面仍在写入时跳过这一条，过几项再看。
2. 先修会改变建筑识别的轮廓与门廊进深，再做材料分组与小件。争议体量做不同参数试样并保留相同相机，不靠移镜头、挡树、删车换取改善。至少一组从不同车道连续行驶的相机用同一高度和视角。对看不清的部位列参数适用范围，避免编造商标和店名。
3. 有改动就用唯一英文或数字修订名跑 probe。比较最差反向、主视图和受影响的近景，打开原尺寸图。每个 probes/<修订>/ 中都保留完整源码、两套投影、checks.json 和页面，先验后选。出现退步就用上个合格快照制作新修订，保留失败样本。摄像机或新增证据变化后重拍。CPU 投影不含完整树车与透明效果，不能宣称正式验收通过。
4. 每项结束在 evidence.md 追加该项读数、图号、假设、淘汰方案、选择理由和最差视角；未核实项写 requests.md。用 mark 保存一个不可覆盖的阶段记录。adopt 表示本项有可见改进，keep 表示复测后有理由保留，blocked 写具体阻塞并继续。未修改时可引用最近一次与当前源码一致的合格修订。禁止用 16 个无内容的 mark 代替建模。下列命令仅示范格式，请替换修订、阶段码和观察。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 3 p03a
python -B -X utf8 $tool mark 3 P03 p03a adopt "填入实际对照图号、量值、改善和剩余偏差"
python -B -X utf8 $tool status 3
```

5. 发现中断时，先看 status 中的 remaining、last_probe、matching 和 incomplete。优先检查未保存的工作，不重做已完成阶段，不删除旧目录。若之前 blocked 的项后来得到证据，追加带时间的补验和新修订，保留原记录，在交接里注明已解决。

## 交付

复查所有原图和反向图、路径覆盖、误差和碰撞，把最后选定源码保存在 overlay/landmark.py。最后一次探针要覆盖全部正式、诊断和新增相机。保留 evidence.md、requests.md（无需求也写明）、report.md、handoff.json。报告包括每项结果、未解决问题、耗时和真人辨识待测。handoff.json 至少含 job 为 taiyanggong，agent 为 3，revision 为最终探针名，candidate_sha256 为当前源码摘要，以及函数、受影响批次、实景来源、诊断、留验、疑点和重跑命令。以下用 final01 示范。

```powershell
$tool = 'outputs/beijing_polish/03/dispatch/tools/beijing_polish_long.py'
python -B -X utf8 $tool probe 3 final01
python -B -X utf8 $tool status 3
python -B -X utf8 $tool finish 3 final01
```

用最后的 SHA 填好 handoff.json 再执行 finish。程序主要验证记录、哈希、留验隔离及相机。交付自行检查肉眼结果和性能。验证完成才写 ready.md。若仍阻塞则写 blocked.md 并指明已完成与未完成项。只给用户一次汇总，不派下一批。
