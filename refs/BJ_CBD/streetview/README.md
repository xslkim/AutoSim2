# 北京二环 → 六环（G4501）`2,862 km²` 全市域第一视角街景参考数据集（共 59 站全景街景 + 96 张四五环专项街景 + 26 张现代开源授权实景）

本目录归档了覆盖北京 **二环、三环、四环、五环、五六环新城科创走廊及六环路（G4501 高速主路与四大门户枢纽）** 共 **59 张** 高清第一视角地面街景参考截图（全部通过完整性与 SHA-256 唯一性校验，详见同目录 [`manifest.json`](manifest.json) 与 [`manifest.csv`](manifest.csv)），协同仓库内 [`refs/BJ/baidu_streetview/`](../../BJ/baidu_streetview/README.md)（96 张四至五环 22 片区街景与特写）、[`refs/BJ_6TH_RING/`](../../BJ_6TH_RING/README.md)（11 张 2016–2026 六环现代开源授权彩色实景）与 [`refs/BJ/`](../../BJ/README.md)（15 张东南五环亦庄荣京东街站 A1 开源授权实拍），构成总计 **181 张** 全北京 `53 km × 54 km`（`2,862 km²`，横跨 13 个行政区/经开区）现代地面人眼尺度视觉参考基准库。

> **合规说明**：本目录街景截图仅作城市空间布局、道路断面、护栏街具与建筑形态的目视建模参考，生成器绝不从街景截图中裁剪或提取贴图纹理，亦不用于模型训练。

## 环线覆盖统计

| 环线分区 | 街景站点数 | 开源实景数 | 覆盖行政区与重点片区 |
| :--- | :---: | :---: | :--- |
| **二环皇城·金融街** | 6 | — | 东城区、西城区、朝阳区（天安门、国家大剧院、前门正阳门、金融街、朝阳门银河SOHO、建国门） |
| **三环国贸CBD商圈** | 23 | — | 朝阳区、海淀区（国贸桥、中国尊、央视、银泰、建外SOHO、世贸天阶、WFC、通惠河、三里屯、芳草地、SKP/华贸、双井、中央电视塔） |
| **四环奥园·望京·中关村** | 3 | — | 朝阳区、海淀区（奥林匹克公园鸟巢、望京SOHO、中关村大街天桥科创群） |
| **五环重点产业与山水片区** | 7 | 15 (`refs/BJ/`) | 石景山区、海淀区、朝阳区、丰台区、亦庄经开区（首钢三号高炉/大跳台/冷却塔、颐和园佛香阁、798包豪斯、丰台科技园总部基地、亦庄荣京东街R46全要素同框） |
| **五六环新城科创与历史走廊** | 7 | 1 (`refs/BJ_6TH_RING/`) | 海淀区、丰台区、大兴区、亦庄经开区、顺义区、昌平区（西二旗后厂村软件园、卢沟桥宛平城、大兴黄村新城、亦庄同济南路、顺义新国展15号线、天通苑立汤路5号线、香山西郊线） |
| **六环 G4501 主路与门户新城** | 13 | 10 (`refs/BJ_6TH_RING/`) | 通州区、顺义区、昌平区、门头沟区、房山区、大兴区（东/南/西/北六环 G4501 高速标准断面与穿山互通、副中心三大文化建筑、运河商务区、环球影城、首都机场T3全流程、昌平未来科学城、房山良乡大学城、门头沟永定楼） |
| **合计（本目录 + 现代开源库）** | **59 (+ 四五环库 96)** | **26** | **13 个行政区 / 经开区，`2,862 km²`（`53 km × 54 km`）全环线现代实景覆盖** |

