> **历史记录，停止按本页派工。** 新任务见[北京 A1 实时样板](v3/README.md)与[参考素材](v3/sources.md)。园区成品退出生产。

# CityGen 执行任务清单 · 北京亦庄与苏州两处街区

> **第一轮目标**　打开三张真实的 UE 灰模主图，能分别看清亦庄的高架站房、平江路的河街与石桥、东方之门的门洞。先解决地点辨识度，再精修日景。
>
> **从这里开始**　先看下表。首次执行从 T01 开始，接续执行先核对已有成果。只做静态街区，地点与镜头看[建模方案](static_city_modeling_plan.md)第 2 节，生成方式看第 3–4 节，画面验收看第 5 节。无需启动仿真项目。

## 1. 领取任务与记录进度

没有指定任务号时，由接手的 Agent 负责集成，按依赖推进至 T08。只分到某个任务号时，完成该项并交接。一个 Agent 可以顺序做完全部任务。

| 编号 | 阶段与交付 | 前置任务 | 负责人 | 状态 | 验证证据或阻塞原因 |
|---|---|---|---|---|---|
| T01 | S0 · 共用生成流程与北京首图 | 无 | pipeline | 完成 | 命令 `autosim citygen render --tile yizhuang_ronghua_01 --look gray --views A`（工作目录 `E:\AutoSim2`，UE 5.9 工程 `ue/AutoSim2City/AutoSim2City.uproject`）；产物 `outputs/city_ir/beijing/yizhuang_ronghua_01/{scene.json,manifest.json}`、关卡 `/Game/CityGen/Maps/Beijing_Yizhuang_01`、实图 `outputs/renders/beijing/yizhuang_ronghua_01/gray/A.png`（1280×720，重开校验 `reloaded=True`、重跑去重 `dups=0`；已目视确认道路前延、高架横跨、右前方高架站房窗带与桥下通透空间可见） |
| T02-BJ | S1 · 亦庄主图布局 | T01 | beijing-builder | 完成 | `configs/cities/beijing_yizhuang_ronghua.yaml`、`src/autosim2/citygen/districts/beijing.py` 及 `beijing_assets/`；7 组多材质网格与 10 张贴图，`autosim citygen build --tile yizhuang_ronghua_01` 校验通过 |
| T02-GS | S1 · 姑苏主图布局 | T01 | gusu-builder | 完成 | `configs/cities/suzhou_gusu_pingjiang.yaml`、`src/autosim2/citygen/districts/gusu.py` 及 `gusu_assets/`；12 组多材质网格与 18 张贴图，`autosim citygen build --tile gusu_pingjiang_01` 校验通过 |
| T02-SIP | S1 · 园区主图布局 | T01 | sip-builder | 完成 | `configs/cities/suzhou_sip_xinggang.yaml`、`src/autosim2/citygen/districts/sip.py` 及 `sip_assets/`；8 组多材质网格与 5 张贴图，`autosim citygen build --tile sip_xinggang_01` 校验通过 |
| T03 | S1 · 三张灰模主图评审 | T02-BJ、T02-GS、T02-SIP | pipeline / verifier | 完成 | 三处 `gray/A.png`（1280×720，全 LOD0、`dups=0`）均已通过 verifier 审查（#21、#24）：修复双侧天空补光消除姑苏右侧暗面，收窄顺水石埠，三处地标轮廓与空间关系均清晰可辨；并排图 `outputs/renders/t03_three_gray_A.png` |
| T04 | S1 · 补齐九张灰模，固定机位 | T03 | pipeline / verifier | 完成 | 三处共 9 张 1280×720 灰模图全部通过 verifier 验收（#29）：`outputs/renders/{beijing/yizhuang_ronghua_01,suzhou/gusu_pingjiang_01,suzhou/sip_xinggang_01}/gray/{A,B,C}.png`、`outputs/renders/t04_nine_gray_views.png`，9 个机位已锁定写回三份 `configs/cities/*.yaml` 与 `manifest.json` |
| T05 | S2 · 共用材质、光照和日景出图 | T04 | pipeline / verifier | 完成 | 已通过 verifier 验收（#31）：`autosim citygen render --tile yizhuang_ronghua_01 --look final --views "A,C"` 产出 1920×1080 日景图（`dups=0`、`reloaded=True`），与灰模机位/画幅/轮廓完全一致，中文站名/路牌清晰无镜像；对比图 `outputs/renders/t05_beijing_gray_vs_final_A.png`，共享材质表见 `src/autosim2/citygen/materials.py`（含缺贴图纯色 PBR 回退与可选法线贴图支持） |
| T06-BJ | S2 · 亦庄日景细化 | T05 | beijing-builder | 完成 | 16 张 PBR/中文标识贴图、花岗岩广场地砖、砖红板缝与风化混凝土、多簇行道树，`autosim citygen build --tile yizhuang_ronghua_01` 校验通过 |
| T06-GS | S2 · 姑苏日景细化 | T05 | gusu-builder | 完成 | 27 张 PBR/楷体标识贴图、粉墙黛瓦与武康石驳岸、青绿倒影河水、红灯笼与乌篷船，`autosim citygen build --tile gusu_pingjiang_01` 校验通过 |
| T06-SIP | S2 · 园区日景细化 | T05 | sip-builder | 完成 | 16 张 PBR/中文标识贴图、东方之门幕墙反光、未来之翼天窗与花岗岩广场、金鸡湖水体与绿化，`autosim citygen build --tile sip_xinggang_01` 校验通过 |
| T07 | S2 · 九张日景看图验收 | T06-BJ、T06-GS、T06-SIP | pipeline / verifier | 完成 | 全部 9 张 1920×1080 精修日景图（含切线空间法线贴图、大气散射与体积云、`dups=0`、`reloaded=True`）及三处 `review.jpg` 均通过 verifier 全分辨率验收（#42）；三处 `review.md` 已落盘 |
| T08 | S3 · 独立重建、复拍与交付 | T07 | pipeline / verifier | 完成 | 已通过 verifier 终验（#45）：清空 `ue/AutoSim2City/Content/CityGen` 与 `outputs/city_ir` 缓存后，执行 `autosim citygen render --tile all --look rebuild --views A` 全量重建三处 `.umap` 关卡并复拍 `rebuild/A.png`（北京 `MAE=0.0003`、姑苏 `MAE=0.0000`、园区 `MAE=0.5478`，全部 `reloaded=True`、`dups=0`、机位/实例完全一致）；三处 `review.md`、`review.jpg`、九组灰模/日景、对比页 `outputs/renders/t08_final_vs_rebuild_A.png` 均齐备 |

