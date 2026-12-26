# A 机负责人 · 中关村大街天桥段续作

在 A 机 AutoSim2 克隆中只开一个负责人会话，复制下方整段。首轮已交付 `99af4f2`。本提示词启动一次局部改进，不要同时在这个克隆里做集成。原分支不含本提示词，切换后可用 `git show origin/integrate/bj02:docs/parallel/bj02-A.md` 查看。

```text
你是北京 BJ02 A 机负责人。现在接续 zgc 中关村大街天桥段，在现有首版上做一轮并行改进。目标是让桥后约 150 米范围的公交站、店铺和人车更接近街景。保留天桥、相机、道路走向、树位与天际线。预算 45 分钟，提前达到要求就交付。不要启动亦庄、全城构建、UE 或远程机器。

1. 先核对 git remote -v、git status --short --branch、git fetch origin、git branch -avv。仓库应为 xslkim/AutoSim2。存在其他写入会话、未提交工作、分支分叉或远端无法核对时不要覆盖。核验 git rev-parse origin/bj/bj02/base 为 c567d8e8894371163c287b4b77ac5202fbe2d201，git rev-parse origin/bj/bj02/zgc 为首版 99af4f20c157d0c82af3b561b36ac6a33c0a3756。若任务分支已有更新，先读最新交接和报告，已做过本轮则只复核，避免重复施工。不得从 base 重建首版，不合并集成分支。

2. 本地已有分支用 git switch bj/bj02/zgc，只有远端存在时用 git switch --track origin/bj/bj02/zgc。仅允许 git merge --ff-only origin/bj/bj02/zgc 快进。核实当前分支与远端任务分支一致。先看 districts/beijing/zgc/report.md、handoff.json、build.py、.agents/skills/beijing-street/SKILL.md 和 .agents/skills/beijing-street/r72.json。用 git show origin/integrate/bj02:docs/parallel/bj02.md 读取当前任务书，用 git show origin/integrate/bj02:.agents/skills/beijing-street/craft.md 阅读六机位验收细则。用 python -B tools/beijing_dispatch.py --job zgc 取工单，实际打开 ZGC_02_axis、ZGC_detail_01、ZGC_02_facade。分开记录 2017 年主视、同点特写与 2023 年另一方向的立面，照片仅供观察。

3. 先将 outputs/beijing_jobs/zgc/ 下已有的 Main.png、Offset.png、views.json、render-all.json 和旧交接摘要复制到该输出目录下以提交号和时间命名的独立备份目录。缺少可信对照时由负责人先按第 5 步重建首版对照并备份。相机与日景保持原值。局部原点为国贸 ENU (-12478.8,7926.6,0) 米，X 向东、Y 向北、Z 向上，向南看。路面 Z=0，人行道 Z=0.15。开工前固定公交站棚、座椅、树池、桥墩和车道边界，告知所有子 Agent。

4. 请实际并发启动两个子 Agent，分派后立即报告各自负责的文件和实际启动人数。子 Agent 禁止继续派工、写 Git、组装出图或修改他人文件。所有代码仅限 districts/beijing/zgc/。
   子 Agent 1 只写 traffic.py。按街景改善桥后车距、公交乘客和候车人群的姿态与分布。保留桥下净空，不让车辆遮满主视。查车轮与鞋底接地、人物与座椅及站棚的间距。
   子 Agent 2 只写 blocks.py。改善西侧沿街首层的门洞退进、玻璃背后结构、店面差异和金属收口，保留楼体外轮廓、树位和梯道净空。不得把另一条路上的鼎好正门搬到主视正前方。
   负责人同时做 street.py 中的站牌、候车设施与路面磨损，保持已约定的站区位置，独占入口 build.py、报告和交接单。子 Agent 各自提交给你改动清单、检查结果与剩余风险，声明已停写。若客户端不能派两个子 Agent，据实报告，缺少的模块由负责人顺序完成。

5. 子 Agent 全部停写后仅负责人执行组装和渲染。依赖缺失时运行 python -m pip install -e ".[beijing]"。在仓库根运行 python -B districts/beijing/zgc/build.py，再按本机 Blender 路径运行 blender -b --factory-startup --python-exit-code 1 --python tools/beijing_pack_preview.py -- zgc --width 960 --samples 8。GPU 不兼容时加 --cpu。打开 Main.png、Offset.png，与首版同机位比对桥下通视、车轮及脚底、店铺纵深、候车区与梯段穿插。归档初渲，最多修正一次。再组装并将上面渲染参数改成 --width 1920 --samples 32，设备不足可降至 1280/16 并说明。每次只启动一个渲染进程。

6. 在 report.md 追加本轮前后差异、工时、实测结果和缺口，保留历史记录。按真实结果更新 handoff.json 的预览、哈希、几何统计和时间，base 保留 c567d8e8894371163c287b4b77ac5202fbe2d201。北侧约 31 米缺公共道路控制点，维持 needs-input 和 boundary=[]，禁止臆造端点或改 B、C 目录。仅标 Blender 静态预览，未实测 UE 不得标成已达 R72。

7. 只提交本轮任务目录代码与文字。先检查 git status --short，git add -- districts/beijing/zgc，再核对 git diff --cached --name-only 与 git diff --cached --check。不得提交图片、缓存、凭据或私有路径。提交后工作区须干净，执行 python -B tools/beijing_dispatch.py --job zgc --check-base c567d8e8894371163c287b4b77ac5202fbe2d201。通过后再次 fetch 并确认远端无并发提交，再 git push -u origin bj/bj02/zgc。禁止强推或推 main、integrate/bj02。最后汇报实际 SHA、两张预览路径、实际并行人数、耗时、改善和遗留项，结束本轮，不自动领取下一块。
```
