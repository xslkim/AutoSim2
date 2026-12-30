# AutoSim2 项目资源目录 · 北京 BJ13

2026-12-29 冻结北京城区范围。当前工作根目录为 `E:\AutoSim2`，分支为 `main`。下一阶段在既有地块和道路内提升地点辨识度。保留文件原位，避免破坏机位登记、跨轮源码依赖、交付签名及历史页面的相对链接。

[精修交接及启动词](parallel/BJ13-handoff.md) · [地块与选用版本](parallel/BJ13-catalog.csv) · [双引擎复现](parallel/BJ13-show.md) · [街段工艺卡](../.agents/skills/beijing-street/craft.md)

## 本机从哪里看

2026-12-30 更新了[第三至第五轮精修、交通库和恢复索引](parallel/BJ13-polish/release05.md)。可直接查看[六段实景对照](../outputs/beijing_polish/05/agent1/index.html)、[盲测](../outputs/beijing_polish/05/agent1/blind.html)、[交通模型](../outputs/beijing_polish/05/agent1/traffic-library/index.html)和[街段试拍](../outputs/beijing_show/polish05/agent1/street-film/BJ13-streets.mp4)。

下表中的 `outputs` 需要本机数据或私有备份。仓库网页只提供源码、清单及文档。

| 任务 | 本地入口 | 使用方法 |
| --- | --- | --- |
| 找某条街、对照百度街景 | [街区资源目录](../outputs/beijing_catalog/index.html) · [结构化索引](../outputs/beijing_catalog/catalog.json) | 搜索地名、机位或采集代号。点击“街景对照”，或逐图浏览时点“对照此镜头”。展开源码可看各轮目录。 |
| 复核本轮单段与联合道路 | [验收单](../outputs/beijing_local/BJ13/acceptance.md) · [目视图册](../outputs/beijing_local/BJ13/audit-preview/index.html) · [数据](../outputs/beijing_local/BJ13/audit.json) | 先看三项返修，再看 7 组联检。每组的 `check.json`、相机和图片在 `outputs/beijing_city/bj13/<组>/`。 |
| 看同机位光影与交通层 | [双引擎图库](../outputs/beijing_show/BJ13/index.html) · [交通样片](../outputs/beijing_show/BJ13/traffic.mp4) | 10 个地块的 14 个机位。P01–P04 为高空广角、远、中、近景，D01–D10 为驾驶视角。 |
| 查历史视觉参照 | [亦庄 R72](../outputs/a1/r72/index.html) · [早期四段](../outputs/beijing_local/index.html) · [R1 同机位对照](../outputs/beijing_local/versions/r1/index.html) | 五道口、万柳与 R1 四段保留原图和复核记录。亦庄有独立 UE 关卡。 |
| 了解底图规模 | [底图](../outputs/beijing_city/index.html) · [粗模检查](../outputs/beijing_city/mass_check.json) | 底图含部分缺失，1,098 个粗模模块中 1,096 个非空。大量高度为估算值。早期任务地图不能用来统计当前街段。 |

### 百度街景对照

在本机目录左侧选模型，右侧选街景原图。切换左图时会重新推荐，单独切换右图可保持左图不动。左右键换模型，Shift 加左右键换街景。用滚轮或加减号同步缩放，拖动平移，点击百分数还原全图。随机辨地时先答题，揭晓后可直接对比该镜头。

- **登记机位** 按交付相机中的 `reference` 绑定原图，核对原图路径、平面位置、航向和水平视角。首批索引共 38 段 81 组。即使登记一致，视高、取景和拍摄年代仍可能有差异。
- **同街段、邻段和联合道路参考** 可检查轮廓、车道、树列和遮挡。自动推荐会参考工单和朝向，不保证站位相同。太阳宫北街和新宫南段使用工单指定的邻段资料。独立大悦城试摆对应采集名 `chaoyang-joy`。部分分享地址的地图中心重复，不用于推算站位。
- **打开百度全景** 在新标签页打开原分享地址。仅保留符合格式且全景编号一致的链接。无有效链接时保留本机图片。在线内容和可用性由百度决定。目录加载和看图均可离线完成。
- 采集更新后在工程根目录执行 `python -B tools/beijing_catalog.py` 并刷新页面。工具只读已登记原图及 BD_001 至 BD_010 的有效行，生成私有索引 `outputs/beijing_catalog/baidu.local.js`。保持两个工程目录的同级关系，勿发布此文件或原图。普通 `catalog.json` 不含私有图片地址与全景链接。

### 数量和边界

- [固定清单](parallel/BJ13-catalog.csv)按地块名去重。44 个地块中，28 个选用带回执的交付包，16 个沿用早期格式。合计 **243 张单段图**，主体和预览补景分别引用 178 和 44 个 NPZ 批次文件。清单中的 `local` 对应 `outputs/beijing_local/<job>/`，其余对应 `outputs/beijing_local/versions/<version>/<job>/`。
- BJ13 更新海淀 6、朝阳 5、丰台 5 段，108 张图已包含在上述 243 张中。另有 42 张联合图。上地、金蝉、南苑、外环、阜石路、太阳宫、新宫 7 组合计核验 29 个接头方向及 21 条道路路线。带车与去车两次各检查 66,900 个地面点、1,095 条车身射线，均无异常。此结论仅适用于已检线路。
- 主体单独加载的视角地面检查有 378 个样点需要补景。C10 大悦城仍为独立试摆，粗模、镜头补景、预览邻格与各轮复修均不计新增道路。全城连续驾驶、地下通行和 UE 帧率尚未验收。
- 展示另有 28 张 3200 × 1800 的 PNG。329 辆标准机动车为 BJ13 单段静态检查数，128 个附加角色只在展示层。丰科路样片验证 16 个角色的 1.5 秒短轨迹。UE 通过临时关卡出图，日志仍有虚拟阴影队列溢出警告。

