# 静态城市场景程序化建模方案（AutoSim2 · CityGen v2.0）

> **文档定位**：本方案**严格聚焦静态城市场景的程序化建模**，仿真模块后续单独衔接。
> **已锁定基线（2026-12-24 确认）**：
> - **目标引擎**：Windows 本机已安装的 **Unreal Engine 5.9**（RTX 5090，PCG + Nanite + Lumen + OpenUSD 导入）；
> - **跨端模式**：WSL2 Ubuntu 执行轻量 Python GIS / OpenDRIVE / 几何预处理 → Windows 原生 UE 5.9 执行自动化装配与渲染；
> - **City 1（北京）首期切片**：**亦庄荣华中路**（WGS-84 中心参考 `39.79245°N, 116.50573°E`，`800m × 800m`，与开源 DAIR-V2X-V 同区实景对标）；
> - **City 2（苏州）双样板切片**：① **姑苏古城**（干将东路–平江河，`31.3125°N, 120.6336°E`，`600m × 600m`）；② **工业园区 SIP**（星港街–现代大道/金鸡湖西，`31.3180°N, 120.6750°E`，`600m × 600m`）。

---

## 1. 数据源选型结论：为什么不用 Google 街景？

### 1.1 Google Street View 不能直接用的两个硬原因
1. **中国大陆几乎零常规道路覆盖（硬伤）**：受测绘资质与法规限制，Google 街景车从未在大陆开展市政道路采集。对北京、苏州道路坐标调 Google Street View API 几乎全部返回 `ZERO_RESULTS`（仅景区内部有极少量游客上传的 Photo Sphere，无法用于道路和立面建模）。
2. **ToS 禁止与工程障碍**：Google Maps Platform 条款（§3.2.3）明确禁止缓存落盘、抓取、提取纹理或离线 3D 建模；且存在网络访问与 GCJ-02 偏移问题。

### 1.2 开源众包街景现状与破局策略
Mapillary / KartaView 在中国大陆同样高度稀疏，因此**不能**设计成“每栋楼按经纬度抓对应街景照片贴图”。本方案采用**“100% 覆盖的开源地理几何底图 + 中国开源实景数据集驱动的风格/PBR 材质资产库”**四层底座：

| 层级 | 数据内容 | 开源数据源（北京 & 苏州均可用） | 注册要求 |
|---|---|---|---|
| **L1 矢量路网与基底** | 道路拓扑、车道、路口、建筑基底、水系河道、绿地、用地标签 | **OpenStreetMap (OSM)**（Overpass / Geofabrik China PBF）+ **Overture Maps**（Buildings / Transportation） | **免注册** |
| **L2 建筑真实高度** | 逐栋建筑高度（彻底解决中国 OSM 普遍缺 `height` 标签的痛点） | **3D-GloBFP**（中山大学，CC BY 4.0，矢量建筑高度，Zenodo）+ **CNBH-10m**（复旦大学，10m 全国建筑高度栅格，Zenodo） | **免注册** |
| **L3 地形与高程** | 地面高程起伏、河道驳岸高差 | **Copernicus DEM 30m (GLO-30)**（AWS Open Data 公开源） | **免注册** |
| **L4 视觉与街具先验** | 中式建筑立面色板/材质、国标交通标志、信号灯杆型、护栏、行道树、视觉真实感对标基线 | ① **TT100K**（清华 10 万张中国街景与国标标志，免注册）；<br>② **DAIR-V2X-V**（北京亦庄实景，与首期切片同区对标！）；<br>③ **ApolloScape**（北京多路段街景与语义，可选）；<br>④ **UE Fab 免费 Megascans 材质/树木母版** + 稀疏 Mapillary/Wikimedia CC 参考 | TT100K 免注册；DAIR-V2X-V 建议注册（见 §9） |

> **坐标系唯一铁律**：全管线在 Python 侧统一采用 **WGS-84 (EPSG:4326) → 切片局部 ENU 右手米制平面**（以切片中心为 `(0, 0, 0)`，+X 东、+Y 北、+Z 上），**严禁混入 GCJ-02 / BD-09 偏移数据**。进入 UE 5.9 时由唯一换算函数转为厘米左手系：
> `UE_X = ENU_East * 100.0`, `UE_Y = -ENU_North * 100.0`, `UE_Z = ENU_Up * 100.0`，从根源杜绝建筑/路网镜像或偏移。

