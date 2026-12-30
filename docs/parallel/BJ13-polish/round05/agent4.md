# Agent 4 · 和义南站与天桥

[启动页](start.html) · [任务总表](README.md) · [第四轮问题图](review.md) · [第四轮合并报告](../../04/agent1/report.md)

你是 Agent 4，负责和义南站与天桥。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent4.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先处理过桥后认不出地点的红楼和桥梯，再核站台端、铁路墙与道口。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent4/nanyuan-brt/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

## 先打开这些角度

- **和义南站**　[桥底与桥梯](../../04/agent1/index.html#F01/Test03_Q25_BR_R) · [蓝框与引坡](../../04/agent1/index.html#F01/Test04_Q35_ST_R) · [沿街红楼](../../04/agent1/index.html#F01/Review_F01_BR_F) · [道口来向](../../04/agent1/index.html#F01/Test04_Q35_TL_F) · [经过](../../04/agent1/index.html#F01/Run04_F4) · [回望](../../04/agent1/index.html#F01/Run04_R3)

## 第四轮起点

只读 [验收源码](../../04/agent1/accepted/nanyuan-brt/landmark.py)、[上一轮本组报告](../../04/agent4/nanyuan-brt/report.md)及同目录 evidence.md、requests.md、handoff.json。只改既有岛站、天桥、所属沿街楼及铁路墙体等本模块物件。路面、护栏、车辆、树列归 1 号。 同步读 [第 5 号取证单](agent5.md)，每两组和交付前检查 05/agent5/notes/，新增原图查 E:/AutoSim2-input/BJ03/polish/05-agent5/。缺图按已有证据先做。禁止打开盲测留验来调模。

~~~powershell
$t = 'outputs/beijing_polish/05/dispatch/tools/beijing_polish05.py'
python -B -X utf8 $t status 4
python -B -X utf8 $t cameras 4
python -B -X utf8 $t start 4
# 仅在首次未改动时执行
python -B -X utf8 $t preview 4 zero01 Test03_Q25_BR_R Test04_Q35_ST_R Review_F01_BR_F
~~~

start 只复制不存在的源码。已有进度时核 SHA 和 progress.md，续做未完项。零改动应 changed 为空。按 [逐栋还原方法](../../../../docs/parallel/BJ13-polish/building-method.md) 在 evidence.md 先列至少三条可核的关系。分开公共层、机位误差与几何问题。诊断位只能另写本目录 diagnostic.json，沿用 04 单张相机字段，id 以 Test05_ 开头，不覆盖原位。reference 只能填本段已登记的旧原图编号，新增实拍另在 evidence.md 配对，由 1 号登记。没有证据的构件不能靠猜补满。

## 八组连续任务

### 1

并看 Review_F01_BR_F、Ref_S16_axis、Test03_Q25_BR_R 与 RP_F/R，标清站台、近桥墩、东梯、第一幢红楼和街边铺面的先后。分清逆光、桥梁和车辆造成的遮挡。

### 2

对 _build_pedestrian_overpass_and_signs 核梁底、帽梁、梯道侧封、平台和坡脚接缝。先测 BR 正反向和 BT，再决定哪一段厚度影响轮廓，保持桥跨、道路、通行净空。

### 3

核天桥两侧已建红楼同一山墙、窗台、阳台与裙房。只在有证据的一面调整 _build_residential_slab 调用或增加局部变体，避免给整排楼加相同店招。相邻楼须保持原边界。

### 4

用 RE 与过桥出画后方向检查首层退进、卷帘门或铺面、檐下暗带和墙脚。实景无法看清的楼层、停车与路树位置列给 1 号。禁止复制建筑延长街墙。

### 5

用 Eval_SG_F、Test04_Q35_SG_F/R、ST_R 复核四根中柱三跨、蓝框入口、票亭三窗、黄梁及坡道。保留已验四柱，不重新假设双排，方位差先由独立机位检查。

### 6

用 Q25-BK-F/R 与 Q35-ST-F/R 校验票亭和桥梯暗面。保留公交遮挡。将调整影响电车、接触线和白栏的位置报给 1 号，不能挪车或重铺道路。

### 7

用 Test04_Q35_JM_R、WL_F、TL_F 和原铁路道口对照，核西侧墙体分段、端柱、信号基座、架线路径和退让。保留真实断口，只改现有物件，缺树列与分隔带报 1 号。

### 8

全量比较 BR、RP、ST、SG、JM、TL 双向和 04 连看。逐项记出画后还能看到的两类固定物、最不利遮挡和最小净空风险。对无改动证据的站台构件明确保留。

## 交付

每轮修改取唯一版本名，打开投影页同实景对照。至少查沿路、侧向和回望，留反例。不以投影差异多少判好坏。CPU 几何投影不能证明材质、公共遮挡或行车可用。最后一次全量须不传机位列表，版本名已有就换号。

~~~powershell
python -B -X utf8 $t preview 4 trial01 Test03_Q25_BR_R Test04_Q35_ST_R Review_F01_BR_F
python -B -X utf8 $t preview 4 final01
# 补齐报告后验签交接
python -B -X utf8 $t finish 4 final01
~~~

逐组更新 progress.md，交 evidence.md、requests.md、report.md、overlay、整套 probes。写明每项实景号、相机、可量化的变化、反例、最弱正反向、未改原因、实际耗时和需 1 号复查的坐标区间。finish 后核对 handoff.json 再写 ready.md。已有交接记录不能覆盖，后续修订先保留原快照。无收益允许交保留基准的结论，不可为了制造差异强行改模。

全部任务以原范围内的真实结构和遮挡为准。每项记录证据、判断、文件与下一项，缺证保留原件。不要等待回信或中途反复询问。不能靠贴照片、放大地名、删车删树、裁图、移正式相机或复制邻区来提高辨识度。