## 文件归属

| 用途 | 路径 | 约定 |
| --- | --- | --- |
| 地块建模 | [基础源码](../districts/beijing) 与 `districts/bj07` 至 [bj13](../districts/bj13) | 新批次可能仅覆盖部分模块。BJ13 使用 [folders](../tools/beijing_bj11.py) 按版本从新到旧查找。保留同名旧目录。 |
| 组装与质检 | [组装](../tools/beijing_pack.py) · [本轮配置](../tools/beijing_bj13.py) · [联合](../tools/beijing_bj11_join.py) · [公用资产](../tools/beijing_assets) | 角色、路面、树木、橱窗共用。历史工单已结束，勿在原批次裸跑构建或重新领取。 |
| 模型交付 | `outputs/beijing_local/versions/`、`outputs/beijing_local/BJxx/` | 前者含交接和冻结结果，后者含分工、核验、报告。保留 `core`、`context`、相机、回执。禁止用补景代替主体联检。 |
| 城市与道路 | `outputs/beijing_city/` | `source.sqlite`、`grid.csv`、`mass/` 为本机底图。各轮 `bjxx/` 单独保留道路组和交界核验。数据来源含 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。 |
| 街景与证据 | [公开参考与来源](../refs) · [采集规程](parallel/BJ11-capture.md) · `E:\AutoSim2-input` | 原始街景、非空清单及定位资料只在私有目录。北京批次位于 `BJ03\_capture\BD_001` 至 `BD_010`，亦庄、底图和苏州另存。以本机清单实际状态为准，未拍行不可作证。 |
| 出图与运行 | [展示流程](parallel/BJ13-show.md) · [UE 工程](../ue/AutoSim2City/AutoSim2City.uproject) | `outputs/beijing_show/BJ13/` 含机位、校验、交通、车头、补景、Cycles 和 UE。导出 OBJ 可再生，独立保留 UE Content 与材质。 |
| 旧项目与工具 | [通用生成器](../src/autosim2) · [配置](../configs/cities) · [亦庄](v3/README.md) · [国贸](../tools/beijing_guomao/README.md) · [苏州](../tools/blender_pilot/README.md) | 各项目保留原坐标和复建方法。历史输出包括 `outputs/a1`、`outputs/v3`、`outputs/beijing_guomao`、`outputs/beijing_jobs` 和 `archive`。这些独立成果不计入上述街段数。 |
| 空间与历史 | [只读盘点工具](../tools/project_space.py) · [本机整理记录](../outputs/storage/20261229/README.md) | 同名模型可能由不同批次引用，亦庄历史文件有硬链接。修订请创建工作副本，避免原地修改归档。 |

## 文档阅读顺序

先读[精修交接](parallel/BJ13-handoff.md)。要核实设计意图，再看 [BJ13 工单](parallel/BJ13-work.md)、[BJ12 返修](parallel/BJ12-work.md)、[BJ11 交接](parallel/BJ11.md)、[BJ10](parallel/BJ10.md) 和 [BJ09](parallel/BJ09.md)。更早的道路、画质与多机分工保留在 [BJ08 验收](parallel/BJ08-acceptance.md) 与 [parallel](parallel/README.md)。文档里出现的 watch、claim、启动词属于当时的批次。

## 备份与复核

公开 Git 保留可共享的源码、任务、配置、空白模板、参考来源及工具。私有快照保存工作区原始字节、生成结果、街景与完整 `main` 历史。凭据、认领目录、运行锁与可再生缓存不参加恢复。

1. 在 `G:\backup` 选择有 `summary.json` 和 `summary.sha256` 的 BJ13 快照。阅读其中的恢复说明，在快照根目录运行 `python -B verify.py`。历史 `outputs/a1` 依赖 12 月 27 日全量目录，须一并保留。默认校验旧索引摘要，重验历史文件需在旧目录单独运行校验。
2. 在空目录用 `git clone -b main` 从快照的 bundle 恢复，核对提交。将快照中的 `AutoSim2` 和 `AutoSim2-input` 按原相对路径普通复制，保留行尾。仅克隆 Git 缺少本地成果。无须为 BJ13 顺序覆盖 BJ08、BJ11 增量。安装环境按项目说明另备。
3. 在恢复后的工程根目录执行 `python -B tools/beijing_catalog.py`。工具核对固定清单、相机与 PNG 对应关系、模型批次文件存在性、交付回执问题列表及展示图哈希，只写 `outputs/beijing_catalog/`。用 `python -B -m unittest discover -s tools -p "test_beijing_*.py"` 回归检查工具。
