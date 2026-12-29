# Agent 2 · 清河站西广场 · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#H06-GJ-F) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `outputs/beijing_polish/02/agent2/shangdi-hub/`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 实景复核与改模

先读 `outputs/beijing_polish/01/agent2/shangdi-hub/` 下的 report.md、handoff.json、requests.md 和 evidence.md。打开 `outputs/beijing_polish/01/agent1/review/index.html` 中本地点所有实景与 01 候选大图，检查 Cycles 与 UE。查看 manifest.json 和 checks.json。旧报告与当前画面不一致时以可核对的实景为准。CPU 只能检查形体，不能据此断言材质、反射或全街车辆遮挡已通过。

**优先 1　站亭和栏杆为什么对不上。** 打开 [隔栏正看](../../../../outputs/beijing_polish/01/agent1/review/index.html#H06-GJ-F) 和 [北侧回望](../../../../outputs/beijing_polish/01/agent1/review/index.html#H06-GJ-R)，再查 H06-QH-F/R。正看时实景站亭在画面右侧，模型在中部偏左。回看实景有成排近栏，模型前景是空路面。先对清同层车道、同一亭体及相邻白灯杆，不能把两座站亭当成一座。记录屋檐两端、站亭端柱、灯杆与护栏端点相对站房柱跨的位置。眼位换到另一幅路会怎样，单独试拍验证。

**优先 2　恢复前后层次。** 允许在副本的 `build_greenery` 中局部调整两处站亭的沿路位置及朝向、附近灯杆、站牌与小型广场设施，连同 `_bus_stop_shelter` 完成。原站亭沿线参数 372 和 438 只作起点。先查是否本应在画幅外。核实后再修站亭顶板、箱体、透明围挡。白色中央栏杆属于 `build_road`，只交定位建议和站距，不要改道路或在广场叠一套栏杆。

**优先 3　站房。** 在 `_build_qinghe_station_and_west_square_hierarchy` 内核对大檐折边、白斜柱与玻璃之间的距离、檐底阴影和门厅退进。保留 G7 与现有真实遮挡，别把站房和北侧枢纽混在一起。桥孔后看不清的门扇留作估算。不得为了展现建筑移动桥、树和车。提交时单列 blocks 与 greenery 两个批次，要求 1 号下轮同时挂载。CPU 页还会投影原道路与路侧设施，省略枝叶和交通。

## 可直接执行的步骤

1. 在工程根目录执行下两条。第一条校验上轮 detail04 并仅在没有副本时创建 `overlay/model.py`。保留已有进度。第二条仅在副本还没改且无同名投影时做零回放，预期 changed 为空。工具保留 BJ13 全套登记相机，追加 1 号采用的诊断机位，直接对比 01 和 02。不要用上一轮 parallel.py 的 probe 命令。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py start 2
python -B -X utf8 tools/beijing_polish_round02.py probe 2 zero
```

2. 在自己的 evidence.md 记录以上三处可见差异。选两站以上，至少三组固定物，写实景、01 和 02 的 x/W、y/H 或遮挡顺序、推断及缺证。保留相机、原点、边界、接口和模块继承，估算眼位要另记。只在自己的 diagnostic.json 数组新增 Test02_ 前缀的诊断相机，字段 id、eye、target、hfov、frame_wh。新留验角度另记 holdout.json，避开上轮和本轮已使用的机位，交 1 号留验。不要用它调模。
3. 只改覆盖模块中的上述范围。先调轮廓和遮挡，再做近处细节。每一轮运行下面对应的命令并打开 probes 下的 index.html。后续修订换新名字，比较最差反向图，发现退步就复修。保留材质接口和既有几何检查。禁用街景贴图和伪造文字。脚本采用模块投影，玻璃按不透明显示，不代表最终光照。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py probe 2 shape01
python -B -X utf8 tools/beijing_polish_round02.py probe 2 detail02
```

4. 开工、结构初稿后和交接前查看 `E:\AutoSim2-input\BJ03\polish\02-agent6\manifest.csv` 的 Q26-QH、Q26-MT。文件未到就用旧图继续。需要额外证据写 requests.md，说明哪两个固定物可排除哪种解释。新图须先判断站位、月份和画幅，禁止把同站变焦计成第二站。
5. 交付 overlay、投影页和 checks.json、evidence.md、holdout.json、report.md、handoff.json 及 ready.md。阻塞才写 blocked.md。handoff.json 列 job、agent、基准与候选路径及 SHA-256、最后修订号、修改函数、涉及的批次、证据代号、复现命令、未解决角度和转交 1 号项。列明一处改善、一处仍不像、至少一张反向验证图以及实际耗时。源码须与最终投影哈希一致。真人辨识待测。
