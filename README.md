# AutoSim2 · 城市程序化建模

## BJ03 · 每台 PC 连续执行八个街段

[三机长任务书](docs/parallel/bj03.md) · [A 机海淀](docs/parallel/bj03-A.md) · [B 机北四环和亚奥](docs/parallel/bj03-B.md) · [C 机酒仙桥和望京](docs/parallel/bj03-C.md) · [亦庄工艺卡](.agents/skills/beijing-street/craft.md)

独立采集 Agent 可直接使用 [百度街景补拍提示词](docs/parallel/bj03-capture/START.md) 和 [66 个机位方案](docs/parallel/bj03-capture/PLAN.md)。从集成分支单独导出任务包，不在建模分支内写入截图。

每台独立克隆，只开一个负责人。基线 `origin/bj/bj03/base`，工作分支 `bj/bj03/a`、`bj/bj03/b`、`bj/bj03/c`。每段提交后直接做下一段。协调机先 `git fetch origin`，再 `python -B tools/beijing_routes.py --board` 查看已推送进度。BJ02 [中关村首版](districts/beijing/zgc/report.md) 已保留，新分支不覆盖原任务。

北京亦庄样板沿宏达中路经过荣京东街站 A1 口，穿过高架桥下停车区，向西南延伸至过街天桥和大族广场。最近完成 UE 验收记录的是 R72，默认生成器已含 R73 和 R74 的离线改动。地标、站房和车流根据公开资料与实景观察制作，部分尺寸为目估值。

**北京多机入口**　[派工配置](configs/beijing_routes.json) · [上一轮试制](docs/parallel/bj02.md) · [历史成本与缺口](docs/parallel/beijing-status.md)

当前队列用 `python -B tools/beijing_routes.py --plan` 查看。旧工具 `python -B tools/beijing_dispatch.py --verify` 仍可离线核查图库，其中打印的 BJ02 工单仅供历史对照。

| 项目 | 入口 | 环境 |
|---|---|---|
| 北京亦庄 R72–R74 | [生成器](tools/beijing.py)、[场景源代码](src/autosim2/citygen)、[UE 工程](ue/AutoSim2City/AutoSim2City.uproject) | Windows、UE 5.9 |
| 北京国贸与其他分区 | [建模状态](docs/beijing_city_modeling_status.md)、[复建说明](tools/beijing_guomao/README.md) | 独立的 Blender 与 UE 流程 |
| 苏州思婆桥 | [Blender 试验说明](tools/blender_pilot/README.md) | 独立的 Blender 流程 |

三个流程共用仓库，各自保留坐标、配置与输出。国贸和思婆桥没有拼接到亦庄地图。

## 复建亦庄

在仓库根目录使用 PowerShell。建议 Python 3.12、UE 5.9、支持 DX12 和 SM6 的显卡。视频导出另需将 FFmpeg 和 FFprobe 加入 PATH。脚本默认使用 Epic Games 下的 UE 5.9，其他安装位置可设置环境变量 `UE_EDITOR_CMD` 指向 `UnrealEditor-Cmd.exe`。

```powershell
python -m pip install -e ".[beijing]"
python -B tools/v3/a1_setup.py
python -B tools/beijing.py check
```

首次准备会按来源清单补齐 15 张 CC0 材质图并核对 SHA-256。已有的材质文件若有差异会报错，配置文件仅在缺失时从[示例](ue/AutoSim2City/Config/DefaultEngine.example.ini)创建。已备好材质的机器可用 `python -B tools/v3/a1_setup.py --check` 离线核验。可用 `python -B tools/beijing.py build` 单独生成 CityIR。

先保存手工改动并关闭同一 UE 工程的编辑器。日景命令会生成或更新 `/Game/CityGen/A1/Maps/Beijing_Rongjing_A1` 和对应的场景文件。可手工编辑的内容请保存在独立层。首次执行包含着色器编译。

```powershell
$env:AS2_SERIAL_GPU = '1'
python -B tools/beijing.py day --no-street-r73 --no-street-r74 --views StationCut,StationCorner,WestEye,BeamLine,CrossWear,MallSurvey --out outputs/a1/qa/r72-rebuild
```

该命令用当前入口选择 R72 生成层。关闭异步计算只作用于当前终端启动的工具，复验后可移除环境变量。新机器需先构建再重放。本机已有成果可直接打开 `outputs/a1/r72/index.html` 或 `A1-R72.mp4`。历史图片、视频和中间数据不随 Git 分发。[R72 记录](docs/v3/r72.md) · [R46 历史版本](docs/v3/r46.md)

## 仓库边界

提交中包含程序化模型、场景配置、UE 脚本、通用网格、材质来源与验收工具。UE 生成的地图与缓存、个人配置、私有街景、运行日志和完整视频保存在本机。重建亦庄无需街景账号、私有截图或旧地图。树和自行车的 Blender 工程可分别通过 [树木生成脚本](tools/v3/a1_tree.py) 和 [自行车生成脚本](tools/v3/a1_cycle.py) 重建。

[亦庄范围与历史记录](docs/v3/README.md)　·　[分工](docs/v3/dispatch.md)　·　[街景采集规范](docs/v3/street-a1-r05/START.md)　·　[车辆与机位配置](configs/a1_pilot.yaml)