---

## 2. 总体架构：WSL2 预处理 + UE 5.9 自动化装配

### 2.1 关键架构决策：混合几何装配（解决 UE 路口撕裂难题）

在 UE5 中如果纯靠 Spline Mesh 放样多车道复杂路口（如亦庄双向 8 车道大十字路口 + 右转渠化岛 + 斑马线），极易产生多边形重叠与 Z-fighting。因此本方案明确采用**“精准道路离线三角化 + 城市立面与街具 UE 5.9 PCG 实例化”**的混合架构：

- **道路、路口、路缘石、人行道、标线、斑马线**：在 Python 侧直接从 `road_network.xodr` 精确参数曲线三角化，按材质槽（沥青、人行道砖、白线、黄双线、斑马线、路缘石）导出标准 **OpenUSD (`.usda`/`.usdc`)** 静态网格导入 UE 5.9。
  - 优势：① 视觉路面与 OpenDRIVE 数学车道**偏差严格为 0 cm**（未来接仿真绝不穿模/漂移）；② 大路口无接缝撕裂；③ 不开 UE5 即可用轻量 USD 查看器预检！
- **建筑立面、街具（路牌/信号灯/护栏/路灯/公交站）、行道树、水系与桥梁**：以结构化点云/多边形/样条数据喂给 **UE 5.9 PCG Graph**，发挥 UE 5.9 的 Nanite、HISM 实例化与 Lumen 全局光照优势。

> **关于 UE 5.9 与未来仿真的解耦说明**：所有地理语义与资产描述沉淀在引擎无关的 `CityIR` v1.0（含标准 `.xodr` + `GeoJSON` + `OpenUSD`）。当前直接享受 UE 5.9 最新 PCG/Nanite/Lumen 特性；未来接仿真时，既可在 UE 5.9 内直接做轻量仿真，也可把同一份 `CityIR` 无缝重放到其他支持 OpenDRIVE/USD 的引擎，零锁定风险。

### 2.2 六阶段端到端流水线

```mermaid
flowchart TB
    subgraph WSL["WSL2 (Ubuntu ext4 · 纯 Python 轻量 GIS 栈)"]
        S1["Stage 1: ingest<br/>OSM + Overture + 3D-GloBFP + CNBH-10m + DEM<br/>裁剪缓存 + WGS84→ENU 投影"]
        S2["Stage 2: road_builder<br/>SUMO netconvert → OpenDRIVE (.xodr)<br/>+ GB 5768 车道/非机动车道/标线后处理 + 拓扑质检"]
        S3["Stage 3: road_mesher & urban_geometry<br/>① .xodr 精确三角化 → road_surface.usdc<br/>② 建筑直角化 + 多源高度融合 + 道路零重叠避让<br/>③ 苏州水系/驳岸/桥梁标高提取"]
        S4["Stage 4: visual_style<br/>city_profile.yaml 规则编译<br/>+ 真实路名国标路牌动态纹理生成<br/>+ PBR 材质槽位分配"]
        S5["Stage 5: CityIR v1.0 打包与质检<br/>输出自包含 CityIR + preview.usda<br/>同步至 Windows staging 目录 C:\AutoSim2_UE\CityIR\"]
        S1 --> S2 --> S3 --> S4 --> S5
    end

    subgraph WIN["Windows (RTX 5090 · Unreal Engine 5.9)"]
        S6A["Stage 6A: UE 5.9 Python 自动化导入<br/>UnrealEditor-Cmd.exe 无头脚本 / Remote Python<br/>导入 road_surface.usdc + Terrain + PCG Point/Spline 数据"]
        S6B["Stage 6B: UE 5.9 PCG Graph 装配<br/>PCG_BuildingBuilder (底商+标准层+屋顶)<br/>PCG_RoadsideFurniture (信号灯/路牌/护栏/路灯/行道树)<br/>PCG_WaterAndBridge (河道/驳岸/桥梁)"]
        S6C["Stage 6C: 自动巡检渲染与验收<br/>沿主干道 1.6m 车端视角批量渲染 ≥200 帧<br/>回传 WSL2 计算与 DAIR-V2X-V 的 KID"]
        S6A --> S6B --> S6C
    end

    S5 -->|"跨端同步 (仅同步成品 IR)"| S6A
```

---

