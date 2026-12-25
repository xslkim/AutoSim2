# AutoSim2 · 北京国贸 CBD 双轨程序化城市生成管线 (`tools/beijing_guomao`)

本模块参考 `SpatiaOS/Wudaokou` 的两阶段纯 Python → Blender C-API 高速网格编译思想，采用 **Clean-Room（净室原创实现）** 方式在 `AutoSim2` 中复刻 **北京朝阳 · 国贸 CBD（大北窑十字）** 核心街区（原点 `WGS84 116.4565°E, 39.9105°N`，核心与中景区 `~3.0 × 2.8 km`，远景天际线基底 `~6.2 × 5.8 km`），同时输出 **路线 A（Blender Cycles 电影级大场景与 360° 全景漫游）** 与 **路线 B（模块化 FBX + HISM → Unreal Engine 5.8 Lumen 实时仿真关卡）**。

## 核心地标与市政体系

- **核心地标精模 (`landmarks_hd.py`)**：
  1. **中信大厦 · 中国尊（528 m）**：双曲圆角方筒“尊”形收腰曲线（底宽 `78m` → 腰部 `54m` → 顶部 `69m`）、四角波浪形青铜口沿、48 道连续香槟银竖向遮阳翼片、7 道避难层深色百叶腰带与塔冠暖金观景内透核。
  2. **中央广播电视总台总部大楼（234 m，“大裤衩”）+ 北配楼 TVCC（159 m）**：严格锚定真实 OSM 基底的双塔双向 `6°` 倾斜塔身、`162~234 m` 高空 L 形双向悬挑连体、三维凸起钛灰斜交钢网格外筒（悬挑高应力区自适应双倍加密菱形网格）、悬挑底面 5 处圆形玻璃观景窗与屋顶悬挑圆形停机坪。
  3. **国贸三期 A 座（330 m）& B 座（296 m）+ 国贸商城裙房 + 国贸一二期**：三期 A 座竹节收分与顶部开放式竖向铝翼灯笼冠、三期 B 座折线钻石皇冠顶、国贸商城 `3D` 挤出“国贸商城 CHINA WORLD MALL”发光金字。
  4. **北京银泰中心（250 m 主塔 + 双 186 m 翼塔）+ 建外 SOHO 白塔群**：主塔顶部标志性**中国红灯笼镂空方格透光冠**、东西翼楼 `YINTAI` / `PICC` 红色发光字，以及西南侧 10 栋纯白方格现代主义建外 SOHO 塔楼群。
  5. **核心区超高层环绕群**：三星大厦（`260 m`）、阳光金融中心（`228 m`）、正大中心双塔（`2×238 m`）、财富金融中心 FFC（`265 m`）、嘉里中心双塔与 SK 大厦。
- **三层互通立交与北京市政体系 (`siteplan_osm.py`, `bridges_and_streets.py`)**：
  - `Shapely 2.2` 二维布尔路网切分 + `mapbox-earcut` 带洞三角化（严格高程分层，零共面闪烁）。
  - **国贸桥三层立交**：地面辅路平交口（`0.0 m`）+ 建国门外大街/建国路东西向跨线主桥（`+6.2 m`）& 东三环跨光华路高架桥（`+6.1 m`）+ 东三环南北向三层高架主桥（`+12.4 m`）+ 四象限曲线互通匝道 + 玻璃钢构人行过街天桥。
  - **北京市政家具与三维路牌**：`Noto Sans SC` + `FontTools` 纯三维挤出悬臂交通指路龙门架、蓝底白字北京路名牌、京式白色圆拱护栏、防撞端头桶、双臂弯杆路灯、八角悬臂红绿灯、公交候车亭、银杏/国槐/白蜡三维有机树冠行道树、三色共享单车及北京红白公交/黄蓝出租/多车道高架与地面车流（共 `17,902` 个实例）。

## 一键重现命令

```powershell
powershell -ExecutionPolicy Bypass -File tools/beijing_guomao/rebuild_guomao.ps1
```

## 产物目录结构

- 配置档：`configs/cities/beijing_chaoyang_guomao.yaml`
- 实景参考图集（15 张 Wikimedia CC 实拍图与署名清单）：`refs/BJ_CBD/`
- 地理底座与 CC0 扫描贴图：`outputs/beijing_guomao/geo/guomao_osm.json`、`outputs/beijing_guomao/art/textures/`
- 纯 Python 编译中间层：`outputs/beijing_guomao/compiled/`（`879,784` 独立面，`17,902` 实例，`~11s` 编译完成）
- **路线 A（Blender Cycles）**：
  - `outputs/beijing_guomao/route_a/Guomao_CBD.blend`
  - `outputs/beijing_guomao/route_a/renders/{CAM_01..CAM_06}.png`（`3840×2160` 4K）+ `PANO_360_Guomao.jpg`（`4096×2048`）
  - `outputs/beijing_guomao/route_a/viewer_360.html`（离线 WebGL 360° 全景漫游器）
- **路线 B（Unreal Engine 5.8 Lumen）**：
  - `outputs/beijing_guomao/route_b/export/`（`59` 个 `SM_GM_*.fbx`、`100` 套 `MI_GM_*` 材质与 `instances.json`）
  - `ue/GuomaoCBD/GuomaoCBD.uproject`（地图 `/Game/CityGen/Guomao/Maps/Guomao_CBD`）
  - `outputs/beijing_guomao/route_b/renders/`（UE 5.8 Lumen 4K 多机位渲染成片）
- 自动化审计报告：`outputs/beijing_guomao/logs/geometry_audit.json`、`ue_guomao_assembly_report.json`
