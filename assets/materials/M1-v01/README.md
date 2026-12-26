# 北京 A1 第一轮材质输入 M1-v01

[文件、通道、来源、尺寸与哈希](manifest.json) · [SHA-256 清单](checksums.sha256)。两套均由 Charlotte Baglioni 制作，来自 Poly Haven，按 [CC0](https://polyhaven.com/license) 提供。原文件未修改。已验证 6 个文件的分辨率、解码与哈希，一次平铺对应下表宽度。

| 2K 实物贴图 | 宽 | 适用范围 |
|---|---:|---|
| [Granite Tile](https://polyhaven.com/a/granite_tile) | 2.3 m | 深色方砖，用于入口石材近景测试。相对实拍石阶偏暗，实际台阶应按石板长度建缝，不能直接把方砖缝铺满踏步 |
| [Herringbone Pavement](https://polyhaven.com/a/herringbone_pavement) | 2.0 m | 前场人字铺地候选。较实拍偏暖，砖缝偏重，需用相同光照对比和校色 |

在本机北京工作树内导入到新资产路径。每组先做同尺度样板，`diff` 为 sRGB，`nor_dx` 为 DirectX 法线，不重复翻绿，`rough` 使用线性灰度的 R 通道，金属度取 0。拍旧标量与新粗糙度贴图两张同机位同光图，再交 Roughness、World Normal 调试截图。发现接缝、镜面反相或色调不合适时调整样板。READY 只说明素材文件完整，未验证 UE 绑定或最终画质。
