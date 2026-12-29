# Agent 6 · 海淀定向补拍 · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#H06-GJ-F) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `E:\AutoSim2-input\BJ03\polish\02-agent6\`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 先复用，再按缺口补拍

读 [BJ11 采集手册](../../BJ11-capture.md) 的选点与质检，旧领取命令不执行。查 `refs/BJ/baidu_streetview/manifest.json`、`E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv`、`polish\01\` 与 `polish\01-agent6\` 的清单、证据和原图。按需读上轮 2、3、4、7 号的 requests.md 与本轮对应新需求。不要把已交付的 Q01、Q06 误作待拍。口径用现有能查到的月份，太阳宫优先 2022-12，其他地点优先 2023-01。

在工程根运行 `python -B -X utf8 tools/beijing_polish_round02.py start 6`。仅在没有清单时从[模板](agent6.csv)初始化。已存在先确认归属和进度。每组最多新增两个独立站位，F 沿路斜看，R 换站后回看。八行是问题清单，无须凑满八张。只开自己的新标签页，不能占用其他窗口，不等建模。每组完成就更新自己的清单及 evidence.md。

### P0 · Q26-QH · shangdi-hub

清河站西广场公交亭与临街护栏。先查 H06-GJ-F/R、H06-QH-F/R、H06-ZY、H06-SN。

上地东路同层、同一侧沿路前后换站回看。画面同时带站亭端板、最近灯杆、白栏和站房端柱。优先核对同一站亭端柱和有固定底座的灯杆或竖碑。辨别是否两个不同站亭，灯杆、护栏开口到底和哪跨重合。

### P0 · Q26-MT · shangdi-hub

G7 桥孔后的站厅入口。先读 2 号 requests.md。

从西广场外公共路靠中轴线位置斜穿桥孔，再换一个可看门厅暗部的角度。保持桥墩入画，不能进封闭区。优先核对中央桥孔一侧桥墩与广场白色竖碑。判别雨篷宽度和相邻开间、门扇及玻璃退进。只能看到桥时注明遮挡。

### P1 · Q26-HH · shangdi-ten

辉煌国际十街停车前场。查 Q06-HH-F/R、H03-SJ-F/R、SD_02_facade、SD_detail_03。

在十街公开道路沿商业裙房两端斜看。优先能同时见双塔天际线、停车场出入口及连续店面的位置。优先核对临街石材转角柱与前场围栏端柱或固定坡口。核实前场是否 U 形、商业裙房后退范围和两塔之间天空何时露出，供 1 号接续。

### P1 · Q26-GL · shangdi-five

五街昊海与高立二千的视差，倾向复用。查 Q06-GL-F/R、N02-GL-F/R、SD_03_facade 与门岗近照。

仅在灰楼与黄楼遮挡仍无法判断时，沿五街公共道路补一侧斜看和越门回看。禁止为拍内院寻找非公开位置。优先核对昊海南立面深框下角与高立二千西南角窗。记录弧形裙房、门墙、门岗、悬臂牌先后，不同入口分别命名。

## 采集与交付

- 只使用百度地图正常公开全景功能。在允许保存的情况下保留原生 PNG、水印、来源与审图号，避开可辨人脸、车牌、账号。不得抓瓦片、批量调接口、绕过验证、拼图、上传或把实景写入工程。遇登录或权限问题先完成离线复用和其余可做项目，具体写明受阻步骤。
- 从小地图位移、全景编号和两处共同固定物的视差判断独立站位。不要用导航箭头、车、树枝当固定物。两站需同月、不同站，同组 anchor1、anchor2 填实际共同可见物且同序。遮挡时试同层相邻公共路点。换年、变焦、同点转头不能充作另一个站位。
- 保留表头、行序和前四列。新增合格图用 ok，file 为 <shot>.png。候选用 candidate，file 为 candidates/<shot>.png。reuse 的 source 填一个旧代号，file 空。仅可看用 view_only，没有覆盖用 missing，受阻用 blocked。后三种不填 file。非 ok 填 note，注明仍不能确认的关系。逐项填来源、定位步骤、用途、月份、group、position、panoid、方向及观察。详细站位及私人链接限私有目录。
- 每组执行第一条，结束执行第二条并将 JSON 输出保存至私有目录 checks.json。核查同批、旧库、方向与真实遮挡。需人工复核日期、视差、授权、隐私与结论边界。终稿不能留 todo。交付 manifest.csv、evidence.md、原图、checks.json、report.md 及 ready.md 或 blocked.md。报告逐组列接收人、可直接纠正的几何、仍不能判断的关系和耗时。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py capture 6
python -B -X utf8 tools/beijing_polish_round02.py capture 6 --final
```