## 一、二环路 · 皇城中轴与金融街/朝阳门/建国门（6 站）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV20` | [sv_20_chaoyangmen_galaxy_soho_domes.png](sv_20_chaoyangmen_galaxy_soho_domes.png) (`1024×640`) | 东城区 | 东二环朝阳门桥西南角 | `2023` / `230.0°` | 4座白色参数化铝板蛋形穹顶 · 三层流线空中连廊 · 首层内嵌商业亮窗 |
| `SV23` | [sv_23_jianguomen_citic_chocolate_changan_lamps.png](sv_23_jianguomen_citic_chocolate_changan_lamps.png) (`1024×640`) | 朝阳区 | 建国门外大街建国门桥东 | `2023` / `120.0°` | 深棕八角华夫格巧克力大厦 · 长安街九球金色玉兰华灯 · 双向十车道迎宾断面 |
| `SV25` | [sv_25_changan_tiananmen_forbidden_city.png](sv_25_changan_tiananmen_forbidden_city.png) (`1024×618`) | 东城区 | 东长安街×天安门前 | `2023` / `45.0°` | 朱红城台重檐黄琉璃歇山顶 · 汉白玉金水桥与蟠龙华表 · 长安街金色莲花护栏 · 九球玉兰华灯 |
| `SV26` | [sv_26_ncpa_titanium_dome_changan.png](sv_26_ncpa_titanium_dome_changan.png) (`1024×618`) | 西城区 | 西长安街人民大会堂西侧 | `2023` / `195.0°` | 212m半椭球钛金属壳体 · 双曲渐开玻璃帷幕 · 内透中国红歌剧院 · 花岗岩环绕水池 |
| `SV27` | [sv_27_qianmen_zhengyangmen_central_axis.png](sv_27_qianmen_zhengyangmen_central_axis.png) (`1024×618`) | 东城区 | 前门东大街×正阳门箭楼广场 | `2023` / `330.0°` | 收分青砖城台 · 四层52孔白框箭窗 · 灰筒瓦绿琉璃剪边歇山顶 · 中轴古典宫灯 |
| `SV58` | [sv_58_financial_street_fuxingmen.png](sv_58_financial_street_fuxingmen.png) (`1024×640`) | 西城区 | 西城区金融大街南段（近复兴门内大街） | `2021-04` / `11.1°` | 米白花岗岩通高巨柱廊金融总部 · 粉褐花岗岩阶梯退台大厦与镇宅石狮 · 暗红彩铺非机动车道与橙黄路缘 · 严整冬青绿篱墙与国槐 |

