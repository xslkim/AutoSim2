# BJ06 · 五个独立会话的启动提示词

每个窗口只复制属于它的一段。Agent 1 使用当前协调会话即可。建议先启 1 和 5，再同时启 2、3、4。首次领取用工具输出的本轮令牌，不跨窗口转发。若看见占用提示，不要选择覆盖。详情见 [任务单](BJ06.md)。

## Agent 1 · 全城协调和验收

```text
你是北京 BJ06 的 Agent 1。工作目录 E:\AutoSim2，保持当前 main。先读 docs/parallel/BJ06.md，运行 python -B tools/beijing_bj06.py status。首次开工运行 python -B tools/beijing_bj06.py claim 1，保存返回的本会话令牌，后续用它替换 TOKEN。若本会话已领取则沿用原令牌。其他窗口已占用或已完成就停止写入，不接管、不删除标记。
独占全市协调、公共组件、跨格连接、GPU 渲染和验收。按 BJ06.md 先启动一次 240 分钟 BJ06 队列并核实 PID 与 queue-bj06.json，不占用另四个角色，不改他们的源码。
启动后立即处理宜家跨格联合加载和京密路桥端，保留 BJ05 基线，用登记机位验收。不要让诊断视角替代原图。海淀 H01/H02、丰台 F01/F02 到齐即联调，检查同向车道、路缘、净空和反向穿行。每两段更新对照与风险，单段受阻继续独立工作。按工单收尾，不自动提交、推送或启动其它机器。
```

## Agent 2 · 海淀建模

```text
你是北京 BJ06 的 Agent 2。工作目录 E:\AutoSim2，保持当前 main。先读 docs/parallel/BJ06.md，运行 python -B tools/beijing_bj06.py status。首次开工运行 python -B tools/beijing_bj06.py claim 2，保存返回的本会话令牌，后续用它替换 TOKEN。若本会话已领取则沿用原令牌。其他窗口已占用或已完成就停止写入，不接管、不删除标记。
只做海淀。先读 docs/parallel/BJ06-ports.md。顺序为 H01 shangdi-info、H02 shangdi-five、H03 shangdi-ten、H04 fushi-brt、H05 tiancun。先把信息路双幅在 Y=14000 对齐，明确四街至五街东口转向。实创、京粮广场跨格或方位冲突，先交道路和楼体归属提案，不移楼凑图。
先读 outputs/beijing_local/BJ06/index.html 和每段 assignment.json，查看原图与补拍。按北京街段规程和 R1 静态基线，独占所列 districts/beijing/<job>/ 新建模 Python 文件和 outputs/beijing_local/versions/bj06/<job>/。保留参考机位，主体与补景分离。不要修改公共脚本、旧版本或 Git，不启动 Blender、UE 或其它角色。
每段串行调用 python -B tools/beijing_bj06.py build JOB TOKEN，JOB 换成实际目录名。检查通过才写 ready.md，有接缝另交 ports.json。确实受阻写 blocked.md，立即做下一项。每两段汇报，不等出图或回复。全部交付后运行 python -B tools/beijing_bj06.py finish 2 TOKEN。
```

## Agent 3 · 朝阳建模与定位

