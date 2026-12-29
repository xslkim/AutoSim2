# Agent 4 续做 · 南苑路和义农场快速公交岛站

继续使用原窗口。工作目录 `E:\AutoSim2`，当前 main。按这份续单与[逐栋还原工作法](building-method.md)执行。先只读查看 `git --no-optional-locks status -sb`，读自己首轮的 ready.md 和 report.md。旧任务已完成，原验收与首轮文件只读，禁止重领。

仅写 `outputs/beijing_polish/01/agent4/nanyuan-brt/`，含候选 `overlay/landmark.py`。这是建筑候选阶段，直接实改，1 号统一做正式组装与验收。不要启动其他角色、Blender、UE、旧队列或 Git 写操作。不要改 districts、公共工具、私有图片及其他窗口的成果。

## 目标与依据

从首轮 `candidate.py`、`integration.md` 和 `verification.json` 续做。看 [原建筑投影](../../../outputs/beijing_polish/01/agent1/nanyuan-brt/probes/reference01/index.html) 和五个原机位。打开 S16_axis、BD_004 的 F01-BR-F/R，结合 F01-BK、JM、TL 核道路层次，复查 5 号 Q01-F01 已登记的图。原 D04 的车头和展示交通单独分析。

- 把首轮候选内联进自有覆盖层。以 `full_island` 为起点替换 `_build_brt_island_station`，核实完整柱跨、顶棚翼缘、蓝色门架、岛头缓坡、南北端与行人通路。保留真实遮挡，避免原站和新站重叠。
- 第二轮细做棚下梁柱、售票亭、半高玻璃挡板、门扇、无障碍入口、护栏端头和接地。按前后站位复查过街桥梯道、接触网横臂和站台的相对位置。同模块确有直接穿插且证据支持时才局部修正，禁止扩改桥体和路网。
- 原点从 street.OX、OY 读取，`build_landmark` 产出 `blocks` 批次。重核专用道净空、立柱落点、东西主辅路和 F02、F06 接口，别把单独构件测试当作完整环境验收。车位、路面与公共护栏由 1 号协调，交接具体碰撞位置。

## 执行与交接

1. 原包在 `outputs/beijing_local/versions/bj13-final/nanyuan-brt/`。原图库在 `refs/BJ/baidu_streetview/`，补拍查 `E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv` 和 `E:\AutoSim2-input\BJ03\polish\01\manifest.csv`。打开原图，先记三项影响辨认的差异到 `evidence.md`。区分实见、估算、缺证，单列相机误差。缺图写 `requests.md`，只列待补角度与两个固定物，交 1 号协调。用现有证据推进，不等采集。
2. 先跑清单和基准回放。首次将 `districts/bj13/nanyuan-brt/landmark.py` 复制到自有 `overlay/landmark.py`，已有进度则续做。候选须自包含，维持原导出接口，不能依赖首轮目录的动态导入。
3. 修改前另存一个未用于调模的反向或斜向到 `holdout.json`。在 `diagnostic.json` 中登记两个不同站位的估算相机，id 以 Test_ 开头，格式见工作法。不将留验放入诊断组。
4. 分两轮实改，每轮均打开 CPU 投影，与原图逐张核对，再按可见缺陷修正。使用以下命令，每次复跑换新修订名。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py inventory nanyuan-brt
python -B -X utf8 tools/beijing_polish_parallel.py probe nanyuan-brt --agent 4 --baseline --revision b00
# 完成结构修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe nanyuan-brt --agent 4 --extra --revision shape01
# 完成细部修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe nanyuan-brt --agent 4 --extra --revision detail02
```

5. 检查原始哈希、实际几何差异、接合处和特殊视角。单模块投影不含道路、树车和真实反射。保留失败角度及原因。按工作法交付候选、修改记录、`probes/`、`handoff.json`、`report.md` 和本任务子目录内的 `ready.md` 或 `blocked.md`。给用户可打开的最新对照页、源码和报告，明确待 1 号复验的事项。
