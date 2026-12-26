# 北京荣京东街 A1 与苏州思婆桥参考素材

当前按 [R05 方案](street-a1-r05/PLAN.md)补齐天桥至大族广场沿街段。R04_001 私有资料只用于内部视觉核对，原片不得进工程。P08 继续独立留验。以下 R04 及更早任务仅作历史记录。

**R04 补充**　[18 张新街景及署名](../../outputs/v3/r04/street/index.html)和[画面判断](../../outputs/v3/r04/evidence.md)单列，原始 15 张参考库保留。通过 [Mapillary 取样脚本](../../tools/v3/a1_street_samples.py)请求指定照片，保留原图预览和来源。仅以可见内容判断站房与路口关系，重复坐标不代表摄像机停在同一点。

当前只做北京荣京东街站 A1。北京验收通过后再启动苏州平江路思婆桥（GS）。苏州工业园区（SIP）已淘汰。每张图只承担它能证明的部分，分清入口形态、周边空间关系、材质细节和独立验收视角。

## 先用现有照片锁定地点

1. 从[北京 15 张照片及署名](../../refs/BJ/README.md)开始。用 [2022 年 A1 正面](../../refs/BJ/bj_125656430.jpg)核对台阶、门框分格、梁底和上层玻璃。用[站外远景](../../refs/BJ/bj_92237740.jpg)和[另一侧外景](../../refs/BJ/bj_92237741.jpg)核对高架、站体和后方楼群。B1 是另一处入口，不能拿来补 A1 立面。
2. 先查已有街景序列，再补授权实拍。2017 年 [Mapillary A 点](../../refs/BJ/yizhuang_A_736555320350263.jpg)距旧目标约 5.6 米，方向字段相差 70°，但[相邻坐标的行进方向](../../outputs/v3/bearing_checks.csv)接近道路走向。保留 A、B 两组核对道路，C 两张只看得到车道与桥。新查时先按位置召回并记录序列 ID、时间、原始朝向、是否全景与允许用途，再沿同一序列核实移动方向与可见地标。角度冲突需看图，不自动淘汰或修改原值。优先找能同时看到入口和桥柱的画面，核对遮挡顺序。
3. GS 启动时先查[苏州 18 张照片及署名](../../refs/GS/README.md)。[思婆桥上望向巷口](../../refs/GS/gs_55870178.jpg)能核对视线，无法证明桥身侧面。补拍上下游看桥、两岸斜看桥头、沿桥面走向巷口和临水台阶。[水岸石阶](../../refs/GS/gs_31690103.jpg)与[木屋](../../refs/GS/gs_31690114.jpg)仅供构造参考。

先做一张对照表，每行对应一个镜头，写清站位、朝向、画面左右的固定物、遮挡关系、可见细节和缺口。优先挑同一天的照片。跨年图片中广告、绿化、护栏有变化时，按主参考的拍摄时期取舍。缺少共同参照物的视角不要硬拼，尚未核实的尺寸标为估算。

## 缺角度时优先找授权实拍

独立的街景任务采用[截图方案](street-a1-r04/PLAN.md)和[私有批次目录](street-a1-r04/SOP.md)。主控收取时使用 `python tools/v3/a1_intake.py --input "E:/AutoSim2-input/A1/_capture/R04_001"`，按实际批次替换末级名称。下面的默认目录适用于零散原片。

**只方便提供一个文件时**，优先一段 30–60 秒连续日间原片。手机横拍，主摄 1×，走近 A1 后从入口一侧向另一侧移动，保留门框、梁底和台阶同时可见的画面。无需剪辑、截图、改名或提供密钥。只在方便且允许拍摄时补充。若只有照片，左右各一张斜拍比重复正面更有用。

