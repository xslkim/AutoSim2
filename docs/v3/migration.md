# 北京街区整合记录

主目录为 `E:/AutoSim2`，分支 `main`。当前只有 [AutoSim2City](../../ue/AutoSim2City/AutoSim2City.uproject) 一个在用工程。当前迭代只看[荣京东街站 A1](../../outputs/a1/index.html)。所有日常生成、复拍和浏览均使用主目录里的资料。

## 合并了什么

1. 比对原分工的 SHA-256 基线。北京模块和北京配置在主目录没有并行修改，纳入北京 Agent 改进过的建筑、道路、站房、纹理和街道物件。保留主目录共享代码中的园区停用判断。迁移前的主代码、项目配置与内容已归档在 [main-pre-migration.zip](../../archive/before-consolidation/main-pre-migration.zip)，[传入文件记录](../../archive/before-consolidation/transfer.json)保存刚复制时的校验值。
2. 保留原 UE 包相对路径，将旧北京 262 个资源复制到 `Content/CityGen/BJ`。主工程启用 D3D12 SM6。旧版 BJ 地图只供对照。新的入口与日景使用 A1 包，诊断使用 Fit 包，互不覆写。此前主工程中的旧北京地图与姑苏地图不参与当前生成。
3. `configs/parallel.yaml` 只列北京为生产对象。`--tile all` 只解析当前生产对象。统一入口为 [tools/beijing.py](../../tools/beijing.py)，旧北京 CLI 的默认配置也转交该入口。保留旧地图内的手工层标记，重新生成只替换本图双标签对象。
4. 参考照片、校准表和 [M1 材质](../../assets/materials/M1-v01/README.md)已在主目录。旧版照片对位页从 `outputs/baseline/bj` 读取，无需打开旧工作树。姑苏和园区只保留评审记录和统计快照，不参与组装。
5. [复核结果](../../outputs/a1/r01/review.md)覆盖实际重建、复拍与连续镜头。导出视频和静态场景还不能证明可玩关卡和实时性能。

## 可恢复的旧工作

旧工作树使用 Git 原生移动，停放在 `E:/AutoSim2-work/retired/` 下的 `bj`、`gs`、`sip`。每份工作树原分支、未提交内容和单独索引仍保留，移动前后状态清单一致。它们仍会出现在 `git worktree list` 中。请勿在那里接续建模，也不要运行旧启动器。早期独立 PingjiangDemo 和主工程中停用的园区地图与专属资源移到同一归档区的 `ue` 子目录。没有删除旧树或用旧源码整树覆盖主目录。

如需找回旧文件，查看迁移清单与归档副本，按单个相对路径比对后再决定是否恢复。历史日志中的旧绝对路径属于当时的记录。原版 BJ 资产中可能残留旧源文件路径，只用于重放。当前 A1 包已在新目录重新导入。

本轮本机合并未提交或推送。大型资产、备份、视频和本地 UE 配置不随普通 Git 克隆自动获得。
