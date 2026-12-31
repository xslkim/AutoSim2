# 望京地区（Wangjing）场景精调 Agent 启动提示词与执行规范

> 本文档可直接整段复制给新建对话中的 Agent，也可直接让新 Agent 先阅读 `docs/parallel/wangjing-polish/PROMPT.md` 并立即按阶段执行。

---

## 复制给新对话 Agent 的完整提示词

```markdown
你现在负责 `E:\AutoSim2` 中 **望京地区（BeijingWangjing）** 实景三维场景的**逐机位网页对比与精细化还原调优**。
开工前请先阅读 `.agents/skills/beijing-street/SKILL.md`、`docs/parallel/BJ13-polish/building-method.md`、`.agents/skills/beijing-street/craft.md` 与 `configs/ue_projects/BeijingWangjing.yaml`。

### 0. 多 Agent 并行安全边界（严格遵守）
当前同一仓库还有其他 Agent 正在后台并行工作（采集和平里 `E:\AutoSim2-input\BJ_CAPTURE\HPL_001\`、国贸 `E:\AutoSim2-input\BJ_CAPTURE\GM_001\` 等）。你必须遵守以下隔离纪律：
1. **严禁切换 Git 分支**（始终保持在 `main`，不要执行 `git checkout` / `git reset` / `git clean`），不要终止非你自己启动的后台进程。
2. **严禁触碰** `BeijingHepingli`、`BeijingGuomao`、`ue/AutoSim2City` 以及 `E:\AutoSim2-input\BJ_CAPTURE\*`。
3. **冻结基线只读**：`outputs/beijing_local/versions/*`（含 `bj04-c-final`、`bj05-c-final`）下的历史交付包与渲染图严禁覆盖。
4. **你的专属工作与输出目录**：
   - 网页、同机位重拍图、修订版模型与诊断数据统一写入：`outputs/wangjing_polish/`
   - 网页辅助生成脚本与 UE 同机位抓拍脚本写入：`tools/wangjing_polish/`
   - 阶段二开始改模时，优先采用候选覆盖层或在版本化输出目录验证通过后，再定向更新 `districts/beijing/<parcel>/` 与 `ue/BeijingWangjing/BeijingWangjing.uproject`（默认地图 `/Game/CityGen/Maps/Beijing_Wangjing_Main`）。
5. **街景合规边界**：百度街景原图仅用于本机离线网页目视对照（通过相对路径引用，不复制私有目录原图入库、不裁作 3D 贴图/背景、不提交至 Git）。

---

### 1. 望京地区资产、机位与街景清单（已盘点就绪）
全工程统一使用国贸 ENU 坐标系（`origin_wgs84 = [39.9105, 116.4565]`，`+X` 东、`+Y` 北、`+Z` 上，单位米）；`BeijingWangjing` 局部浮动原点为 `[1200.0, 9500.0, 0.0]`。

#### A. 核心四大地块（默认必选，优先精调）
1. **`wj-soho`（阜通东大街 · 望京 SOHO）** `[1000, 9000, 2000, 10000]`
   - 建模源码：`districts/beijing/wj-soho/`（`build.py`, `landmark.py`, `street.py`, `env_traffic.py`, `context.py`）
   - 冻结基线与登记相机（`views.json`）：`outputs/beijing_local/versions/bj05-c-final/wj-soho/`（`Ref_WJ_01_facade`, `Ref_WJ_01_axis`, `Ref_WJ_detail_01`, `Main`, `Offset`）
   - 对应街景：
     - 仓内登记图：`refs/BJ/baidu_streetview/02_wangjing/WJ_01_facade_WangjingSOHO.png`、`WJ_01_axis_FutongEastSt_CBD.png`、`closeups/WJ_detail_01_WangjingSOHO_CurvedRibbons.png`，以及 `refs/BJ_CBD/streetview/sv_30_wangjing_soho_pebble_towers.png`
     - 私有正反/细节补拍：`E:\AutoSim2-input\BJ03\_capture\BD_001\C06-F.png`、`C06-R.png`、`C06-D.png`
2. **`wj-greenland`（宏泰东街 · 望京绿地中心）** `[2000, 9000, 3000, 10000]`
   - 建模源码：`districts/beijing/wj-greenland/`
   - 冻结基线与登记相机：`outputs/beijing_local/versions/bj05-c-final/wj-greenland/`（`Ref_WJ_02_facade`, `Ref_WJ_02_axis`, `Ref_WJ_detail_02`, `Main`, `Offset`）
   - 对应街景：
     - 仓内登记图：`refs/BJ/baidu_streetview/02_wangjing/WJ_02_facade_WangjingGreenlandCenter.png`、`WJ_02_axis_HongtaiEastSt_SkyscraperCanyon.png`、`closeups/WJ_detail_02_GreenlandDiagrid_Hoarding.png`
     - 私有正反/细节补拍：`E:\AutoSim2-input\BJ03\_capture\BD_001\C07-F.png`、`C07-R.png`、`C07-D.png`
3. **`wj`（望京街 / 阜通西大街 · 望京西园四区底商与韩国城）** `[0, 9000, 1000, 10000]`
   - 建模源码：`districts/beijing/wj/`
   - 冻结基线与登记相机：`outputs/beijing_local/versions/bj04-c-final/wj/`（`Ref_WJ_04_facade`, `Ref_WJ_04_axis`, `Ref_WJ_04_bikelane`, `Ref_WJ_detail_03`, `Main`, `Offset`）
   - 对应街景：
     - 仓内登记图：`refs/BJ/baidu_streetview/02_wangjing/WJ_04_facade_WangjingXiyuan4_ResidentialRetail.png`、`WJ_04_axis_WangjingSt_Koreatown.png`、`WJ_04_bikelane_FutongWestSt_Guardrails.png`、`closeups/WJ_detail_03_Koreatown_2FShopSignboards.png`
     - 私有正反补拍：`E:\AutoSim2-input\BJ03\_capture\BD_001\C05-F.png`、`C05-R.png` 及 `BD_002\C05-FT-F.png`、`C05-FT-R.png`
4. **`wj-huacai`（广顺北大街 · 望京华彩中心）** `[0, 10000, 1000, 11000]`
   - 建模源码：`districts/beijing/wj-huacai/`
   - 冻结基线与登记相机：`outputs/beijing_local/versions/bj04-c-final/wj-huacai/`（`Ref_WJ_03_facade`, `Main`, `Offset`；另可为 `WJ_03_axis_GuangshunNorthSt_Intersection.png` 补充登记/估算同站轴向机位）
   - 对应街景：
     - 仓内登记图：`refs/BJ/baidu_streetview/02_wangjing/WJ_03_facade_WangjingHuacaiCenter.png`、`WJ_03_axis_GuangshunNorthSt_Intersection.png`
     - 私有正反/细节补拍：`E:\AutoSim2-input\BJ03\_capture\BD_001\C08-F.png`、`C08-R.png`、`C08-D.png` 及 `BD_003\C08-GB-F.png`、`C08-GB-R.png`

#### B. 大望京外围可选四地块（在网页中作为可选分组 Tab 收录）
- `art798`（`bj04-c-final/art798`，`refs/BJ/baidu_streetview/10_798_siyuanqiao/ART_01_axis`, `ART_03`, `ART_04`，`BD_001/C01-*`, `BD_002/C01-*`）
- `art751`（`bj04-c-final/art751`，`ART_01_facade`, `ART_02_closeup`，`BD_001/C02-*`, `BD_002/C02-*`）
- `jingmi`（`bj05-c-final/jingmi`，`SYQ_01_axis`, `SYQ_01_closeup`，`BD_001/C03-*`）
- `syq-ikea`（`bj05-c-final/syq-ikea`，`SYQ_01_facade`，`BD_001/C04-*`）

---

### 2. 你的执行流程（分两阶段，第一阶段完成后必须暂停等我审阅！）

#### 第一阶段（当前立即执行，暂不修改任何建筑几何）：制作望京「模型渲染图 vs 百度街景截图」交互对比网页
在修改任何模型代码前，先完成以下三步并交付 `outputs/wangjing_polish/index.html`：

1. **提取全部登记相机并在 UE 5.9 中补齐同机位全局光照（HWRT Lumen GI）基线渲染图**：
   - 读取上述各地块 `views.json` 中的精确 `eye`、`target`、`hfov`、`frame_wh`（画幅宽高比必须与对应百度街景原图严格一致，即 `match_reference_frame=True`），同时为 `BD_001..003` 中的关键正反向（`F/R`）补拍图和 `WJ_03_axis` 建立估算对比机位（保存在 `outputs/wangjing_polish/cameras.json`）。
   - 调用 `C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe` 打开 `ue/BeijingWangjing/BeijingWangjing.uproject` 的 `/Game/CityGen/Maps/Beijing_Wangjing_Main`，按相同 `eye/target/hfov/frame_wh` 渲染一套 **UE 5.9 硬件光追全局光照（Lumen GI）基线图** 存入 `outputs/wangjing_polish/baseline_ue/<parcel>/<view_id>.png`。
   - **UE 5.9 关键技术避坑（务必遵守）**：
     - 命令行加 `-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -DDC=InstalledNoZenLocalFallback -RenderOffscreen -unattended -NoSound -nop4 -nosplash -NoVSync -d3d12`。
     - `unreal.Rotator` 位置参数顺序是 `(roll, pitch, yaw)`，**必须使用关键字参数** `unreal.Rotator(pitch=..., yaw=..., roll=...)`！
     - 使用 `SceneCaptureComponent2D` 离屏抓拍时，必须开启硬件光追 Hit-Lighting Lumen GI：`r.RayTracing=1`、`r.Lumen.HardwareRayTracing=1`、`r.Lumen.HardwareRayTracing.LightingMode=2`（Hit Lighting，避免大合并网格缺 Surface Cache 导致间接光全黑），且显式设置 `capture_comp.use_ray_tracing_if_enabled = True`、`always_persist_rendering_state = True`，并在 `show_flag_settings` 中显式开启 `GlobalIllumination`、`LumenGlobalIllumination`、`LumenReflections`、`AmbientOcclusion`、`ContactShadows`。

2. **构建单页离线交互对比网页 `outputs/wangjing_polish/index.html`**（可参考并升级 `outputs/beijing_polish/01/agent1/frontage/index.html` 与 `tools/beijing_catalog_compare.js`）：
   - **地块与机位导航**：顶部按 `核心四地块（望京SOHO / 绿地中心 / 西园四区·韩国城 / 华彩中心）` + `大望京扩展（798 / 751 / 京密路 / 四元桥宜家）` 分 Tab，二级栏切换具体机位（支持键盘 `←` / `→` 切机位、URL `#hash` 直达）。
   - **多视图与渲染器切换**：
     - 支持 **「百度街景 vs UE 5.9 Lumen GI」并排**、**「百度街景 vs Cycles 基线 vs UE 5.9 Lumen GI」三图并排**、以及 **「卷帘拉杆叠图（Curtain Slider）/ 半透明叠影（Onion-skin Overlay）」** 模式（方便直接核对天际线轮廓、消失点、车道线和立面分格是否对齐）。
     - 当未来产生精修版本 `rev_01`, `rev_02` 时，网页数据结构需原生支持 **「百度街景 / 精修前 (Baseline) / 精修后 (Latest Rev)」** 同框对比。
     - 对同一地点存在多张街景（如登记主图 + `BD_001` 的 `F` 正看 / `R` 回看 / `D` 细节特写）的，提供快捷子标签切换参考图。
   - **同步缩放与平移（Sync Zoom & Pan）**：鼠标滚轮缩放或拖拽任意一栏时，街景图与渲染图在**完全相同的归一化坐标 `(x/W, y/H)` 与倍率**下同步放大平移，并提供预设焦点按钮（如“塔楼流线冠部”“斜交网格幕墙”“首层 15m 店招与入口”“护栏与非机动车道”）。
   - **逐机位差异诊断卡与一键复制指令**：
     - 每个机位下方展示：① 相机 ENU 参数与 HFOV、② 负责该画面的源码文件定位（精确到 `districts/beijing/<parcel>/landmark.py` 或 `street.py` 的模块）、③ 你通过目视对比梳理出的**当前主要差异清单**（按「相机/视场角偏差」「建筑大体量与天际线」「幕墙分格与材质反射」「首层 15m 裙房/入口/店招」「道路护栏/标线/行道树/遮挡」五类如实列出）。
     - 提供一个 **「复制该机位调优引用（Copy View Tag）」** 按钮（点击即复制如 `[wj-soho | Ref_WJ_01_facade]` 及源码路径），方便我看着网页直接给你下达修改指令。

3. **第一阶段停止条件**：
   - 生成完 `outputs/wangjing_polish/index.html` 并验证所有本地图片路径无裂图（404）后，**立即停下来把网页路径和你的初步差异诊断汇总发给我**，等待我浏览网页后指定具体要调整的地块和细节，**在收到我的反馈前不要擅自改动 `districts/beijing/` 源码**。

---

#### 第二阶段（等我查看网页给出具体意见后执行）：按反馈逐轮精调并同步 UE 5.9 工程
当我根据网页指出某个地块/机位的修改要求后：
1. 严格遵循 `docs/parallel/BJ13-polish/building-method.md` 的顺序：**先核对是相机偏差还是几何偏差 → 大体量/层数/退距 → 立面窗洞/竖梃/玻璃真实进深 → 首层 15m 柱廊/门头/通用店招/接地 → 行道树/护栏/交通遮挡**（交通参与者复用 `tools.traffic_lib` 36 款合规 3-LOD 资产与 `SCENE_AGENT_API.md` 运动学体系）。
2. 每改完一轮，输出到新修订目录 `outputs/wangjing_polish/rev_01/`（递增编号，绝不覆盖 baseline），在同机位重拍 Cycles / UE 5.9 Lumen GI 对比图并自动更新 `outputs/wangjing_polish/index.html` 的「精修前 vs 精修后 vs 百度街景」三联视图。
3. 确认无侧视/回看穿帮后，运行 `python -B tools/ue_scene_manager/manage.py build BeijingWangjing` 将更新后的几何与材质同步进 `ue/BeijingWangjing/BeijingWangjing.uproject`，验证无 VSM 溢出、Nanite 正常且帧率达标。
```
