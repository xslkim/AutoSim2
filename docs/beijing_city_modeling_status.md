# AutoSim2 北京全城程序化三维建模工程状态文档（v4.0 基线与全环线铺开路线图）

> 更新时间：2026-12-26  
> 当前工作分支：`city/beijing-guomao`（同仓库已完成基线分支：`city/blender` 苏州平江路思婆桥专项）  
> 核心目标：以真实地理矢量（OpenStreetMap）与第一视角实景街景（百度全景街景 + 实拍参考）为双重锚点，通过 `1 km × 1 km` 模块化瓦片流水线，实现从北京核心商圈到**二环、三环、四环及全北京城**的高辨识度、GTA 级人眼视角与高空全局双轨（Blender 4.2 Cycles + Unreal Engine 5.8.3 RTX 硬件光追 Lumen）程序化三维重建。

---

## 1. 阶段演进与当前状态总览（v1.0 → v4.0 已交付）

| 版本 | Git 提交 | 建模地理面积 | 核心进展与里程碑 |
| :--- | :--- | :--- | :--- |
| **苏州基线** | `city/blender` | `0.64 km²` | 完成苏州平江路思婆桥历史水乡街区 `bpy` 程序化生成、FBX 导出与 UE 5.8 A/C/shift 三机位渲染验证。 |
| **北京 v1.0** | `city/beijing-guomao` | `~2.1 km²` | 建立国贸桥 WGS84/ENU 原点，完成中国尊（528m）、央视总部、国贸三期、银泰中心、建外 SOHO 等核心地标与双路线管线。 |
| **北京 v2.2** | `727fcae` | `~3.8 km²` | 引入 8 张百度实地街景（`sv_01`–`sv_08`）、15m 进深首层 3D 内透商业店面、多阶植物学行道树、CC0 曲面车队（北京出租车/双层公交/共享单车）与国贸三层互通立交。 |
| **北京 v3.0** | `f809efc` | `~9.7 km²` | 新增程序化商业发光平面贴图库（外汇牌价屏/重奢腕表高定海报/LED 天幕）、合抱国槐与垂柳冠层，并向四向扩展**世贸天阶 220m 天幕、CBD 万达广场、209m 京广中心与 WFC 水晶门厅、通惠河庆丰公园雕花石栏垂柳带**（`sv_09`–`sv_16`）。 |
| **北京 v4.0（当前基线）** | `68031cb` | **`36 km²` 高精连续区 + `150 km²` 远景** | 架构面向全北京的 **`1 km × 1 km` 自动分块 OSM 拉取与模块化瓦片导出管线**，连片扩展至**三里屯太古里/SOHO、东二环朝阳门银河 SOHO、东大桥侨福芳草地、大望桥北京 SKP/华贸中心、双井桥富力广场/乐成中心**（`sv_17`–`sv_24`），完成路线 A/B 各 20 张 4K 成片与 8 站位 360° WebGL 漫游。 |

---

## 2. 统一地理空间坐标系与 `1 km × 1 km` 全城分块规范

- **统一大地坐标原点（`ORIGIN_WGS84`）**：`39.9105°N, 116.4565°E`（北京东三环国贸桥中心）
- **局部平面直角坐标（ENU，单位：米）**：
  - `+X` 指向正东（`KX = 111319.49 * cos(39.9105°) ≈ 85396.04 m/deg`）
  - `+Y` 指向正北（`KY = 111035.00 m/deg`）
  - `+Z` 指向天顶（主机动车道基准面 `Z = 0.000 m`，人行道路缘顶面 `Z = +0.145 m`，通惠河等下沉河道水面 `Z = -1.150 m`）
- **全城瓦片编号约定 `Tile_(tx, ty)`**：
  - 任意整数瓦片 `(tx, ty)` 严格覆盖 `X ∈ [tx * 1000, (tx + 1) * 1000) m`、`Y ∈ [ty * 1000, (ty + 1) * 1000) m`。
  - 原始矢量缓存路径：`outputs/beijing_guomao/geo/tiles/tile_+XX_+YY.json`，跨瓦片按 OSM `node/way/relation ID` 全局唯一去重合并至 `outputs/beijing_guomao/geo/beijing_tiled_osm.json`。
  - 导出网格命名：`SM_GM_06_MID_Urban_Blocks_*_Tile_X*_Y*.fbx`，可直接映射 UE 5.8 World Partition 流式网格。

---

