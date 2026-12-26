# 荣京东街站前 · 单株阔叶树

[三版同机位对照](../../../outputs/v3/r03/index.html)　`A1_Scholar.blend`（本地生成）　[简化版 OBJ](A1_Scholar_LOD1.obj)　[近景版 OBJ](A1_Scholar_LOD0.obj)　[独立补丁](enable-sw01.patch)

**先试中景版本。** 按原生成器 `bj:forecourt:tree:sw_01` 的树池和冠幅制作，树高实模约 8.2 米。保留原树池、路面和另外 101 棵树。位置为 ENU 米 (111.326509, −50.712265, 0.160)，朝向取 90°，单位缩放。正门 A1 看不到它，C 和 C-near 中靠右。原树种设定为国槐，真实树种尚未确认。树皮采用 Charlotte Baglioni 制作的 [Chinese Hackberry Bark](https://polyhaven.com/a/chinese_hackberry_bark)，按 [Poly Haven CC0](https://polyhaven.com/license) 提供。原始底色、法线和粗糙度均为 2048 × 4096，见[下载记录和校验值](textures/source.json)。

| 比较对象 | 三角面 | 依据与限制 |
|---|---:|---|
| 原树 | 1,099 | 原生成器同一棵，树池只在布景中保留一次 |
| mid | 35,328 | 4,800 组枝叶折面，遮罩由原创建模的复叶正交渲染。透明重叠和边缘闪烁需要在 UE 测试 |
| near | 249,100 | 约 52,800 片独立小叶。用于观察近处细节，暂不批量投放 |

树皮取样尺度参考素材元数据。叶色、地面与光照属于样件展示。三张整树和三张树下图使用相同摄影参数分别比较。横移图相机右移 2 米，同时朝目标点右移 1 米重新构图，不用作固定朝向的投影测量。

## 接入与回退

1. 先完成 [R03 单车任务](../../../docs/v3/prompt-bj-r03.md)。本补丁与单车补丁彼此独立，可以单独试验。由 UE 写入人核对 `git apply --no-index --check assets/street/A1-tree-v01/enable-sw01.patch`，上下文一致后去掉 `--check` 执行。当前主工程未应用。
2. 在日景构建配置用 `a1_tree_preview` 选择 `mid` 或 `near`，仅在 `a1_finish` 为真时替换。关闭选项恢复原树。两档用于单独试拍，不自动切换。OBJ 使用厘米，MTL 及贴图跟随场景副本。原图和发布包不可覆写。
3. 建议试拍 ENU (99.134443, −50.117675, 0.160)，视高 1.6 米，方位 92.79°，仰角 13°，水平视场 80°。先核实该点无遮挡，再做右移两米和约五米的树下近景。检查树干落点、双面叶、阴影、透明边缘、近树耗时和 C 镜头右缘。此机位尚未在 UE 中实拍。
4. [离线检验](../../../outputs/v3/r03/preflight/checks.json)已完成，含单车单独启用和配合两种树的场景。重新检查时执行 `python tools/v3/a1_street_check.py`，该脚本在临时源文件上应用两份补丁，写入 `outputs/v3/r03/preflight`。仅在单车和树木补丁兼容时有意义。

## 重建

用 Blender 4.2 后台执行 [a1_tree.py](../../../tools/v3/a1_tree.py)。随后用项目 Python 执行 [a1_tree_compare.py](../../../tools/v3/a1_tree_compare.py) 导出老树，再用 Blender 的 `-b --factory-startup --python-exit-code 1 --python tools/v3/a1_tree_compare.py` 生成同机位对照。原始树皮素材保留在 textures 下，生成器用固定种子。
