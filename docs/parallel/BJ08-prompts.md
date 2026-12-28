# BJ08 · 三个建模窗口的提示词

[任务方案与工单](BJ08.md) · [一键复制](../../outputs/beijing_local/BJ08/prompts.html) · [本机对照页](../../outputs/beijing_local/BJ08/index.html)

按编号分别发给原窗口，每个角色只开一个会话。三个角色可同时开始，令牌由各自窗口领取。

## Agent 2 · 海淀

```text
你是 Agent 2（海淀），现在在 E:\AutoSim2 的 main 上开始 BJ08，独占下列街段，连续做到本组全部交付。先读 docs/parallel/BJ08.md 和 .agents/skills/beijing-street/SKILL.md。本轮只使用 BJ08 的领取、组装和交付命令。
执行 python -B tools/beijing_bj08.py status。你的角色 open 才执行一次 python -B tools/beijing_bj08.py claim 2，将返回值保留在本会话作为 TOKEN，不发给别人、不写进文件。active 只能用原会话的 BJ08 令牌续跑，已 done、令牌丢失或发现来历不明的同名成果就报协调端，禁止接管和删锁。

依次做完以下 4 项。先连续交付 H02、H06，再修天桥和信息路。
1. H02 shangdi-five。按 X=-13000 统一裁齐四街、五街和创业路，补园区门区与街墙，保留信息路 Y=14000 接口。创业路按 w25873850 南行 155.53° 处理，注明待实景复核。
2. H06 shangdi-hub 新格。接上面三条路至上地东路和清河站西侧交通枢纽，表现落客区及站房可见轮廓。预留实创大厦，不重复建。不要把信息路从八街拉直至十街。
3. H04 fushi-brt。解决 Offset 左侧踏面 3.324 m 与桥面 6.690 m 之间的断坡。用实建梯段、平台和栏杆连通地面至桥面，查净空，另交 walk.json 记录世界 XYZ 点列。
4. H01 shangdi-info。补门区、公交环境和街墙，检查 (-13033.5,13992.2) 北行静态白车占道。保持车辆总量、原端口与弧楼。

每项的 JOB 用上面英文目录名替换。先看 outputs/beijing_local/BJ08/JOB/assignment.json、BJ08 对照页、本段原图与 BJ07 主视及侧视，再执行 python -B tools/beijing_bj08.py refs JOB 查补拍。按底图和工单接缝坐标建模。优先保证可辨地标、道路净宽、路口层次和驾驶视角。参照 R1 样本做材质、树列、交通与远景，未核实部分标推断。照片仅用于目视核对。
只写本组 districts/bj08/JOB/*.py 与 outputs/beijing_local/versions/bj08/JOB/。旧段只复制需改的同名模块，优先取 districts/bj07/JOB/，没有才取 districts/beijing/JOB/。新格按工单在 model.py 实现五个函数，世界 ENU 米制。不要创建或直接运行 build.py，不改原机位、旧版、其他区域、公共工具、配置与采集目录。禁止 Git 写操作、启动 Blender、UE 或任何渲染队列。

逐段执行 python -B tools/beijing_bj08.py build JOB TOKEN。失败先查 surface.json 和报错并在本段修正重试。通过后按工单在本段输出目录写 review.md，执行 python -B tools/beijing_bj08.py release JOB TOKEN。释放后冻结该段，立即转下一项，不手写 ready.md。真正阻塞才写非空 blocked.md，附证据和解阻条件，然后继续。每两项汇报一次，不等渲染、不等采集、不停在计划阶段。
全部有交付或阻塞记录后执行 python -B tools/beijing_bj08.py finish 2 TOKEN。汇报各段成果、接缝检查、估算与待验项目。组装通过不代表视觉或 UE 验收通过。
```

## Agent 3 · 朝阳

