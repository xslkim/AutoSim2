# AutoSim2 · UE 5.9 多工程场景管理、交通配置与渲染优化指南

本模块为 AutoSim2 提供统一的 **多工程 Unreal Engine 5.9 场景管理架构**，在保持历史基线工程 `ue/AutoSim2City` 与冻结交付包 `outputs/beijing_local/versions/*` 完全只读不变的前提下，提供 **多套独立可打开、可切换街区/全景、可灵活配置交通参与者、并经过 Nanite + 池化材质 + HISM 深度渲染优化的 UE 5.9 工程**。

---

## 1. 提供的独立 UE 5.9 工程清单

所有工程统一锚定国贸桥 ENU 局部米制坐标架（`WGS84 39.9105°N, 116.4565°E`），各自拥有经过浮动原点重对齐的持久化默认关卡（`.umap`）、独立 `Config/` 与一键双击启动脚本 `open_editor.cmd`：

| 序号 | 区域定位 | UE 工程路径 | 默认持久化关卡 (`.umap`) | 默认加载街段 / 全景层 | 默认交通预设 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **北京全景** | `ue/BeijingPanorama/BeijingPanorama.uproject` | `/Game/CityGen/Maps/Beijing_Panorama_Main` | 二至六环地标群 (`panorama-landmarks`) + 全城环路水系绿地 (`panorama-arterials`) + 二至六环 7.6 万栋去重体块 + 挂载国贸核心（支持按需挂载任意高精街段并自动挖孔去重） | `panorama_highway` |
| **2** | **望京地区** | `ue/BeijingWangjing/BeijingWangjing.uproject` | `/Game/CityGen/Maps/Beijing_Wangjing_Main` | `wj-soho`（望京 SOHO）、`wj-greenland`（绿地中心）、`wj`（望京西园四区）、`wj-huacai`（华彩中心）；支持一键增载 `art798`、`art751`、`jingmi`、`syq-ikea` | `tech_campus` |
| **3** | **中关村地区** | `ue/BeijingZhongguancun/BeijingZhongguancun.uproject` | `/Game/CityGen/Maps/Beijing_Zhongguancun_Main` | `zgc`（中关村大街天桥与丹棱街）、`zgc-n`（中关村一号桥）、`zhichun`（知春路 13 号线高架）、`chengfu`（清华科技园）、`wudaokou`（五道口站）；支持切换 `wanliu`、`xueyuan`、`xueqing` | `tech_campus` |
| **4** | **和平里地区** | `ue/BeijingHepingli/BeijingHepingli.uproject` | `/Game/CityGen/Maps/Beijing_Hepingli_Main` | `hepingli-core`（和平里西街北街十字、5 号线和平里北街站、天丰利 MALL、东单菜市场、和平里医院与红砖坡顶院落）、`hepingli-ditan`（地坛东门红墙牌楼与中粮置地）、`hepingli-bridge`（北三环和平西桥—东桥立交）；支持联动 `taiyanggong` | `transit_hub` |
| **5A** | **国贸 CBD 地区** *(推荐扩展 1)* | `ue/BeijingGuomao/BeijingGuomao.uproject` | `/Game/CityGen/Maps/Beijing_Guomao_Main` | `guomao-cbd-core`（中国尊、央视大楼、国贸三期、银泰、建外 SOHO 与国贸桥）+ `guangqu`（广渠快速百子湾）+ `joy-pilot`（朝阳大悦城）；支持增载 `gaobeidian`、`jinchan` | `busy` |
| **5B** | **上地—清河科创区** *(推荐扩展 2)* | `ue/BeijingShangdi/BeijingShangdi.uproject` | `/Game/CityGen/Maps/Beijing_Shangdi_Main` | `shangdi-info`（实创大厦）、`shangdi-five`（上地四至六街）、`shangdi-ten`（辉煌国际）、`shangdi-hub`（清河高铁枢纽）、`shangdi`（上地站 A 口） | `tech_campus` |
| *扩展* | **奥林匹克中心区 / 丰台科技园** | `configs/ue_projects/BeijingOlympic.yaml` / `BeijingFengtai.yaml` | 按需一键生成 (`manage.py build BeijingOlympic`) | 奥运中轴鸟巢水立方安立路 BRT / 丰科路总部基地南苑路快速公交 | `normal` / `busy` |