**更新方式**　领取时记录负责人和“进行中”。代码已交但还缺实际验证时写“待验证”。遇到阻塞写“受阻”、复现命令、日志位置和恢复办法。满足下文完成条件才写“完成”，给出可打开的文件或记录路径。使用相对仓库路径，外置工程注明实际位置。多人同时执行时由集成负责人统一更新表格，其他人回传结果。

## 2. 分工边界

- **集成负责人**负责 T01、T03、T04、T05、T07、T08，维护共用生成器、命令入口、数据格式、共享材质和 UE 工程。在同一个工程中串行执行导入、保存关卡和渲染，避免同时写入同一份 `.umap` 或 `.uasset`。
- **街区负责人**可以并行做同阶段的 BJ、GS、SIP 三项。各自只改对应街区配置、专用构件、资源和测试。共用接口需要调整时交给集成负责人合入。共用工程出图由集成负责人安排，街区负责人根据实图修正配置。
- **跨阶段复用**　T01 的北京样例继续用于 T02-BJ。所有街区共用同一个生成入口。构图调整写回配置，避免靠编辑器里的临时挪动或逐张修图维持画面。

## 3. 执行与完成条件

### T01 · 跑通一次从配置到真实 PNG 的流程

1. 检查仓库现状，复用已有代码。方案中的 YAML 是片段，命令是接口示例。若仍只有文档，就创建最小 Python 入口、亦庄配置和 UE 工程。先支持单街区、灰模、A 机位。
2. 先用方案第 4.1 节的局部坐标搭道路、站房、高架、基础光照与相机。核对东、北方向和单位，输出 `scene.json`、`manifest.json`，生成并保存北京关卡。数据缺失时直接用参数化体块。
3. 重新打开关卡，渲染并实际查看 `outputs/renders/beijing/yizhuang_ronghua_01/gray/A.png`。确认道路向前延伸，站房在右前方，高架和桥下空间可见。重跑同一输入检查没有重复实例。

