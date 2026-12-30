# Agent 1 · 六段协调、实创与辉煌

[启动页](start.html) · [任务总表](README.md) · [第四轮问题图](review.md) · [第四轮合并报告](../../04/agent1/report.md)

你是 Agent 1，负责六段协调、实创与辉煌。在 E:/AutoSim2 先读 outputs/beijing_polish/05/dispatch/agent1.md、同目录 README.md 和 outputs/beijing_polish/04/agent1/report.md。先封存六段正反向盲测，再核四街实创北翼和辉煌双塔。全程独占公共道路、交通、植被、组装、Blender、UE 与验收。 仅在第四轮原六段、原边界和已有对象内精修或取证。目标是让熟悉这里的人看无提示街景，三秒内认出具体地段。仅写 outputs/beijing_polish/05/agent1/ 和工单指定的 05 CPU、出图、UE 目录。 先查进度，连续执行全部八组，逐组落盘。缺证先做独立项，收尾再查一次，不等其他窗口。不得改旧交付、做 Git 写操作或启动其他 Agent。

## 先打开这些角度

- **实创大厦**　[四街北翼](../../04/agent1/index.html#H01/View_N01_SJ_R) · [门廊前场](../../04/agent1/index.html#H01/Check_Q36_SC_R) · [单段与联合](../../04/agent1/index.html#H01/Joint_View_Q01_H01_R) · [灯杆与退界](../../04/agent1/index.html#H01/View_Q01_H01_F) · [经过](../../04/agent1/index.html#H01/Run04_F3) · [回望](../../04/agent1/index.html#H01/Run04_R4)
- **辉煌国际**　[塔缝与裙楼](../../04/agent1/index.html#H03/View_H03_SJ_R) · [东端车口](../../04/agent1/index.html#H03/Check_Q36_HE_R) · [前场开口](../../04/agent1/index.html#H03/Forecourt) · [塔脚回望](../../04/agent1/index.html#H03/Check_Q36_HT_R) · [经过](../../04/agent1/index.html#H03/Run04_F4) · [回望](../../04/agent1/index.html#H03/Run04_R2)
- **清河站西广场**　[南侧引桥](../../04/agent1/index.html#H06/Test04_Q36_CY_R) · [站房正面](../../04/agent1/index.html#H06/Test03_Q26_MT_R) · [广场出入口](../../04/agent1/index.html#H06/Test04_Q36_QZ_R) · [园区一侧](../../04/agent1/index.html#H06/Eval_WS_F) · [经过](../../04/agent1/index.html#H06/Run04_F3) · [回望](../../04/agent1/index.html#H06/Run04_R4)
- **太阳宫凯德**　[转角大屏](../../04/agent1/index.html#C09/Review_C09_KD_R) · [C 口与停车带](../../04/agent1/index.html#C09/Check_Q35_CE_R) · [低翼与后塔](../../04/agent1/index.html#C09/Check_Q35_EL_R) · [北侧门](../../04/agent1/index.html#C09/Test04_Q35_NW_F) · [经过](../../04/agent1/index.html#C09/Run04_F4) · [回望](../../04/agent1/index.html#C09/Run04_R1)
- **和义南站**　[桥底与桥梯](../../04/agent1/index.html#F01/Test03_Q25_BR_R) · [蓝框与引坡](../../04/agent1/index.html#F01/Test04_Q35_ST_R) · [沿街红楼](../../04/agent1/index.html#F01/Review_F01_BR_F) · [道口来向](../../04/agent1/index.html#F01/Test04_Q35_TL_F) · [经过](../../04/agent1/index.html#F01/Run04_F4) · [回望](../../04/agent1/index.html#F01/Run04_R3)
- **上地五街与六街**　[六街蓝楼](../../04/agent1/index.html#H02/Test04_Q36_LT_F) · [反向掉头岛](../../04/agent1/index.html#H02/Test04_Q36_LT_R) · [五街红墙](../../04/agent1/index.html#H02/Test03_Q36_RC_F) · [四街看创业路方向](../../04/agent1/index.html#H02/Test03_H02_CX_R) · [经过](../../04/agent1/index.html#H02/Run04_F4) · [回望](../../04/agent1/index.html#H02/Run04_R3)

## 独占目录与边界

只写 outputs/beijing_polish/05/agent1/、outputs/beijing_local/versions/polish05/agent1/、outputs/beijing_show/polish05/agent1/ 和 /Game/CityGen/BJ13Polish05/Agent1。你独占道路、交通、绿化、联合、引擎和验收。不要直接运行 04 旧写入口。读 [04 复现脚本](../../04/agent1/replay.ps1)、同目录 tools/r4.py、layers.py、public04.py、seam.py、render.py、engine.py、ue.py、verify.py 与页面模板，先审查目录保护、导入层级、缓存键、资源名和手工替换。新写脚本放 05/agent1，显式限定写根，保留旧版路径保护。

[基准清单](seeds.json) 内四个建筑模块取 04/agent1/accepted，H01、H03 按 04 的有效源码继承，公共层也须沿用。完整 before 是 04/agent1 对应 CPU after，不能用 02、03、04 的 before 或单模块试稿。保留 ENU、边界、原始 core/context 和相机哈希。文件层覆写顺序为 05 已验覆盖、04 已验层、其原继承层。05/dispatch/qa 是工具自检，不能当作任何一个正式交接。

## 八组连续任务

### 1

封存基线。核 04/agent1/verified.json 和本次 seeds.json，在 05 独立工具中复制或只读挂接第四轮 after、union、source、accepted 和补位。两栋也必须取 04 现版。新旧 CPU 按批次核数量、顶点、材质映射与登记机位，先做零改动回放。将 04 已曝光的留验排除在新留验外。每段正反各一张全新独立眼位，另备替换位，封存后再动模型。

### 2

四街与实创。对照单段及 Joint_View_N01_SJ_R、Joint_View_Q01_H01_R、Joint_Check_Q36_SI_F/R，列出同机位缺失和重复对象。检查 joint.py 已建点窗面法向、深度、材质和被哪一个面挡住，核竖筒露边与端墙先后。等 6 号 BN 时先用旧证据做遮挡试验。核对矮石牌、门廊和灯笼前场，和 7 号划清四街归属。联合保留四个核心与唯一实创，仅从已存在对象补缺，剔除替身，不能整层叠加远景。

### 3

辉煌塔缝。沿用 View_H03_SJ_R 自上 14.5% 的原取样线并补邻行及反向、Ref_SD_02_axis、HT 双站。分别测中心、宽度、檐线及遮挡，排除枝条、仰角与误认楼面。约 4% 对 12% 是线索。先测相机误差，再单变量试西塔前缘或翼墙纵深，保持入口与裙楼投影。仅一个视点好转则不采纳。

### 4

十街沿街。用 HE、HH、Forecourt、EastEnd 和新 EE 分辨东翼端墙、白折框、岗亭、首个真店。核绿色连续面究竟是绿布、矮栏、基座还是遮挡，按实景恢复透空、车口、停放和树坑关系。首层检查凹门、橱窗暗部和柱脚。保持九街两转向头、白车停止线和实创银车净距，保留两栋原 14 位。

### 5

上地公共层。先做当前 04 版六街绿岛圆弧与树冠遮挡、五街院墙前的乔木和停车、清河站亭前后绿带和灯杆。2 号只做站房与桥等既有构件，7 号只做所属建筑与院界。先读取 04 的 public04.py 文字替换与 layers.py 联合裁切逻辑，05 改成带哈希和替换次数校验的独立配方。复核站亭、信号杆和最近铺装距离，防止候选合入后重复。原 gate 失败线保留。

### 6

凯德与和义公共层。查 C 口停车列与台地、箱体开口、两组五级踏步、主辅路与 509 真实遮挡；凯德北端仅接旧邻段。和义保留白栏开口、分隔带和桥下无横道，按 5 号 RE/BT/WX 核红楼树列、桥下阴影和道口。保留原擦碰试验，复核票亭、电车平移包络及接触网净空，禁止当作动态认证。所有树车只为有证据的错误调整。

### 7

逐项接件。每两组检查 05 的已交记录，收尾再查。四份模型按基准、全量投影、源码、哈希、边界、反向劣化、实景证据核对，单独装入候选层。分别输出 04 原版、仅建筑、叠公共层、去车、有车。按项接受或回退。未交的沿用 04，列出未纳入项及可补跑的验收命令。未齐也完成两楼与联检，不把占位件写成验收通过。

### 8

复拍与盲测。先固定光照曝光与第 0 秒交通拍小图，确认后同镜复拍 04 与 05。保留 04 的 31 个正式位与 41 登记位，六段各选至少一个本轮弱位纳入正式复查，可复用重叠位。Cycles 和 UE 各出两版，核材质槽、VSM 和异常。复跑全部机位地面及车距、交通截面、橱窗、48 个连看站位、12 条带车及去车试线、上地 7 接头 4 路线和太阳宫北接，列原失败线及新问题。交三栏网页、双引擎切换、盲测、报告和只读复验入口。

## 交付

输出 progress.md、report.md、每组采用或拒绝表、哈希、复现命令和网页链接。盲测按同一地点、同一方向、同一引擎分层比较，用不同人群分配 04 与 05，随机出图且每人每段只见一张。人测未做写待测。记录仅靠文字辨认、只认片区、误认和中断。后到任务只给补验入口，禁止自动开启其它 Agent。

全部任务以原范围内的真实结构和遮挡为准。每项记录证据、判断、文件与下一项，缺证保留原件。不要等待回信或中途反复询问。不能靠贴照片、放大地名、删车删树、裁图、移正式相机或复制邻区来提高辨识度。

