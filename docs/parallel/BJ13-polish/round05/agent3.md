# Agent 3 · 太阳宫凯德

[启动页](start.html) · [任务总表](README.md) · [第四轮问题图](review.md) · [第四轮合并报告](../../04/agent1/report.md)

你是 Agent 3，负责太阳宫凯德。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent3.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。优先核大屏转角与地铁 C 口、低翼与后塔，保住北门台阶和箱体。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent3/taiyanggong/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

## 先打开这些角度

- **太阳宫凯德**　[转角大屏](../../04/agent1/index.html#C09/Review_C09_KD_R) · [C 口与停车带](../../04/agent1/index.html#C09/Check_Q35_CE_R) · [低翼与后塔](../../04/agent1/index.html#C09/Check_Q35_EL_R) · [北侧门](../../04/agent1/index.html#C09/Test04_Q35_NW_F) · [经过](../../04/agent1/index.html#C09/Run04_F4) · [回望](../../04/agent1/index.html#C09/Run04_R1)

## 第四轮起点

只读 [验收源码](../../04/agent1/accepted/taiyanggong/landmark.py)、[上一轮本组报告](../../04/agent3/taiyanggong/report.md)及同目录 evidence.md、requests.md、handoff.json。只改商城、C 口、门廊与已建楼座。树带、停车、路面及挡墙缺口归 1 号。 同步读 [第 5 号取证单](agent5.md)，每两组和交付前检查 05/agent5/notes/，新增原图查 E:/AutoSim2-input/BJ03/polish/05-agent5/。缺图按已有证据先做。禁止打开盲测留验来调模。

~~~powershell
$t = 'outputs/beijing_polish/05/dispatch/tools/beijing_polish05.py'
python -B -X utf8 $t status 3
python -B -X utf8 $t cameras 3
python -B -X utf8 $t start 3
# 仅在首次未改动时执行
python -B -X utf8 $t preview 3 zero01 Review_C09_KD_R Check_Q35_CE_R Check_Q35_EL_R
~~~

start 只复制不存在的源码。已有进度时核 SHA 和 progress.md，续做未完项。零改动应 changed 为空。按 [逐栋还原方法](../../../../docs/parallel/BJ13-polish/building-method.md) 在 evidence.md 先列至少三条可核的关系。分开公共层、机位误差与几何问题。诊断位只能另写本目录 diagnostic.json，沿用 04 单张相机字段，id 以 Test05_ 开头，不覆盖原位。reference 只能填本段已登记的旧原图编号，新增实拍另在 evidence.md 配对，由 1 号登记。没有证据的构件不能靠猜补满。

## 八组连续任务

### 1

按主路、辅路、太阳宫南街、近台地分组。对 Review_C09_KD_R、Test03_Q25_KD_R、Check_Q35_CE_F/R、Eval_CE_F 比较路缘、消失点与角柱。Eval 退远约 26 米，不能用来直接推楼高。

### 2

用 KA、Q25-KD、C09-KD 正反重测屏框两侧竖边、角柱和首层退进。单独试屏柜朝向与折角连贯，不改广告文案来代替结构。

### 3

查大屏下悬挑、门廊净空、第一根柱与相邻店面。用 Ref_TYG_02_facade 和 Test04_Q35_NW_F 反查玻璃后墙、竖肋深度、侧门暗部与反光带断点。

### 4

沿 C 口靠街檐角至商场侧门追踪。对比 Check_Q35_CE_F/R、Check_Q35_EL_F/R 和 CP，核地铁口顶棚、侧板、基座、阶梯、入口的相互遮挡。停车、树带与路缘断口只报坐标。

### 5

比较 EL 两向和 Test04_Q35_SH_F/R，单独验证低翼末跨、后塔首露边与高低檐转折。用街口远景反证，若只有估位支持不要整体移动塔身。

### 6

复查 Road04_Q35_NW_R 和 PX 的双配电箱基座、短篱间隙、北侧主阶与南翼台阶。按 04 实测台阶而非旧估位，核第一级和最后一级接地。原 Test04_Q35_NW_R 落篱仅诊断。

### 7

检查已建对街楼体与裙楼遮挡、主路过街前后的角楼露边。只调模块内能被独立两站确认的已有体块。y=7000 北接归 1 号，严禁补建外区楼群。

### 8

以 KD、CE、EL、NW、SH 和 Review_Q01_C09_R 做反向复核，保留 509 遮挡。交角柱、屏、亭、后塔定位表和请求单，注明区分开来仍需见到哪一段停车带。

## 交付

每轮修改取唯一版本名，打开投影页同实景对照。至少查沿路、侧向和回望，留反例。不以投影差异多少判好坏。CPU 几何投影不能证明材质、公共遮挡或行车可用。最后一次全量须不传机位列表，版本名已有就换号。

~~~powershell
python -B -X utf8 $t preview 3 trial01 Review_C09_KD_R Check_Q35_CE_R Check_Q35_EL_R
python -B -X utf8 $t preview 3 final01
# 补齐报告后验签交接
python -B -X utf8 $t finish 3 final01
~~~

逐组更新 progress.md，交 evidence.md、requests.md、report.md、overlay、整套 probes。写明每项实景号、相机、可量化的变化、反例、最弱正反向、未改原因、实际耗时和需 1 号复查的坐标区间。finish 后核对 handoff.json 再写 ready.md。已有交接记录不能覆盖，后续修订先保留原快照。无收益允许交保留基准的结论，不可为了制造差异强行改模。

全部任务以原范围内的真实结构和遮挡为准。每项记录证据、判断、文件与下一项，缺证保留原件。不要等待回信或中途反复询问。不能靠贴照片、放大地名、删车删树、裁图、移正式相机或复制邻区来提高辨识度。

