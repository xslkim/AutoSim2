# Agent 2 续做 · 清河站西立面与西广场入口

继续使用原窗口。工作目录 `E:\AutoSim2`，当前 main。按这份续单与[逐栋还原工作法](building-method.md)执行。先只读查看 `git --no-optional-locks status -sb`，读自己首轮的 ready.md 和 report.md。旧任务已完成，原验收与首轮文件只读，禁止重领。

仅写 `outputs/beijing_polish/01/agent2/shangdi-hub/`，含候选 `overlay/model.py`。这是建筑候选阶段，直接实改，1 号统一做正式组装与验收。不要启动其他角色、Blender、UE、旧队列或 Git 写操作。不要改 districts、公共工具、私有图片及其他窗口的成果。

## 目标与依据

沿用海淀复核经验，直接建模。优先看 [原建筑投影](../../../outputs/beijing_polish/01/agent1/shangdi-hub/probes/reference01/index.html) 中的 Audit_H06_QH 和原包其余 7 个机位。H06 没有登记的 Ref 图。先打开私有 BD_005 的 H06-QH-F/R、BD_006 的 H06-GJ-F/R，再核 BD_009 的 H06-SN-F/R。北侧交通枢纽与清河站主站房分别标注，避免借错楼。H06-CY、ZY 仅作街道定位。

- 先核对上地东路、G7 高架与声屏障、进站坡道、后方站房的遮挡顺序。保留桥体和真实遮挡。用屋顶端部、斜柱柱脚、竖碑或桥墩定位两个不同方向。不能为露出站房移动高架。
- 在自己的 `overlay/model.py` 中从 `_build_qinghe_station_and_west_square_hierarchy` 入手。先校准大悬挑屋面外轮廓、折边厚度、斜柱数量和开间，再做玻璃幕墙、层间横梁、门厅开口和雨篷下的进深。近侧临街交通枢纽入口只核对关系。原脚本内其他函数和道路、交通、补景保持原状。
- H06 采用世界 ENU，原点为零，检查工具只调 `build_blocks`。报告列出从两侧看见的玻璃与斜柱范围、桥上方露出的檐口以及仍被挡住的入口。已有交通问题单独交给 1 号，勿用改车解决可见度。

## 执行与交接

1. 原包在 `outputs/beijing_local/versions/bj13-final/shangdi-hub/`。原图库在 `refs/BJ/baidu_streetview/`，补拍查 `E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv` 和 `E:\AutoSim2-input\BJ03\polish\01\manifest.csv`。打开原图，先记三项影响辨认的差异到 `evidence.md`。区分实见、估算、缺证，单列相机误差。缺图写 `requests.md`，只列待补角度与两个固定物，交 1 号协调。用现有证据推进，不等采集。
2. 先跑清单和基准回放。首次将 `districts/bj13/shangdi-hub/model.py` 复制到自有 `overlay/model.py`，已有进度则续做。候选须自包含，维持原导出接口，不能依赖首轮目录的动态导入。
3. 修改前另存一个未用于调模的反向或斜向到 `holdout.json`。在 `diagnostic.json` 中登记两个不同站位的估算相机，id 以 Test_ 开头，格式见工作法。不将留验放入诊断组。
4. 分两轮实改，每轮均打开 CPU 投影，与原图逐张核对，再按可见缺陷修正。使用以下命令，每次复跑换新修订名。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py inventory shangdi-hub
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-hub --agent 2 --baseline --revision b00
# 完成结构修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-hub --agent 2 --extra --revision shape01
# 完成细部修改后
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-hub --agent 2 --extra --revision detail02
```

5. 检查原始哈希、实际几何差异、接合处和特殊视角。单模块投影不含道路、树车和真实反射。保留失败角度及原因。按工作法交付候选、修改记录、`probes/`、`handoff.json`、`report.md` 和本任务子目录内的 `ready.md` 或 `blocked.md`。给用户可打开的最新对照页、源码和报告，明确待 1 号复验的事项。