---

## 2. 统一场景管理 CLI（切换北京街区与全景模式）

在仓库根目录 `E:\AutoSim2` 下通过 [`tools/ue_scene_manager/manage.py`](../tools/ue_scene_manager/manage.py) 统一管理所有 UE 工程配置文件（[`configs/ue_projects/`](../configs/ue_projects)）与 `.umap` 关卡组装：

```powershell
# 1. 查看所有 UE 工程、48 个可选北京街段、7 套交通预设与 3 档渲染优化配置
python -B tools/ue_scene_manager/manage.py list

# 2. 切换工程加载的北京街区（自动重算局部浮动原点并生成无缝 OSM 补景连接非相邻地块）
# 示例：在望京工程中加载 望京SOHO + 绿地中心 + 798艺术区 + 四元桥宜家，并立即重建 UE 关卡
python -B tools/ue_scene_manager/manage.py configure-scene BeijingWangjing --mode district --parcels wj-soho,wj-greenland,art798,syq-ikea --rebuild

# 3. 切换为“全景 + 多处高精街区”混合挂载模式（粗模体块自动按高精街区边界挖孔去重，零重叠闪烁）
python -B tools/ue_scene_manager/manage.py configure-scene BeijingPanorama --mode hybrid --parcels guomao-cbd-core,wj-soho,zgc,hepingli-core --rebuild

# 4. 切换为纯全景模式
python -B tools/ue_scene_manager/manage.py configure-scene BeijingPanorama --mode panorama --rebuild
```

每个工程目录下也已生成快捷脚本：
- 双击 `ue/<ProjectName>/open_editor.cmd`：直接在 Unreal Engine 5.9 编辑器中打开该工程与默认关卡。
- 双击 `ue/<ProjectName>/rebuild_level.cmd`：按最新 YAML/JSON 配置自动更新 `.umap` 关卡。
- 双击 `ue/<ProjectName>/benchmark_level.cmd`：在后台执行 1920×1080 多机位预热与帧率评测。

---

## 3. 多模态交通参与者配置体系

交通系统 [`tools/ue_scene_manager/traffic_config.py`](../tools/ue_scene_manager/traffic_config.py) 基于 `outputs/beijing_city/source.sqlite` 真实道路中心线、单双向属性、车道横向偏移、路缘停车带、非机动车道与人行道几何自动对齐并做有向间距防重叠校验，涵盖 **4 大类 15 款北京城市交通参与者模型**：

1. **社会乘用车 (`passenger_cars` / `parked_cars`)**：`family-sedan`、`hatchback`、`suv`、`estate-car`（支持配置新能源绿牌比例 `--nev-ratio` 及真实京城黑白灰蓝车漆分布）。
2. **公共交通与营运货运 (`taxis` / `buses` / `vans`)**：`jing-taxi`（北京金蓝双色出租车）、`city-bus`（城市公交客车）、`delivery-van`（城市物流厢式货车）。
3. **非机动车与即时配送 (`cyclists` / `couriers` / `parked_two_wheelers`)**：`commuter`（16 帧骑行姿态通勤单车）、`courier`（外卖/闪送电动踏板车骑手）、`city-bicycle`（路缘斜列停放共享单车）、`delivery-scooter`（停放电动踏板车）。
4. **多姿态行人 (`pedestrians`)**：`casual-walker`、`dog-walker`、`hiker`、`road-worker`（市政养护/路口执勤人员，均含 16 帧步态采样）。

