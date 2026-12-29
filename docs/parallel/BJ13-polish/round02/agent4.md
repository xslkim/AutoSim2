# Agent 4 · 和义农场 BRT · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q01-F01-R) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `outputs/beijing_polish/02/agent4/nanyuan-brt/`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 实景复核与改模

先读 `outputs/beijing_polish/01/agent4/nanyuan-brt/` 下的 report.md、handoff.json、requests.md 和 evidence.md。打开 `outputs/beijing_polish/01/agent1/review/index.html` 中本地点所有实景与 01 候选大图，检查 Cycles 与 UE。查看 manifest.json 和 checks.json。旧报告与当前画面不一致时以可核对的实景为准。CPU 只能检查形体，不能据此断言材质、反射或全街车辆遮挡已通过。

**优先 1　先判定路幅。** 上轮交接时还缺的 [Q01-F01-F](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q01-F01-F) 与 [Q01-F01-R](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q01-F01-R) 已到。北侧实景来向能看到白色隔离栏、横跨车道的信号杆和道路右侧斜梯，模型相应位置出现绿带，桥梯与蓝色站棚的相对方向也可疑。先画一个北箭头和行向示意，明确截图所在主辅路、公交道、桥南北、哪一侧梯道及遮挡顺序。相机误差和道路归属未排除前不得镜像或平移整站。旧 Test_F01_BR 两张不作同站依据，采用复核页的 Review 机位。

**优先 2　桥与站棚的距离。** 用 S16_axis、F01-BR-F/R 和 Q01-F01-F 同时检查近处站棚顶线和蓝挡板末端、北门架到中梯的可见空隙、护栏收口、桥底和两侧梯脚。当前模型近处棚体占幅偏大。允许改 `_build_brt_island_station` 与站内护栏、玻璃门、售票亭相关辅助函数，以及 `_build_pedestrian_overpass_and_signs` 的桥梯、实体侧墙、栏板、标牌。若横杆缺失，先查 street 和 env 的重复物及归属，属于该桥附属构件才建静态外形。不可改信号逻辑和车道。

**优先 3　细节。** 补蓝色立柱、玻璃半高挡板、无障碍通道、售票窗开口与雨篷下支撑。线网只处理确有穿插的桥旁部分，不能靠删线过检。附桥下净空、梯脚接地及与通行范围关系。西侧背墙小门、开口数量和文字必须有可读证据。

## 可直接执行的步骤

1. 在工程根目录执行下两条。第一条校验上轮 detail03 并仅在没有副本时创建 `overlay/landmark.py`。保留已有进度。第二条仅在副本还没改且无同名投影时做零回放，预期 changed 为空。工具保留 BJ13 全套登记相机，追加 1 号采用的诊断机位，直接对比 01 和 02。不要用上一轮 parallel.py 的 probe 命令。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py start 4
python -B -X utf8 tools/beijing_polish_round02.py probe 4 zero
```

2. 在自己的 evidence.md 记录以上三处可见差异。选两站以上，至少三组固定物，写实景、01 和 02 的 x/W、y/H 或遮挡顺序、推断及缺证。保留相机、原点、边界、接口和模块继承，估算眼位要另记。只在自己的 diagnostic.json 数组新增 Test02_ 前缀的诊断相机，字段 id、eye、target、hfov、frame_wh。新留验角度另记 holdout.json，避开上轮和本轮已使用的机位，交 1 号留验。不要用它调模。
3. 只改覆盖模块中的上述范围。先调轮廓和遮挡，再做近处细节。每一轮运行下面对应的命令并打开 probes 下的 index.html。后续修订换新名字，比较最差反向图，发现退步就复修。保留材质接口和既有几何检查。禁用街景贴图和伪造文字。脚本采用模块投影，玻璃按不透明显示，不代表最终光照。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py probe 4 shape01
python -B -X utf8 tools/beijing_polish_round02.py probe 4 detail02
```

4. 开工、结构初稿后和交接前查看 `E:\AutoSim2-input\BJ03\polish\02-agent5\manifest.csv` 的 Q25-BR、Q25-BK。文件未到就用旧图继续。需要额外证据写 requests.md，说明哪两个固定物可排除哪种解释。新图须先判断站位、月份和画幅，禁止把同站变焦计成第二站。
5. 交付 overlay、投影页和 checks.json、evidence.md、holdout.json、report.md、handoff.json 及 ready.md。阻塞才写 blocked.md。handoff.json 列 job、agent、基准与候选路径及 SHA-256、最后修订号、修改函数、涉及的批次、证据代号、复现命令、未解决角度和转交 1 号项。列明一处改善、一处仍不像、至少一张反向验证图以及实际耗时。源码须与最终投影哈希一致。真人辨识待测。
