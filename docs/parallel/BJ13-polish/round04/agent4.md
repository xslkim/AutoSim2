# Agent 4 · 和义农场快速公交

[启动页](start.html) · [共同目标](README.md) · [第三轮复核](../../03/agent1/report.md)

你是 Agent 4，负责和义农场快速公交。在 E:/AutoSim2 先读 outputs/beijing_polish/04/dispatch/agent4.md 和 outputs/beijing_polish/03/agent1/report.md，再按工单连续执行全部 8 组。只精修原有地段，绝不扩大范围。目标是熟悉此处的人看到无提示街景截图能一眼认出具体地点。

优先复核站台雨棚三跨假设，再校准票亭、坡道、天桥关系。只改 landmark.py 中岛站、桥及本模块已有构件。

仅写 outputs/beijing_polish/04/agent4/nanyuan-brt/。不改旧交付，不做 Git 写操作，不启动其他 Agent。禁止 Blender、UE、正式组装和修改公共层。

## 实际起点和命令

从 `outputs/beijing_polish/03/agent4/nanyuan-brt/overlay/` 接第三轮候选，读该目录上一级的 report.md、evidence.md、requests.md、handoff.json 及最终 probes。冻结文件由 [seeds.json](seeds.json) 指定。用 [第三轮三栏](../../03/agent1/index.html#F01/Eval_SG_F) 查看完整街景，按 [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md) 检查。03/agent1/added.json 中 Eval 为估位诊断，不代表实测。原留验不用于调模，新留验由 1 号单独登记。

```powershell
$tool = 'outputs/beijing_polish/04/dispatch/tools/beijing_polish04.py'
python -B -X utf8 $tool status 4
python -B -X utf8 $tool start 4
python -B -X utf8 $tool preview 4 zero01 Eval_SG_F Eval_SG_R Test03_Q25_BK_R
```

start 只在无文件时复制。首次核零改动，若已修改直接续做，禁止回写旧版本。只编辑自己的 overlay/landmark.py。每次变化用唯一版本名，先选关键机位小范围验证，至少每完成两组再查一次反向或远景。所有对照需实际打开看，量化固定物横向位置、宽度或遮挡顺序，记录相机和证据编号。不要追求修改数量。必要时在本目录 diagnostic.json 新增 Test04_ 开头的相机，格式沿用 03，reference 仅取同地段旧配对或 03 新图 ID。禁止覆盖旧机位。新增实景可另列对照。

```powershell
python -B -X utf8 $tool preview 4 trial01 Eval_SG_F Eval_SG_R Test03_Q25_BK_R
# 完成全部组后，不带机位列表跑全量。若版本已存在换新名。
python -B -X utf8 $tool preview 4 final01
python -B -X utf8 $tool finish 4 final01
```

几何投影不证明全街交通、材质和遮挡。交接前查 `outputs/beijing_polish/04/agent5/` 的证据结论，未到不等。交付 progress.md、evidence.md、requests.md、report.md、源码与全量 probes。报告指出最强和最弱的两个方向、反例、试验结果、未改原因、实际耗时。finish 写 handoff.json 后补 ready.md。新版本需要先把本人的旧交接记录留档。对任何未解决的固定物、公共道路问题提供坐标，不在楼层重建。

## 八组连续任务

### 1

打开 Q35-SG-F/R 原图、Eval_SG_F/R、Q25-BK 与 Q25-BR。Q35 侧视可数四个竖向位置，现 col_ys 为 (-0.60,8.10,16.80)。标注近排、远排和杆件，辨认是否同一顶棚。

### 2

以票亭、站台端部和天桥为参照，比三排两跨与四排三跨假设。分别试总长不变与柱距近似不变，检查端挑、蓝栏开口及两端坡道，留各向反例。证据不足不直接加一跨。

### 3

确认后再调整黄梁、出屋面柱头、挑檐比例、檐下灰带和蓝色裙板。以站台侧视和斜视同时能读清柱列为准，保留车辆净空。

### 4

用 Q35-ST 正反查票亭、雨棚末端、阶梯、缓坡之间的空隙，避免亭体与楼梯穿插。对比 Q35-RP 的沿路视角，区分坡道与天桥。

### 5

用 Q25-BR 与 F01-BR 核桥面净高、桥头暗墙、梯道落点与栏杆透空率。电车、接触网和信号横杆只检查已有负责部分，避免双杆。

### 6

回看 Review_Q01_F01_R 与 Test02_Q01_F01_R_WestMain 区分主辅路；逐帧复查 Test03_Drive。列出南鼻绿岛、西白栏和桥下斑马线坐标，交 1 号。

### 7

用 Q35-JM、WL、TL 检查地块内既有墙楼和远处道口是否保持正确轮廓。只修能从站点和来向看到、且确定在边界内的缺口。电杆、乔木需求另记。

### 8

输出柱位对照图、支持与反对证据、选定结构、净空风险及最容易被误认成普通快速公交的画面。路面、车辆和信号逻辑只读。

## 续跑规则

每组写 progress.md，列证据、选择、文件和下一步。冲突未解先保留原模型，继续独立工作。每两组检查一次相关窗口已落盘的证据，收尾再看一次。不要等待、重复造图拖时间或每项停下确认。无可做事项时列具体阻塞及复现方式。禁止靠新增地块、放大地名、加提示牌、删车、裁图和挪相机提高辨识度。

