# Agent 2 · 清河站西广场

[启动页](start.html) · [任务总表](README.md) · [第四轮问题图](review.md) · [第四轮合并报告](../../04/agent1/report.md)

你是 Agent 2，负责清河站西广场。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent2.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。优先核南引桥对站厅的遮挡、檐下进深和站前低棚，再查发展园与站亭。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent2/shangdi-hub/，只改自己的 overlay/model.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

## 先打开这些角度

- **清河站西广场**　[南侧引桥](../../04/agent1/index.html#H06/Test04_Q36_CY_R) · [站房正面](../../04/agent1/index.html#H06/Test03_Q26_MT_R) · [广场出入口](../../04/agent1/index.html#H06/Test04_Q36_QZ_R) · [园区一侧](../../04/agent1/index.html#H06/Eval_WS_F) · [经过](../../04/agent1/index.html#H06/Run04_F3) · [回望](../../04/agent1/index.html#H06/Run04_R4)

## 第四轮起点

只读 [验收源码](../../04/agent1/accepted/shangdi-hub/model.py)、[上一轮本组报告](../../04/agent2/shangdi-hub/report.md)及同目录 evidence.md、requests.md、handoff.json。只改 build_blocks 及其站房、站亭、已建园区立面和既有高架可见构件。不得改 build_road、build_traffic、build_context 与公共绿化。站亭若归 build_greenery，则将局部函数和建议参数交 1 号，不能让单模块投影冒充已验证。 同步读 [第 6 号取证单](agent6.md)，每两组和交付前检查 05/agent6/notes/，新增原图查 E:/AutoSim2-input/BJ03/polish/05-agent6/。缺图按已有证据先做。禁止打开盲测留验来调模。

~~~powershell
$t = 'outputs/beijing_polish/05/dispatch/tools/beijing_polish05.py'
python -B -X utf8 $t status 2
python -B -X utf8 $t cameras 2
python -B -X utf8 $t start 2
# 仅在首次未改动时执行
python -B -X utf8 $t preview 2 zero01 Test04_Q36_CY_R Test03_Q26_MT_R Eval_WS_F
~~~

start 只复制不存在的源码。已有进度时核 SHA 和 progress.md，续做未完项。零改动应 changed 为空。按 [逐栋还原方法](../../../../docs/parallel/BJ13-polish/building-method.md) 在 evidence.md 先列至少三条可核的关系。分开公共层、机位误差与几何问题。诊断位只能另写本目录 diagnostic.json，沿用 04 单张相机字段，id 以 Test05_ 开头，不覆盖原位。reference 只能填本段已登记的旧原图编号，新增实拍另在 evidence.md 配对，由 1 号登记。没有证据的构件不能靠猜补满。

## 八组连续任务

### 1

在 Test04_Q36_CY_R、Test03_H06_ZY_R、Eval_QZ_F 画出近墩、梁底、站房南檐、地平线的投影顺序。核地面层与道路方向，区分站位偏差和高架本体偏差。

### 2

查 _build_hub_distant_skyline_and_south_overpass 中原匝道和南端转折。只在既有跨度内逐项试梁腹厚度、檐边或墩柱断面，不能改接入道路、高架线路或里程。若站位不符，留给 1 号诊断。

### 3

用 Test03_Q26_MT_F/R 和 Review_H06_QH_F 核大挑檐两端、斜柱落点、柱后第二道玻璃及檐下暗带，分开屋顶外轮廓与站厅深度，保留准确的轮廓。

### 4

查 QZ、NB 与 WK 的石墙、站碑、下沉口、低连廊。按遮挡确定哪个构件该连续到哪根柱，保留真实开口，不能为填空添加无据雨棚。

### 5

核 Test04_Q36_NB_F、Eval_NB_R、Test03_H06_SN_F 的北枢纽白檐、玻璃直梯与匝道折墙，辨清天际缺口。院内不可见部分不建，保留客车通道。

### 6

Eval_WS_F 与 Road04_Q36_WS_R 复核发展园立面真实转折、首层入口和西亭关系。西亭 d=341.5、园区口 d=420.8 是当前基准，不能凭车内原废位移动。核四跨灯箱和通透侧板，公共灯杆、分隔带交 1 号。

### 7

看 Q26-QH 正反、Q36-CY-F/R 和 Run04_F1–F4、R1–R4，逐帧写下进入遮挡时哪一层消失。把影响树带、站名牌、灯杆、白栏的取舍写明方位和坐标，不能复制远南另一座站亭。

### 8

全量投影。至少交正面站房、南引桥及北枢纽三个方向的测量表，指出哪处是未校准机位造成，哪处须整街复拍。保留失败假设与双向回退标准。

## 交付

每轮修改取唯一版本名，打开投影页同实景对照。至少查沿路、侧向和回望，留反例。不以投影差异多少判好坏。CPU 几何投影不能证明材质、公共遮挡或行车可用。最后一次全量须不传机位列表，版本名已有就换号。

~~~powershell
python -B -X utf8 $t preview 2 trial01 Test04_Q36_CY_R Test03_Q26_MT_R Eval_WS_F
python -B -X utf8 $t preview 2 final01
# 补齐报告后验签交接
python -B -X utf8 $t finish 2 final01
~~~

逐组更新 progress.md，交 evidence.md、requests.md、report.md、overlay、整套 probes。写明每项实景号、相机、可量化的变化、反例、最弱正反向、未改原因、实际耗时和需 1 号复查的坐标区间。finish 后核对 handoff.json 再写 ready.md。已有交接记录不能覆盖，后续修订先保留原快照。无收益允许交保留基准的结论，不可为了制造差异强行改模。

全部任务以原范围内的真实结构和遮挡为准。每项记录证据、判断、文件与下一项，缺证保留原件。不要等待回信或中途反复询问。不能靠贴照片、放大地名、删车删树、裁图、移正式相机或复制邻区来提高辨识度。

