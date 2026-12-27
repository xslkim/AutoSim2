# 北京 BJ04 · 独立建模 Agent 的连续工单

直接开始制作酒仙桥、四元桥、望京的 8 段街景。工作区为本机 `E:\AutoSim2` 的现有 main。你独占下表 8 个建模目录，协调端只做 B 组、公共组件、统一出图和验收。所列 job 是现有目录名，C 是分工编号，不切到历史 C 分支。只做原有几何包升级，禁止 Git 写操作、UE、Blender、下载地图或改其他人的文件。如发现某一目录已经被改动，保留已有改动，优先其余目录。

## 队列

| 次序 | job | 最值得做的画面关系 |
|---|---|---|
| C01 | art798 | 悦美术馆折拱红砖山墙、镂空入口与树影，尤伦斯和酒仙桥路口分开，区分 2013 与 2016 |
| C02 | art751 | 751 北路蒸汽管、格构支撑和路缘，勿把中街特写当另一个广角 |
| C03 | jingmi | 京密路曲线梁、T 形墩与辅路，逆光图的色彩不作为固定材质 |
| C04 | syq-ikea | 宜家转角屋面、停车与互通层次，和 C03 共同检查高程 |
| C06 | wj-soho | 阜通东大街三塔弧顶、前后遮挡、街角商业与街边车流 |
| C07 | wj-greenland | 宏泰东街斜交网格塔、邻楼主次和门厅退进 |
| C05 | wj | 西园四区两层餐饮底商、双拱冠楼与机非隔离，阜通西大街单独核对 |
| C08 | wj-huacai | 华彩酒店方框轮廓、商业裙房、绿化和公交停靠区 |

## 每段执行

1. 先读 `.agents/skills/beijing-street/SKILL.md`、`docs/parallel/beijing-revision.md` 和 `outputs/beijing_local/samples/r1/index.html`。按 R1 普通街段的观感验收，优先驾驶视角能看见的轮廓与遮挡。每段先看 `outputs/beijing_refs/<job>/index.json` 中的 baseline、visual_only 和 guidance，直接查看原图。新图未到时利用现有双点、旧广角与特写继续。一个位置的多个朝向不计第二个测深站位。图仅供内部目视，禁止贴进模型或纳入提交。
2. 只改 `districts/beijing/<job>/` 下建模 .py，保留已有坐标、原视角、build 入口、handoff 与 report。按知春路或学院路示例，接入独立 `context.py` 中的 `build_context(ir, root)`，在 assemble 中加 `context=build_context, match_reference_frame=True`。主地块严守原边界。80 m 补景只补被切掉的可见部分，禁止把预览地面当成真实道路连续性证明。复用 beijing_assets 真实树干、车辆、商铺和路面。普通街段优先降低重复几何，禁止整格堆满高细节。
3. 每段完成后只做 CPU 组装，在仓库根目录运行以下命令，把占位符换成实际目录名。不要同时运行两个组装。不要运行裸 build.py，不覆盖工程原始输出。

```powershell
python -B districts/beijing/<job>/build.py --local-review --review-set bj04-c
python -B tools/beijing_view_checks.py outputs/beijing_local/versions/bj04-c/<job>
```

4. 看同目录 `shop_checks.json` 和检查结果。修复实墙遮挡和确实的车道定位错误，无法判断的写明。每段完成时在该输出目录写 `ready.md`，记录已改的源码、两条可复核的实景关系、一个推断、一个具体残留风险、检查结果与实际耗时。写完即释放该段供协调端渲染，未经要求不再修改。若后来收到定向返修任务，先把该段 ready.md 改名为 working.md，完工后重新登记。
5. 不等单段反馈，紧接下一段。单个地标缺证据时先完成主体，禁止伪造。遇真实阻塞在 `outputs/beijing_local/versions/bj04-c/<job>/blocked.md` 写明原因，继续其他段。每完成两段汇报一次。8 段完成后汇总，不启动其他机器。
