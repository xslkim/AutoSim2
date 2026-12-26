> **历史记录，停止按本页派工。** 新任务见[北京 A1 实时样板](v3/README.md)与[参考素材](v3/sources.md)。园区成品退出生产。

# CityGen 日景复核与返工任务

**复核结论　九张图可以作为布局样片，当前画质退回重做。** 三处都有值得保留的结构。最大的问题是人眼最容易判断真假的东西还停在占位模型阶段。路边的树没有透空的枝叶，前景铺地整片重复，店铺和站口没有可感知的进深与使用痕迹。即使能认出东方之门，画面依旧像建筑沙盘。

[打开九个机位的交互对比](../outputs/quality_review/index.html) · [查看原交付九宫格](../outputs/renders/t07_nine_final_views.png) · [查看运行日志摘录、面数和几何采样](../outputs/quality_review/evidence.txt)

**建议只先做 R0–R2。** 保留现有生成器、三个街区和原机位。选平江路 A 的思婆桥前后约 30–50 米做一段样板，用 C 和侧移视角检查。它同时暴露了水面、石材、树、店面和光影的问题。用亦庄 B 验证树替换能复用。等样板达到下文要求，再扩到其他机位。保持静态日景，精力集中在镜头看得见的范围。

## 1　先看这三组对照

| 地点 | 现象与试拍结果 | 下一版保留和调整的内容 |
|---|---|---|
| [平江路 A 原图](../outputs/quality_review/gs_A_original.png) · [同机位](../outputs/quality_review/gs_A_base.png) · [靠近思婆桥](../outputs/quality_review/gs_A_alt.png) | 右侧阴影里能分出门窗了，水面倒影也更连贯。脚下仍像新贴的白瓷砖，两排屋檐节奏接近，窗后空黑，树像绿球。 | 保留左河右街、桥与巷口的关系。让桥在画面中更大，避免切到前景长凳。优先精修右侧最近的三间铺面、对岸墙脚和桥头。 |
| [亦庄 A 原图](../outputs/quality_review/bj_A_original.png) · [路侧试拍](../outputs/quality_review/bj_A_near.png) · [B 路口](../outputs/quality_review/bj_B_original.png) | 靠近后能读到红色站房、楼梯和高架的关系，护栏仍占据大片前景。站前没有接驳活动，路口有连续重复的办公楼和实心树。 | 保留站房侧影和高架。用树池、车站导向、成组停放的单车、候车人和少量静态车辆建立尺度。把远端道路接入下一组建筑与树列。 |
| [园区 A 原图](../outputs/quality_review/sip_A_original.png) · [同机位](../outputs/quality_review/sip_A_base.png) · [B 仰拍](../outputs/quality_review/sip_B_alt.png) | 门洞轮廓最有辨识度。换渲染设置后玻璃偏亮偏蓝。B 原图上部连接体在画外，大幅仰拍又破坏了平视的感觉。 | A 交代门洞全貌。B 交代星港街与塔脚入口的关系，允许裁顶。C 补苏州中心的雨棚接缝、店铺入口、导视和前景。主楼与背景楼拉开明度和材质。 |

旧清单 T07 和 T08 留作历史记录。能复拍、无重复实例、地标入镜都值得保留。复拍误差只检验重现性。比如[姑苏评审](../outputs/renders/suzhou/gusu_pingjiang_01/review.md)写暗面已彻底解决，原图的首层细节仍难看清。[园区评审](../outputs/renders/suzhou/sip_xinggang_01/review.md)对 B 机位的描述也应按实图修订。新验收单列“技术通过”“地点可辨”“画面可信”，分别给证据。

## 2　R0 · 保护现有工程和人工细节