## 二、三环路 · 国贸 CBD 核心区、四大扩展区与三里屯/芳草地/SKP/双井/西三环（21 站）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV01` | [sv_01_guomao_bridge_underpass_ew.png](sv_01_guomao_bridge_underpass_ew.png) (`1024×906`) | 朝阳区 | 建国门外大街×东三环国贸桥下 | `2023` / `90.0°` | 多肋箱梁桥腹 · 倒角混凝土桥墩 · 地面导向箭头 · 桥下阴影照明 |
| `SV02` | [sv_02_3rd_ring_under_guomao_south.png](sv_02_3rd_ring_under_guomao_south.png) (`1024×906`) | 朝阳区 | 东三环中路辅路国贸桥南口 | `2023` / `180.0°` | 高架连续箱梁 · 东三环指路蓝牌 · 北京双色公交 · 综合执法岗亭 |
| `SV03` | [sv_03_guomao_bridge_intersection_pier.png](sv_03_guomao_bridge_intersection_pier.png) (`1024×906`) | 朝阳区 | 国贸桥中心十字路口 | `2023` / `115.0°` | 桥底纵横梁格 · 贴墩白色PVC落水管 · 京式白护栏 · 主辅路车流 |
| `SV04` | [sv_04_jianguo_ave_yintai_dabeiyao_bus.png](sv_04_jianguo_ave_yintai_dabeiyao_bus.png) (`1024×906`) | 朝阳区 | 建国门外大街南辅路银泰中心北侧 | `2023` / `245.0°` | 银泰石材裙房 · 银色百叶店面 · 长廊公交候车亭 · 深棕单车围栏 · 国槐行道树 |
| `SV05` | [sv_05_guomao_subway_e1_cwtc_plaza.png](sv_05_guomao_subway_e1_cwtc_plaza.png) (`1024×906`) | 朝阳区 | 东三环中路西辅路国贸商城前广场 | `2023` / `35.0°` | 深蓝地铁出入口立柱 · 菱形钢网玻璃亭 · 金色菱格灯柱 · 中国尊与央视天际线 |
| `SV06` | [sv_06_cwtc_tower_b_dropoff_canopy.png](sv_06_cwtc_tower_b_dropoff_canopy.png) (`1024×906`) | 朝阳区 | 国贸三期B座东侧内部落客环岛 | `2023` / `88.0°` | 工字钢深挑玻璃雨棚 · 花岗岩矮墙玻璃栏板 · 造型油松与修剪绿篱 |
| `SV07` | [sv_07_guanghua_rd_cctv_podium_guardrail.png](sv_07_guanghua_rd_cctv_podium_guardrail.png) (`1024×906`) | 朝阳区 | 光华路中段东三环东侧 | `2023` / `20.0°` | 央视斜交网格幕墙 · 橙黄路缘双排京式白护栏 · 北京金蓝出租车 · 白蜡行道树池 |
| `SV08` | [sv_08_jianwai_soho_commercial_street.png](sv_08_jianwai_soho_commercial_street.png) (`1024×906`) | 朝阳区 | 建外SOHO东区内部步行街 | `2023` / `195.0°` | 纯白方框柱廊 · 通高玻璃商业橱窗 · 拼色步道砖与线性排水沟 · 浓密国槐树冠 |
| `SV09` | [sv_09_the_place_skyscreen_plaza.png](sv_09_the_place_skyscreen_plaza.png) (`760×938`) | 朝阳区 | 光华路世贸天阶商业廊内广场 | `2023` / `270.0°` | 250m凌空LED天幕 · 双排钢构立柱 · 暖米黄古典拱窗裙房 · X撑玻璃连廊 |
| `SV10` | [sv_10_jintong_west_the_place_parkview.png](sv_10_jintong_west_the_place_parkview.png) (`1010×938`) | 朝阳区 | 金桐西路×光华路口 | `2023` / `0.0°` | 金色中央隔离护栏 · 暗红彩铺非机动车道 · 修剪冬青绿篱带 · 古典石材商业裙房 |
| `SV11` | [sv_11_wanda_plaza_cbd_forecourt.png](sv_11_wanda_plaza_cbd_forecourt.png) (`760×938`) | 朝阳区 | 建国路北辅路CBD万达广场前 | `2023` / `15.0°` | 米黄石材竖向壁柱 · 红色万达发光大字 · 转角巨幅彩色广告灯箱 · 球形修剪灌木坛 |
| `SV12` | [sv_12_jianguo_rd_east_wanda_corridor.png](sv_12_jianguo_rd_east_wanda_corridor.png) (`760×938`) | 朝阳区 | 建国路辅路郎家园至大望桥西 | `2023` / `90.0°` | 发光广告公交站亭 · 铁艺绿篱主辅隔离带 · 跨街人行天桥 · 合抱国槐林荫道 |
| `SV13` | [sv_13_hujialou_jingguang_center_subway.png](sv_13_hujialou_jingguang_center_subway.png) (`1010×938`) | 朝阳区 | 东三环北路呼家楼桥西北角 | `2023` / `210.0°` | 扇形弧面蓝玻京广中心 · 呼家楼跨线桥匝道 · 地铁6号线出入口玻璃亭 · 居民楼空调外机 |
| `SV14` | [sv_14_wfc_crystal_lobby_canopy.png](sv_14_wfc_crystal_lobby_canopy.png) (`1010×938`) | 朝阳区 | 东三环中路辅路渣打大厦/WFC前 | `2023` / `280.0°` | 超白斜切水晶幕墙 · 白色斜交钢构三角门厅 · 竖向发光海报灯箱阵列 · 涂白悬铃木 |
| `SV15` | [sv_15_tonghui_river_qingfeng_park_willows.png](sv_15_tonghui_river_qingfeng_park_willows.png) (`760×938`) | 朝阳区 | 通惠河南岸庆丰公园滨水步道 | `2023` / `25.0°` | 汉白玉雕花驳岸石栏 · 拱形景观人行桥 · 临水垂柳冠层 · 远景国贸天际线倒影 |
| `SV16` | [sv_16_tonghui_north_expressway.png](sv_16_tonghui_north_expressway.png) (`760×938`) | 朝阳区 | 通惠河北路快速路主路 | `2023` / `95.0°` | 混凝土防撞墩绿植中分带 · 红白辅路隔离栏 · 大型蓝底指路龙门架 · 双挑弯臂路灯 |
| `SV17` | [sv_17_sanlitun_taikooli_south_village.png](sv_17_sanlitun_taikooli_south_village.png) (`1024×640`) | 朝阳区 | 三里屯路×工体北路太古里南区南口 | `2023` / `350.0°` | 黑白菱格悬挑旗舰店 · 橙灰拼盒开放式街区 · 裸眼3D转角巨幕 · 商业步行广场铺装 |
| `SV18` | [sv_18_sanlitun_soho_gongti_north_rd.png](sv_18_sanlitun_soho_gongti_north_rd.png) (`1024×640`) | 朝阳区 | 工人体育场北路三里屯SOHO北广场 | `2023` / `195.0°` | 5栋流线横向白带曲线塔楼 · 下沉商业广场裙房 · 黑色导视精神堡垒 |
| `SV19` | [sv_19_parkview_green_dongdaqiao_pyramid.png](sv_19_parkview_green_dongdaqiao_pyramid.png) (`1024×640`) | 朝阳区 | 东大桥路侨福芳草地西侧 | `2023` / `80.0°` | 88m斜交钢网ETFE玻璃金字塔罩 · 罩内四子塔与空中吊桥 · 东大桥路林荫辅路 |
| `SV21` | [sv_21_dawanglu_beijing_skp_bronze_facade.png](sv_21_dawanglu_beijing_skp_bronze_facade.png) (`1024×640`) | 朝阳区 | 建国路×西大望路大望桥东南 | `2023` / `145.0°` | 玫瑰古铜穿孔铝板与竖肋 · 重奢折角玻璃橱窗 · 红色SKP屋顶发光字 · 古铜中分护栏 |
| `SV22` | [sv_22_huamao_center_stepped_towers.png](sv_22_huamao_center_stepped_towers.png) (`1024×640`) | 朝阳区 | 建国路大望桥东北角华贸中心 | `2023` / `55.0°` | 三栋退台斜切皇冠超高层 · 石材与玻璃酒店裙房 · 跨街二层玻璃连廊 |
| `SV24` | [sv_24_shuangjing_bridge_fuli_plaza.png](sv_24_shuangjing_bridge_fuli_plaza.png) (`1024×640`) | 朝阳区 | 东三环南路双井桥南口 | `2023` / `355.0°` | 双井跨线高架桥 · 富力广场弧角商业综合体 · 乐成中心SPACE3 · 北望中国尊轴线 |
| `SV28` | [sv_28_west_3rd_ring_cctv_tower.png](sv_28_west_3rd_ring_cctv_tower.png) (`1024×618`) | 海淀区 | 西三环中路玉渊潭西侧 | `2023` / `285.0°` | 405m双曲混凝土塔身 · 蓝银金色宫灯观景楼 · 红白钢构发射桅杆 · 西三环快速路断面 |

