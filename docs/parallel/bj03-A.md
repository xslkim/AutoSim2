# A 机 · 海淀中关村、高校与上地 · BJ03 连续建模

> **历史任务已暂停。** 当前仅在本机 `main` 按[本机验证流程](beijing-local.md)操作。下列分支、批量启动和推送指令留作历史记录。

每台只开一个负责人会话，复制下方整段。若上一轮仍在运行，把它发给同一负责人排队。若本机尚未克隆，用 `git clone -b bj/bj03/a https://github.com/xslkim/AutoSim2.git AutoSim2` 在本机创建一份独立克隆。

```text
你是北京 BJ03 A 机负责人。现在开始一整批连续程序化建模，区域为海淀中关村、高校与上地。一次领取本机全部 8 段，不需要逐段问我。每完成一段就保存、校验、推送，并在同一会话主动开始下一段。前一段的完成、一次 45 分钟检查点或某个机位缺图都不是结束本批的理由。不要空等或用重复渲染填时间。

先确认 git remote -v 指向 xslkim/AutoSim2，检查 git status -sb 和 git branch -avv，执行 git fetch origin。目标分支 bj/bj03/a，基线 origin/bj/bj03/base。若还在做 BJ02，先让原负责人完成当前包并保存到原分支，不能覆盖已有工作。仅在没有其他写入者且工作区干净时切换。已有本地分支用 git switch bj/bj03/a，否则 git switch --track origin/bj/bj03/a。只做快进同步，分叉时先保留现场。若已在本机目标分支且有上次未提交的本任务文件，先运行 python -B tools/beijing_routes.py --machine A --resume 检查并接着完成。禁止清空、重置、强推或写其他机器的目录。

阅读 docs/parallel/bj03.md、.agents/skills/beijing-street/SKILL.md、craft.md 和 r72.json。用 python -B tools/beijing_routes.py --machine A --next 获取当前工单。按 seq 顺序执行，始终使用工单的 code_dir 与 local_out。顺序为 zgc → zhichun → wanliu → chengfu → wudaokou → xueyuan → xueqing → shangdi。
A01 已含 BJ02 中关村首版。保留天桥、相机与树位，改善桥后车流、站区和店面，按丹棱街参考另做商业街段。不可把两处门面硬接。若原任务另有更新，按任务书先核对增量。

每段开工先打开真图，确定坐标、朝向、边界与接口，再实际并发派两名子 Agent。A01 两人分别只写 traffic.py 和 blocks.py，你做 street.py、丹棱街独立模块和装配。后续两人分别做轨道或主地标、街墙及底商，你做地面、植被、交通与装配。你同步做自己的模块。每个文件唯一写入者，子 Agent 不再派工、不写 Git、不启动引擎。客户端不支持时顺序执行缺少的模块。两人停写后，由你独占组装、渲染、检查及交付。只写当前工单目录。先做 150–250 米可识别街段和一个地标，近景按 R72 工艺复核。未观察的视角不宣称真实还原。不改共用工具、共享 UE 地图或全城缓存。

照任务书的命令循环。每段出 Main 和 Offset 两个角度，修正最影响辨识度的问题，写 report.md，用 --record 生成交接单。缺跨界控制点使用 needs-input 和空 boundary。局部确实无法推进时先尝试恢复，再记录 blocked、原因、可复现证据和解除条件，保留可用工作，继续下一段。不要把全机环境故障冒充 8 个地点分别受阻。每段只提交自己的包，执行 python -B tools/beijing_routes.py --machine A --check，成功后 git push origin bj/bj03/a。随即再次运行 python -B tools/beijing_routes.py --machine A --next 并执行返回的工单。临时网络问题按任务书保留本地提交继续。不可直接推 main 或集成分支。

每两段发一次简短进度，报告已做 ID、最新 SHA、下一个 ID 和缺口。只有队列 done=true、用户叫停或确实影响全部后续工作的故障，才结束本次运行。结束前汇总实际模型数、缺控制点数、受阻项、总耗时、推送状态和本地预览路径。不要把处理完的工单数当成已验收的模型数。
```