```powershell
# 按预设或逐类数量精细定制某 UE 工程的交通参与者，并同步更新关卡与 LevelSequence 动画
python -B tools/ue_scene_manager/manage.py configure-traffic BeijingHepingli `
  --preset transit_hub --cars 40 --taxis 16 --buses 10 --cyclists 28 --couriers 22 --pedestrians 75 `
  --nev-ratio 0.32 --sim-mode hybrid --seed 5901 --rebuild
```

- **渲染与仿真双模式 (`--sim-mode`)**：
  - `instanced`：全部交通参与者（含独立四轮变换）按 `(车型, 姿态, 车漆)` 归并至 `HierarchicalInstancedStaticMeshComponent (HISM)`，数百个角色仅需约 20–35 个实例化组件即可完成绘制。
  - `hybrid`（默认推荐）：核心镜头周边的重点行驶车辆与骑行/行人生成带独立旋转车轮的 `Movable` Actor 并自动烘焙 `/Game/CityGen/Sequences/SEQ_Traffic_Sim`（30 FPS 真实道路曲线轨迹与车轮滚动角），中远景与路侧停放车队全部走 HISM 硬件实例化。
  - `dynamic`：行驶参与者优先生成动态可驱动 Actor。

---

## 4. UE 5.9 工程级渲染效率优化项

针对此前临时关卡方案存在的 **半透明材质拖累整批网格退出 Nanite**、**每槽位动态材质实例（MID）爆炸**、**虚拟阴影贴图（VSM）页池溢出警告** 与 **重复着色器编译** 四大瓶颈，实施了五项核心工程优化：

1. **Opaque / Glass 导出期几何分离（Nanite 覆盖率提升至 96%–99%+）**  
   在 [`mesh_exporter.py`](../tools/ue_scene_manager/mesh_exporter.py) 中将不透明建筑/道路三角面（`SM_*_Opq_*`，强制开启 **Nanite**）与橱窗/幕墙半透明玻璃三角面（`SM_*_Gls_*`，关闭 Nanite、关闭动态投射阴影并设置 1.1 km 视距裁剪）彻底拆分为独立网格流，消除此前“因单个玻璃槽位被迫关闭整栋 18 万面建筑 Nanite”的性能退化，并根治非 Nanite 几何导致的 VSM 物理页溢出。
2. **量化材质实例池化 (`MaterialInstanceConstant` Asset Pooling)**  
   将跨地块颜色与粗糙度参数量化归并至 `/Game/CityGen/Materials/Pool/MI_*` 静态材质实例资产，替代原先逐 Actor 逐槽位创建的数千个 `DynamicMaterialInstance`，大幅提升 Nanite BasePass 合批率。
3. **HISM 硬件实例化交通车队 + 分层视距与距离场裁剪**  
   停放车辆、共享单车与中远景交通全部走 HISM；远景补景 (`surround`) 与全景外环体块 (`panorama-outer-fabric`) 自动关闭 `bAffectDistanceFieldLighting` 与动态阴影投射，按 `performance` / `balanced` / `quality` 三档配置 `LDMaxDrawDistance` 与树冠细叶 LOD 裁剪半径。
4. **跨工程共享着色器与网格缓存 (`ue/SharedDDC`)**  
   所有新建 UE 5.9 工程在 `DefaultEngine.ini` 的 `[DerivedDataCacheGraphs]` 中统一挂载可读写的 `ue/SharedDDC` 并只读回退复用 `ue/AutoSim2City/DerivedDataCache`，避免多套 UE 工程重复编译着色器与距离场。
5. **三档可切换渲染配置文件 (`optimize --profile <performance|balanced|quality>`)**  
   开启纹理流送池（`r.TextureStreaming=True`, 3–6 GB Pool）、Software Lumen + Screen Traces + TSR 超分（`performance` 75% / `balanced` 85% / `quality` 100% HWRT）与 `r.Shadow.Virtual.NonNanite.IncludeInCoarsePages=1`。

```powershell
# 一键将任意工程切换为高帧率实时仿真档或硬件光追高画质档
python -B tools/ue_scene_manager/manage.py optimize BeijingZhongguancun --profile performance --rebuild --benchmark
```