## 三、四环路 · 奥林匹克公园鸟巢、望京 SOHO 与中关村大街科创走廊（3 站）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV29` | [sv_29_olympic_park_birds_nest_water_cube.png](sv_29_olympic_park_birds_nest_water_cube.png) (`1024×618`) | 朝阳区 | 北辰东路国家体育场东广场 | `2023` / `265.0°` | 马鞍形三维编织箱型钢桁架 · 内透中国红混凝土看台碗 · 花岗岩庆典广场与绿茵带 |
| `SV30` | [sv_30_wangjing_soho_pebble_towers.png](sv_30_wangjing_soho_pebble_towers.png) (`1024×618`) | 朝阳区 | 阜通东大街×望京街路口 | `2023` / `315.0°` | 200m非对称流线白铝带山峰塔 · 曲线玻璃商业裙房 · 黄黑警示阻车桩与街角斑马线 |
| `SV57` | [sv_57_zhongguancun_ave_sci_tech_hub.png](sv_57_zhongguancun_ave_sci_tech_hub.png) (`1024×640`) | 海淀区 | 中关村大街西辅路海淀黄庄至中关村桥段 | `2020-03` / `344.9°` | 大跨度银灰现代钢箱梁人行天桥 · 主辅路墨绿种植槽冬青绿篱带 · 折面与弧面青蓝玻璃科创综合体 · 三脚木桩支撑悬铃木行道树 |

