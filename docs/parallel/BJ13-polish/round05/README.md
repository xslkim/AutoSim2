# 第五轮 · 原六段辨识度精修

[七个启动词与问题图](start.html) · [纯文字](prompts.txt) · [第四轮复看](review.md) · [第四轮对照](../../04/agent1/index.html) · [基准](seeds.json)

使用 E:/AutoSim2 的 main。在现有七个对应窗口各粘贴一次，不另起同名角色。建议先启动 5、6，随后 1 和 2、3、4、7，均可并行。由用户启动。本目录是计划与可运行的投影工具，不代表第五轮模型已经生产。

目标是熟悉此处的人能在无提示道路截图中认出准确的路口、站口、建筑或地段。先处理能从多个角度认出的轮廓、遮挡、门前退距、结构节奏，再处理材质和光照。范围固定，禁止扩地块、延路、新增楼群、借用邻区补空或靠地名、提示牌、滤镜和裁剪制造辨识度。

|角色|工作范围|首项|
|---|---|---|
|[Agent 1](agent1.md)|六段协调、实创与辉煌|先封存六段正反向盲测，再核四街实创北翼和辉煌双塔。全程独占公共道路、交通、植被、组装、Blender、UE 与验收。|
|[Agent 2](agent2.md)|清河站西广场|优先核南引桥对站厅的遮挡、檐下进深和站前低棚，再查发展园与站亭。|
|[Agent 3](agent3.md)|太阳宫凯德|优先核大屏转角与地铁 C 口、低翼与后塔，保住北门台阶和箱体。|
|[Agent 4](agent4.md)|和义南站与天桥|先处理过桥后认不出地点的红楼和桥梯，再核站台端、铁路墙与道口。|
|[Agent 5](agent5.md)|太阳宫、和义街景补拍|先从百度正常街景补凯德转角、C 口停车带、和义红楼与桥底的独立站位。新旧证据分列，不能只复述第四轮。|
|[Agent 6](agent6.md)|上地四段街景补拍|先补实创北翼、辉煌双塔与东端车口、清河站引桥遮挡，再核六街院门和创业路。新旧证据分列，不能只复述第四轮。|
|[Agent 7](agent7.md)|上地五街、六街与创业路|保住六街蓝玻璃转角，优先修院门、白翼、五街红墙与街口远近层次。|

## 执行和交接

1. 只读 git 状态、[原范围](../../../../docs/parallel/BJ13-handoff.md)、[逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)及本组旧证据。只准写各自工单列出的目录。任何人不得启动其它 Agent、做 Git 写操作、重新领历史批次、覆盖旧文件或改前版签名。新任务只从已验第四轮起步。先查本组 progress.md 和已有成果，按组记录文件、实景号、已排除假设、结果、下一项与耗时。
2. 5、6 号按[太阳宫与和义](agent5-shots.csv)、[上地四段](agent6-shots.csv)独立核实。组名为本轮新编号，实际旧图仍用旧号。优先提交 P0 小组，建模岗无需等齐。每个新观察说明两处固定物怎么移动、主体前后关系有无反转。只将许可的本机截图保存到专用输入目录，不把实景作为纹理或背景。
3. 2、3、4、7 号用 [独立工具](tools/beijing_polish05.py) 只改本模块。入口只读 04 的验收源码，继承原街段坐标系。04 四处候选各有 2 个零改动自检位，存于 dispatch/qa，不属于 05 任一正式交接。全量工具包含 04 登记和诊断机位，含保留的历史坏位，未开放盲测。每次试验按新版本号保存，改模型不改评价镜头。前后截图不能有一个来自旧展示页。每两组查一次新证据，交付前复查，不等其他会话。
4. 1 号独占组装、道路、交通、绿化、Blender、UE、页面和联检。依次核旧版、建筑、公共层、有车与去车。保留真实遮挡，校准机位另存。未齐的先标 04 沿用，给可重复补验入口。每个终稿先验 SHA、独立证据、边界、主反向退化与道路净空再用。晚到证据不直接推翻全段，只重核受影响范围。
5. 先用车道线、路缘、柱脚、檐角等分布在画面多处的固定点核相机，留出未拟合点检查。每项至少记录两个站位、固定物横纵占幅或遮挡次序，注明误差和反例。同一全景转头、变焦不算两站。沿路看一遍再决定取舍，正向变好但反向露出错误就回退或再试。单个临时车、人或布幅不能成为永久构件。
6. 1 号封存新的双向留验，若拿来调模须更换。建议真人首看每张三秒，每人每段仅看一次。地点、方向、版本和引擎分别计数。记录具体地点、只认区域或类型、误认、认不出、不熟悉、中断与是否只靠文字。沿用上轮建议，每个方向至少 5 位熟悉当地的独立参与者中 4 位说出具体地点作为试验性目标，小样本只作筛查。无人实测必须写待测。

## 可直接复制

### [Agent 1 · 六段协调、实创与辉煌](agent1.md)

你是 Agent 1，负责六段协调、实创与辉煌。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent1.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先封存六段正反向盲测，再核四街实创北翼和辉煌双塔。全程独占公共道路、交通、植被、组装、Blender、UE 与验收。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。仅写 outputs/beijing_polish/05/agent1/ 和工单指定的 05 CPU、出图、UE 目录。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 2 · 清河站西广场](agent2.md)

你是 Agent 2，负责清河站西广场。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent2.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。优先核南引桥对站厅的遮挡、檐下进深和站前低棚，再查发展园与站亭。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent2/shangdi-hub/，只改自己的 overlay/model.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 3 · 太阳宫凯德](agent3.md)

你是 Agent 3，负责太阳宫凯德。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent3.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。优先核大屏转角与地铁 C 口、低翼与后塔，保住北门台阶和箱体。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent3/taiyanggong/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 4 · 和义南站与天桥](agent4.md)

你是 Agent 4，负责和义南站与天桥。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent4.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先处理过桥后认不出地点的红楼和桥梯，再核站台端、铁路墙与道口。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent4/nanyuan-brt/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 5 · 太阳宫、和义街景补拍](agent5.md)

你是 Agent 5，负责太阳宫、和义街景补拍。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent5.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先从百度正常街景补凯德转角、C 口停车带、和义红楼与桥底的独立站位。新旧证据分列，不能只复述第四轮。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent5/ 和 E:/AutoSim2-input/BJ03/polish/05-agent5/。新图仅存外部目录，不改模型，不开引擎。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 6 · 上地四段街景补拍](agent6.md)

你是 Agent 6，负责上地四段街景补拍。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent6.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先补实创北翼、辉煌双塔与东端车口、清河站引桥遮挡，再核六街院门和创业路。新旧证据分列，不能只复述第四轮。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent6/ 和 E:/AutoSim2-input/BJ03/polish/05-agent6/。新图仅存外部目录，不改模型，不开引擎。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

### [Agent 7 · 上地五街、六街与创业路](agent7.md)

你是 Agent 7，负责上地五街、六街与创业路。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent7.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。保住六街蓝玻璃转角，优先修院门、白翼、五街红墙与街口远近层次。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。只写 outputs/beijing_polish/05/agent7/shangdi-five/，只改自己的 overlay/landmark.py，用工单的 05 入口做 CPU 投影。不得操作 Blender、UE、公共层或正式组装。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。
