# 北京街区精修第一轮 · 逐栋还原与并行分工

**原窗口续做**　[2 号清河站](agent2-next.md) · [3 号太阳宫凯德](agent3-next.md) · [4 号南苑路岛站](agent4-next.md) · [逐栋还原工作法](building-method.md)

1 号就是当前协调会话。2、3、4 号的首轮已交接，分别在原窗口粘贴对应提示词，直接转入建筑候选阶段。5 号保持原采集任务。不要重领或覆盖上一轮。

**窗口 2**

> 你是 Agent 2，继续海淀任务。请在 E:\AutoSim2 当前 main 读取 docs/parallel/BJ13-polish/agent2-next.md，按续单直接改模。负责 H06 清河站西立面与西广场入口，用多站街景核对大屋面、斜柱、玻璃幕墙与门厅。只写 outputs/beijing_polish/01/agent2/shangdi-hub/，交付候选源码、CPU 多角度对照和待复验项。不要重复上一轮审计，不等其他人。

**窗口 3**

> 你是 Agent 3，继续朝阳任务。请在 E:\AutoSim2 当前 main 读取 docs/parallel/BJ13-polish/agent3-next.md，按续单直接改模。把首轮凯德转角小样接入 C09 太阳宫凯德的隔离模型，修正旧实体穿插，细化玻璃幕墙、双层柱廊、入口和首层商铺。只写 outputs/beijing_polish/01/agent3/taiyanggong/，交付候选源码、CPU 多角度对照和待复验项，不等补拍。

**窗口 4**

> 你是 Agent 4，继续丰台任务。请在 E:\AutoSim2 当前 main 读取 docs/parallel/BJ13-polish/agent4-next.md，按续单直接改模。把首轮南苑路和义农场 BRT 站棚小样接入 F01 隔离模型，完成整个岛站，核对雨篷、售票亭、玻璃挡板、入口和过街桥衔接。只写 outputs/beijing_polish/01/agent4/nanyuan-brt/，交付候选源码、CPU 多角度对照和待复验项，不等补拍。

**新增两个窗口**　[6 号补拍](agent6.md) · [7 号高立二千建模](agent7.md) · [补拍清单模板](agent6.csv)

用户手动新开两个独立会话，各粘贴下面一段即可，顺序不限。原有窗口不重开。此处只分配任务，不代表已经运行。

**窗口 6**

> 你是 Agent 6，上地建筑街景补拍。工作目录 E:\AutoSim2。先读 docs/parallel/BJ13-polish/agent6.md，按任务书直接执行 Q06。先复用已有实景，缺证再用百度地图正常全景补拍，优先上地五街高立二千，再查四街接头和十街辉煌国际。只写 E:\AutoSim2-input\BJ03\polish\01-agent6\，每组及时交接，不等待 7 号，不接管 5 号，不自行开其他角色。

**窗口 7**

> 你是 Agent 7，上地五街高立二千大厦建模。工作目录 E:\AutoSim2，当前 main。先读 docs/parallel/BJ13-polish/agent7.md 和 building-method.md，按任务书直接实改。用 BD_003 的 N02-GL-F/R 和登记实景先做楼体、角窗，再做首层和入口，逐轮出 CPU 多角度对照。只写 outputs/beijing_polish/01/agent7/shangdi-five/，不等待 6 号，不做正式组装、Blender、UE 或 Git 写操作，不自行开其他角色。

## 原有窗口和交付边界

[Agent 1 主建模与验收](agent1.md) · [Agent 2 海淀](agent2.md) · [Agent 3 朝阳](agent3.md) · [Agent 4 丰台](agent4.md) · [Agent 5 街景](agent5.md)

## 本轮目标

保留 BJ13 的 44 个地块和现有道路范围。让熟悉北京当地街段的人在看不到文件名和页面地名提示时，也能凭轮廓、街道断面、入口和遮挡关系说出具体地点。先完成上地两段实际改模，验证改法，再决定是否批量应用。当前没有独立的辨识率结论。

## 可同时启动

各窗口共用本机 E:\AutoSim2 和当前 main。每个角色只启动一个实例。用户负责开窗口，各窗口独立推进，不用等其他角色回复。任务书不代表已启动。

