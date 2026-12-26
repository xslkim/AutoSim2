# 自动驾驶轻量化仿真重构设计方案与实施计划（AutoSim2）

> **当前任务**为[荣京东街站 A1 实时样板](v3/README.md)。先做北京，姑苏待复核，园区成品淘汰。按[任务分工](v3/dispatch.md)执行。原静态建模清单只作历史记录。
>
> **后续规划**包括轻量闭环仿真、算法评测与双环境部署（Windows + WSL2、Linux Docker）。[AutoSim](file:///home/xsl/AutoSim/README.md) 与 [MySim](file:///home/xsl/MySim/README.md) 作为只读参考。

---

## 1. 重构原则与取舍清单（参考两仓，去重减负）

静态建模复用参考项目的场景要素和出图经验，仿真模块按后续需求移植。两者各自管理依赖。

| 维度 | 从 [AutoSim](file:///home/xsl/AutoSim/docs/architecture.md) 吸收 | 从 [MySim](file:///home/xsl/MySim/AGENTS.md) 吸收 | 本次明确**砍掉**（轻量化裁剪） |
|---|---|---|---|
| **引擎与渲染** | 清晰的 Python 分层包结构（`src/` + `pyproject.toml` + `pytest` + `ruff`） | CARLA 0.10 (UE5.5) 实测闭环经验、车型池探测、同步模式退出保护 | ❌ CARLA UE4 (0.9.x)<br>❌ Cosmos / Drive-Dreams-7B（~70GB 权重）<br>❌ gsplat / DriveStudio 静态 3DGS 轨道 |
| **静态场景** | 中国道路场景要素认知（机非分隔、中式路口、街具） | 固定机位渲染与画面复核 | ❌ 依赖手工逐栋摆放或未记录的编辑器调整<br>❌ 依赖特定街景账号或数据集 |
| **动态场景** | 中国典型博弈行为参数（如 [cn_aggressive_cutin.py](file:///home/xsl/AutoSim/src/autosim/scenarios/cn_aggressive_cutin.py)） | `BackgroundTraffic` 可复现随机种子 + 距离保护（[bg_traffic.py](file:///home/xsl/MySim/tools/bg_traffic.py)） | ❌ 臃肿的 Bench2Drive `leaderboard` + `scenario_runner` 重度耦合 |
| **算法接入** | [protocol.py](file:///home/xsl/AutoSim/src/autosim/e2e_plugins/protocol.py) 的 `Observation` / `Action` 契约 + [pure_pursuit.py](file:///home/xsl/AutoSim/src/autosim/kinematics/pure_pursuit.py) 轨迹跟踪 | 跨 conda 环境 Socket RPC 隔离模式（[t33_simlingo_agent_server.py](file:///home/xsl/MySim/tools/t33_simlingo_agent_server.py)）、软重置免重复冷加载、ckpt 严格键校验 | ❌ 仿真核心 env 内硬绑 PyTorch/模型依赖 |
| **部署与运维** | Docker CARLA 启动约定 | [server_watchdog.py](file:///home/xsl/MySim/tools/server_watchdog.py) 6 大防坑机制（winNAT 端口检测、adapter 轮询 + 显存增量校验、子进程探活防半开 TCP 挂死、按端口精准杀进程） | ❌ 任务编号脚本堆砌（`tools/t05–t45`）与硬编码路径 |
| **评测与诊断** | EPDMS + `verify_batch` L1/L2/L3（ENG/ALG/SCN）自动根因分类 | 纯函数唯一事实源 [scoring_core.py](file:///home/xsl/MySim/tools/ue5harness/scoring_core.py)（零 CARLA 依赖）+ 可选视觉域 KID | ❌ proxy/navsim 混跑口径不统一 |

---

## 2. 总体分层架构

当前只执行图中的离线建模与出图路径。虚线表示未来从 `CityIR` 单独构建仿真地图的可选路径。仿真核心与外部模型通过 `PlannerRPC` 衔接。

```mermaid
flowchart TB
    subgraph L1["1. 离线程序化场景管线 (citygen)"]
        Layout["街区布局与地标<br/>地图轮廓 / 可复用的参数化构件"] --> IR["CityIR<br/>程序化布局与视觉参数"]
        Style["街区配置<br/>机位 / 风格 / 种子 / 人工修正"] --> IR
        IR --> UE5Build["Windows UE 5.9 + Python<br/>灰模出图 → 地标与街景细化"]
        UE5Build --> Review["固定机位渲染<br/>街区辨识度与画面质量评审"]
        IR -.-> Adapt["后续适配<br/>补全车道、碰撞与拓扑"]
        Adapt -.-> ODR["OpenDRIVE 预览或<br/>面向目标 CARLA 版本重新构建地图"]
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
        Diag["L1-L3 根因诊断<br/>可选视觉域 KID"]
    end

    ODR -.-> Runtime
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

## 3. 静态场景先行，交付可辨识的街区画面

### 3.1 画面目标与取舍

执行[静态建模方案](static_city_modeling_plan.md)时，先选能看清地标的主机位，再用车端和街边视角补充。以下是三个样板的识别重点，切片边界与镜头细节统一在静态方案维护。

| 样板 | 地点识别重点 | 可以简化的部分 |
|---|---|---|
| 北京亦庄 `beijing/yizhuang_ronghua_01` | 沿荣京东街从荣华中路方向看亦庄线高架和荣京东街站的砖红色站房 | 路口精确渠化、轨道细部、远处窗格 |
| 苏州姑苏 `suzhou/gusu_pingjiang_01` | 平江路南段的思婆桥、平江河与沿街店面，干将东路一侧的苑桥和街区入口 | 逐户院落、屋面瓦片、桥下不可见结构 |
| 苏州园区 `suzhou/sip_xinggang_01` | 从湖西步道看东方之门的开口轮廓，沿星港街及苏州中心补拍天际线与翼状屋盖 | 地下隧道全线、商业体内部和背景塔楼细节 |

先保留镜头中的地标轮廓、前后遮挡、道路尺度和视线方向，再改善近景材质、照明和细节密度。地名牌仅作辅助，画面辨识度不能只靠文字。

### 3.2 执行顺序与复现

1. **灰模出图。** 用 Python 读取街区配置和可用地图轮廓，搭出道路、河岸、建筑体块与地标轮廓。在 Windows 原生 UE 5.9 固定机位出图，先解决地标被挡、比例失衡和视线方向错误。WSL2 可以用于离线预处理。
2. **街景细化。** 程序化重复生成普通建筑、街具和植被。可为关键地标单独做形体或材质。允许人工调整位置、尺度、材质和遮挡，调整要写回配置或可重用资产，重建后能得到同一构图。
3. **成图复核。** 在相同机位比较灰模与最终图，检查辨识度、光影、近景质感及显眼的穿插、悬空和闪烁。按静态方案交付画面与重建方法。

`outputs/city_ir/<city_id>/<tile_id>/` 存放引擎外的生成结果。记录输入版本、资产引用、随机种子和局部修正，完整格式由静态方案维护。街景照片、DAIR-V2X、逐栋高度估算和 DEM 均为可选参考，缺失时按街区规则和镜头构图补足。记录实际使用的来源与授权范围，区分实测数据和视觉推断。

### 3.3 后续仿真适配边界

静态交付无须生成 `.xodr`、运行 SUMO 或 CARLA、评测 KID 或精确还原车道。图中的路面仅表达视觉布局。若日后启动闭环仿真，单独补齐道路语义、车辆通行限制、路口转向、信号控制与碰撞，核对其与可见路面的对应关系。

仿真适配可用 SUMO `netconvert` 辅助生成 OpenDRIVE，再验证车道连通性与可行驶路线。避免假设 UE 5.5 / CARLA 0.10 能直接加载 UE 5.9 工程和资产。先验证目标版本的小样地图导入与打包，再按需从中间数据重建。仿真适配的兼容性测试独立于街区出图验收。

---

## 4. 后续仿真接口契约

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
  2. 使用自定义地图时，挂载宿主机 `assets/cities/` 下已验证兼容的 CARLA 地图包。静态建模输出目录与该目录分开。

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
id: beijing_yizhuang_aggressive_cutin_01
city: beijing
tile: yizhuang_ronghua_01
map_mode: opendrive_runtime # 仿真适配后的路网，或使用已验证的 ue5_pak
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
4. **可选视觉域分析（KID / FID）**。有可比且获准使用的实景样本时，可按统一相机、光照与采样条件比较图像分布。该指标不用于判定地点辨识度。

---

## 5. 仓库目录规划

```text
AutoSim2/
├── pyproject.toml                   # 精简依赖，extras 分组: [sim], [citygen], [eval], [dev]
├── README.md
├── configs/
│   ├── deploy/
│   │   ├── windows_wsl2.yaml        # 本机 RTX 5090 + Windows CARLA 0.10
│   │   └── linux_docker.yaml        # 服务器 Docker CARLA 0.10
│   ├── cities/                      # 三个街区配置，详见静态建模方案
│   └── scenarios/                   # 轻量 YAML 测试场景集
├── src/autosim2/
│   ├── citygen/                     # 街区布局、程序化几何、UE 5.9 装配与出图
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
│   │   └── visual_domain.py         # 可选视觉域对比
│   └── cli.py                       # 统一入口: autosim citygen / run / batch / eval / serve-planner
├── outputs/city_ir/                 # 静态生成结果，按城市与切片分目录
├── outputs/renders/                 # 灰模、日景、复拍和评审记录
├── tests/                           # 纯单测（无 CARLA 亦可秒跑）+ integration 标记
└── docs/
    ├── citygen_tasks.md             # 静态建模任务分工和交接进度
    ├── static_city_modeling_plan.md # 当前静态建模执行与验收依据
    ├── refactor_design_plan.md      # 本文，含后续仿真规划
    ├── architecture.md
    └── known_pitfalls.md            # 继承 MySim 实测 UE5 坑录，持续维护
```

---

## 6. 后续仿真模块迁移清单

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

## 7. 后续仿真实施路线图（M0–M4）

本表仅用于后续闭环仿真项目。当前静态建模按[专项目标与里程碑](static_city_modeling_plan.md)独立推进。启动仿真后，M0–M1 可用默认地图，M2–M4 再按需求接入街区。

| 阶段 | 核心交付 | 明确验收标准（Definition of Done） |
|---|---|---|
| **M0：双环境基座** | 在现有仓库补充仿真依赖、CLI 与配置，实现 `WindowsWSL2Launcher` + `LinuxDockerLauncher` + 单元测试 | `pytest -m "not integration"` 全绿，本机通过 `autosim doctor` 拉起 Windows UE5 CARLA 0.10 并完成端口、显存增量校验与安全关闭 |
| **M1：轻量闭环与 IPC 贯通** | 实现 `sim/` 核心循环、`kinematics`、`PlannerRPC`（二进制帧）、`Dummy/Autopilot` 与首个真实模型适配器（复用现有 `mysim-simlingo` env）、纯函数 `scoring_core` + `epdms` | 在 CARLA 0.10 默认地图上跑通 `Dummy` 与 `SimLingo` 跨 conda 环境闭环评测，产出 `TickRecord` JSONL、DS/SR + EPDMS 报告，单帧 RPC 传输开销 < 15ms |
| **M2：北京街区仿真适配** | 从亦庄选取一条路线补齐 OpenDRIVE 拓扑与信号。需要自定义地图时先在目标版本验证小样导入 | 验证路线连通、交通流、碰撞与路面位置，完成一条闭环测试。记录哪些视觉元素可迁移、哪些需重建 |
| **M3：苏州适配与中国动态场景** | 接入姑苏与园区的机动车路线，区分步行区、桥面和地下道路。实现 4 个动态事件原语与批量运行器、L1–L3 自动诊断 | 北京、苏州各 ≥5 个动态场景无人值守批跑通过，输出 DS/SR 与 EPDMS 报告 |
| **M4：多模型接入与 Docker 验证** | 接入第二个模型（`AutoMoT` 或 `SparseDriveV2`）；在 Linux Docker 服务器端验证全套 `deploy/linux_docker.py` + 批跑 + 断点续跑 | 同一批北京/苏州场景在双模型与双部署环境下可复现运行，完成文档与 CI 收口 |

---

## 8. 风险与处置

| 风险 | 判断与处置 |
|---|---|
| 风格正确，却只能看出城市类型 | 隐去地名提示检查主要机位。先调地标轮廓、体量组合与街道朝向，再加路牌、绿化和表面细节 |
| 数据缺失或来源受限 | 用可复用的参数化构件和街区规则补齐。优先解决镜头里看得见的缺口，记录推断和手工修正 |
| 地下道路被当作地面，或桥面与水体相交 | 分开表示可见层级，省略不可见路段。检查镜头内的穿插和遮挡，避免对所有建筑做二维道路裁剪 |
| 仿真适配发现缺车道、错连或包版本不兼容 | 在仿真分支补齐路网并验证导入。保持已验收的静态街景与机位可独立重建 |
