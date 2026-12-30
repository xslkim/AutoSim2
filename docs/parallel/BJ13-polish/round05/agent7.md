# Agent 7 · 上地五街、六街与创业路

[启动页](start.html) · [任务总表](README.md) · [第四轮问题图](review.md) · [第四轮合并报告](../../04/agent1/report.md)

你是 Agent 7，负责上地五街、六街与创业路。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent7.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。保住六街蓝玻璃转角，优先修院门、白翼、五街红墙与街口远近层次。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent7/shangdi-five/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

## 先打开这些角度

- **上地五街与六街**　[六街蓝楼](../../04/agent1/index.html#H02/Test04_Q36_LT_F) · [反向掉头岛](../../04/agent1/index.html#H02/Test04_Q36_LT_R) · [五街红墙](../../04/agent1/index.html#H02/Test03_Q36_RC_F) · [四街看创业路方向](../../04/agent1/index.html#H02/Test03_H02_CX_R) · [经过](../../04/agent1/index.html#H02/Run04_F4) · [回望](../../04/agent1/index.html#H02/Run04_R3)

## 第四轮起点

只读 [验收源码](../../04/agent1/accepted/shangdi-five/landmark.py)、[上一轮本组报告](../../04/agent7/shangdi-five/report.md)及同目录 evidence.md、requests.md、handoff.json。只改已有园区建筑、门岗和所属院界。联合去重、绿化、道路、路灯及车辆归 1 号。 同步读 [第 6 号取证单](agent6.md)，每两组和交付前检查 05/agent6/notes/，新增原图查 E:/AutoSim2-input/BJ03/polish/05-agent6/。缺图按已有证据先做。禁止打开盲测留验来调模。

~~~powershell
$t = 'outputs/beijing_polish/05/dispatch/tools/beijing_polish05.py'
python -B -X utf8 $t status 7
python -B -X utf8 $t cameras 7
python -B -X utf8 $t start 7
# 仅在首次未改动时执行
python -B -X utf8 $t preview 7 zero01 Test04_Q36_LT_F Test04_Q36_LT_R Test03_Q36_RC_F
~~~

start 只复制不存在的源码。已有进度时核 SHA 和 progress.md，续做未完项。零改动应 changed 为空。按 [逐栋还原方法](../../../../docs/parallel/BJ13-polish/building-method.md) 在 evidence.md 先列至少三条可核的关系。分开公共层、机位误差与几何问题。诊断位只能另写本目录 diagnostic.json，沿用 04 单张相机字段，id 以 Test05_ 开头，不覆盖原位。reference 只能填本段已登记的旧原图编号，新增实拍另在 evidence.md 配对，由 1 号登记。没有证据的构件不能靠猜补满。

## 八组连续任务

### 1

用 Test04_Q36_LT_F/R、Eval_LT_F/R 和 Test03_H02_LJ_F/R 先看同栋不同站。分开白翼位置、蓝架立柱、院口围墙和近路树，记录转角露出比例与误差。

### 2

核六街蓝玻璃两处弧面半径衔接、白框顶冠和横向百叶侧面。保持改对的朝向，先检查遮挡再改真轮廓，不能用提高蓝色饱和度替代分格。

### 3

用 LC 与 LT 正反核白翼首层、蓝架院门、围墙端柱和车道开口，试门柱位置或进深的单项调整。分隔岛、院外林带、树和信号杆均交 1 号。

### 4

从 Test03_Q36_RC_F/R 校五街红楼窗洞、端墙、院墙转折、透栏和白柱节奏。先找哪些是绿化挡住而非建筑缺失，查模型锥树归属，禁止在建筑层造替代树。

### 5

Ref_SD_03_facade、Ref_SD_detail_02 与 Test_Q06_GL_F/R 同看高立二千，保留门岗、伸缩门与楼顶构架。只调整有实景证据的倒角窗、基座尺度或台阶接地。

### 6

沿 Test_N02_GL_F/R、Test03_H02_CX_F/R 和 Eval_CY_Road 检视白楼深窗、端部暗带和退界。CX 在四街，不能当中段实拍。若 CY 无覆盖只验已有两端，远端露空标为边界。

### 7

查 _build_south_4th_st_tech_complex 与 1 号联合裁切约定。保留 raw_bldg 与 west_hedge 区段标记和低篱、石牌、道闸，不能重做实创或把替身算成独立楼。若有冲突给 1 号留局部坐标，不自行改联合层。

### 8

全量投影并看 04 正反四站，交六街斜看、掉头岛反看、五街西口和创业路最弱角。注明应保留的真实首层遮挡和可由 1 号还原的树带端点。不要使用 Test03_N02_WJ_R 土面机位评价驾驶。

## 交付

每轮修改取唯一版本名，打开投影页同实景对照。至少查沿路、侧向和回望，留反例。不以投影差异多少判好坏。CPU 几何投影不能证明材质、公共遮挡或行车可用。最后一次全量须不传机位列表，版本名已有就换号。

~~~powershell
python -B -X utf8 $t preview 7 trial01 Test04_Q36_LT_F Test04_Q36_LT_R Test03_Q36_RC_F
python -B -X utf8 $t preview 7 final01
# 补齐报告后验签交接
python -B -X utf8 $t finish 7 final01
~~~

逐组更新 progress.md，交 evidence.md、requests.md、report.md、overlay、整套 probes。写明每项实景号、相机、可量化的变化、反例、最弱正反向、未改原因、实际耗时和需 1 号复查的坐标区间。finish 后核对 handoff.json 再写 ready.md。已有交接记录不能覆盖，后续修订先保留原快照。无收益允许交保留基准的结论，不可为了制造差异强行改模。

全部任务以原范围内的真实结构和遮挡为准。每项记录证据、判断、文件与下一项，缺证保留原件。不要等待回信或中途反复询问。不能靠贴照片、放大地名、删车删树、裁图、移正式相机或复制邻区来提高辨识度。