## 3. v4.0 当前量化工程指标与质量审计结果

- **已覆盖瓦片范围**：`tx ∈ [-3, +2], ty ∈ [-3, +2]`（共 `36` 个 `1 km × 1 km` 瓦片 = **`36 km²`** 连续高精城区 + 外围 `[-6.2 km, +6.2 km]` **`150 km²`** 城市天际线体块）。
- **实景参考图归档**：`refs/BJ_CBD/streetview/` 共归档 **24 张百度第一视角街景截图**（`sv_01`–`sv_24`，详见 `refs/BJ_CBD/streetview/manifest.json`）与 `refs/BJ_CBD/` 19 张单反实拍图。
- **地理要素与几何规模**（单次纯 Python 编译耗时 `84.16 s`）：
  - 去重真实 OSM 建筑：**`5,810` 栋**（切分为 `59` 个 `Tile_X*_Y*` 独立网格批次 + `4,548` 个远景天际线街坊）
  - 实测主干道与立交：**`18` 条北京主干道走廊** + **`8` 座多层互通立交桥**（国贸桥、呼家楼桥、长虹桥、双井桥、朝阳门桥、建国门桥、光华桥、通惠河桥）
  - 独立网格多边形：**`6,470,365` 面 / `10,885,802` 顶点**
  - 三维实例化构件：**`118,369` 个实例**（含 `9,125` 辆地面车辆 + `334` 辆高架桥面车辆、五阶植物学国槐/银杏/白蜡/油松/垂柳/黄杨球、路灯、红绿灯、公交候车亭、护栏、共享单车与行人）
- **自动化 BVH 几何空间审计（`outputs/beijing_guomao/logs/geometry_audit.json`）**：
  - 抽检 `36 km²` 全域 **`3,039` 辆地面车辆**：车轮接地误差 `> 65 mm` 违规数为 **`0`**（零悬空、零陷地）。
  - 全部 **`28 / 28` 个相机与 360° 全景站位**（`CAM_S01..S08`、`CAM_E01..E04`、`CAM_M01..M06`、`CAM_01`、`CAM_06`、`PANO_S1..S7`、`PANO_A1`）：周边 `60 cm` 障碍物净空 100% 通过（人眼高度 `1.42–1.72 m`）。
- **双引擎交付产物**：
  - **路线 A（Blender 4.2 LTS Cycles OptiX）**：`outputs/beijing_guomao/route_a/Guomao_CBD.blend`、`20` 张 4K (`3840×2160`) 渲染图、8 站位交互式 360° WebGL 漫游页 `outputs/beijing_guomao/route_a/viewer_360.html`（本地服务：`http://127.0.0.1:8765/viewer_360.html`）。
  - **路线 B（Unreal Engine 5.8.3 RTX 3090 硬件光追 Lumen）**：`201` 个模块化 FBX、`306` 个材质实例、`73` 个 HISM 实例化组自动导入 `ue/GuomaoCBD/GuomaoCBD.uproject`（地图 `/Game/CityGen/Guomao/Maps/Guomao_CBD`，20 台 CineCamera 朝向误差 `≤ 1.28e-6`），完成 `20` 张 4K 硬件光追成片（`outputs/beijing_guomao/route_b/renders/`）。

---

## 4. 代码模块清单与一键复现指南

### 核心脚本架构（`tools/beijing_guomao/`）
- `fetch_beijing_tiles.py`：按 `--tx-min/--tx-max/--ty-min/--ty-max` 自动分块请求 Overpass API（含多镜像容灾）、缓存 `1 km × 1 km` 瓦片并执行跨块 ID 去重。
- `ir_model.py`：跨引擎中间表示层（`DistrictIR` / `TransformScope`），统一管理世界坐标网格生成、PBR/发光贴图材质元数据与实例化矩阵。
- `graphic_textures.py`：基于 `Pillow` + `Noto Sans SC`（SIL OFL）程序化生成 2K 商业 LED 天幕、金融牌价屏、重奢橱窗海报、商场导视与品牌门头贴图。
- `botanical_trees.py` & `vehicles_cc0.py`：五阶植物学北京常见乔灌木生成器与 CC0 曲面汽车/北京金蓝出租车/双层公交/22 辐条单车资产注册器。
- `landmarks_hd.py` / `expanded_districts.py` / `outer_beijing_districts.py`：国贸核心区、内圈四大扩展区及外圈四大商圈（三里屯、银河 SOHO/芳草地、SKP/华贸、双井）1:1 精模地标生成器。
- `siteplan_osm.py` / `bridges_and_streets.py` / `streetscape_hd.py` / `urban_osm.py`：Shapely 2D 布尔路网/步道/水系剖分、多层互通立交、首层 15m 进深 3D 亮灯商业街与模块化瓦片城市肌理生成器。
- `compile_city.py` & `audit_scene.py`：全城几何编译总控与 BVH 车辆接地/相机净空自动审计脚本。
- `route_a_blender.py` & `export_fbx_for_ue.py`：Blender 4.2 Cycles 4K/360° 渲染器与面向 UE 5.8 的模块化 FBX + JSON 清单导出器。
- `rebuild_guomao.ps1`：从编译、审计、路线 A 渲染、FBX 导出到 UE 5.8.3 自动导入与路线 B 4K 硬件光追渲染的一键全流程脚本。