## 3. `CityIR` v1.0 精确数据契约（接口冻结）

所有城市切片输出完全一致的目录与 Schema，位于 WSL2 `outputs/city_ir/<city_id>/<tile_id>/`，并在构建完成后单向同步到 Windows `C:\AutoSim2_UE\CityIR\<city_id>\<tile_id>\`：

```text
<tile_id>/
├── manifest.json            # 切片元数据、WGS-84 原点、ENU↔UE5 变换参数、文件校验和
├── road_network.xodr        # 标准 OpenDRIVE 1.4+（经 GB 5768 后处理与连通性质检）
├── road_surface.usdc        # 由 .xodr 精确三角化的道路/路口/人行道/标线 OpenUSD 网格
├── buildings.geojson        # 清洗后建筑轮廓 + 高度 + 建筑语法属性
├── furniture.json           # 街具实例点与折线（信号灯、真实路名路牌、护栏、路灯、树木）
├── water_bridges.geojson    # 水体多边形、驳岸折线、桥梁跨度与桥面抬升曲线
├── terrain_heightmap.png    # 16-bit 灰度高程图 + terrain_meta.json
├── generated_textures/      # 动态生成的中文路牌贴图（如“荣华中路”、“干将东路”）
├── city_profile.yaml        # 城市风格配置文件快照
└── qa_report.json           # 几何与拓扑自动质检结果（不通过则阻断 UE 导入）
```

### 3.1 关键 Schema 字段约定

1. **`manifest.json`**：
   ```json
   {
     "ir_version": "1.0.0",
     "city_id": "beijing",
     "tile_id": "yizhuang_ronghua_01",
     "origin_wgs84": {"lat": 39.79245, "lon": 116.50573, "alt_m": 32.0},
     "tile_size_m": [800.0, 800.0],
     "ue_coord_rule": "X=East*100, Y=-North*100, Z=Up*100",
     "sources": {"osm_date": "...", "height": ["osm", "3d_globfp", "cnbh_10m"], "dem": "copernicus_30m"}
   }
   ```
2. **`buildings.geojson`（每个 Feature 的 `properties`）**：
   - `building_id`: 全局稳定 ID（关联 OSM ID）
   - `height_m`: 最终融合高度（米）；`height_source`: `"osm" | "3d_globfp" | "cnbh_10m" | "profile_fallback"`
   - `floors`: 推算总层数；`podium_height_m`: 首层底商高度（0 表示无底商）；`floor_height_m`: 标准层高
   - `roof_type`: `"flat_parapet"`（平屋顶+女儿墙，北京主流）| `"gabled_tile"`（坡屋顶黛瓦，苏州姑苏主流）
   - `style_class`: 风格类别（如 `yizhuang_tech_office` / `bj_residential_slab` / `gusu_whitewall` / `sip_glass_tower`）
   - `material_id`: 映射到 UE 5.9 材质实例表；`seed`: 确定性随机种子（控制立面色彩微扰与窗帘开关分布）
3. **`furniture.json`（按类型分组）**：
   - `traffic_lights`: `{id, x, y, z, yaw_deg, mount_type: "cantilever_horizontal"|"pole_vertical", arm_length_m}`
   - `road_signs`: `{id, x, y, z, yaw_deg, sign_type: "gantry_blue"|"cantilever_blue"|"speed_limit"|"no_left", texture_relpath, width_m, height_m}`
   - `guardrails`: `[{id, style: "cn_white_bike_fence"|"median_fence"|"canal_stone_rail", polyline_enu: [[x,y,z], ...]}]`
   - `street_lamps` / `trees`: `{id, x, y, z, yaw_deg, species_or_type, scale}`（生成阶段已执行**路口视距净空过滤**）

---

## 4. 核心算法与工程模块详细设计

### 4.1 道路建模与 `.xodr` 精确三角化（`road_builder` + `road_mesher`）
1. **OSM → OpenDRIVE**：调用 `netconvert`（开启 `--junctions.join --tls.guess --ramps.guess --opendrive-output`），把原始 OSM 转换为拓扑合法的 `.xodr`。
2. **中国国标（GB 5768）增强**：
   - 靠右行驶；按主干道（3.5m）/ 次干道（3.25m）/ 非机动车道（2.0–2.5m）/ 人行道（3.0–4.0m）校验并补全车道属性；
   - 自动识别中央分隔带与机非分隔线，写入 `furniture.json` 作为护栏/绿化带生成基准线；
   - 根据路口连接关系（`<junction>` + `<connection>`）自动推算每条进口道的导向箭头（直/左/右/掉头）、停止线与过街斑马线多边形。
3. **离线道路网格生成（`road_mesher`）**：
   - 沿每个 `<road>` 的 `<planView>` 与 `<laneSection>` 按 1.0–2.0m 步长采样生成带 UV 的路面/路缘/人行道条带；
   - 对 `<junction>` 区域用 Shapely 融合所有进出口道路边界轮廓生成平滑路口大面片（杜绝多条 Spline 交叉叠面闪烁），并在路面表面上方 `z + 0.015m` 生成独立标线/斑马线网格层；
   - 打包为单个 `road_surface.usdc`，内置 6 个清晰材质槽：`M_Asphalt`、`M_Sidewalk`、`M_Curb`、`M_Marking_White`、`M_Marking_Yellow`、`M_BikeLane_RedGreen`。

### 4.2 建筑几何清洗与多源高度融合（`urban_geometry`）
1. **清洗与直角化**：过滤 `< 15 m²` 碎多边形；对近似直角的边缘做规整化，避免 OSM 手绘扭曲导致 PCG 立面窗格畸变。
2. **道路零重叠硬约束**：对 `road_surface` 外扩 `0.8m` 安全缓冲，所有建筑多边形执行 `building.difference(road_buffer)`；裁剪后面积不足 `15 m²` 的退化碎块自动剔除。
3. **四级高度融合**：`OSM height/levels` → `3D-GloBFP 矢量 IoU 匹配` → `CNBH-10m 栅格中位值` → `city_profile.yaml` 同类统计均值。并在 `qa_report.json` 记录各来源占比（目标：真实高度覆盖率 ≥ 90%）。

### 4.3 中文国标路牌与立面 PBR 材质策略（`visual_style`）
- **动态中文路牌生成器（Pillow + 开源黑体/思源黑体）**：
  - 读取当前切片 OSM 道路的 `name` 标签（如“荣华中路”、“万源街”、“荣京西街”、“干将东路”、“平江路”），按 GB 5768 蓝底白字规范自动渲染 **1024×512 高清路牌贴图**并写入 `generated_textures/`；
  - UE 5.9 脚本自动将其绑定为路牌网格的动态材质实例，实现**“路牌文字与真实北京/苏州地名 100% 一致”**！
- **建筑立面 PBR 材质母版库**：
  - 结合 Fab 免费基础材质（混凝土、石材、玻璃、灰瓦、白墙灰泥）+ 从 DAIR-V2X-V / ApolloScape / CC 街景统计的中国城市色板与窗墙比参数，在 UE 5.9 中制作 **1 套主控父材质 `M_CityFacade_Master`**（支持色相偏移、窗格行列密度、窗户自发光/反光、底部污渍、随机 Seed 变异），只需 15–25 个轻量化 Material Instance 即可呈现丰富的北京/苏州建筑多样性。

### 4.4 UE 5.9 工程结构与自动化装配脚本（`ue5_builder`）

Windows 侧新建一个干净轻量的 UE 5.9 工程（建议路径 `C:\AutoSim2_UE\AutoSim2City\AutoSim2City.uproject`）：

```text
C:\AutoSim2_UE\
├── CityIR\                          # WSL2 同步过来的各城市切片包
│   ├── beijing\yizhuang_ronghua_01\
│   └── suzhou\gusu_pingjiang_01\
└── AutoSim2City\                    # UE 5.9 独立工程
    ├── AutoSim2City.uproject        # 启用 PythonScriptPlugin, PCG, PCGGeometryScriptInterop, USDImporter, Water
    └── Content\
        ├── Assets\                  # 轻量中式模块化资产库（道路材质、建筑父材质、红绿灯、护栏、路牌框、树）
        ├── PCG\                     # PCG_BuildingBuilder, PCG_RoadsideFurniture, PCG_WaterAndBridge
        ├── Python\                  # build_city.py, render_audit_views.py（由 AutoSim2 仓库同步管理）
        └── Maps\                    # 自动生成的关卡: Beijing_Yizhuang_01.umap, Suzhou_Gusu_01.umap ...
