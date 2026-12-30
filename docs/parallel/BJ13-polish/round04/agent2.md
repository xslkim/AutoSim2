# Agent 2 · 清河站西广场

[启动页](start.html) · [共同目标](README.md) · [第三轮复核](../../03/agent1/report.md)

你是 Agent 2，负责清河站西广场。在 E:/AutoSim2 先读 outputs/beijing_polish/04/dispatch/agent2.md 和 outputs/beijing_polish/03/agent1/report.md，再按工单连续执行全部 8 组。只精修原有地段，绝不扩大范围。目标是熟悉此处的人看到无提示街景截图能一眼认出具体地点。

核对西侧站亭、广场双碑及北枢纽，让沿路来向也能读出站房。只改 model.py 内站房、枢纽与站亭附属构件。

仅写 outputs/beijing_polish/04/agent2/shangdi-hub/。不改旧交付，不做 Git 写操作，不启动其他 Agent。禁止 Blender、UE、正式组装和修改公共层。

## 实际起点和命令

从 `outputs/beijing_polish/03/agent2/shangdi-hub/overlay/` 接第三轮候选，读该目录上一级的 report.md、evidence.md、requests.md、handoff.json 及最终 probes。冻结文件由 [seeds.json](seeds.json) 指定。用 [第三轮三栏](../../03/agent1/index.html#H06/Eval_WS_F) 查看完整街景，按 [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md) 检查。03/agent1/added.json 中 Eval 为估位诊断，不代表实测。原留验不用于调模，新留验由 1 号单独登记。

```powershell
$tool = 'outputs/beijing_polish/04/dispatch/tools/beijing_polish04.py'
python -B -X utf8 $tool status 2
python -B -X utf8 $tool start 2
python -B -X utf8 $tool preview 2 zero01 Eval_WS_F Eval_QZ_F Test03_Q26_MT_R
```

start 只在无文件时复制。首次核零改动，若已修改直接续做，禁止回写旧版本。只编辑自己的 overlay/model.py。每次变化用唯一版本名，先选关键机位小范围验证，至少每完成两组再查一次反向或远景。所有对照需实际打开看，量化固定物横向位置、宽度或遮挡顺序，记录相机和证据编号。不要追求修改数量。必要时在本目录 diagnostic.json 新增 Test04_ 开头的相机，格式沿用 03，reference 仅取同地段旧配对或 03 新图 ID。禁止覆盖旧机位。新增实景可另列对照。

```powershell
python -B -X utf8 $tool preview 2 trial01 Eval_WS_F Eval_QZ_F Test03_Q26_MT_R
# 完成全部组后，不带机位列表跑全量。若版本已存在换新名。
python -B -X utf8 $tool preview 2 final01
python -B -X utf8 $tool finish 2 final01
```

几何投影不证明全街交通、材质和遮挡。交接前查 `outputs/beijing_polish/04/agent6/` 的证据结论，未到不等。交付 progress.md、evidence.md、requests.md、report.md、源码与全量 probes。报告指出最强和最弱的两个方向、反例、试验结果、未改原因、实际耗时。finish 写 handoff.json 后补 ready.md。新版本需要先把本人的旧交接记录留档。对任何未解决的固定物、公共道路问题提供坐标，不在楼层重建。

## 八组连续任务

### 1

以 Q26-MT、Q26-QH、H06-GJ 与 Eval_WS_F、Eval_QZ_F、Eval_NB_R 重建东西两侧沿路顺序。用护栏端、灯笼杆和车口定位，画出遮挡次序。不要从对岸复制造第二套东侧站亭。

### 2

从 Q36-WS-F/R 分辨西侧站亭与园区车口前后关系。核四格遮棚是否连续及端部，检查原 SDE_WEST_SB 沿路位置。仅当两个独立站位支持才改变距离，旧估位保留。

### 3

将目标位置、旧位置和备选位置在东西两车道南中北六帧比较。记录最接近时何处遮挡斜柱、灯杆、入口，淘汰只适合正面的解。

### 4

从 Q36-QZ-F/R 定双竖碑、下沉口边缘、站房基座在画面里的高差和重叠，先做轮廓再做台阶，标出白栏缺口交 1 号。

### 5

固定 Test03_Q26_MT_F/R 的屋檐及柱脚参照，复核从西北侧看挑檐厚度、斜柱读数和站厅通透带。保留已成立的浅翼形。

### 6

按 Q36-NB-F/R 和 H06-ZY 复核北侧公交口、玻璃竖井、坡道转折、桥下门厅的层次，避免将站房与北部换乘设施连成一堵墙。

### 7

用 Q36-CY 和 H06-SN 检查从桥下、四街方向为何不见车站。只修原地块有证据的体量与遮挡，桥路公共层开单，保留不可见的真实情况。

### 8

核对两批 blocks 和 greenery，除站亭构件外不改公共植被、build_road、build_traffic、build_context。输出两侧顺序表、站亭定位可信区间、正反及远景退化清单。

## 续跑规则

每组写 progress.md，列证据、选择、文件和下一步。冲突未解先保留原模型，继续独立工作。每两组检查一次相关窗口已落盘的证据，收尾再看一次。不要等待、重复造图拖时间或每项停下确认。无可做事项时列具体阻塞及复现方式。禁止靠新增地块、放大地名、加提示牌、删车、裁图和挪相机提高辨识度。

