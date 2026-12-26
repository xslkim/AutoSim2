# 荣京东街 A1 · 站前共享单车样件

[单车正面](../../../outputs/v3/r02/cycle/cycle.png)　[背面](../../../outputs/v3/r02/cycle/rear.png)　[十辆车的试排](../../../outputs/v3/r02/cycle/parking.png)　`A1_Cycle.blend`（本地生成）

原创程序化城市通勤车，用于解决现有车筐、车座和轮圈在近景过于方正的问题。车架、踏板、刹把、线缆、开孔车筐、轮辐、锁和挡泥板均为几何。车款和配色经过设计，停车位置沿用现有生成器。路口环境参考[钉钉拍摄的车站照片](https://commons.wikimedia.org/wiki/File:Rongjingdongjie_Station.jpg)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。模型未使用照片贴图。试排地面使用 [M1 中的 Poly Haven 人字砖](../../materials/M1-v01/README.md)。

## 模型

| 版本 | 三角面 | CityIR 用厘米 OBJ | FBX | GLB |
|---|---:|---|---|---|
| 近景 | 25,556 | [LOD0](A1_Cycle_LOD0.obj) | [FBX](A1_Cycle_LOD0.fbx) | [GLB](A1_Cycle_LOD0.glb) |
| 简化 | 6,186 | [LOD1](A1_Cycle_LOD1.obj) | [FBX](A1_Cycle_LOD1.fbx) | [GLB](A1_Cycle_LOD1.glb) |

两轮中点投影为原点，+X 指向车头，+Z 向上。轮距 1.08 m，半径 0.31 m。FBX 和 GLB 经 Blender 重新导入，三角面与包围盒符合原模型，见[回读记录](../../../outputs/v3/r02/cycle/roundtrip.json)。两个精度的 OBJ 已按厘米写出，缩放取 1。网格按零部件组合，未作为刚体车辆或可骑行道具测试。两档几何已分别生成，当前试排固定第一辆使用近景版，另外九辆使用简化版，合计 81,230 个三角面。UE 自动距离切换、碰撞和帧耗时待测。

## 接入窗口

**当前只做离线试排。** 本批不改正在运行的 R02 工程。等门厅、玻璃、石阶固定机位对照结束，再由 UE 写入人接入。供整个流程使用的 [group_a.json](group_a.json) 只包含新车的两套网格、材质和十个放置记录。别在已有的整组车辆上叠放。

- [可选补丁](enable-group-a.patch)对 `beijing.py`、`street_life.py` 做了小范围修改。已在临时副本上应用，实际工程尚未应用。接入前在工程根目录运行 `git apply --no-index --check assets/street/A1-cycle-v01/enable-group-a.patch`，适用时再去掉 `--check` 执行。
- 用北京配置中的 `a1_cycle_preview: true` 开启。补丁仅在该字段和 `a1_finish` 同时为真时替换 A 组原有单车。移除开关可恢复旧生成逻辑。保留原来的白线和其余街具，挡杆由前向 0.52 m 移到 0.81 m。单车后续不要重复导入为独立的第二组。
- 已使用新日景场景配置在[独立 CityIR](../../../outputs/v3/r02/cycle/ir_test/city_ir/beijing/yizhuang_ronghua_01/scene.json)完成构建和结构验证。开关关闭时街具 OBJ 与原版逐字节相同。开启后十车共用两套网格。两个精度的顶点分别验算，沿队列方向最近间隙 13.7 cm，挡杆高度以内车轮顶点至挡杆最近约 7.4 cm，详见[试排数据](../../../outputs/v3/r02/cycle/layout.json)。这些为几何检查，UE 内阴影、地面接触、远景轮辐闪烁和车架材质仍待实测。
- 复建顺序为用 Blender 4.2 后台执行 [模型脚本](../../../tools/v3/a1_cycle.py)，再用项目 Python 运行 [布局脚本](../../../tools/v3/a1_cycle_layout.py)，最后用 Blender 4.2 后台执行 [复导与预览脚本](../../../tools/v3/a1_cycle_preview.py)。只用 CPU 出预览，避免占用 UE 的渲染设备。
