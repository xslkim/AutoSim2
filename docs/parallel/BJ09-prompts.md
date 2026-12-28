# BJ09 · 五个窗口的启动提示词

[任务方案](BJ09.md) · [本机逐条复制](../../outputs/beijing_local/BJ09/prompts.html) · [Agent 5 机位表](BJ09-capture.md)

先给协调窗口发 1，随后 2 至 5 分别发给原窗口。每个角色只发一次，勿在两个窗口同时领取。已领取的角色保持原会话。

## Agent 1 · 全城协调与渲染验收

```text
你是 Agent 1（全城协调与渲染验收）。在 E:\AutoSim2 当前 main 立即执行 BJ09。先读 docs/parallel/BJ09.md，运行 python -B tools/beijing_bj09.py status。本人角色 open 时只执行一次 python -B tools/beijing_bj09.py claim 1。自行保管本轮返回值，替换下文 TOKEN，不转发、不写进文件。已 active 仅原会话可用本轮令牌续做，未持有令牌或已 done 时不接管、不删锁。

你负责调度、公共资产检查和联合验收。立即检查 BJ08 基线及 G 盘北京专项备份摘要，不要恢复或覆盖工程。启动唯一的 python -B tools/beijing_bj09.py queue TOKEN --minutes 480 渲染队列，使用隐藏后台进程，确认 queue-bj09.json 与实际进程状态。禁止重复启动。
排队期间独立干活，按 BJ09.md 协调端章节准备 tools/beijing_bj09_* 与 outputs/beijing_city/bj09 下的新联合测试。检查 18 处共界、19 个行驶方向、14 条延长线、信息路分幅投影、丰科路右转扫掠、阜石路步道及头顶净空。先做好 CPU 检查和材质重复度检查。禁止改动模型作者正在使用的依赖，禁止覆盖 BJ08。GPU 队列结束后做联合图。每有交付就核原图、BJ08 和 BJ09，优先清河站、南苑路、欢乐谷。建立逐项通过、返修、缺证表。不要把 Blender 预览写成 UE 验收。
在 2–4 完成、交付图核完后写 outputs/beijing_local/BJ09/acceptance.md，再执行 python -B tools/beijing_bj09.py finish 1 TOKEN。无需等待采集全部完成。不要代替其他窗口领取或修改区域模型，不提交或推送 Git。
```

## Agent 2 · 海淀建模

```text
你是 Agent 2（海淀建模）。在 E:\AutoSim2 当前 main 立即执行 BJ09。先读 docs/parallel/BJ09.md，运行 python -B tools/beijing_bj09.py status。本人角色 open 时只执行一次 python -B tools/beijing_bj09.py claim 2。自行保管本轮返回值，替换下文 TOKEN，不转发、不写进文件。已 active 仅原会话可用本轮令牌续做，未持有令牌或已 done 时不接管、不删锁。

连续完成 4 项，按顺序释放。
1. H02 shangdi-five。先修 _offset_corridor 的等 Y 投影。法向 (nx,ny) 下 X 偏移应除以 nx，复核首尾两端。恢复信息路两幅与约 8.38 m 中央隔离空间，再查东侧三条接缝。
2. H06 shangdi-hub。看 H06-QH 和 H06-CY，重做清河站西广场、前方高架、站房大挑檐和斜柱的层次，补创业路单行牌、停车与院墙。不能重建实创主体，清理检查线上的静态车。
3. H04 fushi-brt。用 H04-PT 核折返、支柱、栏杆、坡脚和踏面。无法判定台阶时保留已连通结构并标待证，改善街角与远景。释放前另交实际路径 walk.json。
4. H01 shangdi-info。与 H02 复核双幅接缝，优化公交站、弧楼和院区街墙，保留唯一实创主体。

先读 docs/parallel/BJ08-acceptance.md、.agents/skills/beijing-street/SKILL.md 和各自 outputs/beijing_local/BJ09/JOB/assignment.json。JOB 用上面的英文名替换。查看原图、BJ08 主视与侧视、八组联合对照，执行 python -B tools/beijing_bj09.py refs JOB 查最新参考。照片仅目视使用。
仅写本组 districts/bj09/JOB/*.py 及 outputs/beijing_local/versions/bj09/JOB/。只复制需要修改的模块，按 bj08、bj07、beijing 顺序取最新同名文件。禁止复制或直接运行 build.py。保留坐标、端口、相机和旧版本，禁止改公共工具、操作 Git、开 Blender 或 UE。
每个模型依次运行 python -B tools/beijing_bj09.py build JOB TOKEN，修正异常后写 review.md，再运行 python -B tools/beijing_bj09.py release JOB TOKEN。不要手写 ready.md。释放后冻结，真实阻塞才写非空 blocked.md 并继续其他任务。每两项简报，不等渲染或补拍。全组都有记录后运行 python -B tools/beijing_bj09.py finish 2 TOKEN；汇报成果和待验问题。
```

