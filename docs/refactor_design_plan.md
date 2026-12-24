# 自动驾驶轻量化仿真重构设计方案与实施计划（AutoSim2）

> **定位**：新建独立仓库（建议 `/home/xsl/AutoSim2`），保留 [AutoSim](file:///home/xsl/AutoSim/README.md) 与 [MySim](file:///home/xsl/MySim/README.md) 只读参考。
> **核心主线**：**轻量化闭环仿真** + **静态场景全程序化构建（开源地图 + 开源街景 → 纯 UE5）** + **双部署环境兼容（Windows+WSL2 & Linux Docker）**。
> **首批目标城市**：City 1 **北京** → City 2 **苏州**。

---

## 1. 重构原则与取舍清单（参考两仓，去重减负）

两个参考仓库分别踩通了“平台架构”和“UE5 实战运维”两类坑，但也各自背负了较重的历史包袱。本次重构坚持**轻量优先、接口先行、静态单依 UE5**：

| 维度 | 从 [AutoSim](file:///home/xsl/AutoSim/docs/architecture.md) 吸收 | 从 [MySim](file:///home/xsl/MySim/AGENTS.md) 吸收 | 本次明确**砍掉**（轻量化裁剪） |
|---|---|---|---|
| **引擎与渲染** | 清晰的 Python 分层包结构（`src/` + `pyproject.toml` + `pytest` + `ruff`） | CARLA 0.10 (UE5.5) 实测闭环经验、车型池探测、同步模式退出保护 | ❌ CARLA UE4 (0.9.x)<br>❌ Cosmos / Drive-Dreams-7B（~70GB 权重）<br>❌ gsplat / DriveStudio 静态 3DGS 轨道 |
| **静态场景** | 中国道路场景要素认知（机非混行、中式路口、非商用数据合规边界） | UE5 高保真渲染评估与 KID 视觉域差距量化方法 | ❌ 手工美术建图 / 商业街景（百度/高德/腾讯）<br>❌ 仅限 Town04/Town10 内置地图 |
| **动态场景** | 中国典型博弈行为参数（如 [cn_aggressive_cutin.py](file:///home/xsl/AutoSim/src/autosim/scenarios/cn_aggressive_cutin.py)） | `BackgroundTraffic` 可复现随机种子 + 距离保护（[bg_traffic.py](file:///home/xsl/MySim/tools/bg_traffic.py)） | ❌ 臃肿的 Bench2Drive `leaderboard` + `scenario_runner` 重度耦合 |
| **算法接入** | [protocol.py](file:///home/xsl/AutoSim/src/autosim/e2e_plugins/protocol.py) 的 `Observation` / `Action` 契约 + [pure_pursuit.py](file:///home/xsl/AutoSim/src/autosim/kinematics/pure_pursuit.py) 轨迹跟踪 | 跨 conda 环境 Socket RPC 隔离模式（[t33_simlingo_agent_server.py](file:///home/xsl/MySim/tools/t33_simlingo_agent_server.py)）、软重置免重复冷加载、ckpt 严格键校验 | ❌ 仿真核心 env 内硬绑 PyTorch/模型依赖 |
| **部署与运维** | Docker CARLA 启动约定 | [server_watchdog.py](file:///home/xsl/MySim/tools/server_watchdog.py) 6 大防坑机制（winNAT 端口检测、adapter 轮询 + 显存增量校验、子进程探活防半开 TCP 挂死、按端口精准杀进程） | ❌ 任务编号脚本堆砌（`tools/t05–t45`）与硬编码路径 |
| **评测与诊断** | EPDMS + `verify_batch` L1/L2/L3（ENG/ALG/SCN）自动根因分类 | 纯函数唯一事实源 [scoring_core.py](file:///home/xsl/MySim/tools/ue5harness/scoring_core.py)（零 CARLA 依赖）+ 视觉域 KID | ❌ proxy/navsim 混跑口径不统一 |

---

## 2. 总体分层架构

系统拆分为 **5 个松耦合核心域**，其中离线程序化建图（`citygen`）与在线闭环仿真（`sim` + `planner`）仅通过版本化的 **`CityIR` + UE5 地图资产** 衔接；仿真核心与模型推理仅通过 **`PlannerRPC`** 衔接：

```mermaid
flowchart TB
    subgraph L1["1. 离线程序化场景管线 (citygen)"]
        OSM["开源地图<br/>OSM / Overpass / DEM"] --> Ingest["采集与裁剪<br/>(北京 / 苏州 ROI)"]
        SV["开源街景<br/>Mapillary / KartaView / Panoramax"] --> Extract["街景语义与立面提取<br/>(立面贴图 / 路牌 / 护栏 / 树种)"]
        Ingest --> IR["统一中间表示 CityIR<br/>(OpenDRIVE .xodr + GeoJSON + Atlas + Style YAML)"]
        Extract --> IR
        IR -->|"Level 1 秒级预览"| ODR["CARLA 0.10<br/>generate_opendrive_world"]
        IR -->|"Level 2 完整资产"| UE5Build["UE5.5 Python + PCG / OpenUSD<br/>生成并打包自定义 UE5 地图"]
    end

    subgraph L2["2. 双环境部署与守护层 (deploy)"]
        WinWSL["Windows 原生 UE5 CARLA<br/>+ WSL2 Watchdog"]
        Docker["Linux Docker UE5 CARLA<br/>+ Container Watchdog"]
    end

    subgraph L3["3. 轻量闭环仿真核心 (sim, 纯 py3.11 + carla-ue5-api)"]
        Runtime["UE5 Sync Runtime<br/>(时钟 / 传感器 / 交通流 / 轻量动态事件)"]
        Tracker["Kinematics Tracker<br/>(Pure Pursuit / 直接控制旁路)"]
        Recorder["轻量录制器<br/>(TickRecord JSONL + 关键帧)"]
    end

    subgraph L4["4. 跨环境算法接入层 (planner)"]
        InProc["进程内直调<br/>(Dummy / Rule / Autopilot)"]
        RPC["PlannerRPC (TCP / Unix Socket + 二进制帧)<br/>隔离不同 Conda / PyTorch 环境"]
        Models["SimLingo / AutoMoT / SparseDriveV2 / Senna"]
        RPC --> Models
    end

    subgraph L5["5. 纯函数评测与诊断层 (eval, 零 CARLA 依赖)"]
        DS["DS / SR 违章评分<br/>(scoring_core)"]
        EPDMS["EPDMS 轨迹评测"]
        Diag["L1-L3 根因诊断<br/>+ 视觉域 KID (UE5 vs 真实街景)"]
    end

    ODR --> Runtime
    UE5Build --> Runtime
    WinWSL --> Runtime
    Docker --> Runtime
    Runtime -->|"Observation"| InProc
    Runtime -->|"Observation"| RPC
    InProc -->|"Action"| Tracker
    RPC -->|"Action"| Tracker
    Tracker -->|"VehicleControl"| Runtime
    Runtime --> Recorder
    Recorder --> DS
    Recorder --> EPDMS
    Recorder --> Diag
```

---

## 3. 核心专题：静态场景全程序化构建（开源地图 + 开源街景 → UE5）

### 3.1 开源数据源与合规边界

| 要素 | 主数据源（开源合规） | 备选 / 补充 | 产出内容 |
|---|---|---|---|
| **路网与拓扑** | OpenStreetMap (Overpass API / Geofabrik China PBF) | — | 道路中心线、车道数、限速、单双行、非机动车道、人行横道、路口信号灯、建筑轮廓 (`building=*`)、水系 (`waterway=*`, `natural=water`)、绿地 |
| **高程与地形** | Copernicus DEM 30m (GLO-30) | SRTM 30m / 平面兜底 | 地面高程网格、立交桥/跨河桥标高提示 |
| **街景与视觉先验** | **Mapillary API v4**（CC-BY-SA，自带图像 + 语义分割 + 交通标志/设施点云检测） | **KartaView** (OpenStreetCam) / **Panoramax**；北京可辅以 **ApolloScape** 公开研究集（非商用） | 建筑立面裁剪贴图、色板/窗墙比、中式路牌/门架类型、信号灯杆型、护栏样式、行道树种与间距、路面磨损纹理 |

> [!IMPORTANT]
> **街景稀疏性兜底设计（中国城市落地关键）**：开源街景（Mapillary / KartaView）在北京、苏州核心干道与景区有一定覆盖，但无法保证每条支路 100% 稠密。因此管线采用**“实景优先 + 城市风格语法回退”**双机制：
> 1. 路段命中开源街景 → 直接从该段街景提取真实立面贴图、标志牌、树种与护栏参数；
> 2. 路段缺失开源街景 → 按建筑/道路 OSM 标签（`residential`/`commercial`/`historic`/`primary`）自动回退到由**同城已采集街景统计生成**的 `city_profile.yaml` 参数库与纹理图集。
> 这样既保留真实街景驱动的视觉保真度，又保证任意选区 **100% 确定性生成，绝不因缺图中断**。

### 3.2 统一中间表示 `CityIR`

将“地图/街景解析”与“UE5 资产生成”彻底解耦，输出纯文件、可版本控制、可人工抽检的 `CityIR` 目录：

```text
assets/cities/<city_id>/<tile_id>/
├── manifest.json            # 投影坐标原点(UTM/ENU)、bbox、数据源版本与哈希
├── road_network.xodr        # 标准 OpenDRIVE 1.4+（经 SUMO netconvert + 中式车道规则后处理）
├── buildings.geojson        # 建筑基底多边形、层高、屋顶型、分配的立面材质 ID
├── furniture.json           # 信号灯、中式蓝/黄/白路牌(含文字/图标)、机非护栏、路灯、树木实例点
├── water_terrain.json       # 高程图引用 + 水体多边形 + 桥梁跨度（苏州刚需）
├── facade_atlas/            # 街景提取并正射校正后的可平铺 PBR 贴图(albedo/normal/roughness)
└── city_profile.yaml        # 城市风格语法与缺失路段回退规则
```

**OSM → OpenDRIVE 中式道路后处理关键点**：
- 优先使用 **SUMO `netconvert`**（`--osm-files ... --opendrive-output ... --junctions.join --tls.guess`）替代粗糙的原生 `Osm2Odr`，再运行自研 `xodr_china_postprocess.py`：
  - 规范中国大陆靠右行驶（RHT）与标准车道宽度（机动车道 3.25–3.75m，非机动车道 1.5–2.5m）；
  - 修复路口停止线、斑马线与红绿灯相位绑定，确保 `carla.Map.get_waypoint()` 与 TrafficManager 连续不报错。

### 3.3 UE5 两级落地模式（兼顾快速迭代与高保真渲染）

CARLA 0.10 Shipping 包本身不支持 Python API 运行时直接导入任意 `.fbx`/`.glb` 模型，因此设计**同源两级落地**，用同一份 `CityIR` 无缝推进：

| 级别 | 实现机制 | 依赖 | 产出耗时 | 适用阶段与能力 |
|---|---|---|---|---|
| **Level 1：秒级闭环预览** | `client.generate_opendrive_world(xodr_str, params)` + CARLA 0.10 内置 prop 稀疏布景 | 仅需已安装的 CARLA 0.10 Shipping | **~5–15 秒** | M2 早期即可立即验证北京/苏州真实路网拓扑、Waypoint、红绿灯、TrafficManager、闭环轨迹规划与评分 |
| **Level 2：完整程序化 UE5 城市场景** | **UE5.5 Python Editor Script + PCG Graph（或 OpenUSD 导入）**读取 `CityIR`：程序化放样道路/标线、实例化带街景立面 PBR 贴图的建筑、PCG 散布行道树/护栏/中式路牌/灯杆、水体材质（苏州河道）与 Lumen/Nanite 光照，最后 Cook 打包为 CARLA 0.10 可加载地图包（`TownBeijing_*` / `TownSuzhou_*`） | UE5.5 Editor / CARLA 0.10 源码构建环境（一次性准备，可跑在服务器或本机） | **分钟级自动生成 + 离线 Cook** | 最终高保真纯视觉仿真与真实街景 KID 域差距对标 |

> [!TIP]
> `CityIR` 同时提供一个轻量 **OpenUSD (`.usda`) / glTF 导出器**，可在无 UE5 Editor 的环境中用轻量查看器直接检查几何、立面贴图与路网对齐，大幅降低调试成本。

### 3.4 双城落地规格：北京（City 1）与苏州（City 2）

| 维度 | City 1：北京 (`beijing`) | City 2：苏州 (`suzhou`) |
|---|---|---|
| **代表道路特征** | 宽阔双向多车道主干道（6–8 车道）、辅路与机非隔离护栏、大型灯控平交口、环路出入口/高架桥阴影 | **双样板验证泛化**：① 姑苏古城（窄路、沿河单/双车道、石拱/平桥、林荫遮挡、人车混行）；② 工业园区 SIP（现代规整宽路、大路口、绿化带） |
| **街景视觉特征** | 北方灰白/米色现代办公与住宅立面、玻璃幕墙、蓝底白字大尺寸指路门架、横臂信号灯、国槐/杨树行道树 | 姑苏粉墙黛瓦低层建筑、河道水面反光与驳岸护栏、绿荫浓密（香樟/垂柳/法桐）、江南尺度路牌 vs 园区现代立面 |
| **首期选区规模** | 1–2 个 `800m × 800m` 典型切片（如中关村大街/望京核心路网），控制静态面数与 VRAM < 12GB | 2 个 `600m × 600m` 切片（姑苏干将路–平江片区 + 工业园区金鸡湖周边），验证零代码改动跨城迁移 |
| **管线泛化检验** | 跑通端到端管线，沉淀中式通用资产库（标线/路牌/信号灯/护栏） | 仅新增 `suzhou_profile.yaml` + 水体/桥梁模块，验证 `citygen` 核心管线不硬编码北京 |

---

## 4. 核心接口契约（冻结设计边界）

### 4.1 双环境部署与守护协议（`deploy/base.py`）

屏蔽 Windows+WSL2 与 Linux Docker 差异，将 [MySim/tools/server_watchdog.py](file:///home/xsl/MySim/tools/server_watchdog.py) 实战踩坑能力结构化沉淀：

```python
@dataclass(frozen=True)
class ServerEndpoint:
    host: str                  # WSL2 动态宿主 IP 或 Docker 容器地址
    rpc_port: int              # CARLA RPC 端口
    tm_port: int               # TrafficManager 端口（多实例严格错开）
    backend: Literal["windows_wsl2", "linux_docker"]

class SimLauncher(Protocol):
    def ensure_running(self) -> ServerEndpoint: ...
    def is_alive(self) -> bool: ...          # 强制子进程隔离探活，防半开 TCP C 层 recv 永久挂死
    def restart(self) -> ServerEndpoint: ... # 清理后重启 + 健康校验
    def stop(self) -> None: ...              # 按 rpc_port 精准终止，绝不误伤并发实例
```

- **`WindowsWSL2Launcher` 内置铁律**（继承自 MySim 踩坑实录）：
  1. 启动前自动执行 `netsh int ipv4 show excludedportrange tcp` 预检端口冲突；
  2. 轮询 `-graphicsadapter` 候选列表 `[0, 2, 1, 3]`，并以 `nvidia-smi` 显存增量（≥4GB）验证真正跑在 RTX 5090；
  3. 宿主 IP 动态解析（`ip route show | awk '/default/{print $3}'`），绝不硬编码 `localhost`；
  4. PowerShell 调用统一加 `timeout`，防止 WSL interop 管道残留挂死。
- **`LinuxDockerLauncher` 内置铁律**：
  1. 管理 `carlasim/carla:0.10.x` 容器生命周期，支持 `-RenderOffScreen` 与 `--gpus device=...`；
  2. 挂载宿主机 `assets/cities/` 地图包目录，自动加载自定义北京/苏州 `.pak`。

### 4.2 统一算法接入协议与跨环境 IPC（`planner/protocol.py` + `planner/rpc.py`）

融合 [AutoSim/protocol.py](file:///home/xsl/AutoSim/src/autosim/e2e_plugins/protocol.py) 的干净数据结构与 [MySim](file:///home/xsl/MySim/tools/t33_simlingo_agent_server.py) 的跨环境隔离能力：

```python
class Observation(TypedDict, total=False):
    tick: int
    timestamp: float
    images: dict[str, np.ndarray]        # {cam_id: HxWx3 uint8 RGB}
    intrinsics: dict[str, np.ndarray]    # {cam_id: 3x3 float32}
    extrinsics: dict[str, np.ndarray]    # {cam_id: 4x4 float32, cam->ego}
    lidar: Optional[np.ndarray]          # Nx4 float32 (可选，兼容 AutoMoT 等多模态模型)
    ego_state: dict                      # {x, y, z, yaw, speed, accel, yaw_rate, steer}
    nav_command: str                     # LEFT | RIGHT | STRAIGHT | FOLLOW | CHANGE_LANE_*
    target_points: np.ndarray            # Kx2 ego 系目标点
    route_world: Optional[np.ndarray]    # Nx3 全局参考路径（仅 reset 或按需传）

class Action(TypedDict, total=False):
    trajectory: Optional[np.ndarray]     # Kx3 (x, y, heading) ego 系；优先交由 Pure Pursuit 跟踪
    control: Optional[dict]              # {throttle, brake, steer}；直接控制模型（如 SimLingo）旁路跟踪器
    meta: dict                           # {inference_ms, raw_output, ...}

class Planner(Protocol):
    def reset(self, scenario_meta: dict) -> None: ...
    def step(self, obs: Observation) -> Action: ...
    def close(self) -> None: ...
```

**`PlannerRPC` v1.0 传输优化**（修复 MySim v0.2 JSON+base64 的序列化开销）：
- 采用 **Length-Prefixed Binary Framing**（4 字节 header 长度 + MsgPack/JSON 元数据 + 原始连续图像/点云 bytes 零拷贝拼接），支持 TCP（跨容器/主机）与 Unix Domain Socket（同机极速）；
- 仿真侧提供 `RemotePlanner(Planner)` 客户端，模型侧提供 `serve_planner(planner, addr)` 服务端；
- 保留 MySim 实测关键特性：**软重置（模型权重常驻显存，多路线零冷加载）**、心跳保活、单步超时 fail-fast、启动时 ckpt `missing/unexpected` 严格门禁。

### 4.3 轻量化场景与动态行为模型（`sim/scenarios/`）

摆脱 `scenario_runner` 的重型依赖，用轻量声明式 YAML + Python 原子行为描述城市测试场景：

```yaml
id: beijing_zgc_aggressive_cutin_01
city: beijing
tile: zgc_01
map_mode: ue5_pak            # 或 opendrive_runtime
dt: 0.05                     # 20 Hz 同步步长（兼容 SimLingo/AutoMoT）
max_sim_time: 90.0
seed: 42
route:
  waypoints: [[x0, y0, z0], [x1, y1, z1], ...]
traffic:
  background_vehicles: 12
  ebike_ratio: 0.25          # 中国场景特色：非机动车道两轮车流
events:
  - type: aggressive_cut_in
    trigger_dist_m: 18.0
    from_lane: left
    delta_speed_ms: 4.0
```

首批内建 4 个轻量纯 CARLA 0.10 原子行为（参考 AutoSim `cn_*`）：`AggressiveCutIn`、`EbikeLateralIntrusion`、`CrosswalkPedestrian`、`StaticObstacleYield`。

### 4.4 纯函数统一评测层（`eval/`）

仿真器每 tick 仅落盘规范化的 `TickRecord`（JSONL）+ 可选关键帧；评测层**零 CARLA 依赖**，可离线重算：
1. **DS / SR 评分**（迁自并清理 [scoring_core.py](file:///home/xsl/MySim/tools/ue5harness/scoring_core.py)）：路线完成率、碰撞分类、闯红灯、偏离车道、卡死超时。
2. **EPDMS 评分**（统一口径，消除 AutoSim Phase 2 的 proxy/navsim 混用）：默认纯 Python 确定性实现 + 可选 NAVSIM adapter。
3. **L1–L3 自动诊断**（参考 AutoSim `verify_batch.py`）：自动归类 `ENG`（工程/传感器/RPC 异常）、`ALG`（规划控制失效）、`SCN`（场景触发/几何异常）。
4. **视觉域对齐指标（KID / FID）**：直接对比 UE5 渲染帧与对应路段的**开源真实街景帧**，量化北京/苏州程序化建图的视觉保真度进步！

---

## 5. 新仓库目录结构（`/home/xsl/AutoSim2`）

```text
AutoSim2/
├── pyproject.toml                   # 精简依赖，extras 分组: [sim], [citygen], [eval], [dev]
├── README.md
├── configs/
│   ├── deploy/
│   │   ├── windows_wsl2.yaml        # 本机 RTX 5090 + Windows CARLA 0.10
│   │   └── linux_docker.yaml        # 服务器 Docker CARLA 0.10
│   ├── cities/
│   │   ├── beijing_zgc.yaml         # 北京首期切片与风格语法
│   │   └── suzhou_gusu_sip.yaml     # 苏州双样板切片与风格语法
│   └── scenarios/                   # 轻量 YAML 测试场景集
├── src/autosim2/
│   ├── citygen/                     # 离线程序化静态场景构建
│   │   ├── ingest/                  # OSM Overpass/PBF + DEM + Mapillary/KartaView 抓取
│   │   ├── road/                    # SUMO netconvert 封装 + 中式 OpenDRIVE 后处理
│   │   ├── streetview/              # 街景语义/立面正射提取 + 风格统计
│   │   ├── ir/                      # CityIR Schema 校验 + OpenUSD/glTF 预览导出
│   │   └── ue5_builder/             # Level 1 OpenDRIVE 预览 & Level 2 UE5.5 Python+PCG 建图脚本
│   ├── deploy/                      # 双环境启动与守护
│   │   ├── base.py
│   │   ├── windows_wsl2.py          # 整合 MySim Watchdog 全部防坑机制
│   │   └── linux_docker.py
│   ├── sim/                         # 轻量 UE5 闭环仿真核心
│   │   ├── runtime.py               # CARLA 0.10 同步循环（含安全退出处理）
│   │   ├── sensors.py               # 相机/LiDAR/碰撞/交通灯采样器
│   │   ├── traffic.py               # 车型池探测 + 可复现背景交通
│   │   ├── events.py                # 轻量中国动态事件原语
│   │   ├── kinematics.py            # Pure Pursuit + Bicycle
│   │   └── recorder.py              # TickRecord JSONL + 关键帧
│   ├── planner/                     # 算法协议与跨环境 IPC
│   │   ├── protocol.py              # Observation / Action / Planner
│   │   ├── rpc.py                   # 二进制帧 Socket Client & Server
│   │   ├── builtin/                 # Dummy / Autopilot / ConstantSpeed
│   │   └── adapters/                # SimLingo / AutoMoT / SparseDriveV2 轻量壳（各自 conda 运行）
│   ├── eval/                        # 纯函数离线评测与诊断
│   │   ├── scoring_core.py          # DS / SR
│   │   ├── epdms.py                 # 统一 EPDMS
│   │   ├── diagnose.py              # L1-L3 (ENG/ALG/SCN)
│   │   └── visual_domain.py         # KID (UE5 渲染 vs 开源真实街景)
│   └── cli.py                       # 统一入口: autosim citygen / run / batch / eval / serve-planner
├── tests/                           # 纯单测（无 CARLA 亦可秒跑）+ integration 标记
└── docs/
    ├── architecture.md
    └── known_pitfalls.md            # 继承 MySim 实测 UE5 坑录，持续维护
```

---

## 6. 从 AutoSim / MySim 的精确迁移清单

| 目标模块 (`AutoSim2`) | 参考源文件 | 迁移方式 | 关键改造点 |
|---|---|---|---|
| `deploy/windows_wsl2.py` | [MySim/tools/server_watchdog.py](file:///home/xsl/MySim/tools/server_watchdog.py) | 重构抽象 | 去硬编码路径/端口；加 `netsh` 保留段预检；实现 `SimLauncher` 协议 |
| `deploy/linux_docker.py` | [AutoSim/scripts/ensure_carla.sh](file:///home/xsl/AutoSim/scripts/ensure_carla.sh) | Python 化重写 | 面向 CARLA 0.10 镜像，支持自定义地图包挂载与子进程探活 |
| `sim/runtime.py` & `traffic.py` | [MySim/tools/ue5harness/route_executor.py](file:///home/xsl/MySim/tools/ue5harness/route_executor.py), [MySim/tools/bg_traffic.py](file:///home/xsl/MySim/tools/bg_traffic.py), [AutoSim/src/autosim/core/carla_runtime.py](file:///home/xsl/AutoSim/src/autosim/core/carla_runtime.py) | 融合精简 | 保留 UE5 车型池探测、先落盘后恢复异步（防 exit 134 abort）、支持 OpenDRIVE 动态世界与打包地图双加载 |
| `sim/kinematics.py` | [AutoSim/src/autosim/kinematics/pure_pursuit.py](file:///home/xsl/AutoSim/src/autosim/kinematics/pure_pursuit.py) | 精简移植 | 剥离硬编码 UE4 域差补丁为可配置参数，保留自适应前瞻与非对称刹车增益 |
| `sim/events.py` | [AutoSim/src/autosim/scenarios/cn_aggressive_cutin.py](file:///home/xsl/AutoSim/src/autosim/scenarios/cn_aggressive_cutin.py) 等 `cn_*.py` | 行为参数参考重写 | 去除 `py_trees`/`srunner` 依赖，用纯 CARLA 0.10 tick 状态机实现 |
| `planner/protocol.py` & `rpc.py` | [AutoSim/src/autosim/e2e_plugins/protocol.py](file:///home/xsl/AutoSim/src/autosim/e2e_plugins/protocol.py), [MySim/tools/t33_simlingo_agent_server.py](file:///home/xsl/MySim/tools/t33_simlingo_agent_server.py) | 合并升级 | 升级为二进制帧 IPC，统一 trajectory 与 direct control 两种输出 |
| `eval/scoring_core.py` & `epdms.py` | [MySim/tools/ue5harness/scoring_core.py](file:///home/xsl/MySim/tools/ue5harness/scoring_core.py), [AutoSim/src/autosim/eval/epdms.py](file:///home/xsl/AutoSim/src/autosim/eval/epdms.py) | 清洗整合 | 保持零 CARLA 依赖，统一 `TickRecord` 输入，补齐单测 |

---

## 7. 分阶段实施路线图（M0–M4）

| 阶段 | 核心交付 | 明确验收标准（Definition of Done） |
|---|---|---|
| **M0：骨架与双环境基座** | 初始化 `/home/xsl/AutoSim2`、`pyproject.toml`、CLI、配置系统；实现 `WindowsWSL2Launcher` + `LinuxDockerLauncher` + 单元测试 | `pytest -m "not integration"` 全绿；本机通过 `autosim doctor` 一键拉起 Windows UE5 CARLA 0.10 并完成端口+显存增量校验与安全关闭 |
| **M1：轻量闭环与 IPC 贯通** | 实现 `sim/` 核心循环、`kinematics`、`PlannerRPC`（二进制帧）、`Dummy/Autopilot` 与首个真实模型适配器（复用现有 `mysim-simlingo` env）、纯函数 `scoring_core` + `epdms` | 在 CARLA 0.10 默认地图上跑通 `Dummy` 与 `SimLingo` 跨 conda 环境闭环评测，产出 `TickRecord` JSONL、DS/SR + EPDMS 报告，单帧 RPC 传输开销 < 15ms |
| **M2：程序化静态场景 v1（北京）** | 实现 `citygen/` 全流程：OSM 抓取→SUMO `netconvert` + 中式后处理→Mapillary/KartaView 街景抓取与立面/设施提取→`CityIR`→**Level 1 秒级预览** & **Level 2 UE5.5 Python+PCG 建图** | ① 北京首期切片（如中关村 `800m×800m`）Level 1 `generate_opendrive_world` 秒级跑通闭环仿真；<br>② Level 2 生成带街景立面与中式路牌/护栏的 UE5 场景并出图，计算 UE5 渲染帧 vs 北京真实街景 KID 基线 |
| **M3：苏州跨城泛化 + 中国动态场景** | 新增 `suzhou_gusu_sip.yaml` 与水系/桥梁程序化模块；实现 4 个中国动态事件原语与批量运行器 + L1–L3 自动诊断 | **零 `citygen` 核心代码修改**生成苏州（姑苏+园区）切片并跑通闭环；北京+苏州各 ≥5 个动态场景批跑无人值守通过，输出对比报告（DS/SR + EPDMS + KID） |
| **M4：多模型接入与 Docker 验证** | 接入第二个模型（`AutoMoT` 或 `SparseDriveV2`）；在 Linux Docker 服务器端验证全套 `deploy/linux_docker.py` + 批跑 + 断点续跑 | 同一批北京/苏州场景在双模型与双部署环境下可复现运行，完成文档与 CI 收口 |

---

## 8. 主要技术风险与提前应对

1. **UE5.5 编辑器 / CARLA 0.10 自定义地图打包环境成本**：
   - *风险*：本机目前仅有 CARLA 0.10 Shipping 二进制（`C:\carla\CARLA_0.10.0\`），Level 2 打包 `.pak` 需要 UE5.5 Editor 或 CARLA 0.10 源码工程。
   - *缓解*：先在 **Level 1 (`generate_opendrive_world`) + OpenUSD/glTF 离线预览** 跑通 `CityIR` 与全链路闭环（不阻塞 M1/M2）；再决定 Level 2 是直接用本机/服务器 UE5.5 Editor 运行 Python+PCG 脚本生成关卡，还是打包为 CARLA 0.10 `.pak`。
2. **开源街景（Mapillary / KartaView）在北京/苏州的覆盖密度不均**：
   - *缓解*：M2 启动前先跑一段轻量探测脚本查询目标切片（北京/苏州候选区）的 Mapillary/KartaView 实景密度，优先挑选**街景覆盖最密的真实路段**作为首批样板区；并辅以 `city_profile.yaml` 风格回退机制。
3. **OSM 原始数据在中国复杂路口（辅路、立交、机非共板）的拓扑噪声**：
   - *缓解*：先聚焦单层平面主干道+典型灯控路口（避免首期碰多层复杂互通立交），在 `road/` 层建立 OpenDRIVE 几何自动校验（车道连通性、最小曲率、碰撞自检）。

---

## 9. 开工前待确认的 4 个小问题

1. **新仓库路径与名称**：直接用 `/home/xsl/AutoSim2`（Python 包名 `autosim2`），还是你有更偏好的名字？
2. **UE5 编辑器环境现状**：本机 Windows 或 Linux 服务器上目前是否已安装 **Unreal Engine 5.5 Editor**（或 CARLA 0.10 源码版）？这将决定 M2 中 Level 2 的脚本是直接面向 UE5.5 Editor 运行，还是先以 Level 1 OpenDRIVE + OpenUSD 预览起步。
3. **北京 & 苏州首批具体选区偏好**：是否有指定路段/区域（例如北京中关村/望京/亦庄，苏州平江路/金鸡湖/高铁新城），还是由我先探测开源街景（Mapillary/KartaView）覆盖密度最高的真实片区后给出候选？
4. **开源街景 API Token**：是否已有 Mapillary API Token（免费注册即可获取），或首期先支持无需 Token 的 KartaView / 离线缓存 + Mapillary 可选接入？