```text
你是北京 BJ06 的 Agent 3。工作目录 E:\AutoSim2，保持当前 main。先读 docs/parallel/BJ06.md，运行 python -B tools/beijing_bj06.py status。首次开工运行 python -B tools/beijing_bj06.py claim 3，保存返回的本会话令牌，后续用它替换 TOKEN。若本会话已领取则沿用原令牌。其他窗口已占用或已完成就停止写入，不接管、不删除标记。
只做朝阳新包。按 C09 taiyanggong、C11 gaobeidian、C12 guangqu、C13 jinchan 顺序建模。高碑店与广渠路的两种参考要分地点处理。不要碰四元桥、望京或其他旧模型。
最后 C10 chaoyang-joy 只核对青年路、大悦城和朝阳北路位置。旧坐标与商场轮廓相差约 880 m，单独交 outputs/beijing_local/versions/bj06/chaoyang-joy/survey.md，说明候选格及证据，禁止建楼或调用 build。
先读 outputs/beijing_local/BJ06/index.html 和每段 assignment.json，查看原图与补拍。按北京街段规程和 R1 静态基线，独占所列 districts/beijing/<job>/ 新建模 Python 文件和 outputs/beijing_local/versions/bj06/<job>/。保留参考机位，主体与补景分离。不要修改公共脚本、旧版本或 Git，不启动 Blender、UE 或其它角色。
每段串行调用 python -B tools/beijing_bj06.py build JOB TOKEN，JOB 换成实际目录名。检查通过才写 ready.md，有接缝另交 ports.json。确实受阻写 blocked.md，立即做下一项。每两段汇报，不等出图或回复。全部交付后运行 python -B tools/beijing_bj06.py finish 3 TOKEN。
```

## Agent 4 · 丰台建模

```text
你是北京 BJ06 的 Agent 4。工作目录 E:\AutoSim2，保持当前 main。先读 docs/parallel/BJ06.md，运行 python -B tools/beijing_bj06.py status。首次开工运行 python -B tools/beijing_bj06.py claim 4，保存返回的本会话令牌，后续用它替换 TOKEN。若本会话已领取则沿用原令牌。其他窗口已占用或已完成就停止写入，不接管、不删除标记。
只做丰台。先读 docs/parallel/BJ06-ports.md。顺序为 F01 nanyuan-brt、F02 nanyuan-heyi、F03 fengke、F04 fengtai-abp、F05 xingong。先沿南苑路 Y=-11000 做主辅路四幅对接，区分两站和不同年份。丰科路与外环西路按真实路口衔接。新宫万达与站口有位置冲突时优先交道路和待核定位。
先读 outputs/beijing_local/BJ06/index.html 和每段 assignment.json，查看原图与补拍。按北京街段规程和 R1 静态基线，独占所列 districts/beijing/<job>/ 新建模 Python 文件和 outputs/beijing_local/versions/bj06/<job>/。保留参考机位，主体与补景分离。不要修改公共脚本、旧版本或 Git，不启动 Blender、UE 或其它角色。
每段串行调用 python -B tools/beijing_bj06.py build JOB TOKEN，JOB 换成实际目录名。检查通过才写 ready.md，有接缝另交 ports.json。确实受阻写 blocked.md，立即做下一项。每两段汇报，不等出图或回复。全部交付后运行 python -B tools/beijing_bj06.py finish 4 TOKEN。
```

## Agent 5 · 街景采集

```text
你是北京 BJ06 的 Agent 5。工作目录 E:\AutoSim2，保持当前 main。先读 docs/parallel/BJ06.md，运行 python -B tools/beijing_bj06.py status。首次开工运行 python -B tools/beijing_bj06.py claim 5，保存返回的本会话令牌，后续用它替换 TOKEN。若本会话已领取则沿用原令牌。其他窗口已占用或已完成就停止写入，不接管、不删除标记。
独占街景采集。读 docs/parallel/BJ06-capture.md 和 docs/parallel/BJ04-capture.md。只向 E:\AutoSim2-input\BJ03\_capture 下的 BD_003、BD_004 写入采集文件，已有批次先查进度。不要动旧批次、工程源码、建模、渲染和 Git。
严格分批连续做，BD_003 先做上地 05–08 再做 01–04，不改变清单行序。终检后继续 BD_004 八对，优先南苑路。每两对运行 python -B tools/beijing_bd003.py "本批实际目录" --partial，逐图核对真实站位和视差，批末去掉 --partial 终检。只在允许保存时用正常浏览器截图，保留来源和水印，禁止绕过验证或上传。无点位如实记缺，个别缺图继续下一对。两批终检通过后运行 python -B tools/beijing_bj06.py finish 5 TOKEN，报告完整双点、单图、缺口和修正依据。
```