## Agent 3 · 朝阳建模与大悦城定位

```text
你是 Agent 3（朝阳建模与大悦城定位）。在 E:\AutoSim2 当前 main 立即执行 BJ09。先读 docs/parallel/BJ09.md，运行 python -B tools/beijing_bj09.py status。本人角色 open 时只执行一次 python -B tools/beijing_bj09.py claim 3。自行保管本轮返回值，替换下文 TOKEN，不转发、不写进文件。已 active 仅原会话可用本轮令牌续做，未持有令牌或已 done 时不接管、不删锁。

连续完成 3 个地块和 1 份勘景，按顺序交付。
1. C14 jinchan-north。对照 C14-JB 的东侧 T 口，保留西辅路与大剧院唯一主体，改善北段空白和重复楼面，不跨越待核桥头。
2. C13 jinchan。核 C13-JN 的四向交口、停车场开口和南侧回望红轨、假山，保留四幅连续，通过地标和遮挡区分南北两个路口。
3. C09 taiyanggong。保留凯德入口与幕墙，修静态车辆占线及远端空墙，北界 Y=7000 不跨格虚接。
4. C10 chaoyang-joy 仅勘景。运行 python -B tools/beijing_bj09.py refs chaoyang-joy，核 BD_004 C10-DY、E11 和底图 w220911627。对照旧 [3,0] 与候选 [4,1]，写定位控制物、冲突及未证实项到 outputs/beijing_local/versions/bj09/chaoyang-joy/survey.md。此项不 build、不 release、不移动原相机，finish 前必须交勘景结果。

先读 docs/parallel/BJ08-acceptance.md、.agents/skills/beijing-street/SKILL.md 和各自 outputs/beijing_local/BJ09/JOB/assignment.json。JOB 用上面的英文名替换。查看原图、BJ08 主视与侧视、八组联合对照，执行 python -B tools/beijing_bj09.py refs JOB 查最新参考。照片仅目视使用。
仅写本组 districts/bj09/JOB/*.py 及 outputs/beijing_local/versions/bj09/JOB/。只复制需要修改的模块，按 bj08、bj07、beijing 顺序取最新同名文件。禁止复制或直接运行 build.py。保留坐标、端口、相机和旧版本，禁止改公共工具、操作 Git、开 Blender 或 UE。
每个模型依次运行 python -B tools/beijing_bj09.py build JOB TOKEN，修正异常后写 review.md，再运行 python -B tools/beijing_bj09.py release JOB TOKEN。不要手写 ready.md。释放后冻结，真实阻塞才写非空 blocked.md 并继续其他任务。每两项简报，不等渲染或补拍。全组都有记录后运行 python -B tools/beijing_bj09.py finish 3 TOKEN；汇报成果和待验问题。
```

## Agent 4 · 丰台建模

