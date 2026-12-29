# Agent 3 · 太阳宫凯德 · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#C09-KD-R) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `outputs/beijing_polish/02/agent3/taiyanggong/`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 实景复核与改模

先读 `outputs/beijing_polish/01/agent3/taiyanggong/` 下的 report.md、handoff.json、requests.md 和 evidence.md。打开 `outputs/beijing_polish/01/agent1/review/index.html` 中本地点所有实景与 01 候选大图，检查 Cycles 与 UE。查看 manifest.json 和 checks.json。旧报告与当前画面不一致时以可核对的实景为准。CPU 只能检查形体，不能据此断言材质、反射或全街车辆遮挡已通过。

**优先 1　转角与双塔。** 逐张对照 [转角大屏](../../../../outputs/beijing_polish/01/agent1/review/index.html#C09-KD-R)、[跨街回望](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q01-C09-R)、Q01-C09-F。实景的屏幕和商场转角与远塔有明确层次，模型近看屏幕留黑、退阶弱，远看公交压住首层。用画面中屏幕左右边、转角竖梃、屋顶折点、塔楼外角及天空缝分别量位置。先用中线、路口和消失点检查是否站错位置。沿用 1 号复拍后的 Review_C09_KD_R，禁用淘汰的 Test_C09_KD_R。

**优先 2　幕墙、大屏与首层。** 在 `_build_capitamall_and_north_corner`、`_subdivided_curtain_wall` 和本栋入口辅助函数里做细玻璃竖梃、楼层暗带、切角处侧墙、挑空顶和石材柱。大屏做箱体、收边和原创低亮色块，可从斜向看到厚度。按 TYG_02_facade、C09-KD-F 处理首层店面分跨、玻璃后退、雨篷支撑、门厅照明、台阶坡口和橱窗内部。保留可读招牌，无法核实的用中性分格，禁止贴街景、照抄画报或臆造店名。

**优先 3　侧翼。** 仅有多站支撑时微调 `_build_blue_step_wing`、`_build_rear_complex_towers` 和地铁 C 口与侧翼的遮挡关系。保留地铁出入口通道和已做的 6 处橱窗检查点，交代哪几个有净空风险。需移动公交、改绿篱或信号杆的情况交 1 号，别删车换视线。

## 可直接执行的步骤

1. 在工程根目录执行下两条。第一条校验上轮 detail03 并仅在没有副本时创建 `overlay/landmark.py`。保留已有进度。第二条仅在副本还没改且无同名投影时做零回放，预期 changed 为空。工具保留 BJ13 全套登记相机，追加 1 号采用的诊断机位，直接对比 01 和 02。不要用上一轮 parallel.py 的 probe 命令。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py start 3
python -B -X utf8 tools/beijing_polish_round02.py probe 3 zero
```

2. 在自己的 evidence.md 记录以上三处可见差异。选两站以上，至少三组固定物，写实景、01 和 02 的 x/W、y/H 或遮挡顺序、推断及缺证。保留相机、原点、边界、接口和模块继承，估算眼位要另记。只在自己的 diagnostic.json 数组新增 Test02_ 前缀的诊断相机，字段 id、eye、target、hfov、frame_wh。新留验角度另记 holdout.json，避开上轮和本轮已使用的机位，交 1 号留验。不要用它调模。
3. 只改覆盖模块中的上述范围。先调轮廓和遮挡，再做近处细节。每一轮运行下面对应的命令并打开 probes 下的 index.html。后续修订换新名字，比较最差反向图，发现退步就复修。保留材质接口和既有几何检查。禁用街景贴图和伪造文字。脚本采用模块投影，玻璃按不透明显示，不代表最终光照。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py probe 3 shape01
python -B -X utf8 tools/beijing_polish_round02.py probe 3 detail02
```

4. 开工、结构初稿后和交接前查看 `E:\AutoSim2-input\BJ03\polish\02-agent5\manifest.csv` 的 Q25-KD、Q25-YJ。文件未到就用旧图继续。需要额外证据写 requests.md，说明哪两个固定物可排除哪种解释。新图须先判断站位、月份和画幅，禁止把同站变焦计成第二站。
5. 交付 overlay、投影页和 checks.json、evidence.md、holdout.json、report.md、handoff.json 及 ready.md。阻塞才写 blocked.md。handoff.json 列 job、agent、基准与候选路径及 SHA-256、最后修订号、修改函数、涉及的批次、证据代号、复现命令、未解决角度和转交 1 号项。列明一处改善、一处仍不像、至少一张反向验证图以及实际耗时。源码须与最终投影哈希一致。真人辨识待测。