### 复现命令
```powershell
# 1. 增量拉取/更新指定瓦片范围的北京 OSM 数据
python tools/beijing_guomao/fetch_beijing_tiles.py --tx-min -3 --tx-max 2 --ty-min -3 --ty-max 2

# 2. 编译全城中间表示（IR）并运行 BVH 空间几何审计
python tools/beijing_guomao/compile_city.py
"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" --background --python tools/beijing_guomao/audit_scene.py

# 3. 一键执行路线 A（Blender Cycles 4K + 360°）与路线 B（FBX -> UE 5.8.3 Lumen 4K）
powershell -ExecutionPolicy Bypass -File tools/beijing_guomao/rebuild_guomao.ps1
```

---

## 5. 下一阶段路线图：按北京环线全量铺开（v5.0 二环 → 三环 → 四环全闭合）

基于已验证的 `1 km × 1 km` 瓦片架构，下一阶段按北京城市环线由内向外全量闭合：

1. **第一环闭合 · 完整北京二环路与皇城古都中轴线（`tx ∈ [-10..+2], ty ∈ [-5..+4]`，`130 km²`）**
   - 完整闭合**东二环、北二环、西二环、南二环（`32.7 km`）**及二环护城河、什刹海/北海/中南海/龙潭湖水系。
   - 重建古都核心地标与风貌：**天安门城楼与天安门广场（人民大会堂/国家博物馆/人民英雄纪念碑）、故宫紫禁城（午门/角楼/太和殿中轴院落与筒子河）、景山万春亭、国家大剧院钛金属巨蛋、前门正阳门与箭楼、天坛祈年殿、钟鼓楼、王府井与西二环金融街**。
   - 引入**二环内历史胡同四合院青砖灰瓦坡屋顶风貌规则**，避免将现代高层公寓误套入老城保护区。
2. **第二环闭合 · 完整北京三环路全域闭合（`tx ∈ [-13..+3], ty ∈ [-7..+6]`，`238 km²`）**
   - 完整闭合**东三环、北三环、西三环、南三环（`48.3 km`）**及三元桥、马甸桥、四通桥、苏州桥、航天桥、公主坟新兴桥、六里桥、丽泽桥、玉泉营桥、木樨园桥、分钟寺桥互通立交。
   - 新增西/南/北三环核心地标：**405m 中央广播电视塔与玉渊潭、丽泽金融商务区（扎哈丽泽 SOHO 双螺旋塔群）、亮马河燕莎国际风情水岸**。
3. **第三环闭合 · 完整北京四环路与北部奥运科创带（`tx ∈ [-16..+4], ty ∈ [-9..+9]`，`399 km² ≈ 400 km²`）**
   - 完整闭合**东四环、北四环、西四环、南四环（`65.3 km`）**及十里长街（五棵松—四惠 `20 km`）与南北大中轴（大红门—奥森 `19 km`）。
   - 新增北部与四环核心地标：**奥林匹克公园（国家体育场“鸟巢”编织钢构、国家游泳中心“水立方”蓝色气泡膜、奥林匹克塔）、望京 SOHO 三座流线山峰塔楼、中关村/五道口科创走廊、朝阳公园水系**。
   - 升级**分区流式 2D 布尔剖分与多级 LOD 扇区导出架构**，确保 `400 km²`（约 `50,000+` 栋真实北京建筑）在单机内存、Blender 4.2 OptiX 与 UE 5.8.3 RTX 3090 24GB 显存内高速编译与 4K 光追渲染。
