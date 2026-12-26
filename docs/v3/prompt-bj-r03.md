# 排队执行 · 北京荣京东街 A1 第三轮

你是 `E:/AutoSim2` 的 UE 写入人。**这条指令接在 R02 之后，不要中断当前任务，也不要启动第二个 UE 进程。** 完成 R02 的门厅、玻璃、石阶、原机位复拍和报告后，直接执行本轮。无需等主控回复。若 R02 尚缺交付，先完成缺项。若 R02 有无法消除的阻塞，保留失败现场，用最后可复现的版本做离线接入验证，报告哪些还未实机验证。

## 本轮要给用户看的画面

从荣京东街站 A1 的站前人行道经过共享单车停车区，横向看见桥下站房、红色格栅和楼群，再走近入口。先让中近景真实可信，检查近处车筐、轮辐、轮胎落地与横移稳定性。限定北京 A1 这一段。主控并行做独立树木资产，本轮不要等待树木，也不要自己重写树生成器。

### 1　先保住 R02，再建立同机位对照

- 查看 `git status -sb`，运行 `python tools/beijing.py check`。唯一工程为 `ue/AutoSim2City/AutoSim2City.uproject`，唯一工作地图为 `/Game/CityGen/A1/Maps/Beijing_Rongjing_A1`。不重置、不清库、不推送、不另建工作树，保留旧 BJ、ManualLayer 和未提交成果。
- 读 `outputs/a1/r02/review.md` 和 [单车说明](../../assets/street/A1-cycle-v01/README.md)。备份要改的源码、A1 包、day 场景、参数和成片至 `outputs/a1/r03/backup/`，保留一次原始快照。另存 R02 的六张宽屏、两张 4∶3 和步行片，避免工作输出覆盖。R01、R02 已归档图和报告只读。现有 `tools/v3/a1_compare.py after` 固定写 R02，本轮需在自己的拍摄入口指定独立输出。
- 利用 [原车位表](../../outputs/v3/r02/cycle/layout.json) 决定两个附加日景机位，一张从人行道以约 1.6 米视高近看首车，另一张沿停车区斜看站房。以车位和站房实际坐标算朝向，避免站在墙内或车列中。先保留旧车的两张对照，再锁定机位、光照和曝光。记录实际参数和场景版本。已有 A1、C-near、C 等机位保持原样。

### 2　单独替换 A 组单车，实际跑 UE

- 使用[更新后的接入补丁](../../assets/street/integration-v02/enable-group-a.patch)。R02 已改过玻璃代码，单车包 README 中原补丁的上下文已过时。请以本节路径为准。
- 在主目录先执行 `git apply --no-index --check assets/street/integration-v02/enable-group-a.patch`。若适用再执行 `git apply --no-index assets/street/integration-v02/enable-group-a.patch`。若已合入就跳过，若上下文变动则按补丁逐项合并，保留新代码。只涉及北京的 `beijing.py` 和 `street_life.py`。
- 在你负责的 `tools/beijing.py` 为 R03 日景构建显式启用 `cfg["a1_cycle_preview"] = True`，配合已有 `a1_finish`，并保留关闭选项。无须改主控的 configs。检查 [十车放置和材质](../../assets/street/A1-cycle-v01/group_a.json)。只替换 A1 前场 A 组，保留 B、C 组及其他街具。保留白线，挡杆中心前移到 0.81 m。切勿再叠放十辆。OBJ 已为厘米，缩放取 1。
- 执行 build 后检查网格、材质槽和十个唯一 Actor。按需用 `python tools/beijing.py day --views A1,C-near,C` 及新增车位镜头迭代，不要每改一个参数就跑整段步行。只有全场稳定后再出完整六视角、两张增补机位、一次重启复拍和一段经过单车的短镜头。用 [Blender 单件](../../outputs/v3/r02/cycle/cycle.png) 与 [试排](../../outputs/v3/r02/cycle/parking.png) 看结构，最终以 UE 画面为准。
- 检查前轮陷地、挡杆穿轮、重复车、颜色错槽、车筐发黑、轮辐闪烁、锯齿、接触阴影。两档网格当前是固定分配，不能把它当作自动 LOD。若近处简模穿帮，按实际镜头距离安排细节。记录开关前后的面数、材质数量、UE 警告和能实际测到的帧耗时，不能用离线渲染时长推断游戏帧率。

### 3　补站前空间层次并交付

- 第一批通过后再做第二批，在同一路段完善停车边线、地坪交接、金属挡杆和灯光下的接触感。用 [路口斜远景](../../outputs/v3/r02/commons/bj_92237742.jpg) 和 [入口实拍](../../refs/BJ/bj_125656430.jpg) 约束位置。斜远景无法确认出口编号，不能据此挪整栋楼。不要靠随机摆车、添加占位人、改曝光或改构图遮挡缺陷。若某批倒退，回到最近合格版，并保留对比图。
- 交付到 `outputs/a1/r03/`。保留 `before/`、`01-bikes/`、`after/` 和各批相机参数。附 `review.md`，列出可复跑命令、同机位比较、重启结果、性能缺口和下一步最重要的修正。自查通过后再写 `READY`。阻塞时记录具体日志和已完成的离线结果。不要把过程文件放入主控的 assets、tools/v3、outputs/v3 或 docs。