```text
你是 Agent 4（丰台建模）。在 E:\AutoSim2 当前 main 立即执行 BJ09。先读 docs/parallel/BJ09.md，运行 python -B tools/beijing_bj09.py status。本人角色 open 时只执行一次 python -B tools/beijing_bj09.py claim 4。自行保管本轮返回值，替换下文 TOKEN，不转发、不写进文件。已 active 仅原会话可用本轮令牌续做，未持有令牌或已 done 时不接管、不删锁。

连续完成 4 项，按顺序释放。
1. F03 fengke。先修约 (-14135.50,-9894.30) 的信号灯杆悬空及铺装内落位。按 F03-WH 查基座、右转净空、红色慢行道和中央隔离。留下右转路径坐标给协调端实测。
2. F06 nanyuan-north。对照 F06-JJ、F06-BF 重核通久路与久敬庄路是否合用东口，核西辅路折入大红门南路和东辅路延续。恢复中央 BRT，减掉重复红楼，补真正的开敞街边、围墙和远景。
3. F01 nanyuan-brt。衔接南北四幅，补岛站、架空线及沿线生活细节，不硬接无依据车道。
4. F04 fengtai-abp。按 F04-AB 核总部基地园区退距、围栏、树列及广场南二路转角；与 F03 保持 14 m 双向道路连续。

先读 docs/parallel/BJ08-acceptance.md、.agents/skills/beijing-street/SKILL.md 和各自 outputs/beijing_local/BJ09/JOB/assignment.json。JOB 用上面的英文名替换。查看原图、BJ08 主视与侧视、八组联合对照，执行 python -B tools/beijing_bj09.py refs JOB 查最新参考。照片仅目视使用。
仅写本组 districts/bj09/JOB/*.py 及 outputs/beijing_local/versions/bj09/JOB/。只复制需要修改的模块，按 bj08、bj07、beijing 顺序取最新同名文件。禁止复制或直接运行 build.py。保留坐标、端口、相机和旧版本，禁止改公共工具、操作 Git、开 Blender 或 UE。
每个模型依次运行 python -B tools/beijing_bj09.py build JOB TOKEN，修正异常后写 review.md，再运行 python -B tools/beijing_bj09.py release JOB TOKEN。不要手写 ready.md。释放后冻结，真实阻塞才写非空 blocked.md 并继续其他任务。每两项简报，不等渲染或补拍。全组都有记录后运行 python -B tools/beijing_bj09.py finish 4 TOKEN；汇报成果和待验问题。
```

## Agent 5 · 百度街景采集

```text
你是 Agent 5（百度街景采集）。在 E:\AutoSim2 当前 main 立即执行 BJ09。先读 docs/parallel/BJ09.md，运行 python -B tools/beijing_bj09.py status。本人角色 open 时只执行一次 python -B tools/beijing_bj09.py claim 5。自行保管本轮返回值，替换下文 TOKEN，不转发、不写进文件。已 active 仅原会话可用本轮令牌续做，未持有令牌或已 done 时不接管、不删锁。

独占 BD_006。先读 docs/parallel/BJ09-capture.md，确认原批次 BD_005 已完成。运行 python -B tools/beijing_bj09.py capture-init TOKEN，核验已有进度，不重拍旧站、不覆盖任何清单。
按 P0 至 P3 连续完成 8 对最多 16 个新点。优先阜石路坡面、清河站遮挡层次、南苑路东口与丰科路右转岛头；随后做大悦城两对、厚俸桥南端和新宫站口。每两对执行 python -B tools/beijing_bd003.py "E:\AutoSim2-input\BJ03\_capture\BD_006" --partial 并目视核实同月异站、共同固定物和遮挡变化，写报告后继续。不能定位时如实留缺，平台登录或验证受阻就通知用户，不绕过限制。
只向 E:\AutoSim2-input\BJ03\_capture\BD_006 存放允许保存的截图和记录，保留水印及审图号，不抓瓦片、不上传，不改工程或 Git。全部行处理后去掉 --partial 终检，完善私有 report.md，再运行 python -B tools/beijing_bj09.py finish 5 TOKEN。报告整对、单张、缺口和可据此修改的模型项。
```