## 四、五环路 · 石景山首钢园、颐和园、798 艺术区、丰台总部基地与亦庄荣京东街 R46 集成区（7 站 + `refs/BJ/` 15 张实拍）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV31` | [sv_31_shougang_blast_furnace_no3.png](sv_31_shougang_blast_furnace_no3.png) (`1024×618`) | 石景山区 | 首钢园秀池北路三号高炉西侧 | `2023` / `95.0°` | 102m深褐锈铁三号高炉 · 三座并列热风炉与煤气环管 · 天蓝斜拉上料钢桁架 · 秀池折面混凝土岸墙 |
| `SV32` | [sv_32_shougang_big_air_cooling_towers.png](sv_32_shougang_big_air_cooling_towers.png) (`1024×618`) | 石景山区 | 首钢园群明湖西街大跳台终点区 | `2023` / `325.0°` | Y形分叉混凝土支撑巨柱 · 外露空间钢桁架底腹 · 绿橙渐变飞天飘带护板 · 蓝红终点看台 |
| `SV32B` | [sv_32b_shougang_cooling_towers_closeup.png](sv_32b_shougang_cooling_towers_closeup.png) (`1024×618`) | 石景山区 | 首钢园制氧创新中心/冷却塔群旁 | `2023` / `240.0°` | 70m双曲抛物面混凝土冷却塔 · 底部斜交人字通风柱 · 工业架空管廊 · 深蓝玻璃酒店改造立面 |
| `SV33` | [sv_33_summer_palace_kunming_foxiangge.png](sv_33_summer_palace_kunming_foxiangge.png) (`1024×618`) | 海淀区 | 颐和园昆明湖东堤知春亭南侧 | `2023` / `310.0°` | 八角三层四重檐金黄琉璃佛香阁 · 花岗岩高台排云殿群 · 刷白垂柳湖岸花岗岩步道 · 远景西山层峦 |
| `SV34` | [sv_34_798_art_zone_bauhaus.png](sv_34_798_art_zone_bauhaus.png) (`1024×618`) | 朝阳区 | 酒仙桥路798艺术区798西街 | `2023` / `85.0°` | 五跨包豪斯抛物线锯齿弧顶 · 北向采光斜天窗与圆通风窗 · 清水红砖山墙与黑框钢窗 · 红伞外摆与当代雕塑 |
| `SV54` | [sv_54_fengtai_science_park_hq_base.png](sv_54_fengtai_science_park_hq_base.png) (`902×903`) | 丰台区 | 丰台科技园中环西路×丰茂南路十字路口 | `2017-06` / `100.6°` | 成片灰白石材配深色条窗独栋总部群 · 超高层玻璃双子塔 · 鲜绿立柱园区分区精神堡垒 · 开阔平整产业园十字街口 |
| `SV56` | [sv_56_yizhuang_r46_a1_to_footbridge_s01.png](sv_56_yizhuang_r46_a1_to_footbridge_s01.png) (`1024×640`) | 亦庄经开区 | 亦庄荣京东街（近宏达中路路口西南65m天桥电梯塔前） | `2020-03` / `109.6°` | 砖红竖格栅荣京东街站与斜玻璃梯 · 穿站混凝土轨道T墩 · 独立过街天桥垂直电梯塔与顺路长梯 · 黄色中央护栏断口与白拱栏 · 大族广场玻璃裙房与双子塔 |

