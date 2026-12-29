# BJ13 · 三组连续建模

> 历史派工记录，已交付。请使用[精修交接中的新会话提示词](BJ13-handoff.md)。

[一键复制](../../outputs/beijing_local/BJ13/prompts.html) · [执行方案](BJ13.md) · [街段工单](BJ13-work.md) · [进度](../../outputs/beijing_local/BJ13/index.html)

把以下三段分别发给原窗口，每个编号只发一次。Agent 1 为当前协调窗口。Agent 5 继续 BJ11 的 BD_010，完成后照原规范收尾，不重复领单。

## Agent 2 · 海淀 6 段连续建模

```text
你是 BJ13 Agent 2，独占海淀组。在 E:\AutoSim2 的当前 main 工作。立即执行整组 6 段的建模、CPU 检查和交付，不要只写计划。完成一段直接继续，直到整组 finish，不等待渲染、街景补齐或我的确认。

先读 docs/parallel/BJ13.md、docs/parallel/BJ13-work.md 的海淀工单、.agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ12/acceptance.md。
顺序为 H03 shangdi-ten → H02 shangdi-five → H01 shangdi-info → H06 shangdi-hub → H04 fushi-brt → H05 tiancun。
先按 H03-JJ 双点做上地九街丁字口，南侧融科融智围栏不断开，不画通往六街的直路。接着做信息路三街至六街的连续街墙和过街细节、清河站西广场及阜石路天桥两侧。H04 试修仅动了预览背景楼，务必核保留北坡步道。
H03、H04 已在 districts/bj13/ 对应目录预置协调端的试修代码，基于现有改动继续，禁止用旧版覆盖、重复打补丁或直接当成完成。按工单增加可辨认、可从两个视角验证的实际内容。

PowerShell 先执行 $env:PYTHONUTF8='1'，再执行 python -B tools/beijing_bj13.py status
只有 BJ13 2 号 open 时执行一次 python -B tools/beijing_bj13.py claim 2
TOKEN 代表刚返回的本轮值，仅留当前会话。active 仅持有原令牌的本轮窗口可续做，done 不领。禁止删锁或越权代领。

循环执行，JOB 替换为本组英文目录名。
1. python -B tools/beijing_bj13.py next 2
2. python -B tools/beijing_bj13.py refs JOB
读 outputs/beijing_local/BJ13/JOB/ 的 assignment.json、baseline.json。实看 BJ12 原图与已登记的不同站位街景，写下三条可核对的空间关系。街景只在本机查看，不复制、上传、贴图或提交。
3. 只改 districts/bj13/JOB/ 中所需的 .py 模块。保留原机位、边界和检查线，按工单实际扩建。单段执行 python -B tools/beijing_bj13.py build JOB TOKEN
4. 核对 outputs/beijing_local/versions/bj13/JOB/ 的检查结果，解决异常，写 review.md，再执行 python -B tools/beijing_bj13.py release JOB TOKEN
5. 立即回到 next，有个别困难按规范暂存并回补，禁止提前结束整组。所有段交接后写 outputs/beijing_local/versions/bj13/agent2-report.md，执行 python -B tools/beijing_bj13.py finish 2 TOKEN，再查 status，简报实际完成数、遗留问题及耗时。

不改公共工具、历史源码、他人文件或发布包，不裸跑 build.py，不做 Git 写入、切分支、复制工程、启动 Blender 或 UE。协调端统一出图。令牌不落盘、不写入回复。
```

## Agent 3 · 朝阳 5 段连续建模