| 角色 | 工作及独占位置 | 当前交付 |
| --- | --- | --- |
| 1 协调与主建模 | H01、H03，独立源码层、精修工具、预览、GPU、UE、联合验收 | 可运行的改模和双引擎同机位前后图 |
| 2 海淀 | `outputs/beijing_polish/01/agent2/shangdi-hub/` | H06 清河站西立面、斜柱与入口 |
| 3 朝阳 | `outputs/beijing_polish/01/agent3/taiyanggong/` | C09 太阳宫凯德玻璃转角、柱廊和店面 |
| 4 丰台 | `outputs/beijing_polish/01/agent4/nanyuan-brt/` | F01 和义农场快速公交岛站、雨棚及端部 |
| 5 街景 | `E:\AutoSim2-input\BJ03\polish\01\` | 既有证据去重、重点缺口的实景补拍、清单与质检 |
| 6 建筑补拍 | `E:\AutoSim2-input\BJ03\polish\01-agent6\` | Q06 三组缺口核对，逐组交接，按需补图 |
| 7 逐栋建模 | `outputs/beijing_polish/01/agent7/shangdi-five/` | 高立二千大厦候选源码、门岗及入口、原 8 镜头与异站诊断投影 |

2–4 号的原型仅在自己的目录做 CPU 试验，不进入正式地块。每人提交一份本机 `report.md`，附证据与可复查产物，最后写 `ready.md` 列出成果位置、已跑检查、未解决项。确因阻碍没有完成则写 `blocked.md` 说明已完成部分、原因与恢复步骤。两种状态只保留符合实际的一种，不能把建议写成已实现。1 号可随时读已完成交接，别人未完成时继续自己的工作。5 号只向私有目录交付，原始资料不要复制进工程。

## 共用约定

- 先读自己的任务书和相关证据。1–4 号先运行只读的 `git status -sb`，保留未提交的街景对照页与现有修改。不要切分支、重置、清理、提交或推送。不要恢复旧分派、运行旧队列、改写已签名包或使用其他窗口的令牌。新对话不要自行重开另外四个角色。
- 只读入口包括[项目资源](../../resources.md)、[原址精修交接](../BJ13-handoff.md)、[工艺卡](../../../.agents/skills/beijing-street/craft.md)、[原验收记录](../../../outputs/beijing_local/BJ13/acceptance.md)、[街景对照](../../../outputs/beijing_catalog/index.html)和[双引擎图库](../../../outputs/beijing_show/BJ13/index.html)。
- 旧单段包位于 `outputs/beijing_local/versions/bj13-final/<job>/`。老成果和资源页全部只读。若当前客户端不支持本地 HTML，直接读取 `views.json`、`assignment.json`、模型 PNG 和原图。登记的 `Ref_*` 按 `reference` 关联，补拍从 `E:\AutoSim2-input\BJ03\_capture\BD_001` 至 `BD_010` 的有效清单查找。不能仅靠文件名猜结论。
- 先看至少两个独立实景站位，再列至少三条可核验的空间关系。同点变焦不算第二站位。区分登记机位、同街段参考和邻段借图。日期、方向、视高、视场角及遮挡差异单独记录。补拍只证明能看见的内容。每项结论标明观察、估算或缺证。
- 原图只做本机目视参考。保留来源和水印，不能贴进模型、训练、外发或写入 Git。报告使用机位代号与相对路径，不写密钥、全景链接、账号或私有定位。禁止用悬浮文字、换相机或隐藏关键遮挡物来提高辨识度。
- 先查街道结构与建筑占幅，再查首层细节、树木与材质。几何通过不能代替目视复核。不要把预览补景当作贯通道路，不声称未验证的游戏帧率或真人辨识率。
- 阶段性汇报写明已经产生的文件和正在做的工作。遇到单项阻塞，先推进其他独立任务，完成本轮规定产物再汇总。不要靠轮询或反复跑相同渲染延长任务。

## 首轮结束后

实创和辉煌的[建筑样板](../../../outputs/beijing_polish/01/agent1/frontage/index.html)已形成可复用工作法。2、3、4、7 号分别提交独立候选，5、6 号按各自清单补拍。1 号统一处理组装与验收，不自动铺开新任务或覆盖 BJ13 验收成果。