```

**两种运行方式（全自动化 + 可视化微调）**：
1. **一键无头构建**：从 WSL2 经 PowerShell 调用 `UnrealEditor-Cmd.exe AutoSim2City.uproject -ExecutePythonScript=".../build_city.py" -CityIR="C:\AutoSim2_UE\CityIR\beijing\yizhuang_ronghua_01"`，全自动导入 USD 道路、生成建筑与街具 PCG 并保存 `.umap`。
2. **交互式调优**：在 Windows 打开 UE 5.9 编辑器直接查看生成的 `.umap`，调整光照/PCG 规则参数后固化回 `Content/PCG/`。

---

## 5. 双城落地规格（具体切片与风格差异表）

### 5.1 City 1：北京 · 亦庄荣华中路 (`beijing / yizhuang_ronghua_01`)
- **WGS-84 中心**：`39.79245°N, 116.50573°E`（朝林广场 / 荣华中路核心段），切片尺寸 **`800m × 800m`**（覆盖荣华中路主干道及周边 3–4 个典型灯控大十字路口与支路）。
- **核心优势**：① 路网正交规整、无首期难啃的复杂多层立交；② 与开源 **DAIR-V2X-V** 处于同一示范区，可直接用真实行车图像做视觉风格标定与 **KID** 定量验收！
- **典型视觉要素**：
  - 双向 6–8 车道宽沥青主干道 + 明确机非隔离白色护栏 + 宽人行道 + 大型十字路口二次过街安全岛；
  - 建筑以现代化科技园区写字楼（玻璃幕墙、浅灰/米色石材、40–100m）+ 规整高层住宅板楼 + 干净首层底商为主；
  - 悬臂式横臂信号灯、蓝底白字龙门架路牌（“荣华中路”、“荣京西街”等真实路名）；
  - 国槐 / 银杏 / 白杨等北方规整行道树。

### 5.2 City 2：苏州 · 双样板切片（验证跨城泛化能力）

| 切片 | WGS-84 中心与尺寸 | 道路与水系特征 | 建筑与视觉风格 | 泛化验证目标 |
|---|---|---|---|---|
| **样板 A：姑苏古城**<br>(`suzhou / gusu_pingjiang_01`) | `31.3125°N, 120.6336°E`<br>（干将东路–平江河片区）<br>**`600m × 600m`** | 干将东路中轴河道 + 平江河支流、石质驳岸、跨河平桥/小拱桥；2–4 车道窄路与沿河慢行路 | 2–3 层低矮**粉墙黛瓦坡屋顶**、深色木框门窗、临街古风商铺；浓密香樟、垂柳、法桐行道树 | 验证 `PCG_WaterAndBridge`、坡屋顶生成器与江南低矮历史肌理 |
| **样板 B：工业园区 SIP**<br>(`suzhou / sip_xinggang_01`) | `31.3180°N, 120.6750°E`<br>（星港街–现代大道/金鸡湖西）<br>**`600m × 600m`** | 现代规整 6 车道宽路、宽绿化中分带、标准大路口 | 现代化玻璃幕墙高层写字楼与高绿化率住宅区 | 验证与北京亦庄同属现代城区但具江南绿化/水系细节的风格区分度 |

> **泛化验收铁律**：City 2 苏州的构建必须做到 **零 `citygen` 核心 Python 代码改动**，仅新增 `configs/cities/suzhou_*.yaml` + 水系/桥梁与苏式屋顶/材质资产配置即可一键生成。

---

## 6. 独立质检与量化验收体系（零仿真依赖）

| 验收维度 | 检查项 | 自动化工具 | 达标门槛 |
|---|---|---|---|
| **几何与拓扑** | OpenDRIVE 车道连通性、最小曲率、路口连接完整度 | `citygen qa` (Python) | 0 断头错连，全部主干道可连通路由 |
| **空间冲突** | 建筑-道路零重叠；树/灯杆/路牌侵入车道净空与路口视距三角检查 | `citygen qa` (Shapely) | 重叠面积 = `0 m²`，侵入件数 = `0` |
| **高度真实性** | 真实高度（OSM + 3D-GloBFP + CNBH-10m）覆盖比例 | `citygen qa` | ≥ 90% 建筑命中真实高度源 |
| **路面-语义一致性** | `road_surface.usdc` 顶面采样与 `.xodr` 数学路面偏差 | Python 几何抽检 | 最大垂直/水平偏差 **< 5 cm** |
| **UE 5.9 性能** | 单切片 VRAM 占用、1280×720 渲染帧率、缺贴图/悬空检测 | UE 5.9 巡检脚本 | VRAM ≤ 10 GB，FPS ≥ 60，缺失材质 = 0 |
| **视觉真实感** | 沿主干道 1.6m 车端前视相机每 10m 渲染一帧（≥200 帧），计算与真实街景的 **KID** + 人工抽检 | `render_audit_views.py` + KID 脚本 | 北京亦庄与 DAIR-V2X-V 产出可复现 KID 基线；中文路牌清晰可读、标线与建筑比例自然 |

---

## 7. 仓库结构与分阶段实施计划（S0–S4）

### 7.1 `/home/xsl/AutoSim2` 静态建模阶段目录规划
```text
AutoSim2/
├── pyproject.toml
├── configs/
│   └── cities/
│       ├── beijing_yizhuang_ronghua.yaml
│       ├── suzhou_gusu_pingjiang.yaml
│       └── suzhou_sip_xinggang.yaml
├── src/autosim2/citygen/
│   ├── ingest/              # OSM Overpass/PBF, 3D-GloBFP, CNBH-10m, Copernicus DEM
│   ├── road/                # SUMO netconvert 封装, GB 5768 后处理, road_mesher (.usdc)
│   ├── geometry/            # 建筑清洗直角化, 多源高度融合, 道路零重叠裁剪, 水系桥梁
│   ├── style/               # 城市风格绑定, 中文国标路牌贴图生成, PBR 材质映射
│   ├── ir/                  # CityIR Schema 校验, qa_report 生成, Windows 同步器
│   ├── ue5_scripts/         # 同步到 UE 5.9 的 build_city.py 与 render_audit_views.py
│   └── eval/                # UE5 渲染帧 vs 真实街景 KID 视觉域评估
├── tests/                   # 坐标转换、直角化、高度融合、零重叠、Schema 单测
└── docs/
    ├── refactor_design_plan.md
    └── static_city_modeling_plan.md   # 本文档
