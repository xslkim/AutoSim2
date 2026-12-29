# Agent 7 · 上地五街高立二千大厦逐栋还原

你是用户新开的独立建筑建模窗口。在 `E:\AutoSim2` 当前 main 工作，先运行只读的 `git --no-optional-locks status -sb`。读 [本轮分工](README.md)、[逐栋还原工作法](building-method.md)、[街段工艺卡](../../../.agents/skills/beijing-street/craft.md)、[前两栋样板记录](../../../outputs/beijing_polish/01/agent1/frontage/report.md) 和 [2 号报告第四节](../../../outputs/beijing_polish/01/agent2/report.md)。目标是交付实际可加载的建筑几何改动与多角度复核结果。

**唯一写入根目录**为 `outputs/beijing_polish/01/agent7/shangdi-five/`。先核对此处有无自己的进度。你的候选源码为 `overlay/landmark.py`，需要可直接替换 H02 的同名模块。原 H02、其他地块和正式版本只读。独占范围是上地五街高立二千大厦、入口和直接影响其遮挡的相邻浅色楼。四街红砖楼位置、五街对面园区、树车及道路问题只记录，交给 1 号复核。不得新增实创、移动辉煌或删掉邻楼来改善构图。

## 可以立即动手

1. 先看 [8 个原机位的建筑投影](../../../outputs/beijing_polish/01/agent1/shangdi-five/probes/reference01/index.html) 与原包 `outputs/beijing_local/versions/bj13-final/shangdi-five/`。核对 assignment、8 个 views、原模型 PNG 和 [登记实景](../../../refs/BJ/baidu_streetview/manifest.json)。同站的 SD_03_axis、SD_03_facade 和 SD_detail_02 不能测深。**已有独立站位**在 `E:\AutoSim2-input\BJ03\_capture\BD_003\`，直接打开 N02-GL-F/R、N02-WJ-F/R。前一对能校验角窗与岗亭遮挡反转，后一对只辅助核对街口。D09 额外叠加展示车辆，不能冒充同一相机。
2. 写 `evidence.md` 记录最影响识别的三处差异、观察与推断。先标出楼角、檐架、窗带、门岗和路缘，检查相机方向与视场。登记一个与调模方向不同的新留验角度到 `holdout.json`，不要提前用来调模。若缺证据写 `requests.md`，列出 Q06-GL 具体缺口和两处固定物。读取 `E:\AutoSim2-input\BJ03\polish\01-agent6\manifest.csv` 已核实的条目，初稿后和交付前各复查一次，不等待采集完成。
3. 在工程根运行清单和零改动回放。核对 `districts/bj13/shangdi-five/landmark.py`、`street.ORIGIN`、继承顺序、边界。首次才把原地标文件复制到自己的 `overlay/landmark.py`，不覆盖续做内容。保留 `build_landmark(ir, root)`、原坐标架和其他建筑函数。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py inventory shangdi-five
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-five --agent 7 --baseline --revision b00
```

## 两轮实改与复查

- **第一轮，楼体和角窗。** 从 `_build_gaoli_2000_building` 入手。优先修西侧立面占幅、角部切面、屋面格构檐架、竖向砖柱和相邻浅色楼遮挡。先核实近侧浅楼和远处白楼是否为不同楼，不根据单图把整栋侧楼后推。原图上能看到带栏杆的连续深色玻璃角窗，下方还有深色开口。分别核实层数和楼板位置。必须在实体墙上留出真实开口，不能把玻璃埋在实墙里。对照正面和 N02-GL 反向视角。
- **第二轮，首层和入口。** 核对 `_build_campus_gate_complex`，重建有证据的内退门洞、玻璃分格、门扇、柱脚、檐下暗部、门岗、伸缩门与黑石门墙的相对位置。查清原文字与实景冲突，缺证就用中性处理。园区不新增商铺。复查入口净宽、杆件支撑和后方玻璃，确保各高度不碰路缘与车位。只有原图支持时才改相邻楼。
- 每一轮都要打开投影看图、记录差异、修复可见错误再出新编号。原 8 机位保留。另在自有 `diagnostic.json` 写两个估算角度，尽量按 N02-GL-F/R 的实际方向和独立站位拟合，逐个标明与真实全景的偏差。不得把原实景当模型材质或背景。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-five --agent 7 --revision shape01 --extra
python -B -X utf8 tools/beijing_polish_parallel.py probe shangdi-five --agent 7 --revision detail02 --extra
```

`--extra` 格式见工作法第 4 节。若暂未拟合成功，先去掉该参数验证原机位。工具没有场景树车、真实玻璃反射和光照，不能用它宣称正式渲染通过。交付时对照 b00 与最终检查中的原始哈希。确认候选与原版确有几何差异，列出最差角度，给出一项可验证的下一步。

## 交接

按工作法第 5 节保留候选源码、证据、请求、留验、诊断镜头、投影、检查记录、报告、`handoff.json` 和真实状态文件。最后给能直接打开的前后对照页、候选源码与报告链接，标明耗时、未验证项及需要协调端复验的角度。禁止写入 districts、公共工具、原交付、私有采集目录，禁止 Git 写操作、完整组装、Blender、UE、GPU、旧队列和自行开其他角色。