**完成证据**　留下可复制的运行命令、工作目录、依赖、工程路径、实图和一份能跑通的配置。让 T02 能照着添加街区。若 UE 出图失败，保留预览和日志，继续可独立开展的布局工作，不把占位图算作 UE 成果。

### T02 与 T06 · 各街区分别执行

每行对应两项任务。先执行 T02 列，等 T05 完成后再执行 T06 列。机位初值和参考资料见方案第 2 节。

| 街区 | T02 交付可生成的 A 机位布局 | T06 交付可复用的 A/B/C 日景布置 |
|---|---|---|
| BJ · 亦庄 | 从北京样例补齐站房外接楼梯、梁跨、桥墩和道路纵深。保留右前方站房视线 | 调整砖红外壳、窗带、桥下明暗、行道树和机非护栏，近景校读站名 |
| GS · 姑苏 | 左河右街，思婆桥横跨河道并接入巷口。桥面、踏步、驳岸与水面分层 | 补错落瓦檐、木窗、近水石材和倒影。确认干将东路车端与沿河步行视角各自成立 |
| SIP · 园区 | 分开搭两侧塔身与上部连接体，保留门洞和完整塔冠。布置裙房与街道 | 调整玻璃反射、翼状屋盖、入口尺度与树冠。星港街视角核对塔楼位于左前方 |

**完成证据**　每项提供变更文件、单街区生成命令、输出清单和自查结果。T02 检查主体和相机确实写入布局，T06 检查材质与构件引用可解析。集中渲染和看图分别由 T03、T07 负责，发现问题退回对应街区修正。

### T03 与 T04 · 先看三张，再补到九张

- **T03**　用同一入口依次渲染三处 `gray/A.png`，并排展示。逐张说出两条可见的形状或空间线索，对照方案第 2 节检查方向和遮挡。灰模阶段不靠颜色或站名判断。构图失败就回到对应 T02 修改并重拍。三处均通过自查后继续，除非用户明确要求停下来审图。
- **T04**　为每处补 B 道路和 C 街边视角。从同一关卡拍摄，检查机位移动后地标仍有厚度，视野边缘没有空洞。将九个机位的位置、离地高度、朝向、俯仰和水平视场角写回配置，保存九张灰模及其配置快照。

### T05 与 T07 · 先验证日景切换，再验收三个街区

- **T05**　让同一场景能切换灰模和日景。提供材质名与资产的对应关系、街区光照参数和缺资源时的替代方案。至少实拍一组北京 A 灰模与日景，核对机位、画幅和主体轮廓一致，再交给 T06 使用。
- **T07**　按方案第 5 节检查三处共九张 `final/*.png`。打开原图看地点线索、近景材质、光影和明显穿插，轻移相机检查闪烁。逐处生成 `review.jpg` 和 `review.md`。若构图或布局变化，补拍受影响的灰模和日景。记录每处通过或待改的具体原因，待改项修复后复查。

### T08 · 证明其他 Agent 能重建并交付

保留原图与原配置快照。从保存的输入和源资产重新生成三个关卡，不能只重新打开已有地图。将三张复拍日景写入各自的 `rebuild/A.png`，与 `final/A.png` 对照，核对机位、地标、主要实例位置和数量。若发现依赖某台机器的缓存、漏记的手工调整或重复实例，修复并复验。

**最终交付**　先展示三张日景主图，再附三个可打开的关卡、九组灰模与日景、三张复拍图、每处的对比页与评审记录，以及实际运行命令和依赖。仅做了自查就明确写明自查。尚未完成的任务保留真实状态。

## 4. 换人时的交接格式

在任务表证据栏链接已有记录即可。交接消息可直接使用下面的模板。

```text
任务号 / 状态 / 负责人
改动文件与可复用入口
已跑命令、工作目录、工程路径
输出路径与实际看图结论
未验证内容、阻塞及恢复方式
下一项任务号与可并行工作
```
