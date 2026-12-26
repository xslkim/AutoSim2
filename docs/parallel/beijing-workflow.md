# 北京多机并行建模工作流

> 本文为 BJ01 阶段记录。当前执行请使用 [BJ02 三机任务书](bj02.md)，以新分支、六环范围和分工为准。

[现状、成本及未完成项](beijing-status.md) · [任务配置](../../configs/beijing_dispatch.json) · [离线派工工具](../../tools/beijing_dispatch.py) · [可复制提示词](beijing-prompts.md)

**本轮目标是验证相邻两格能否低成本交接。** 以 1 km 网格分工，以 150–250 m 街段验收。先看道路和地标能不能让人认出位置，再决定是否提高细节。没有街景的普通地块由底图批量覆盖。现阶段各机可并行产出独立几何包和局部预览。全城 UE 增量写入仍需开发。

## 1　协调机分配

每台机器保留一份正常克隆，例如各自的 `E:\AutoSim2`。同机可开多个只读审查任务，同时只有一个可写生成任务。不要另建一串 worktree。由协调人记录每个任务的机器、Agent、分支、基线 SHA 和领取时间。派工工具检查静态配置的冲突，不具备在线抢单锁。

| 顺序 | 任务和网格 | 主要验证 | 最小产出 |
|---|---|---|---|
| 1 | `zgc` 中关村 (-13,+7) | 钢箱梁、桥墩和商业街轮廓 | 天桥组件，北边界端点 |
| 2 | `zgc-n` 北四环辅路 (-13,+8) | 主辅路和楼体转角 | 道路横断面，南边界端点 |
| 3 | `art798` 酒仙桥 (+2,+8) | 拱形屋顶与红砖工业街 | 厂房原型。三个站位年份不同，远景只看风貌 |
| 4 | `wj` 望京 (0,+9) | 住宅与商业裙房退距 | 底商原型。同站位两角度不能当作三角测量 |
| 5 | `oly` 北辰西路 (-7,+8) | 宽路与场馆廊柱 | 场馆外廊。近边界处只写本格对象 |

两台工作机先跑前两项。额外机器按顺序补位。一台兼任协调机时先分发、再做自己的单包、最后统一核验。首批通过后，协调人从 `grid.csv` 选下一组，更新配置的 `wave`、唯一任务名和 `jobs`，提交新基线。已有任务不要重新认领。

在协调机的干净 main 上运行。只需要 Python 3.11+ 和 Pillow 做图片核验。派工工具不发网络请求，也不调用建模软件。

```powershell
git fetch origin main
git switch main
git merge --ff-only origin/main
$Base = git rev-parse HEAD
$Base
python -B tools/beijing_dispatch.py --verify --export
python -B tools/test_beijing_dispatch.py
```

把同一个 40 位 `$Base` 发给全部工作机。生成的 `outputs/beijing_dispatch/grid.csv` 含 1,080 格，`outside.csv` 单列范围外资料，各任务 JSON 带图号、路径、位置、朝向、时间、范围及验收特征。**有图的网格不代表全街可见。**

协调机一并发放同批 OSM 数据版本、边界控制点和校验值。建议保存在各机 `outputs/beijing_inputs/<wave>/`。仓库未携带完整五环缓存。只有照片时，先做可复用组件和参考匹配表，位置标 `needs-input`。没有控制点时不要杜撰接缝，也不要各自向公开接口拉全城。

## 2　工作机边界

1. 在干净克隆执行下列只读核对与建分支操作。使用协调人发来的确切 SHA。已有同名分支时检查原交付，勿重置或覆盖。
2. 只在 `districts/beijing/<任务名>/` 写入 `build.py`、参数、`handoff.json`、`report.md`。本地生成目录为 `outputs/beijing_jobs/<任务名>/`。文件夹名以派工 JSON 为准。只提交 Python、JSON、Markdown 单个不超过 1 MB。
3. 读取 [DistrictIR](../../tools/beijing_guomao/ir_model.py)，下阶段各任务提供独立入口 `python -B districts/beijing/<任务名>/build.py`。入口按仓库根定位依赖，导入时不执行，固定随机种子，支持离线复跑。调用 `DistrictIR("bj01_<任务名>").write_section(本任务输出目录)` 写出独立 `section.json` 和网格 NPZ。对象、材质和灯光 ID 带任务前缀。独立包未注册进整城编译器。
4. 工作机不改公共入口、材质库、全局灯光、共享 UE 地图、其他任务和 `refs/`。不运行整城重建或导入脚本。UE 5.9 亦庄与国贸双引擎工具各有版本和单位约定，禁止直接复制引擎包。局部预览可用隔离的 Blender 场景或独立测试关卡，标明所用渲染器。无法渲染时保留几何检查和待验状态。

```powershell
$Job = "zgc"
$Base = "<协调人发的40位SHA>"
git status --short
git fetch origin main
git switch -c "bj/bj01/$Job" $Base
python -B tools/beijing_dispatch.py --job $Job
```

## 3　空间和接缝约定

