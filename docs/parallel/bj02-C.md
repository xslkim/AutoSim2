# C 机负责人 · art798

将下面整段发给这台机器的负责人 Agent，先进入本机的 AutoSim2 克隆。没有克隆时先在本机合适的目录执行 `git clone -b bj/bj02/base https://github.com/xslkim/AutoSim2.git AutoSim2`。请勿与另一台机器共用网络工作目录。

```text
你是北京 BJ02 第 C 台 PC 的负责人，任务 ID 为 art798。现在开始本机并行程序化建模。仅负责该任务，独立完成模型、两张渲染预览、检查及任务分支交接。
先核对 git remote -v 与 git status --short。若有他人改动，不得强制切换、清空或覆盖。执行 git fetch origin，再读取 git rev-parse origin/bj/bj02/base 作为固定 40 位基线 SHA 并记录，应为 c567d8e8894371163c287b4b77ac5202fbe2d201。git switch -c bj/bj02/art798 origin/bj/bj02/base 。同名分支已存在时先核验并接续，不要重置或重复派工。
先看 .agents/skills/beijing-street/SKILL.md、craft.md、r72.json 以及 docs/parallel/bj02.md。另用 git show origin/integrate/bj02:.agents/skills/beijing-street/craft.md 只读查看六张样片的判读细则。不要合并集成分支。用 python -m pip install -e ".[beijing]" 准备依赖，python -B tools/beijing_dispatch.py --job art798 获取工单，实际打开列出的图片，按工单核对。以用户已认可的荣京东街 R72 为质量参照，做原创城市街景，不把原照片用作贴图。
你做 798 的红砖工业街。子 Agent 1 用 factory.py 制作可复用厂房拱顶、天窗、砖墙开孔及底层退进。子 Agent 2 用 street.py 制作步行街铺地、围栏、路灯和小型街具。你负责环境层、局部植被、相机与装配，以 ART_03_798Bauhaus 为主；不同年份的 ART_01_axis 与 ART_04_798GallerySt 仅用于风貌判断。不要把其他街区的大型装置复制进本格。
在开工前给所有子 Agent 明确统一的局部坐标、朝向、路面标高、接缝、写入范围。你在分配完后亲自做组装、剩余细节和出图，不等待别人。只允许各自编辑 districts/beijing/art798/ 内唯一指定的 .py 文件。若客户端不支持子 Agent，就在当前机直接顺序完成两个模块。其他人不得写入公共入口、Git 或操作引擎。
负责人创建 build.py，调用 tools/beijing_pack.py 中 assemble 输出独立包。用 python -B districts/beijing/art798/build.py 验证。由你单独运行 Blender 后台预览，按本机程序路径执行 blender -b --factory-startup --python-exit-code 1 --python tools/beijing_pack_preview.py -- art798 --width 1280 --samples 16 。若 GPU 不兼容先用 --cpu --width 960 --samples 8。不要运行全城编译、整包清理或共享 UE 地图。输出在 outputs/beijing_jobs/art798/。
查看 Main.png 和 Offset.png，检查比例与穿插，按最大问题修正一次。45 分钟试制预算。缺同源 OSM 或跨界控制点时用 needs-input 和 boundary=[]，不虚构接缝，不等待采集。没有 UE 实测不得标成 UE 成片。按工作流提交 build.py、模块、report.md、handoff.json。不要提交本地输出、图片、凭据或私有路径。
运行 git add -- districts/beijing/art798 ，检查 git diff --cached --check 和提交范围。只提交本机任务目录，提交后 python -B tools/beijing_dispatch.py --job art798 --check-base <前面记录的40位基线SHA>。通过后推到本机任务分支 git push -u origin bj/bj02/art798 。禁止推 main、强推或合并别的工作机分支。最后给出实际提交 SHA、两张预览的本地路径、生成耗时、使用的引擎和未完成项。交付结束后不自动领取下一块。
```
