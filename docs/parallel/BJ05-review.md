# BJ05 · C 组首版复核与望京跨格试验

## 结论与交接

C 组 8 个源包和渲染副本均与各自回执散列一致。35 张静态图中有 19 张登记参考图，49 个有标记橱窗未检出阻挡。25,334 条有效射线均命中，C06 和 C07 两张仰视细节图的视锥不含 75 米内零高程地面，记录为不适用，仍需逐图验立面。8 次渲染合计 146.93 秒，不含建模。首版并非整体终验。

| 工单 | 从登记视角和侧移图看到什么 | 处理 |
|---|---|---|
| C01 艺术区 | 主入口红砖与拱形可辨，画廊街尽头白楼过强 | 保留主楼，待 C01-UC 与 JX 补拍分区校正末端 |
| C02 751 | 管廊、支架、台阶关系成立，侧视车辆与台阶是投影重合 | 保留。不要把中街特写当成北路第二站 |
| C03 京密路 | 蓝牌在实景前方，模型牌面在登记眼点后方约 167 m；高架远端在画面里中断 | 新版检查边界、远景和车位，跨格标牌端待定位 |
| C04 宜家 | Main 有蓝黄门厅，但登记机位中商场完全消失。原点与展示眼点相距 105.49 m，招牌偏离登记视线约 90.74° | 改为可独立调用的单一商场，联合加载邻格后再核。原 OSM 轮廓约 99.48% 落在相邻 [0,7] 格 |
| C05 西园 | 双拱冠、底商与隔离栏可辨；自行车道林荫偏稀 | 保留，BD_002 阜通西大街双点到齐再核 |
| C06 SOHO | 右后塔被遮挡，主塔偏小 | 按独立补拍 F/R 核查前后错位。塔冠交叠时不要强开天际线 |
| C07 绿地 | 原图主塔高出裙房很多，渲染主塔偏矮，左侧道路见空白 | 核查主体距离、尺度和裙房遮挡，补支路尽头 |
| C08 华彩 | 原图方框酒店和棕色住宅关系可辨，原侧视公交遮底商 | 冻结核心，单独扩到望京北路 |

[四元桥空间证据](../../outputs/beijing_city/siyuan_audit.svg) · [原图对照](../../outputs/beijing_local/BJ04.html) · [返修任务](BJ05-modeler.md) · [新旧对照](../../outputs/beijing_local/BJ05.html)

## 华彩北接

[驾驶镜头与参考](../../outputs/beijing_city/huacai/index.html)。坐标来自已有工程及本机 Geofabrik 北京提取包，[© OpenStreetMap contributors · ODbL](https://www.openstreetmap.org/copyright)。本轮保留南段 core，禁用原 80 m 补景。从旧路端 Y=10997.90 补 2.10 m 到 Y=11000，北向延伸至 Y=11370。横路口近似范围 Y=11060.4–11091.6。WJ_03_axis 的眼点在交叉口内，视高按原登记 2.5 m。方位、路幅和地标需要 BD_003 的额外站位校准。北段暂按原断面平直外推，远端路网有偏移，不应继续无约束直线外推。

选择北行 X=408.55，视高 1.65 m，从 Y=10962 到 11110。检查核心与北段的 2,983 个地面点、15 条净空线均无异常，已抽查六张静帧和接缝前后视频。此结果只适用于所选车道与样本。远景在检查之后才加载，路面以外的立面、树、人车和高度含估算。移动相机、固定人车；不代表实车或 UE 验证。下一次跨格测试需抽查对向、转弯、侧路和地块加载切换，核实绿篱接头、远端曲率和路面碰撞。

## 复现

只读冻结的 `bj04-c-final/wj-huacai`、本机街景库及 `source.sqlite`。GPU 出图在渲染队列空闲时单独执行。两个检查图都可独立重建。以下命令在根目录执行。

```powershell
python -B tools/beijing_siyuan_audit.py
python -B tools/beijing_huacai_seam.py
python -B tools/beijing_huacai.py
$blender = 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_huacai_preview.py --
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_huacai_preview.py -- --clip --count 144
$dir = 'outputs/beijing_city/huacai'
ffmpeg -v error -framerate 16 -i "$dir/frames/frame_%04d.png" -frames:v 144 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$dir/huacai.mp4"
python -B tools/beijing_huacai_review.py
python -B tools/beijing_bj05.py --review-only
python -B tools/beijing_overview.py
```

独立建模助手按工单写入 `bj05-c`。协调端用 `python -B tools/beijing_bj05.py --minutes 240` 启动一次有限时队列，仅读四段已释放包。默认不带时长只扫一次。成片到 `bj05-c-final`，队列状态在 `outputs/beijing_local/queue-bj05.json`。可用同目录 `BJ05.stop` 提前停止，当前出图先收尾。BJ04 基线不覆盖。新旧对照会检查原相机是否改动，校准附加机位单列。
