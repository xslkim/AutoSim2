> **历史记录，停止按本页派工。** 新任务见[北京 A1 实时样板](v3/README.md)与[参考素材](v3/sources.md)。园区成品退出生产。

# 街景参考获取调研 · 北京亦庄、苏州平江路与星港街

**当前先用开放照片做平江路样板，沿线视频补充观察。** 不依赖百度高级权限，无需逐点手动截图。先从 21 张初选照片里找局部参考，再按实际缺口补连续视角。现有来源不能保证复刻每个指定坐标和朝向。

[按机位浏览照片候选](../outputs/street_reference_research/index.html) · [候选清单](../outputs/street_reference_research/commons_candidates.csv) · [九个机位坐标与视角](../outputs/street_reference_research/camera_queries.csv) · [检索脚本](../outputs/street_reference_research/query_commons.py)

## 不开通百度全景时，先看这些路线

| 目标 | 在线观察线索 | 建模时优先核对 |
|---|---|---|
| 姑苏 A、C | 这段平江路步行视频的作者标注了[南入口约 00:33](https://www.bilibili.com/video/BV1H1421q7t6/?t=33)和[思婆桥约 02:50](https://www.bilibili.com/video/BV1H1421q7t6/?t=170)。另有[平江历史街区 2013 年全景](https://www.360cities.net/zh/image/suzhou-pingjiang-historic-district-14-2013) | 先从南入口往桥走，观察桥在视野中的大小、临河步道宽度和店面开口，再和建新巷照片对照。旧全景只作空间尺度参考。 |
| 亦庄 A、C | [荣京东街与大族广场步行视频](https://www.youtube.com/watch?v=B-LQxTOJb_U)及[北京经开区的过街天桥改造图文](https://kfqgw.beijing.gov.cn/ywdt/gsprcgd/lxyz/202406/t20240621_4178324.html) | 站前接驳、道路边缘和商业楼退界。过街天桥与地铁高架应分开识别。 |
| 园区 A、B | [星港街至东方之门行车视频](https://www.bilibili.com/video/BV1Rv411P7Da/) | 看行车接近时门洞的遮挡和绿化层次，2021 年的商铺与道路细节需用近年照片核实。 |

路线依据发布页标题、说明或章节初选，尚未逐帧验证。公开视频与全景只列作在线观看线索，不默认有下载、抽帧、交给模型处理或制作纹理的授权。拿到自有或已获相应用途授权的原视频后，按第 3 节自动选帧。

## 1　已经跑过的检索

程序从 `configs/cities/*.yaml` 读取当前九个机位的局部坐标，用街区原点换算出近似 WGS84，经纬度仅用于找图。调用 Wikimedia Commons 的 [Geosearch](https://www.mediawiki.org/wiki/API:Geosearch) 按每个机位半径 150 米检索，用 [Categorymembers](https://www.mediawiki.org/wiki/API:Categorymembers) 补查五个分类中的直接文件，依照页面 ID 去重，再用 [Imageinfo](https://www.mediawiki.org/wiki/API:Imageinfo) 获取原图地址、作者、尺寸、拍摄时间字段和许可。仅保存元数据与链接。没有抓取地图页面。

| 目标 | A / B / C 附近文件数 | 补充查找的分类 | 最需要核查的地方 |
|---|---|---|---|
| 亦庄 | 2 / 1 / 9 | [荣京东街站](https://commons.wikimedia.org/wiki/Category:Rongjingdongjie_Station) | 站台和站内照片剔除。先看出口、站房侧面，路口远景另补。 |
| 姑苏 | 7 / 4 / 7 | [平江路](https://commons.wikimedia.org/wiki/Category:Pingjiang_Road)、[沿街店铺](https://commons.wikimedia.org/wiki/Category:Shops_on_Pingjiang_Road) | 建新巷与思婆桥相邻。位置相近仍须看镜头朝向和桥型，防止误用别的拱桥与北段街景。 |
| 园区 | 1 / 5 / 29 | [东方之门](https://commons.wikimedia.org/wiki/Category:Gate_of_the_Orient)、[苏州中心](https://commons.wikimedia.org/wiki/Category:Suzhou_Center) | 排除商场内部与相反方向湖景。区分门洞全景、星港街车端、裙房入口。 |

各机位半径有交叠。上表为各机位独立命中量，分类补查的图可能相距数公里。坐标可能标在主体上，未必是摄影者的站位。图片的朝向、实际内容、年份适用性和单张授权没有逐张确认。[Commons 复用说明](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)要求核实文件页上的作者、许可和适用条件。保留来源和署名。未确认许可的图只留来源线索。

2026-12-24 实测去重后共 **262 个图片候选**。机位 150 米内共 52 个，其余 210 个通过分类补充。亦庄共 14 个、附近 10 个，姑苏共 76 个、附近 7 个，园区共 172 个、附近 35 个。三处各按标题和说明初选 6、9、6 个线索，共 21 个。打开索引默认先看这些，切换“所有候选”可查全部。索引按需使用 [Commons 的缩略图链接](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/technical/en)，需要网络，文件页和原图也可单独打开。

建议先核对[荣京东街站 A1 口](https://commons.wikimedia.org/wiki/File:Exit_A1_of_Rongjing_Dongjie_Station.jpg)、[建新巷](https://commons.wikimedia.org/wiki/File:Jianxin_Alley_%2820170204135738%29.jpg)和[东方之门](https://commons.wikimedia.org/wiki/File:Suzhou_Gate_of_the_Orient.jpg)。建新巷的上传说明提及从思婆桥拍摄，拍摄点与应当看见思婆桥的镜头不能混同。园区的 35 个近点文件里有商场内的店铺和商品，不能按 35 张街景来做计划。

在仓库根目录用已有 Python 和 PyYAML 环境执行下列命令即可重跑。脚本将接口结果在本机临时目录缓存 24 小时，命中限流时会等待。重新执行会刷新 CSV 和索引页，人工挑选记录应另存。

```powershell
python outputs/street_reference_research/query_commons.py
```

## 2　连续街景与自动浏览器截图

### 百度地图

- [全景静态图 v2](https://lbsyun.baidu.com/docs/webapi/viewstatic/viewstatic-base) 支持直接发 HTTP 请求指定经纬度、方向、俯仰和水平视场。[产品说明](https://lbsyun.baidu.com/docs/webapi/viewstatic/index)标明高级付费权限。已在白名单服务器实测，普通地理编码成功，官方示例和平江路 A 的全景接口均返回 240。当前无法检验各点的实际覆盖，不将开通服务列为前置任务。
- 以平江路 A 为例，向 `https://api.map.baidu.com/panorama/v2` 传 `location=120.630558,31.311801`、`coordtype=wgs84ll`、`heading=345`、`pitch=0.5`、`fov=68`、`width=896`、`height=504` 和已授权 AK。为避免误差先小样核对方向。接口按经度、纬度排列，默认坐标系为 BD09。文档的最大宽、高为 1024、512，俯仰范围 0–90°，姑苏 C 的 −2.5° 需另找机位或标明近似。业务错误码 402 可能表示该点无全景，不要当成图片保存。
- 如果目的是对照，直接在内部评审页嵌入[官方 JS 全景控件](https://lbsyun.baidu.com/docs/jsapi/jsapi4/guide/maplayer/pano)，一侧为 UE 图，另一侧用全景服务按机位切换位置与朝向。按 JS 接口的坐标要求转换，核实是否吸附到邻路、另一条河岸或高架上下层。控件模式用相应的前端凭据，服务端 AK 不下发。
- **不建议用 Playwright 批量截取百度地图页面。** [百度开放平台条款 2.2 和 3.3](https://lbsyun.baidu.com/docs/pcsa/law/open/law)与[合规手册](https://lbsyun.baidu.com/docs/pcsa/compliance/openguide)对未经授权的自动抓取、截图、存储、复制及衍生用途有限制。普通展示权限和付费试用都不足以确认可离线存档、上传给第三方视觉模型或制作三维衍生物。用浏览器截图也容易截进控件、未加载的画面，缺少真实拍摄点与朝向记录。对自有或明确许可的查看器，可以自动控制浏览器取景，能导出原始图片和参数时优先使用导出接口。

**给供应商的确认清单**　提供九个点位、用途和预估量。首轮每个点查前向、左侧、右侧各一次，共 27 个视角。请回复有无覆盖、实拍点和日期能否返回、调用价格与额度，是否允许本地缓存与保存期限、第三方模型推理、提取非个人视觉特征、按特征制作并展示或交付 UE 场景。若还需要直接使用照片制作纹理或训练模型，应再单独询问。

### 其他平台

| 来源 | 检查结果 |
|---|---|
| [KartaView](https://kartaview.org/doc/faq) 与 [Panoramax](https://docs.panoramax.fr/federated-catalog/) | 三个代表点分别查 KartaView 半径 500 米与 Panoramax 约 1 千米见方，均未返回照片。另查纽约和巴黎的对照请求有结果。仅代表这些范围与本次查询。 |
| [Mapillary](https://www.mapillary.com/developer/api-documentation/) | [平台免费](https://help.mapillary.com/hc/en-us/articles/8348198426396-Mapillary-FAQ)，API 需开发者令牌，尚未验证三处覆盖。照片按[平台说明](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data)提供 CC BY-SA，调用、保存和用途还要看服务条款及文件来源。 |
| [腾讯位置服务](https://lbs.qq.com/service/staticV2/staticGuide/staticOverview) | 当前公开静态图产品提供二维地图，未核实有可新申请、允许批量保存并用于建模的街景服务。 |
| [定制拍摄服务示例](https://www.datatang.com/street-view) | 可按项目问价，未确认其手中已有这三处影像。若只缺少几百米路段，按路线委托拍摄也可行。 |

实测点与复查链接使用公开的坐标查询，不含任何凭据。平江路选思婆桥附近，园区选道路 B 机位，亦庄选站点附近。

- 亦庄 [KartaView](https://api.kartaview.org/2.0/photo/?lat=39.79203&lng=116.50746&radius=500) · [Panoramax](https://api.panoramax.xyz/api/search?bbox=116.501614,39.787538,116.513306,39.796522&limit=5)
- 姑苏 [KartaView](https://api.kartaview.org/2.0/photo/?lat=31.31211&lng=120.63046&radius=500) · [Panoramax](https://api.panoramax.xyz/api/search?bbox=120.625203,31.307618,120.635717,31.316602&limit=5)
- 园区 [KartaView](https://api.kartaview.org/2.0/photo/?lat=31.31708&lng=120.67619&radius=500) · [Panoramax](https://api.panoramax.xyz/api/search?bbox=120.670932,31.312588,120.681448,31.321572&limit=5)

## 3　怎么交给建模 Agent

1. 优先跑平江路 A 和 C。用候选照片核对桥型与巷口、首层进深、树荫、铺石和河岸水线。先区分“构图对照”“局部材质参考”和“无关”。把文件页、拍摄年份、作者、许可、可见特征与采用原因记录到机位清单。
2. 连续视线不够时，按缺口补一段有授权的步行或车行原视频。平江路沿东岸走到思婆桥，再回看建新巷口。亦庄和园区要保留进站道路、路缘与地标关系。按时间或距离抽帧，自动去掉运动模糊、重复和明显遮挡，记录时间码。给第三方分析前按授权范围处理可辨人脸、车牌。无需逐帧截图。
3. 让 Agent 用同一机位的实景、旧图、新图并排核对。先确认空间关系，再看材质与视觉密度。找不到相同角度时明确标成近似参考。原图来源、取景和授权均保留，避免把自动命中数当成有效参考图数。