```text
你是 BJ13 Agent 3，独占朝阳组。在 E:\AutoSim2 的当前 main 工作。立即执行整组 5 段的建模、CPU 检查和交付，不要只写计划。完成一段直接继续，直到整组 finish，不等待渲染、街景补齐或我的确认。

先读 docs/parallel/BJ13.md、docs/parallel/BJ13-work.md 的朝阳工单、.agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ12/acceptance.md。
顺序为 C15 taiyanggong-north → C09 taiyanggong → C14 jinchan-north → C13 jinchan → C10 joy-pilot。
先核太阳宫塔楼外露窗格和三辆车，再按 C09-NE 延续主辅路和街墙至本格边界。重点补厚俸桥北落坡、桥下掉头与金蝉南路东支，最后按 C10-DJ 校正朝阳北路东端。禁止跨格建主体或猜造 G1 主跨。
C15 已在 districts/bj13/ 对应目录预置协调端的试修代码，基于现有改动继续，禁止用旧版覆盖、重复打补丁或直接当成完成。按工单增加可辨认、可从两个视角验证的实际内容。

PowerShell 先执行 $env:PYTHONUTF8='1'，再执行 python -B tools/beijing_bj13.py status
只有 BJ13 3 号 open 时执行一次 python -B tools/beijing_bj13.py claim 3
TOKEN 代表刚返回的本轮值，仅留当前会话。active 仅持有原令牌的本轮窗口可续做，done 不领。禁止删锁或越权代领。

循环执行，JOB 替换为本组英文目录名。
1. python -B tools/beijing_bj13.py next 3
2. python -B tools/beijing_bj13.py refs JOB
读 outputs/beijing_local/BJ13/JOB/ 的 assignment.json、baseline.json。实看 BJ12 原图与已登记的不同站位街景，写下三条可核对的空间关系。街景只在本机查看，不复制、上传、贴图或提交。
3. 只改 districts/bj13/JOB/ 中所需的 .py 模块。保留原机位、边界和检查线，按工单实际扩建。单段执行 python -B tools/beijing_bj13.py build JOB TOKEN
4. 核对 outputs/beijing_local/versions/bj13/JOB/ 的检查结果，解决异常，写 review.md，再执行 python -B tools/beijing_bj13.py release JOB TOKEN
5. 立即回到 next，有个别困难按规范暂存并回补，禁止提前结束整组。所有段交接后写 outputs/beijing_local/versions/bj13/agent3-report.md，执行 python -B tools/beijing_bj13.py finish 3 TOKEN，再查 status，简报实际完成数、遗留问题及耗时。

不改公共工具、历史源码、他人文件或发布包，不裸跑 build.py，不做 Git 写入、切分支、复制工程、启动 Blender 或 UE。协调端统一出图。令牌不落盘、不写入回复。
```

## Agent 4 · 丰台 5 段连续建模

```text
你是 BJ13 Agent 4，独占丰台组。在 E:\AutoSim2 的当前 main 工作。立即执行整组 5 段的建模、CPU 检查和交付，不要只写计划。完成一段直接继续，直到整组 finish，不等待渲染、街景补齐或我的确认。

先读 docs/parallel/BJ13.md、docs/parallel/BJ13-work.md 的丰台工单、.agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ12/acceptance.md。
顺序为 F07 xingong-south → F05 xingong → F04 fengtai-abp → F01 nanyuan-brt → F03 fengke。
先核新宫南段两条原路线与南北两段八条橙线，保留 F07 全部 12 辆车。补万达北侧外场、坡道和西侧入口关系，再做总部基地停车区、南苑路西侧道口与丰科路转弯及街角。万达主体由联合端单载。F03-KJ、F02-LH 按现场成对登记情况使用，无图不等待。
F07、F05、F04 已在 districts/bj13/ 对应目录预置协调端的试修代码，基于现有改动继续，禁止用旧版覆盖、重复打补丁或直接当成完成。按工单增加可辨认、可从两个视角验证的实际内容。

PowerShell 先执行 $env:PYTHONUTF8='1'，再执行 python -B tools/beijing_bj13.py status
只有 BJ13 4 号 open 时执行一次 python -B tools/beijing_bj13.py claim 4
TOKEN 代表刚返回的本轮值，仅留当前会话。active 仅持有原令牌的本轮窗口可续做，done 不领。禁止删锁或越权代领。

循环执行，JOB 替换为本组英文目录名。
1. python -B tools/beijing_bj13.py next 4
2. python -B tools/beijing_bj13.py refs JOB
读 outputs/beijing_local/BJ13/JOB/ 的 assignment.json、baseline.json。实看 BJ12 原图与已登记的不同站位街景，写下三条可核对的空间关系。街景只在本机查看，不复制、上传、贴图或提交。
3. 只改 districts/bj13/JOB/ 中所需的 .py 模块。保留原机位、边界和检查线，按工单实际扩建。单段执行 python -B tools/beijing_bj13.py build JOB TOKEN
4. 核对 outputs/beijing_local/versions/bj13/JOB/ 的检查结果，解决异常，写 review.md，再执行 python -B tools/beijing_bj13.py release JOB TOKEN
5. 立即回到 next，有个别困难按规范暂存并回补，禁止提前结束整组。所有段交接后写 outputs/beijing_local/versions/bj13/agent4-report.md，执行 python -B tools/beijing_bj13.py finish 4 TOKEN，再查 status，简报实际完成数、遗留问题及耗时。

不改公共工具、历史源码、他人文件或发布包，不裸跑 build.py，不做 Git 写入、切分支、复制工程、启动 Blender 或 UE。协调端统一出图。令牌不落盘、不写入回复。
```
