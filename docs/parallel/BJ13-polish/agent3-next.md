# Agent 3 续做 · 太阳宫凯德玻璃转角与首层商铺

继续使用原窗口。工作目录 `E:\AutoSim2`，当前 main。按这份续单与[逐栋还原工作法](building-method.md)执行。先只读查看 `git --no-optional-locks status -sb`，读自己首轮的 ready.md 和 report.md。旧任务已完成，原验收与首轮文件只读，禁止重领。

仅写 `outputs/beijing_polish/01/agent3/taiyanggong/`，含候选 `overlay/landmark.py`。这是建筑候选阶段，直接实改，1 号统一做正式组装与验收。不要启动其他角色、Blender、UE、旧队列或 Git 写操作。不要改 districts、公共工具、私有图片及其他窗口的成果。

## 目标与依据

从首轮 `candidate.py`、`evidence.md` 和 `integration.md` 续做。先看 [原建筑投影](../../../outputs/beijing_polish/01/agent1/taiyanggong/probes/reference01/index.html) 和六个原机位，打开 TYG_02_axis、TYG_02_facade、BD_004 的 C09-KD-F/R。用 C09-BY、HK、NE 定位相邻街口，复查 5 号 Q01-C09 已登记的图。同站的轴向、正面和 Main 不提供测深基线。

- 把首轮参数化转角迁入候选文件，在 `_build_capitamall_and_north_corner` 中替换原转角。先检查北翼外挑、折面、顶檐高差与南段衔接。查清旧底盒是否穿出新幕墙和屋面，首轮建议的收退尺寸须实际复测。不能把两套实体叠在一起。
- 再做蓝色幕墙竖梃、层间带、双层柱廊、入口退进、雨篷、门框和临街橱窗。看不清的商户不杜撰，保留地铁 C 口、人行通路和原橱窗检查要求。复查玻璃背后是否还有实体墙，斜视是否露出空侧面。
- 保留街道原点和旋转 −38.60°，只在候选文件内改凯德相关函数。不要遗漏供 context 使用的导出函数。报告附转角接合处、最不相似的反向和第一轮候选复用情况。

## 执行与交接

1. 原包在 `outputs/beijing_local/versions/bj13-final/taiyanggong/`。原图库在 `refs/BJ/baidu_streetview/`，补拍查 `E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv` 和 `E:\AutoSim2-input\BJ03\polish\01\manifest.csv`。打开原图，先记三项影响辨认的差异到 `evidence.md`。区分实见、估算、缺证，单列相机误差。缺图写 `requests.md`，只列待补角度与两个固定物，交 1 号协调。用现有证据推进，不等采集。
2. 先跑清单和基准回放。首次将 `districts/bj13/taiyanggong/landmark.py` 复制到自有 `overlay/landmark.py`，已有进度则续做。候选须自包含，维持原导出接口，不能依赖首轮目录的动态导入。
3. 修改前另存一个未用于调模的反向或斜向到 `holdout.json`。在 `diagnostic.json` 中登记两个不同站位的估算相机，id 以 Test_ 开头，格式见工作法。不将留验放入诊断组。
4. 分两轮实改，每轮均打开 CPU 投影，与原图逐张核对，再按可见缺陷修正。使用以下命令，每次复跑换新修订名。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py inventory taiyanggong
python -B -X utf8 tools/beijing_polish_parallel.py probe taiyanggong --agent 3 --baseline --revision b00
# 完成结构修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe taiyanggong --agent 3 --extra --revision shape01
# 完成细部修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe taiyanggong --agent 3 --extra --revision detail02
```

5. 检查原始哈希、实际几何差异、接合处和特殊视角。单模块投影不含道路、树车和真实反射。保留失败角度及原因。按工作法交付候选、修改记录、`probes/`、`handoff.json`、`report.md` 和本任务子目录内的 `ready.md` 或 `blocked.md`。给用户可打开的最新对照页、源码和报告，明确待 1 号复验的事项。
