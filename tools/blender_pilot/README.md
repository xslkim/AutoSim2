# AutoSim2 · Blender 程序化城市建模流水线 (`tools/blender_pilot/`)

本目录实现 `city/blender`（`BL` 分支）从 YAML 配置到 Blender 程序化构件/街区建模、模块化 FBX 与实例清单导出、回读校验、独立 Unreal Engine 5.8 工程批量导入装配，以及重开关卡 4K 超采渲染（`3840×2160` → Lanczos `1920×1080`）的完整自动化生产管线。

## 1. 环境与硬件记录

- **操作系统**：Windows 11 专业版 (`10.0.26300`)
- **GPU / 显存**：NVIDIA GeForce RTX 3090 (`24576 MiB` VRAM, Driver `621.14`)
- **独立 Python**：`D:/tvgun/.venv/Scripts/python.exe` (`Python 3.12.10`, `PyYAML`, `Pillow 12.3.0`, `NumPy 2.5.3`)
- **Blender**：`E:/tools/blender-4.2.9-windows-x64/blender.exe` (`Blender 4.2.9 LTS`, 内置 Python 3.11 + Cycles OptiX)
- **Unreal Engine**：`E:/unreal/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` (`UE 5.8.3-58210709`，对照预设目标写为 `UE 5.9`，已在 `manifest.json` 与 `review.md` 记录版本差异)

## 2. 脚本职责与城市级 500m 分块扩展架构

| 脚本 | 职责 | 全城批量扩展角色 |
|---|---|---|
| `resolve_config.py` | 合并 `parallel.yaml`、城市底图 YAML 与样板覆盖预设（移除旧 `steps_per_side`，解析相机/日光 ENU 与 UE 变换） | 支持任意 `500m × 500m` `tile_id` 与 `pilot_offset_enu_m` |
| `generate_textures.py` | 以固定种子 `108` 程序化合成 23 套无缝 PBR 贴图（BaseColor sRGB、OpenGL Normal、线性 ORM、双面树叶 Alpha 与苏式书法牌匾图集） | 城市级共享材质库（按江南古镇、现代园区、北方街区扩展风格包） |
| `calibrate_blender.py` / `ue_calibrate.py` | 1 米方向字母立方体、三轴不等长非对称旋转探针与 `(0,0,0)/(2,0,0)/(0,3,0)/(0,0,1)` 端到端实测校准 | 新引擎版本或新导入管线启用前的自动化几何门禁 |
| `geo_utils.py` | 基于 `SHA-256(seed:stable_id)` 的顺序无关确定性随机数、折线圆角弧长采样、带真实墙厚洞口与江南举折黛瓦/马头墙的 `BMeshBuilder` | 跨分块共享几何内核，保证边界道路与河岸切点标高一致 |
| `kit_assets.py` | 生成 28 种局部枢轴 `(0,0,0)` 可复用构件（思婆桥、河埠、木格窗、半开木排门、1.7m 进深铺面、石栏杆、摇橹船、牌匾、红灯笼、盆栽、香樟、垂柳） | 可直接提取有版本的 `SM_*` 构件供 CityGen 或相邻街块复用 |
| `build_sipo_district.py` | 按弧长与地块生成河床、水面、干湿分层驳岸、压顶条石、沿里程展开 UV 的平江路石板、建新巷及两岸独立枢轴建筑，导出 `SM_*.fbx` 与 `instances.json` | 单块独立生成，通过 `floor(E/500), floor(N/500)` 归属锚点避免跨块重复输出 |
| `verify_fbx_roundtrip.py` | 干净 Blender 会话逐一重导全部 FBX，校验三角化、UV、材质槽、稳定 ID 唯一性及三机位防穿墙净空 | CI 静态几何验收门禁 |
| `ue_import_and_assemble.py` | UE 5.8 批量导入贴图/FBX、构建 5 类母材质与 23 个材质实例，增量更新 `BL_GENERATED` 层并保留 `BL_MANUAL_LAYER` 手工层 | 支持 World Partition 按块导入与无损局部重建 |
| `postprocess_and_verify_renders.py` | 检验第 `64 / 96 / 128` 帧曝光收敛稳定性，保留 `3840×2160` 原图并 Lanczos 缩至 `1920×1080` | 自动化视觉回归与帧稳定性校验 |
| `verify_rebuild_idempotence.py` | 连续构建两次比对 `instances.json` 哈希/矩阵零误差及 UE 手工层存活 | 可重建性门禁 |

## 3. 一键全流程复现命令

在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File tools/blender_pilot/rebuild_all.ps1
```
