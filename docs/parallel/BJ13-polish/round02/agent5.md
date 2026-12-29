# Agent 5 · 朝阳、丰台定向补拍 · 第二轮

[本轮总表](README.md) · [从这张实景开始看](../../../../outputs/beijing_polish/01/agent1/review/index.html#Q01-F01-R) · [上轮整体验收记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋工作法](../building-method.md)

工程 `E:\AutoSim2`，当前 main。先只读执行 `git --no-optional-locks status -sb`。本单取代旧轮次的目录与命令。只写 `E:\AutoSim2-input\BJ03\polish\02-agent5\`，不得覆盖其他交付。1 号独占组装、道路联检、Blender、UE、验收。不要启动新角色、旧领取或签名工具，不写 Git、公共源码、工具或旧目录。无需等人。

## 先复用，再按缺口补拍

读 [BJ11 采集手册](../../BJ11-capture.md) 的选点与质检，旧领取命令不执行。查 `refs/BJ/baidu_streetview/manifest.json`、`E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv`、`polish\01\` 与 `polish\01-agent6\` 的清单、证据和原图。按需读上轮 2、3、4、7 号的 requests.md 与本轮对应新需求。不要把已交付的 Q01、Q06 误作待拍。口径用现有能查到的月份，太阳宫优先 2022-12，其他地点优先 2023-01。

在工程根运行 `python -B -X utf8 tools/beijing_polish_round02.py start 5`。仅在没有清单时从[模板](agent5.csv)初始化。已存在先确认归属和进度。每组最多新增两个独立站位，F 沿路斜看，R 换站后回看。八行是问题清单，无须凑满八张。只开自己的新标签页，不能占用其他窗口，不等建模。每组完成就更新自己的清单及 evidence.md。

### P0 · Q25-BR · nanyuan-brt

和义农场天桥北侧过桥前后。用 Q01-F01-R、F01-BR-R 和 S16_axis 校验行向、桥位和隔离类型。

桥北公共主路看向桥下，再从过桥同层回望。尽量同时看桥梁、中央梯道、信号与分隔设施。优先核对中梯实墙北端与天桥同一桥墩。分清哪条是公交专用道，横杆在桥前还是桥后，左侧是白栏还是绿带。

### P0 · Q25-KD · taiyanggong

凯德大屏下首层。查 TYG_02_facade、C09-KD-F/R 和 Q01-C09-F/R。

从太阳宫中路公开辅路斜看西北转角，越过入口回看。尽量带到柱脚和台阶，不用近距离变焦伪造站位。优先核对屏幕下外侧石柱与入口雨篷支撑。确认店面比柱列后退几道、哪一跨是真入口，记录被车辆遮住的范围。

### P1 · Q25-BK · nanyuan-brt

和义农场岛站西侧及北端售票亭。先读 4 号 requests.md，旧单中 Q01-F01 已到。

西侧南行公共车道朝东看站台背面，向前换一站回看同一门架。若西侧无图，记录可见的东侧北入口，不能冒充西面。优先核对北门架西柱与中梯白框小窗或售票亭外角。核实背墙开口、安全门分段、门架与白栏收口。

### P1 · Q25-YJ · taiyanggong

凯德街角沿太阳宫南街延伸的侧翼和塔间隙。先查 C09-NE、BY、HK 与 Q01-C09-R。

路口对侧公共道路向商场回看，再沿南街移至另一斜角。两张尽量都有完整天际线和裙房落地位置。优先核对蓝玻璃与低翼的高差角和地铁 C 口方亭固定角。分辨后塔与商场相对退距及侧翼入口，勿凭暗部猜车库。

## 采集与交付

- 只使用百度地图正常公开全景功能。在允许保存的情况下保留原生 PNG、水印、来源与审图号，避开可辨人脸、车牌、账号。不得抓瓦片、批量调接口、绕过验证、拼图、上传或把实景写入工程。遇登录或权限问题先完成离线复用和其余可做项目，具体写明受阻步骤。
- 从小地图位移、全景编号和两处共同固定物的视差判断独立站位。不要用导航箭头、车、树枝当固定物。两站需同月、不同站，同组 anchor1、anchor2 填实际共同可见物且同序。遮挡时试同层相邻公共路点。换年、变焦、同点转头不能充作另一个站位。
- 保留表头、行序和前四列。新增合格图用 ok，file 为 <shot>.png。候选用 candidate，file 为 candidates/<shot>.png。reuse 的 source 填一个旧代号，file 空。仅可看用 view_only，没有覆盖用 missing，受阻用 blocked。后三种不填 file。非 ok 填 note，注明仍不能确认的关系。逐项填来源、定位步骤、用途、月份、group、position、panoid、方向及观察。详细站位及私人链接限私有目录。
- 每组执行第一条，结束执行第二条并将 JSON 输出保存至私有目录 checks.json。核查同批、旧库、方向与真实遮挡。需人工复核日期、视差、授权、隐私与结论边界。终稿不能留 todo。交付 manifest.csv、evidence.md、原图、checks.json、report.md 及 ready.md 或 blocked.md。报告逐组列接收人、可直接纠正的几何、仍不能判断的关系和耗时。

```powershell
python -B -X utf8 tools/beijing_polish_round02.py capture 5
python -B -X utf8 tools/beijing_polish_round02.py capture 5 --final
```