```

### 7.2 分阶段实施路线（S0–S4）

| 阶段 | 核心交付 | 验收标准（DoD） |
|---|---|---|
| **S0：数据底座与管线骨架** | 初始化 `pyproject.toml` 与 `citygen/` 包结构；WSL2 安装 `sumo` 与 GIS 依赖；跑通北京亦庄 + 苏州双样板的 OSM / 3D-GloBFP / CNBH-10m / DEM 拉取与 ENU 投影 | 一键拉取三个切片原始数据并落盘缓存；`pytest` 投影与 Schema 单测全绿；三切片真实建筑高度覆盖率 ≥ 90% |
| **S1：精准路网 + 白模 USD 预览** | 实现 `road_builder`（`netconvert` + GB 5768 后处理）、`road_mesher`（`.xodr` → `road_surface.usdc`）、`urban_geometry`（建筑清洗/避让/水系）与 `qa_report.json` | 亦庄 `800m×800m` 产出完整 `CityIR` 与 `preview.usda`；通过零重叠与连通性门禁；视觉/几何抽检无错位 |
| **S2：UE 5.9 工程搭建 + 北京亦庄完整成城** | 创建 `C:\AutoSim2_UE\AutoSim2City` UE 5.9 工程；制作基础中式材质/街具资产库 + `PCG_BuildingBuilder` / `PCG_RoadsideFurniture`；实现一键脚本 `build_city.py` + `render_audit_views.py` | 一键在 UE 5.9 自动生成 `Beijing_Yizhuang_01.umap`；VRAM ≤ 10GB、FPS ≥ 60；输出 ≥200 帧车端视角渲染图并完成与 DAIR-V2X-V 的 KID 视觉基线对比 |
| **S3：水系桥梁 + 苏州双样板泛化** | 补齐 `PCG_WaterAndBridge` 与苏式粉墙黛瓦坡屋顶模块；新增 `suzhou_gusu_pingjiang.yaml` 与 `suzhou_sip_xinggang.yaml` | **零 `citygen` 核心代码改动**一键生成苏州姑苏与工业园区两个 UE 5.9 关卡并通过全部质检 |
| **S4：标准化收口与仿真契约冻结** | 固化 `CityIR` v1.0 规范、一键重跑脚本与文档；验证道路 `.xodr` 与 UE 5.9 网格精度 < 5cm | 静态建模阶段完整收口，随时可无缝接入下一阶段的轻量化仿真核心 |

---

## 8. 需要你配合注册与准备的操作清单

**好消息：S0 和 S1 阶段的核心地理建模完全免注册，零阻塞即可起步！**  
为了在 S2（北京亦庄风格化与视觉对标）达到最佳画质，以下 3 项按优先级整理，你可以利用空闲时间顺手完成：

### 项 1【强烈推荐 · 免费 · ~3 分钟】：OpenDataLab 统一账号（一站搞定 DAIR-V2X / ApolloScape / TT100K / ONCE）
- **为什么换这里**：清华官方旧站 `thudair.baai.ac.cn` 经常登录异常或断链；上海人工智能实验室维护的 **OpenDataLab** 国内高速直连，**一个账号同时覆盖 DAIR-V2X（北京亦庄）、ApolloScape（北京街景）、TT100K（中国国标路牌）、ONCE 全部四个数据集**，且支持按文件/子集精准下载！
- **怎么弄**：
  1. 打开 `https://opendatalab.com`（支持手机号 / 微信 / GitHub 一键注册登录）
  2. 分别打开所需数据集页面点击确认协议即可访问：
     - DAIR-V2X（北京亦庄）：`https://opendatalab.com/OpenDataLab/DAIR-V2X`
     - TT100K（国标交通标志）：`https://opendatalab.com/OpenDataLab/TT100K`
     - ApolloScape（北京街景参考）：`https://opendatalab.com/OpenDataLab/ApolloScape`
  3. 如需后续在 WSL2 命令行直接按需拉取少量样片，在 OpenDataLab 个人中心生成一个 **Access Key (AK/SK)**（后续配合 `openxlab` CLI 使用，不需要全量下载几十 GB 数据）。
  4. *备选参考*：官方 GitHub 仓 `https://github.com/AIR-THU/DAIR-V2X` 的 README 里也提供小型样例数据链接。

