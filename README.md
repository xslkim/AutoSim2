# AutoSim2 · 城市程序化建模

北京亦庄样板沿宏达中路经过荣京东街站 A1 口，穿过高架桥下停车区，向西南延伸至过街天桥和大族广场。当前可复建版本为 R39。地标、站房和车流根据公开资料与实景观察制作，部分尺寸为目估值。

| 项目 | 入口 | 环境 |
|---|---|---|
| 北京亦庄 R39 | [生成器](tools/beijing.py)、[场景源代码](src/autosim2/citygen)、[UE 工程](ue/AutoSim2City/AutoSim2City.uproject) | Windows、UE 5.9 |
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
python -B tools/beijing.py day --views StationCut,PierFront,IslandBox,BridgeTurn,TowerPair,StationHall --out outputs/a1/r39/final
python -B tools/beijing.py walk-15 --approach-pass --out outputs/a1/r39/approach
python -B tools/beijing.py walk-15 --portrait-pass --out outputs/a1/r39/portrait
python -B tools/v3/a1_check_north.py outputs/a1/r39/approach/walk_15_report_0552_1055_ss1.json
python -B tools/v3/a1_compare_corridor.py r39 --video approach/A1-approach.mp4
```

打开本机 `outputs/a1/r39/index.html` 检查视图和视频。历史对照只在保有往期图片的工作区内显示。以上命令选取六个代表机位。完整日景的 58 个机位、录制命令和验收结论见 [R39 复核记录](docs/v3/r39.md)。

## 仓库边界

提交中包含程序化模型、场景配置、UE 脚本、通用网格、材质来源与验收工具。UE 生成的地图与缓存、个人配置、私有街景、运行日志和完整视频保存在本机。重建亦庄无需街景账号、私有截图或旧地图。树和自行车的 Blender 工程可分别通过 [树木生成脚本](tools/v3/a1_tree.py) 和 [自行车生成脚本](tools/v3/a1_cycle.py) 重建。

[亦庄范围与历史记录](docs/v3/README.md)　·　[分工](docs/v3/dispatch.md)　·　[街景采集规范](docs/v3/street-a1-r05/START.md)　·　[车辆与机位配置](configs/a1_pilot.yaml)