- 按 [采集器](../../tools/beijing_guomao/fetch_beijing_tiles.py) WGS84 转米。原点纬度 39.9105、经度 116.4565。东向乘数为 111319.49 × cos(39.9105°)，北向为 111035。网格索引向下取整，尤其注意负数。每格西南边含、东北边不含。国贸 ENU 为全局存储单位，亦庄本地 500 m 图索引不得混用。引擎转换在相应适配器完成，每包禁止重定世界原点。
- 读取边界外 80 m 只供上下文。建筑以完整轮廓质心唯一归属，跨格地标由主格持有完整对象。道路和连续轨道按交线切段。跨界 ID 由协调机给定，推荐 `way/<id>/<层号>/<边界轴>/<全局坐标>/<交点序号>`。端点两侧都登记同一 ID，不能带各自任务前缀。边界线上的整段只由东侧或北侧格生成。
- 先核中关村两包的公共边 Y=8000 m、X 在 −13000 至 −12000 m 之间。首批两处主相机相距数百米，任务单的照片无法证明共享边连接。请按同源 OSM 核定至少一条真实穿边道路，不能为了通过测试把两条无关道路相接。XY 差不超过 5 cm，Z 差不超过 2 cm 为工程拼接标准，与实景定位精度分开评价。再检查车道数、切向、材质、树冠、碰撞和隔离栏延续。

## 4　时间预算与验收

| 工作机分钟 | 工作 | 到点交付 |
|---|---|---|
| 0–5 | 核对图号、年代、相机、底图和边界 | 缺口清单、两个定位特征 |
| 5–20 | 先做路宽、遮挡、天际线和一件可复用原型 | 可重复执行的几何包 |
| 20–32 | 完成主视和偏移 5–10 m 侧视，核验比例与接地 | 两张 720p 预览。照片不足的视角标注推测 |
| 32–40 | 只改最影响辨识度的一个问题 | 至多一轮修正，记录实际耗时 |
| 40–45 | 写清单并提交分支 | 一份交接单、复现命令和局限 |

45 分钟是试点预算，等待下载、首次安装、冷启动着色器时间单列。超时或缺数据就交未完成包和问题，避免拖住其他机器。人物、车流、天气、天空和后处理在公共层统一做。普通格不逐一出 4K、360°、动画和 9,900 帧基准。

协调人让未参与制作的人关掉文件名、机位提示和文字标注，从三个候选地点辨认主视与侧视，说出两个空间特征。认不出先调街宽、轮廓、前后遮挡、路口开口。通过后只对拼接路线出 6–10 秒 UE 实机镜头，查破面、跳变、穿插、闪烁及驾驶视高。里程碑再测帧时间和阴影报警。样板之外没有独立验收时明确标为待验。

## 5　交付与合并

`handoff.json` 示例为格式演示。实际值取任务单，边界未核实保持空数组。

```json
{
  "id": "zgc",
  "base": "<40位基线SHA>",
  "cell": [-13, 7],
  "bounds_xy_m": [-13000, 7000, -12000, 8000],
  "edge": "north",
  "references": ["ZGC_02_axis", "ZGC_02_facade"],
  "status": "needs-input",
  "minutes": 35,
  "boundary": [],
  "assumptions": ["缺少共享道路控制点"]
}
```

边界数组每项形如 `{"id":"双方共用ID","edge":"north","enu_m":[东,北,高]}`。状态限 `needs-input`（缺输入）、`preview`（独立预览）、`review`（申请整合）。报告列出代码入口、输入版本、耗时分项、复用组件、与实景偏差、生成物哈希和私有预览位置。原片不得当纹理或重新提交。仅在获准向指定仓库推送后执行推送命令。

```powershell
git add -- "districts/beijing/$Job"
git diff --cached --check
git commit -m "feat(beijing): deliver bj01 $Job package"
python -B tools/beijing_dispatch.py --job $Job --check-base $Base
if ($LASTEXITCODE -ne 0) { throw "交接检查未通过" }
git push -u origin "bj/bj01/$Job"
```

协调人核对每个分支与基线的完整差异，确认没有私有资料、意外删除、相同对象 ID 或共用场景修改。先并入单独的集成分支，运行配对检查。

```powershell
git fetch origin
git switch -c integrate/bj01 $Base
git merge --no-ff origin/bj/bj01/zgc
git merge --no-ff origin/bj/bj01/zgc-n
python -B tools/beijing_dispatch.py --seam districts/beijing/zgc/handoff.json districts/beijing/zgc-n/handoff.json
```

边界为空、ID 不配对或高差超限均不通过。空数组可交缺口单，不能当作通过。路径检查和接缝检查不验证视觉质量、代码安全或世界坐标真实性。协调机还须独立重建两个包，用临时合并场景核对实际几何，确认无重复对象和遗漏，再将通过的源代码合并 main。某一块失败就退回其分支，不重跑全城。

**共用工具下一步**由一位整合 Agent 独占开发分区加载器。先实现按清单加载选中包、按稳定 ID 覆盖简模、仅清理本包旧对象、失败回滚。验收条件是替换 A 后 B 的对象列表和哈希不变，重复导入无新增副本。验收前不要把局部清单交给现有全城 UE 清理逻辑。