将可使用的 `.mp4`、`.mov` 或原照片直接放到 `E:/AutoSim2-input/A1/`。单独反向一遍可放到 `E:/AutoSim2-input/A1/holdout/`。如有使用范围限制，请同时说明。告诉主控后，由主控在主目录运行 `python tools/v3/a1_intake.py`。它只扫描这两个目录的第一层，为两组单独建索引，视频每秒抽两张预览，结果留在仓库外的 `E:/AutoSim2-input/A1-review/`。脚本按需运行，不常驻。照片登记原件，不重编码。主控只把审过的建模样本交给另一名 Agent。

向拍摄者索取原片、日期、路线方向、设备及镜头信息，确认允许抽帧、建模及预期发布范围。建议日间用主摄固定焦段，4K、30 帧每秒，缓步平移，保持曝光稳定。仅在允许拍摄的安全步行位置取景，避开清晰人脸、车牌。

- 正对 A1 从远到近，起点保留高架与周边楼体，终点拍到台阶和雨棚下表面。
- 沿人行道横移经过入口，左右斜角都要看见门洞进深、桥柱及路缘。补拍铺地接缝、栏杆连接和玻璃边框。
- 单独录一遍反方向步行，整段留作验收，建模、选材和调光都不用这段。

在仓库外的原片目录运行 PowerShell，每条视频用独立目录。用 [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html#fps-1) 每秒抽两张预览图，挑清晰且视角有变化的帧。精确对位回查原片时间戳，保留原始分辨率。

```powershell
New-Item -ItemType Directory -Path .\a1_front_01 -ErrorAction Stop
ffmpeg -n -i .\a1_front_01.mp4 -an -vf "fps=2,scale=1280:-2" -q:v 2 -start_number 0 .\a1_front_01\%06d.jpg
```

## 自动驾驶数据集只试小样

[清华 DAIR-V2X](https://air.tsinghua.edu.cn/DAIR.htm)覆盖北京示范区部分道路，公开说明无法确认荣京东街 A1。无需等数据集才能开工。

1. 先核对数据使用条款，从[官方仓库下载区](https://github.com/AIR-THU/DAIR-V2X#dataset-download)只取 [V2X-Seq-SPD-Example](https://drive.google.com/file/d/1gjOmGEBMcipvDzu2zOrO9ex_OscUZMYY/view?usp=drive_link)，解压到仓库外。TFD 以轨迹为主，跳过。
2. 按[数据目录说明](https://github.com/AIR-THU/DAIR-V2X-Seq/blob/main/dataset/v2x-seq-spd/README.md)读取 `vehicle-side/data_info.json`，按 `sequence_id` 分组并按 `image_timestamp` 排序，打开每组首、中、尾的 `image_path`。能同时认出两处固定结构并与实景位置关系吻合，才查连续帧和相机内外参。[论文](https://arxiv.org/pdf/2305.05938)说明地图坐标加过偏移，不能直接当作 WGS84 经纬度定位。
3. 授权不清、样例不可取或抽查无匹配就停止，不拉全量。记录“样例未证实覆盖”。[Rope3D](https://openaccess.thecvf.com/content/CVPR2022/papers/Ye_Rope3D_The_Roadside_Perception_Dataset_for_Autonomous_Driving_and_Monocular_CVPR_2022_paper.pdf)是高位路侧视角。[TJ4DRadSet](https://arxiv.org/pdf/2204.13483)虽在苏州采集，未证实经过思婆桥，且[申请条件](https://github.com/TJRadarLab/TJ4DRadSet)限高校学生非商业科研。

即使找到匹配序列，也要检查时间戳、图像畸变和点云投影。[官方常见问题](https://github.com/AIR-THU/DAIR-V2X/issues/78)提到相机与激光雷达时间同步及标定误差。先看桥柱、路缘的点云投影能否对齐照片中相应物体的轮廓，若明显错开，仅用照片判断外观。

## 交付前核对许可

逐项登记来源链接、作者、日期、原片时间戳、用途、许可和改动。Wikimedia 逐图查许可。[Mapillary 署名要求](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data)适用其照片，发布改编图须遵守 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 的署名、变更说明和相同方式共享要求。参考观察、制作贴图、重建和再分发分别核权。代码许可不能替代数据授权，未获发布许可的原片和抽帧留在本地。