### 项 2【强烈推荐 · 免费 · ~5 分钟】：UE 5.9 / Fab 免费基础资产入库（大幅提升渲染真实感）
- **用途**：既然 Windows 已装好 UE 5.9，可直接用你已有的 **Epic Games 账号**在 **Fab**（Unreal 官方资产库，含免费 Quixel Megascans）领取几套免费通用母版，避免从零手搓贴图和树模：
  1. **路面材质（1–2 套）**：搜索 `Megascans Asphalt` / `Concrete Sidewalk`（免费）
  2. **建筑表面材质（3–4 套）**：搜索 `Megascans Concrete`、`Brick`、`Plaster / Stucco`（白墙灰泥，苏州姑苏刚需）、`Roof Tiles`（灰瓦）
  3. **行道树与灌木（1–2 套免费 Nanite Foliage 包）**：如 `European Beech` / `Broadleaf Forest` / `Megascans Trees` 免费树包（先选形态接近北方国槐/江南香樟的阔叶乔木）
- **怎么弄**：打开 Windows 上的 **Epic Games Launcher → Fab**（或浏览器登录 `https://www.fab.com`），搜上述关键词筛选 `Price: Free`，点击 `Add to My Library` 即可，等 S2 建好 UE 5.9 工程后一键导入。

### 项 3【可选 · 免费 · ~3 分钟】：Mapillary Developer Token（探索性稀疏街景补充）
- **用途**：测试北京亦庄/苏州平江路是否恰好有众包街景命中（不强依赖，没有也不影响任何流程）。
- **怎么弄**：
  1. 访问 `https://www.mapillary.com/dashboard/developers` 并注册登录
  2. 点击 **Register Application**，任意填一个应用名（如 `autosim2-citygen`），勾选 **Read** 权限
  3. 生成后复制 **Client Token**（格式如 `MLY|123456...|abcdef...`），后续写入本地 `.env`（不入 git）。

### 附：Windows UE 5.9 本机信息核对（无需现在操作，动工 S2 前确认即可）
- 确认 UE 5.9 的安装根目录（例如 `C:\Program Files\Epic Games\UE_5.9\`）；
- 确认 Windows C 盘（或你偏好的高速 SSD 盘）预留约 **30–50 GB** 空间用于 `C:\AutoSim2_UE\` 工程与材质缓存。
