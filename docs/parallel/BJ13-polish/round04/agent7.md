# Agent 7 · 上地五街与六街口

[启动页](start.html) · [共同目标](README.md) · [第三轮复核](../../03/agent1/report.md)

你是 Agent 7，负责上地五街与六街口。在 E:/AutoSim2 先读 outputs/beijing_polish/04/dispatch/agent7.md 和 outputs/beijing_polish/03/agent1/report.md，再按工单连续执行全部 8 组。只精修原有地段，绝不扩大范围。目标是熟悉此处的人看到无提示街景截图能一眼认出具体地点。

先查六街口蓝玻璃楼的地块归属，再修五街对街、门岗及两栋主楼。只改 landmark.py 本地块构件。

仅写 outputs/beijing_polish/04/agent7/shangdi-five/。不改旧交付，不做 Git 写操作，不启动其他 Agent。禁止 Blender、UE、正式组装和修改公共层。

## 实际起点和命令

从 `outputs/beijing_polish/03/agent7/shangdi-five/overlay/` 接第三轮候选，读该目录上一级的 report.md、evidence.md、requests.md、handoff.json 及最终 probes。冻结文件由 [seeds.json](seeds.json) 指定。用 [第三轮三栏](../../03/agent1/index.html#H02/Eval_LT_F) 查看完整街景，按 [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md) 检查。03/agent1/added.json 中 Eval 为估位诊断，不代表实测。原留验不用于调模，新留验由 1 号单独登记。

```powershell
$tool = 'outputs/beijing_polish/04/dispatch/tools/beijing_polish04.py'
python -B -X utf8 $tool status 7
python -B -X utf8 $tool start 7
python -B -X utf8 $tool preview 7 zero01 Eval_LT_F Eval_LT_R Test03_Q36_RC_F
```

start 只在无文件时复制。首次核零改动，若已修改直接续做，禁止回写旧版本。只编辑自己的 overlay/landmark.py。每次变化用唯一版本名，先选关键机位小范围验证，至少每完成两组再查一次反向或远景。所有对照需实际打开看，量化固定物横向位置、宽度或遮挡顺序，记录相机和证据编号。不要追求修改数量。必要时在本目录 diagnostic.json 新增 Test04_ 开头的相机，格式沿用 03，reference 仅取同地段旧配对或 03 新图 ID。禁止覆盖旧机位。新增实景可另列对照。

```powershell
python -B -X utf8 $tool preview 7 trial01 Eval_LT_F Eval_LT_R Test03_Q36_RC_F
# 完成全部组后，不带机位列表跑全量。若版本已存在换新名。
python -B -X utf8 $tool preview 7 final01
python -B -X utf8 $tool finish 7 final01
```

几何投影不证明全街交通、材质和遮挡。交接前查 `outputs/beijing_polish/04/agent6/` 的证据结论，未到不等。交付 progress.md、evidence.md、requests.md、report.md、源码与全量 probes。报告指出最强和最弱的两个方向、反例、试验结果、未改原因、实际耗时。finish 写 handoff.json 后补 ready.md。新版本需要先把本人的旧交接记录留档。对任何未解决的固定物、公共道路问题提供坐标，不在楼层重建。

## 八组连续任务

### 1

先把 Q36-LT-F/R、Eval_LT_F/R 与 Test03_SD6_Zizhu_Side 并排。白色框边、深蓝横带、弧角与现黄框直角矛盾。用门岗、园区招牌、路缘和邻楼做同栋与异栋两种解释。

### 2

确认同楼才试弧角和退界，先做轮廓后做幕墙，双向复拍。若异楼或不能确定，不换楼不加地块，保留现状并给出坐标与矛盾。不要把五街黄楼跟六街角楼混为一栋。

### 3

用 Q36-RC-F/R 核红墙、门头挑出、门岗和前院进深，补有证据的边框、檐带与首层洞口。成排树木和路边柱归 1 号，提交遮挡图。

### 4

对照 SD_03_facade、SD_detail_02 与 Q06-GL 和 N02-GL 两独立站，校高立二千的屋顶格栅、转角窗、入门退台及围栏开口。原登记同点变焦不算两站。

### 5

核昊海灰色弧窗、五街黄楼与门岗沿路相互遮挡，比较 Test03_SD5_Lane 三帧，检查反向露边。按门卫房与灰楼之间的实际缝隙判断退距。

### 6

H02-CX 先查街口属于四街还是创业路。原 Holdout03_Chuangye_Mid_SWLook 在楼内已作废，另看 Eval_CY_Road。不可削楼迁就镜头，也不将重拍当作独立留验。

### 7

核 gate 停车试线与五街人行带位置，提出车道及树列复拍要求。不得改公共交通、绿化、四街 _build_south_4th_st_tech_complex 或与实创北翼重合范围。

### 8

交同楼判定与反证、首层角部前后图、五街和六街两条接近序列。保留 1 号联合去重所需包络及接口，不把平面不撞车当作相机有效。

## 续跑规则

每组写 progress.md，列证据、选择、文件和下一步。冲突未解先保留原模型，继续独立工作。每两组检查一次相关窗口已落盘的证据，收尾再看一次。不要等待、重复造图拖时间或每项停下确认。无可做事项时列具体阻塞及复现方式。禁止靠新增地块、放大地名、加提示牌、删车、裁图和挪相机提高辨识度。