## 五、五环至六环新城科创与山水走廊 · 西二旗后厂村、卢沟桥宛平城、大兴黄村、亦庄南区、顺义国展、天通苑、香山（7 站）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV41` | [sv_41_haidian_xierqi_software_park.png](sv_41_haidian_xierqi_software_park.png) (`1024×640`) | 海淀区 | 海淀后厂村路北侧软件园南街 | `2017-06` / `75.2°` | 深炭灰石材百度科技园方盒子群 · 白色横向遮阳百叶互联网总部 · 白色圆拱机非护栏 · 互联网园区单车电摩潮 |
| `SV42` | [sv_42_lugou_bridge_wanping.png](sv_42_lugou_bridge_wanping.png) (`1024×640`) | 丰台区 | 丰台卢沟桥畔宛平城城北街西门外 | `2017-07` / `141.0°` | 明代青灰城砖半圆瓮城墙 · 锯齿雉堞垛口与吐水石槽 · 朱红柱重檐歇山威严门城楼 · 黑铁栏杆黄花护城绿带 |
| `SV44` | [sv_44_daxing_huangcun_newtown.png](sv_44_daxing_huangcun_newtown.png) (`1024×640`) | 大兴区 | 大兴黄村兴华大街新辰天地购物中心路段 | `2021-04` / `332.8°` | 深褐竖格栅大型商业裙房 · 新城高层写字楼与住宅天际线 · 白色圆拱中央护栏 · 刷白高大毛白杨行道树 |
| `SV45` | [sv_45_yizhuang_south_6th_corridor.png](sv_45_yizhuang_south_6th_corridor.png) (`1024×640`) | 亦庄经开区 | 亦庄宏达南路/同济南路站×康定街路口 | `2023-01` / `57.9°` | 朱红竖向金属百叶高架地铁站体 · 双柱混凝土轨道高架桥 · 米黄石材科创厂房园区 · 刷白冬树与路口共享单车 |
| `SV49` | [sv_49_shunyi_new_exhibition_airport_line.png](sv_49_shunyi_new_exhibition_airport_line.png) (`1024×640`) | 顺义区 | 顺义京密路G101×天北路路口 | `2021-04` / `335.0°` | 宽幅京密路国门干道 · 并行T形独柱墩混凝土高架地铁15号线 · 长悬臂交通信号灯杆 · 临空区开阔天际线 |
| `SV51` | [sv_51_tiantongyuan_litang_rd_metro5.png](sv_51_tiantongyuan_litang_rd_metro5.png) (`1024×640`) | 昌平区 | 昌平立汤路S213天通苑地铁站东侧南向主路 | `2020-03` / `212.9°` | 浅灰铝板大玻璃幕墙地铁5号线高架站 · 高密度板式高层居住区天际线 · 中央BRT快速公交专用道与站亭 · 连续沿街底商招牌带 |
| `SV52` | [sv_52_xiangshan_fragrant_hills_west.png](sv_52_xiangshan_fragrant_hills_west.png) (`902×903`) | 海淀区 | 海淀香山路国家植物园站向西望香山主峰 | `2019-02` / `285.0°` | 西山/香山鬼见愁连绵主峰天际线 · 赭红钢木雨棚冰裂纹玻璃有轨电车站 · 中式青砖灰瓦压顶园林院墙 · 行道松柏与国槐混交林 |

## 六、六环路（G4501 全长 187.6 km 东南西北主路断面）与副中心三大文化建筑、环球影城、首都机场 T3、未来科学城、良乡大学城、门头沟永定楼（13 站 + `refs/BJ_6TH_RING/` 11 张现代开源实景）

| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SV35` | [sv_35_tongzhou_3icons.png](sv_35_tongzhou_3icons.png) (`1024×640`) | 通州区 | 通州绿心森林公园北侧上码头路/汇林路 | `2024-01` / `168.8°` | 16m超高通透玻璃幕墙 · 白色银杏树状分叉伞柱阵列 · 流线金属飞檐暖光吊顶 · 叠书纹理铜棕侧翼 |
| `SV36` | [sv_36_tongzhou_canal_cbd.png](sv_36_tongzhou_canal_cbd.png) (`1024×640`) | 通州区 | 通州通胡大街东关大桥主桥面 | `2023-01` / `318.5°` | 北运河六车道跨河景观桥 · 阶梯白条纹中央花箱 · 石雕护栏与拉索塔柱 · 北关五河交汇超高层双子塔群 |
| `SV37` | [sv_37_tongzhou_universal.png](sv_37_tongzhou_universal.png) (`1024×640`) | 通州区 | 通州环球大道北京环球影城入口广场 | `2022-10` / `103.5°` | 陶红筒瓦西班牙复兴拱廊塔楼 · 金色UNIVERSAL STUDIOS立体字 · 修剪绿篱模纹花坛与棕榈景石 |
| `SV38` | [sv_38_capital_airport_t3_departures.png](sv_38_capital_airport_t3_departures.png) (`1024×640`) | 顺义区 | 首都国际机场T3航站楼四层出发高架10号门 | `2023-01` / `277.6°` | 金铜色流线大挑檐横向条板吊顶 · 中国红倾斜圆钢柱 · 银灰斜交幕墙门斗 · 红砖落客安全岛与防撞栏 |
| `SV39` | [sv_39_capital_airport_t3_approach.png](sv_39_capital_airport_t3_approach.png) (`1024×640`) | 顺义区 | 首都机场二高速进T3航站楼南引桥高架 | `2021-04` / `352.2°` | 三车道进场高架与银灰铝护栏 · 320m椭圆GTC交通中心白色拱肋玻璃穹顶 · T3双曲龙鳞金铜巨顶 · 98m机场西塔台 |
| `SV40` | [sv_40_changping_future_science_city.png](sv_40_changping_future_science_city.png) (`1024×640`) | 昌平区 | 昌平未来科学城南区岭上路×英才南一街 | `2023-05` / `186.2°` | 浅灰石材网格框青蓝幕墙总部楼 · 双黄线与京式白色U型机非护栏 · 蓝底新城指路龙门牌 · 疏朗退界绿化带 |
| `SV43` | [sv_43_mentougou_yongdinglou.png](sv_43_mentougou_yongdinglou.png) (`1024×640`) | 门头沟区 | 门头沟石担路辅路/永定河滨河路西岸 | `2019-01` / `60.5°` | 七层八角十字脊朱红灰瓦永定楼 · 永定河汉白玉望柱石栏 · 高耸灰褐色西山群峰天际线 |
| `SV46` | [sv_46_fangshan_liangxiang_univ.png](sv_46_fangshan_liangxiang_univ.png) (`1024×640`) | 房山区 | 房山良乡学园北街×长虹东路路口 | `2022-12` / `146.8°` | 上跨路口混凝土双柱地铁高架桥 · 砖红浅灰拼色高校与住宅塔楼 · 双向八车道新城平直交叉口 |
| `SV47` | [sv_47_tongzhou_grand_canal_museum_arts.png](sv_47_tongzhou_grand_canal_museum_arts.png) (`1024×640`) | 通州区 | 通州绿心路北京大运河博物馆西门广场 | `2025-01` / `136.0°` | 双曲上扬金属白帆屋盖与陶铜高窗 · 斜向钢构桅杆撑柱 · 超白蓝玻璃共享大厅 · 米白横纹石材展馆基座与景石草坡 |
| `SV48` | [sv_48_east_6th_ring_g4501_expressway.png](sv_48_east_6th_ring_g4501_expressway.png) (`1024×640`) | 通州区 | 东六环路G4501南向主路常屯桥（通燕高速S12出口12） | `2016-05` / `173.0°` | 双向四车道+应急车道高速断面 · W型波形钢护栏配墨绿防眩板 · 白色V形匝道分流导流斑马线 · 国家高速绿底指路门架与防护林 |
| `SV50` | [sv_50_north_6th_ring_changping_baige_shahe.png](sv_50_north_6th_ring_changping_baige_shahe.png) (`1024×640`) | 昌平区 | 北六环路G4501东向主路近百葛桥（京藏高速G6互通） | `2020-02` / `96.9°` | 高架六环混凝土防撞护墙 · 浅灰金属吸音折顶声屏障 · 中分波形护栏绿防眩板 · 绿底G6八达岭/北安河高速门架 |
| `SV53` | [sv_53_west_6th_ring_junzhuang_mountain_cut.png](sv_53_west_6th_ring_junzhuang_mountain_cut.png) (`1024×640`) | 门头沟区 | 门头沟军庄桥西六环G4501跨永定河高架群 | `2013-07` / `324.9°` | 陡峭翠绿太行西山山体切坡 · 大曲率高墩混凝土箱梁互通匝道群 · 永定河鹅卵石河床与跨河桥墩 · 混凝土防撞护墙配单横钢管栏 |
| `SV55` | [sv_55_south_6th_ring_shuangheng_daxing.png](sv_55_south_6th_ring_shuangheng_daxing.png) (`902×903`) | 大兴区 | 南六环路G4501东向主路大兴双源桥互通 | `2013-09` / `78.6°` | 南城开阔平原高速路堤断面 · 合流/分流白色虚实标线与高杆照明灯塔 · 中分波形梁绿防眩板 · 绿底G45固安方向指路牌与杨树林带 |

## 七、四环—五环 360° 全环线走廊 22 大片区专项图库联动（共 96 张带 WGS-84 / `Tile_(tx,ty)` 坐标与朝向元数据）

- 详见 [`../../BJ/baidu_streetview/README.md`](../../BJ/baidu_streetview/README.md) 与 [`../../BJ/baidu_streetview/manifest.json`](../../BJ/baidu_streetview/manifest.json)（覆盖北10区 + 东4区 + 南4区 + 西4区共 22 个城市风貌区、48 块独立 `1 km × 1 km` 国贸原点瓦片，含 83 张道路断面/立面广角与 13 张高倍变焦构件/PBR风化/古建斗拱特写，详见 [`../../../docs/beijing_4th_5th_ring_streetview_plan.md`](../../../docs/beijing_4th_5th_ring_streetview_plan.md)）。

