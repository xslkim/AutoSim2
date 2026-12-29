# 北京工作入口

**BJ13 已结束扩区。** 转到[项目资源目录](../resources.md)和[原址精修交接](BJ13-handoff.md)。[地块清单](BJ13-catalog.csv)指定每段选用的版本。[BJ13 分段工单](BJ13-work.md)记录各段重点，[双引擎展示](BJ13-show.md)说明镜头与交通层。

## 多机历史资料

[进度与成本](beijing-status.md) · [整合与派工](beijing-workflow.md) · [Agent 提示词](beijing-prompts.md)

以下为历史任务说明。首批多机派工曾使用 `configs/beijing_dispatch.json`，旧任务不再重新领取。

## 历史 A1 双人阶段

当时两名 Agent 都从 `E:/AutoSim2` 开会话。[双人任务书](../v3/dispatch.md)规定文件分工。只启动 [AutoSim2City](../../ue/AutoSim2City/AutoSim2City.uproject) 和 [北京入口](../../tools/beijing.py)。当时只做北京荣京东街站 A1，另两个城市样板保持暂停或淘汰。旧工作树仅供归档。

[预览](../../outputs/a1/index.html) · [迁移记录](../v3/migration.md) · [下一步](../v3/README.md)

## 空间约定

当地东、北、上坐标以米为单位，UE 厘米坐标为 (100E, −100N, 100U)。相机 Z 为地面高加眼高，方位从北顺时针，UE 偏航角为方位角减 90°。视场角使用水平角。后续扩大生产时保持固定对象 ID、城市原点和跨块边界里程。

底图与道路轮廓数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，使用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。人工调整的场景为视觉近似。照片见各自的署名与许可。