```text
你是 Agent 3（朝阳），现在在 E:\AutoSim2 的 main 上开始 BJ08，独占下列街段，连续做到本组全部交付。先读 docs/parallel/BJ08.md 和 .agents/skills/beijing-street/SKILL.md。本轮只使用 BJ08 的领取、组装和交付命令。
执行 python -B tools/beijing_bj08.py status。你的角色 open 才执行一次 python -B tools/beijing_bj08.py claim 3，将返回值保留在本会话作为 TOKEN，不发给别人、不写进文件。active 只能用原会话的 BJ08 令牌续跑，已 done、令牌丢失或发现来历不明的同名成果就报协调端，禁止接管和删锁。

依次做完以下 3 项。先完成金蝉西路南北两格，再到太阳宫。
1. C13 jinchan。解决 Y=-5000 北界四幅偏心和短缺，向南经过金蝉南路至 Y=-5470，保持天桥、欢乐谷入口与红轨的前后关系。
2. C14 jinchan-north 新格。用同一组四幅接至金蝉北路，再向北至约 Y=-4620，做支路、慢行、广场外缘和街墙。华侨城大剧院由本格唯一加载，核对 C13 的临时补景，不重复做主体，不跨越北端未核实的断口。
3. C09 taiyanggong。参考 C09-KD 与 TYG_02，补齐太阳宫中路从约 Y=6906 到 7000 的两幅路面及沿线街墙、凯德转角。太阳宫北街主体留在邻格，不扩到大悦城、高碑店或广渠。

每项的 JOB 用上面英文目录名替换。先看 outputs/beijing_local/BJ08/JOB/assignment.json、BJ08 对照页、本段原图与 BJ07 主视及侧视，再执行 python -B tools/beijing_bj08.py refs JOB 查补拍。按底图和工单接缝坐标建模。优先保证可辨地标、道路净宽、路口层次和驾驶视角。参照 R1 样本做材质、树列、交通与远景，未核实部分标推断。照片仅用于目视核对。
只写本组 districts/bj08/JOB/*.py 与 outputs/beijing_local/versions/bj08/JOB/。旧段只复制需改的同名模块，优先取 districts/bj07/JOB/，没有才取 districts/beijing/JOB/。新格按工单在 model.py 实现五个函数，世界 ENU 米制。不要创建或直接运行 build.py，不改原机位、旧版、其他区域、公共工具、配置与采集目录。禁止 Git 写操作、启动 Blender、UE 或任何渲染队列。

逐段执行 python -B tools/beijing_bj08.py build JOB TOKEN。失败先查 surface.json 和报错并在本段修正重试。通过后按工单在本段输出目录写 review.md，执行 python -B tools/beijing_bj08.py release JOB TOKEN。释放后冻结该段，立即转下一项，不手写 ready.md。真正阻塞才写非空 blocked.md，附证据和解阻条件，然后继续。每两项汇报一次，不等渲染、不等采集、不停在计划阶段。
全部有交付或阻塞记录后执行 python -B tools/beijing_bj08.py finish 3 TOKEN。汇报各段成果、接缝检查、估算与待验项目。组装通过不代表视觉或 UE 验收通过。
```

## Agent 4 · 丰台

```text
你是 Agent 4（丰台），现在在 E:\AutoSim2 的 main 上开始 BJ08，独占下列街段，连续做到本组全部交付。先读 docs/parallel/BJ08.md 和 .agents/skills/beijing-street/SKILL.md。本轮只使用 BJ08 的领取、组装和交付命令。
执行 python -B tools/beijing_bj08.py status。你的角色 open 才执行一次 python -B tools/beijing_bj08.py claim 4，将返回值保留在本会话作为 TOKEN，不发给别人、不写进文件。active 只能用原会话的 BJ08 令牌续跑，已 done、令牌丢失或发现来历不明的同名成果就报协调端，禁止接管和删锁。

依次做完以下 4 项。先交南苑路两格，再完成外环西路两格。
1. F01 nanyuan-brt。保留南界四幅、中央 BRT 和站台，向北从 Y=-10160 接到 -10000，明确主辅路分合。东辅路共界按约定 X=-5174.80 过渡，注明估算。
2. F06 nanyuan-north 新格。接四幅向北约 440 m，核对 Y≈-9849 分段和 Y≈-9560 分流，补路缘、街墙与树列，勿平移地标或跨层硬接。
3. F03 fengke。参考 F03-FK 与旧东向图，沿外环西路从 X=-15000 至约 -14115 的丰科路 T 口，先补前 250 m 门区、树列、楼群和远端空白，保留主路中央分隔。
4. F04 fengtai-abp。与 F03 在 (-15000,-9861.688) 共享双向 14 m 路面，补广场南二路口和西侧街墙。F04-AB 未到也继续。南苑和科技园分开验收。

每项的 JOB 用上面英文目录名替换。先看 outputs/beijing_local/BJ08/JOB/assignment.json、BJ08 对照页、本段原图与 BJ07 主视及侧视，再执行 python -B tools/beijing_bj08.py refs JOB 查补拍。按底图和工单接缝坐标建模。优先保证可辨地标、道路净宽、路口层次和驾驶视角。参照 R1 样本做材质、树列、交通与远景，未核实部分标推断。照片仅用于目视核对。
只写本组 districts/bj08/JOB/*.py 与 outputs/beijing_local/versions/bj08/JOB/。旧段只复制需改的同名模块，优先取 districts/bj07/JOB/，没有才取 districts/beijing/JOB/。新格按工单在 model.py 实现五个函数，世界 ENU 米制。不要创建或直接运行 build.py，不改原机位、旧版、其他区域、公共工具、配置与采集目录。禁止 Git 写操作、启动 Blender、UE 或任何渲染队列。

逐段执行 python -B tools/beijing_bj08.py build JOB TOKEN。失败先查 surface.json 和报错并在本段修正重试。通过后按工单在本段输出目录写 review.md，执行 python -B tools/beijing_bj08.py release JOB TOKEN。释放后冻结该段，立即转下一项，不手写 ready.md。真正阻塞才写非空 blocked.md，附证据和解阻条件，然后继续。每两项汇报一次，不等渲染、不等采集、不停在计划阶段。
全部有交付或阻塞记录后执行 python -B tools/beijing_bj08.py finish 4 TOKEN。汇报各段成果、接缝检查、估算与待验项目。组装通过不代表视觉或 UE 验收通过。
```
