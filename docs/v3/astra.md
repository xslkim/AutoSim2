# GPT-6.3 Astra 的城市案例能教我们什么

荣京东街站 A1 口最值得借鉴的是[北京五道口公开工程](https://github.com/SpatiaOS/Wudaokou)。它把三个问题拆开验证。街道和地标的位置靠共同的空间基准，入口和路面的质感靠资产与材质，换视角后是否可信则靠连续运镜检查。多收街景能帮助前两项，实时性能仍需在 UE 中实测。

## 五道口怎样做出街区辨识度

**先统一道路，再分片建模。** 据[作者复盘](https://github.com/SpatiaOS/Wudaokou/blob/main/MAKING_OF.md)，发起人指定地点、地标和成片目标，Astra 持续模式下的主会话约 21 小时，分出地铁、科技园和东侧街区三个任务。工时与分工来自自述。可核查的是[道路坐标代码](https://github.com/SpatiaOS/Wudaokou/blob/main/src/siteplan.py)和[横断面记录](https://github.com/SpatiaOS/Wudaokou/blob/main/study/cross_sections.csv)。双向道路先确定共用断面，桥柱、路缘、树池和行车轨迹据此排布。七条轴线检查了 1,485 个断面，但生成与对照共用地图，结果只说明模型与输入的一致程度。

**先排查相机误差。** [实景表](https://github.com/SpatiaOS/Wudaokou/blob/main/study/observations.csv)记录了 29 组方向，部分共用机位。一次试拍中住宅挡住了目标楼。作者保留住宅，将相机向东移约 34 米、向北移约 39 米、降低约 1 米，再调焦距和俯角，才得到[接近实拍的构图](https://github.com/SpatiaOS/Wudaokou/blob/main/MAKING_OF.md#换个机位看看哪里露馅)。18 个标记同时用于拟合和复核，所以还需要独立视角检验。

**让磨损跟着使用方式走。** [素材清单](https://github.com/SpatiaOS/Wudaokou/blob/main/CREDITS.md)列出 20 组 Poly Haven 材质和 11 款车辆原型。[沥青着色代码](https://github.com/SpatiaOS/Wudaokou/blob/main/src/shaders.py#L117-L174)按米控制纹理尺度，用车道横距和纵向里程定位轮迹，同时改变颜色与粗糙度，路肩另算积灰。A1 的石阶踏面、立面和边缘也应分开处理。

## 展示形式决定能证明什么

五道口的[连续航线](https://github.com/SpatiaOS/Wudaokou/blob/main/src/through.py)贯穿约 976 米，另有 52 个全景点。[作者说明](https://github.com/SpatiaOS/Wudaokou/blob/main/MAKING_OF.md#最后一道工序)两部影片均由 Cycles 离线渲染，合计 2,880 帧，其中 1,628 帧使用弹性算力。影片帧率无法推算实时驾驶帧率。

| 案例 | 公开依据 | 适用边界 |
|---|---|---|
| [Jacksonville Landing](https://github.com/jonathangarrettjr/landing-after-the-game) | 作者公开脚本，用航拍定岸线、照片定店面、视频核对舞台方向 | Blender 影片，作者自报约 133 小时，含等待和渲染 |
| [Egret Pier](https://www.meshy.ai/tutorials/build-a-walkable-3d-town-with-gpt-6-3-astra-and-meshy) | 制作团队称人全程指导，Astra 编排，Meshy 制作约 24 件道具 | 浏览器可漫游的虚构小镇 |
| [Shikhar 的 UE5 城市](https://gameslash.app/en/item/gpt-6-3-astra-unreal-city-12-hours-fact-check) | 二手报道转述作者用 Blender 场景、Tripo 角色和 Epic 动作库 | 自称 12 小时，报道时仅有 84 秒预告，未公开可玩构建 |

## 荣京东街 A1 建议增加的验收

先用同一段灰模分别拍正面和斜侧面。若所有竖线都朝同一方向偏，优先复查相机朝向和视场角。若外框已经对齐，只有门厅在横移时露出过多，再回查门框厚度与入口退深。保留每轮参数，避免一边移动相机一边修改楼体。

1. **校准与复核分开。** 用 [A1 正面实拍](../../refs/BJ/bj_125656430.jpg)标出梁底折角、门框、台阶两端和盲道，保存相机参数与叠图。另留一张同入口斜视实拍，锁定几何后再核对。缺图就标记待验证，[B1 口](../../refs/BJ/bj_125656556.jpg)仅供构件比较。
2. **检验空间和地点。** 从正面向侧方连续移动，检查红格栅、玻璃反射、门厅退深与梁底遮挡。保留原片，另遮住站名交给熟悉当地的人盲认，记录首次回答和识别线索。
3. **验证实时表现。** 同一路线在 UE 独立运行，记录显卡、分辨率、画质、CPU 与 GPU 帧耗时及第 95 百分位帧时间。随视频交付原始记录，单列格栅闪烁、阴影跳变和贴图延迟出现的位置。
