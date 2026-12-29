# AutoSim2 · 城市程序化建模

## 北京 · BJ13 范围冻结

**本机 `main` 进入原址精修阶段。** 现有 44 个独立地块，按各自最新交付去重后共 243 张单段图。BJ13 更新其中 16 段，另有 7 组道路联检、14 对 Cycles 与 UE 同机位画面。粗模底图和预览补景单独统计。旧工单、采集计划与多机启动词仅供追溯。

[项目资源与恢复说明](docs/resources.md) · [44 个地块清单](docs/parallel/BJ13-catalog.csv) · [精修交接与新会话提示词](docs/parallel/BJ13-handoff.md) · [双引擎出图](docs/parallel/BJ13-show.md)

已恢复本地数据的机器可直接打开 `outputs/beijing_catalog/index.html`，按地点、编号或镜头检索，或用“随机看图辨地”隐藏地名。下列命令只核对交付并更新本地索引。Git 单独克隆不含生成模型、街景或图库。

```powershell
python -B tools/beijing_catalog.py
Start-Process .\outputs\beijing_catalog\index.html
```

## 早期街段 · 本机验证记录

五道口和万柳为画质参照，上地和成府路为复用验证街段。24 段历史工单的代码已汇总，A、B、C 代表原始来源。下方命令会重建早期样片，仅在复现对应历史版本时执行。

[验证流程及现场记录](docs/parallel/beijing-local.md) · [亦庄工艺卡](.agents/skills/beijing-street/craft.md)

```powershell
python -B tools/beijing_local.py
Start-Process .\outputs\beijing_local\index.html
```

四段对照页包括 12 个原交付相机、8 个街景广角和 1 个站口特写。默认保留已确认的 11 张样图，新两段按登记方向和原图宽高比复拍。估算补景与主地块分开，所有本轮图像留在本机。原始 BJ03 交接记录和渲染保留供复核。

北京亦庄样板沿宏达中路经过荣京东街站 A1 口，穿过高架桥下停车区，向西南延伸至过街天桥和大族广场。最近完成 UE 验收记录的是 R72，默认生成器已含 R73 和 R74 的离线改动。地标、站房和车流根据公开资料与实景观察制作，部分尺寸为目估值。

**历史资料**　[BJ03 三机队列](docs/parallel/bj03.md) · [66 个补拍机位](docs/parallel/bj03-capture/PLAN.md) · [BJ02 试制](docs/parallel/bj02.md) · [历史成本与缺口](docs/parallel/beijing-status.md)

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
