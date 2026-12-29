# Agent 7 · 高立二千与昊海大厦 · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q06-GL-F) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `outputs/beijing_polish/02/agent7/shangdi-five/`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 实景复核与改模

先读 `outputs/beijing_polish/01/agent7/shangdi-five/` 下的 report.md、handoff.json、requests.md 和 evidence.md。打开 `outputs/beijing_polish/01/agent1/review/index.html` 中本地点所有实景与 01 候选大图，检查 Cycles 与 UE。查看 manifest.json 和 checks.json。旧报告与当前画面不一致时以可核对的实景为准。CPU 只能检查形体，不能据此断言材质、反射或全街车辆遮挡已通过。

**优先 1　西侧灰楼要先对准。** [西侧驶入](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q06-GL-F) 里，昊海灰楼在模型中顶出画面、弧形低裙房不明显，实景能看到楼顶和主楼转折。对照 N02-GL-F/R、Q06-GL-R，量灰楼边线、弧形裙房端点、高立二千西南转角、两楼之间可见空隙。先试估算眼位和视场，至少两站支持才改相对退距、灰楼深框和裙房。只改 `_build_south_and_surrounding_campus_blocks` 中直接遮挡此入口的昊海及紧邻部分，保留实体遮挡。

**优先 2　高立二千。** [主立面](../../../../outputs/beijing_polish/01/agent1/review/index.html#SD_03_facade) 中西墙偏窄、墙上构件偏突出，正面明暗和窗格过于整齐。用 `_build_gaoli_2000_building` 核实西墙与南面宽度比、黄砖水平带、转角玻璃层间分隔和细栏杆、屋顶格架、首层柱间退进。SD_03_axis、SD_03_facade、SD_detail_02 属于同一站。

**优先 3　门前最后十几米。** 在 `_build_campus_gate_complex` 与 `_scissor_gate` 中查 [门岗近照](../../../../outputs/beijing_polish/01/agent1/review/index.html#SD_detail_02)。实景岗亭偏暗，门扇密、地面可见圆形井盖及坡口。补挑檐下缘、岗亭窗、导轨和门轮，确认院内铺砖及井盖属于哪个地面再做，避免重面。黑石门墙归昊海，不能移作高立二千招牌。公共树车、悬臂牌及四街红楼只登记问题，门前既有车辆命中交 1 号核查。

## 可直接执行的步骤

1. 在工程根目录执行下两条。第一条校验上轮 polish03 并仅在没有副本时创建 `overlay/landmark.py`。保留已有进度。第二条仅在副本还没改且无同名投影时做零回放，预期 changed 为空。工具保留 BJ13 全套登记相机，追加 1 号采用的诊断机位，直接对比 01 和 02。不要用上一轮 parallel.py 的 probe 命令。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py start 7
python -B -X utf8 tools/beijing_polish_round02.py probe 7 zero
```

2. 在自己的 evidence.md 记录以上三处可见差异。选两站以上，至少三组固定物，写实景、01 和 02 的 x/W、y/H 或遮挡顺序、推断及缺证。保留相机、原点、边界、接口和模块继承，估算眼位要另记。只在自己的 diagnostic.json 数组新增 Test02_ 前缀的诊断相机，字段 id、eye、target、hfov、frame_wh。新留验角度另记 holdout.json，避开上轮和本轮已使用的机位，交 1 号留验。不要用它调模。
3. 只改覆盖模块中的上述范围。先调轮廓和遮挡，再做近处细节。每一轮运行下面对应的命令并打开 probes 下的 index.html。后续修订换新名字，比较最差反向图，发现退步就复修。保留材质接口和既有几何检查。禁用街景贴图和伪造文字。脚本采用模块投影，玻璃按不透明显示，不代表最终光照。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py probe 7 shape01
python -B -X utf8 tools/beijing_polish_round02.py probe 7 detail02
```

4. 开工、结构初稿后和交接前查看 `E:\AutoSim2-input\BJ03\polish\02-agent6\manifest.csv` 的 Q26-GL。文件未到就用旧图继续。需要额外证据写 requests.md，说明哪两个固定物可排除哪种解释。新图须先判断站位、月份和画幅，禁止把同站变焦计成第二站。
5. 交付 overlay、投影页和 checks.json、evidence.md、holdout.json、report.md、handoff.json 及 ready.md。阻塞才写 blocked.md。handoff.json 列 job、agent、基准与候选路径及 SHA-256、最后修订号、修改函数、涉及的批次、证据代号、复现命令、未解决角度和转交 1 号项。列明一处改善、一处仍不像、至少一张反向验证图以及实际耗时。源码须与最终投影哈希一致。真人辨识待测。
