# Agent 3 · 太阳宫凯德

[启动页](start.html) · [共同目标](README.md) · [第三轮复核](../../03/agent1/report.md)

你是 Agent 3，负责太阳宫凯德。在 E:/AutoSim2 先读 outputs/beijing_polish/04/dispatch/agent3.md 和 outputs/beijing_polish/03/agent1/report.md，再按工单连续执行全部 8 组。只精修原有地段，绝不扩大范围。目标是熟悉此处的人看到无提示街景截图能一眼认出具体地点。

先校正侧门和地铁口的站位，再修入口、台阶与双塔。只改 landmark.py 已有商城、出入口及本地块沿街建筑。

仅写 outputs/beijing_polish/04/agent3/taiyanggong/。不改旧交付，不做 Git 写操作，不启动其他 Agent。禁止 Blender、UE、正式组装和修改公共层。

## 实际起点和命令

从 `outputs/beijing_polish/03/agent3/taiyanggong/overlay/` 接第三轮候选，读该目录上一级的 report.md、evidence.md、requests.md、handoff.json 及最终 probes。冻结文件由 [seeds.json](seeds.json) 指定。用 [第三轮三栏](../../03/agent1/index.html#C09/Eval_EL_R) 查看完整街景，按 [逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md) 检查。03/agent1/added.json 中 Eval 为估位诊断，不代表实测。原留验不用于调模，新留验由 1 号单独登记。

```powershell
$tool = 'outputs/beijing_polish/04/dispatch/tools/beijing_polish04.py'
python -B -X utf8 $tool status 3
python -B -X utf8 $tool start 3
python -B -X utf8 $tool preview 3 zero01 Eval_EL_R Eval_CE_F Test03_Q25_KD_R
```

start 只在无文件时复制。首次核零改动，若已修改直接续做，禁止回写旧版本。只编辑自己的 overlay/landmark.py。每次变化用唯一版本名，先选关键机位小范围验证，至少每完成两组再查一次反向或远景。所有对照需实际打开看，量化固定物横向位置、宽度或遮挡顺序，记录相机和证据编号。不要追求修改数量。必要时在本目录 diagnostic.json 新增 Test04_ 开头的相机，格式沿用 03，reference 仅取同地段旧配对或 03 新图 ID。禁止覆盖旧机位。新增实景可另列对照。

```powershell
python -B -X utf8 $tool preview 3 trial01 Eval_EL_R Eval_CE_F Test03_Q25_KD_R
# 完成全部组后，不带机位列表跑全量。若版本已存在换新名。
python -B -X utf8 $tool preview 3 final01
python -B -X utf8 $tool finish 3 final01
```

几何投影不证明全街交通、材质和遮挡。交接前查 `outputs/beijing_polish/04/agent5/` 的证据结论，未到不等。交付 progress.md、evidence.md、requests.md、report.md、源码与全量 probes。报告指出最强和最弱的两个方向、反例、试验结果、未改原因、实际耗时。finish 写 handoff.json 后补 ready.md。新版本需要先把本人的旧交接记录留档。对任何未解决的固定物、公共道路问题提供坐标，不在楼层重建。

## 八组连续任务

### 1

先比较 Test03_Q35_EL_F/R、CE_F/R 和 Test03_Q25_YJ_R 与 Eval 同名机位。原点下为台地或停车前场，新点在车道。按 Q35-EL、CE 前景车道、路缘及车位决定参照等级，不能拿站位偏差推塔楼。

### 2

Q35-NW-F/R 侧门与 Q25-KD 正门分开编号。记清门斗、通长柱廊、橱窗、坡道的前后关系，交叉核实 2019 与 2022/23 证据。

### 3

侧门区域按门斗玻璃面、雨棚厚度、门廊阴影与侧墙竖梃调整，另查 Eval_EL_R 从背面露出的结构。对停车进深给范围，不用填满铺地遮错。

### 4

复核 C 口顶棚、进深、扶梯两侧和主屏转角。比较 Eval_CE_F/R 与原街口，交 1 号公共树带、绿篱和挡墙需断开的区间。

### 5

检查 Test03_Q25_KD_R 大屏下柱距、首跨、入口暗部和 Q25-KD-F 沿街橱窗。台阶落点 ly≈33.7–38.1 待复核，保留商铺开口检查。不为避公交移动门厅。

### 6

用 Q35-SH 两站核后塔错位、深色竖肋、退台与裙楼比例。至少做两种轮廓试验，比较天际缝和靠街檐线，不能只改玻璃颜色。

### 7

对 Q35-NE、HT 仅检查现有边界里对街楼座、裙房和路口来向轮廓。核实是否属于本模块，缺证或在边界外只写限制。

### 8

逐帧对照主辅路各四帧及 Eval_Main02，注明 Test03_SeqMain_02 平面投影落车身。输出主门、侧门、C 口独立定位表和联调请求。街道、车辆、植被只读。

## 续跑规则

每组写 progress.md，列证据、选择、文件和下一步。冲突未解先保留原模型，继续独立工作。每两组检查一次相关窗口已落盘的证据，收尾再看一次。不要等待、重复造图拖时间或每项停下确认。无可做事项时列具体阻塞及复现方式。禁止靠新增地块、放大地名、加提示牌、删车、裁图和挪相机提高辨识度。