[关卡重建脚本](../src/autosim2/citygen/ue_scripts/assemble_and_render.py#L699)没有检查首次加载的返回值，清理条件里用了 `or cls_name not in _keep_classes`。即使没有生成标签，大多数手工摆放的 Actor 也会被删除，随后保存关卡。当前只确认存在风险，没有证据表明已发生数据丢失。

- 先在副本或新关卡路径工作。校验加载成功且当前关卡包路径等于目标路径，再限定清理范围为当前关卡、当前街区、有生成标签的 Actor。保留人工层和外部资产，清理失败须报错。不要整目录清空原工程。
- 连续重建两次，检查手工测试物仍在、生成物无重复。模拟加载失败，验证没有销毁或保存操作。把摆放点和变体写回配置，使重建可复现。

## 3　R1 · 把真实渲染路径跑对

**先查实际平台。** 三份最终日志都记录了 `PCD3D_SM5`。原工程指定了 DX12，但本机 UE 5.9 的 Windows D3D 路径下，SM5 不满足 Lumen 与虚拟阴影贴图所需条件。脚本里给后处理选 Lumen 仍无法越过平台限制。可对照本机 `RenderCore/Private/RenderUtils.cpp` 的 `DoesPlatformSupportLumenGI` 相关判断和 [Epic 渲染条件](https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-specifications-for-unreal-engine)。在 [DefaultEngine.ini](../ue/AutoSim2City/Config/DefaultEngine.ini#L24) 已有段中配置如下。

```ini
[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6
```

**改采集时序。** [现有脚本](../src/autosim2/citygen/ue_scripts/assemble_and_render.py#L649)在同一帧调用八次 `capture_scene()`，三台相机都在引擎帧 2 创建。等待关卡、着色器和贴图就绪，重捕天光，保留相机状态，每次编辑器 ticker 回调只采一帧。先对比第 64、96 帧的门窗、桥下倒影和树影，未稳定就继续预热并设超时。可用 Movie Render Queue 作为正式出图的另一条路径。核对采集组件的实际抗锯齿设置。[当前输出](../src/autosim2/citygen/ue_runner.py#L65)已经是 3840 × 2160 缩到 1920 × 1080，先维持这个规格。参见 [Epic 渲染预热说明](https://dev.epicgames.com/documentation/unreal-engine/setting-up-pre-roll?lang=en-US)。

**按街区重调光照。** [布光代码](../src/autosim2/citygen/ue_scripts/assemble_and_render.py#L401)给日景额外加两盏强度 1.85 的无阴影方向光和一盏 1.10 的向上补光，还把三处配置的雾密度统一抬至至少 0.0055。将这些值显式配置化。保持机位和天气，先调太阳、天光和固定曝光，再少量加补光。用白墙受光面、檐下木门和玻璃高光同时检查，避免园区玻璃泛白与姑苏暗部糊成一片。

**验收**　存下平台日志、跨帧编号、相机参数和同机位对照图。用 [Lumen Overview 与 Surface Cache](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) 检查桥洞、店面和站底。SM6 只证明平台条件改变。试渲日志有 VSM 非 Nanite 标记队列溢出的性能警告，需排查横跨整街的大网格，按建筑或街段拆分后比较。尚无证据把它认定为画面缺陷的主因。

### 平江路 A 的独立验证

我在工程副本中重新加载同一张已保存的地图，保留原相机和灯光。两次分别使用 SM5 和 SM6，重捕天光后立即在同一帧连续采集八次，再每个编辑器 tick 采集一次。两次立即导出都只有天空和底面，说明在这条重开路径上，检查 PNG 存在或非空仍可能放过缺失主体的图。原交付九图都能看到模型，加载路径与此试验有差异。

| 右侧店面区域 | [原交付](../outputs/quality_review/gs_A_original.png) | [SM6 第 16 帧](../outputs/quality_review/gs_A_sm6_16.png) | [第 64 帧](../outputs/quality_review/gs_A_sm6_64.png) | [第 96 帧](../outputs/quality_review/gs_A_sm6_96.png) | [SM5 第 96 帧](../outputs/quality_review/gs_A_sm5_96.png) |
|---|---:|---:|---:|---:|---:|
| 接近黑色的像素比例 | 50.2% | 54.3% | 27.0% | 21.4% | 4.3% |

取 1920 × 1080 PNG 左上角为原点，像素范围 x ∈ [1475,1865)、y ∈ [490,718)，8 位 RGB 的加权亮度 0.2126R + 0.7152G + 0.0722B ≤ 16。此指标用来观察同一位置随采集时间发生的变化，不能按数值给画质排名。SM5 等待后也能提亮，SM6 从 64 到 96 仍有变化，正式采集要看稳定性。对照页默认组还在开拍前等了约 30 个 tick，且按街区连拍，所以和这组单独重启的结果略有不同。

## 4　R2 · 把平江路一段做出真实尺度

以[思婆桥桥型和照片](https://dfzb.suzhou.gov.cn/dfzb/szdq/201811/93f014f81a794a7292a8b29a427149d0.shtml)及[原方案的街区参考](static_city_modeling_plan.md)为起点。先找与 A、C 观察方向相近的实景，画面旁记录桥在画面中的大小、檐口节奏、河岸高差、树荫覆盖和门店开口。允许压缩距离，保留单孔平梁石桥、踏步、建新巷口与河街的关系。参考资料不足的部分按视觉推断标注。

1. **换树的生成方式。** 目前[亦庄](../src/autosim2/citygen/districts/beijing_assets/roads_streetscape.py#L396)和[园区](../src/autosim2/citygen/districts/sip_assets/streetscape.py#L518)都用实心团块拼树冠，部分副枝与树干分离。树占这两处 OBJ 三角面约 70% 和 83%，只反映导出几何分配。保留程序化选点，改成调用有来源的树模型或自制分枝和带透明遮罩的双面叶片，按组实例化。先做一株可近看的垂柳，检查逆光下枝叶透空、落影破碎、根部接地，再做亦庄树列。缺成品资产时先做一棵合格样树，别铺满占位球。
2. **让店铺有里外。** 三间近铺分别做退进去的入口、带陈列的橱窗、半开木门。用浅室内、门槛、桌椅、帘子和少量行人给出尺度。错开檐口、粉墙修补和挂灯节奏。[店招选择](../src/autosim2/citygen/districts/gusu.py#L694)的两个取模条件使有招牌的索引总为 4 的倍数，东岸主段和北段 OBJ 只引用茶铺。改用独立的店铺计数或按铺面固定种子抽样，检查连续铺面。
3. **重做脚下和水线。** 近处石板给真实宽窄变化、错缝、微倒角、接缝和磨损。驳岸在水位附近增湿痕和深浅变化，桥脚压入岸石，水面用低幅双尺度法线和视角相关反射，让桥影可辨又有扰动。当前[水面纹理](../src/autosim2/citygen/districts/gusu_assets/textures.py#L226)主要把波纹画进颜色。
4. **让材质参数真正生效。** [贴图分支](../src/autosim2/citygen/ue_scripts/assemble_and_render.py#L289)把乘色设为白色。按街区统计，76 个实际引用的带贴图材质中 47 个配置了非白底色，均未参与该分支调色。区分缺图回退色与显式染色参数，保持已有彩色贴图的原色。接入线性粗糙度贴图或 ORM，保留法线和标量回退。先做石材、玻璃、水、叶片四种样材。[父材质已存在时直接复用](../src/autosim2/citygen/ue_scripts/assemble_and_render.py#L47)，更新图表时要有版本号或迁移步骤，并确认关卡实例使用了新版本。

**交样**　在 `outputs/quality_rework/pilot/` 留下原机位 A 的原图、只改渲染、换树和材质、补齐街景四个阶段，再交 C、横移约 2 米的一张日景及亦庄 B 树列对比。附参考来源、改动、运行命令、实际日志、剩余问题。检查缩略图能否看到桥和街巷关系，原尺寸能否看到窗后空间、枝叶空隙、石缝和岸线。侧移后不能暴露悬空或单面布景。仍是一眼实心树、黑窗排、整片同纹地砖时，继续修样板，暂缓扩区。

## 5　R3 · 补齐街区和几何缺口

以下是从当前 OBJ 全部朝上三角面采样的局部东、北、高坐标，单位为米。用于定位生成问题，部分位置在现有机位外。

| 街区与采样点 | 检出问题 | 修法与复测 |
|---|---|---|
| 亦庄 (145, −0.5) | 广场顶面 0.140 盖住沥青 0.015 | [裁剪站前广场](../src/autosim2/citygen/districts/beijing_assets/roads_streetscape.py#L125)，按车道边界留口。复测点上层应为路面。 |
| 姑苏 (−8, −142.8) | 苑桥东引道只命中底面 1.310。[试拍可见路面横缝](../outputs/quality_review/gs_B_alt.png) | [道路切分](../src/autosim2/citygen/districts/gusu.py#L375)时插入精确桥头点，桥面与路面共用端点和标高，沿车道横纵采样确保连续。此处与 A 图的思婆桥分属两座桥。 |
| 园区 (86, 122) | 广场 0.080 盖住白标线 0.072 和沥青 0.050 | [广场与车道做平面裁剪](../src/autosim2/citygen/districts/sip_assets/streetscape.py#L70)，重拍人行横道，检查标线连续。 |

- **缩小过度清空的范围。** [亦庄一侧树列](../src/autosim2/citygen/districts/beijing_assets/roads_streetscape.py#L555)在 −18 到 194 米间断开，[园区](../src/autosim2/citygen/districts/sip_assets/streetscape.py#L577)部分树按距主视线 34 米排除。改为按相机投影检查站名、楼梯、桥面和门洞的遮挡，仅移动冲突物。让视野边缘有前景、地面有阴影。各处近景按出行、逛店、停留分组摆放人车，远端用低成本街廓收住道路。
- **消除立面重复。** 亦庄办公楼至少区分入口、首层、上层窗带和机房轮廓。园区用[东方之门幕墙](../src/autosim2/citygen/districts/sip_assets/gate_of_orient.py#L150)和[苏州中心雨棚](../src/autosim2/citygen/districts/sip_assets/suzhou_center.py#L376)检查跨面接缝。[逐面重置 UV](../src/autosim2/citygen/mesh_builder.py#L238)的连续曲面改用累计弧长与标高，雨棚沿曲面双向累计距离。贴棋盘格检查，再换回玻璃。

## 6　R4 · 复评与交付

1. 每处单独提交同机位前后图、实景参考和 A/B/C。新机位另附，保留旧机位做归因。先不提示地点看主图，记录地标和街道的关系，再看自然出现的站名或路牌定位。把“能看出江南”和“能指出平江路思婆桥一带”分开记录。
2. 原尺寸检查树冠、首层、脚下、远景和阴影。不得有明显悬空、穿插、铺装吞路、树球、死黑窗排、整片无变化的广场或道路通向空白地平线。逐图标出最弱区域和仍存问题。未找人评审时写明仅做自查。
3. 在隔离路径重新生成、载入、复拍。核对相机、实际渲染平台、人工摆放保护、模型与纹理来源。交付前将可复用改动写回生成流程。保留旧版及本次 `quality_review` 对照资料。

### 试拍参数备查

对照页的试验均在 UE 5.9 副本上完成，保留原始模型和贴图。以下是找景起点，尚未批准作成片。

- “调整布光”把原太阳强度乘 0.80，光源角 1.6°，三盏补光乘 0.32，天光用 YAML 值的 1.60 倍，饱和度 0.96，曝光补偿亦庄和园区 −0.06、姑苏 0.29。姑苏“柔化直射光”另用 0.64、3°、0.42、2.20、0.97、0.32。
- 位置为相机脚下 ENU 米坐标，后接朝向角、俯仰角、水平视场角，沿用原眼高。亦庄 A 路侧 `[26,17,0] / 98°,3°,79°`，平江路 A 近桥 `[-24.5,-65.5,1.35] / 335°,0°,71°`，姑苏 B 入口 `[19,-132.5,1.45] / 266°,1°,72°`。园区 B 的 20° 仰拍与亦庄 A 立杆挡站房的试拍作为反例保留。

### 可直接交给执行 Agent 的提示词

> 先读 `docs/citygen_render_review.md` 并打开 `outputs/quality_review/index.html` 对照实图。以街区可辨、日景可信为目标，先完成 R0–R2。保护原工程和历史出图，在隔离路径验证重建。用真实 UE 完成平江路 A 的分阶段样片、C 和侧移图，另交亦庄 B 树列对比。优先换树、做店铺进深、石岸和水面，保留原机位用于对照。交付可重建的代码和配置、运行证据、原尺寸图及未解决问题。先交样板给我看，待确认后再扩到 R3–R4。不要把运行成功或旧 T07/T08 的通过记录当作画质验收。
