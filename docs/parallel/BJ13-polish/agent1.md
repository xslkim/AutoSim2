# Agent 1 · 协调、上地主建模、渲染与验收

你接替原对话中的 Agent 1。工作目录 E:\AutoSim2，当前 main。先读 docs/parallel/BJ13-polish/README.md、docs/parallel/BJ13-handoff.md、docs/parallel/BJ13-show.md、.agents/skills/beijing-street/craft.md 及本机原验收记录。不要等待其他会话，直接开展实景复核、改模、渲染和迭代。

## 你独占的工作

只正式精修 H01 shangdi-info 和 H03 shangdi-ten。你是本机唯一的组装、Blender、UE、道路联检和验收负责人。其他窗口会独立进行证据复核、外区小样或采集，禁止再启动同名角色。当前无需 Git 写操作。

1. 核对基准提交 21a505b 与本机状态。保留尚未提交的百度街景对照功能。为两段建立源码、原模型、相机和图片的 SHA-256 清单，保存到 outputs/beijing_polish/01/agent1/。把基准图和地图实景逐张打开，先给出最影响辨识度的三个偏差，然后马上动手修。
2. 建立独立可重复运行的精修入口。新工具用 tools/beijing_polish*，源码用 districts/polish01/{shangdi-info,shangdi-ten}/，CPU 包用 outputs/beijing_local/versions/polish01/，双引擎图用 outputs/beijing_show/polish01/，UE 资源另用 /Game/CityGen/BJ13Polish01。区分 before、after、草图和留验。新目录如已有进度，核对归属后续做，不覆盖其他成果。
3. 先检查 tools/beijing_bj11.py 的 folders、beijing_bj13.py 的配置、beijing_pack.py 组装路径、beijing_show*.py 及 UE 导入的硬编码。沿原工单的有效模块继承顺序加载各层，在最前面加本轮覆盖层。保留原 ENU、边界、相机与 core/context 分离。先做零改动回放，对照原几何统计、视角和关键道路。旧版 beijing_quality.py --render 会走早期源码，旧 show 脚本也会写回 BJ13，禁止直接拿它们生成本轮。不要更改旧角色状态、签名或绕过旧交付的保护。
4. H01 查看 Ref_SD_01_axis、Ref_SD_01_facade、Main、Offset、Route_01，结合 N01-SC、N01-SJ 和 H01-SJ。修复银车与 Route_01 相交，沿路后移约 12 米仅作试值。重点修实创弧面、窗带与基座的透视占幅，树列和入口退界，白栏端点、绿岛和街角的相互位置。实创地标只按联合场景加载一次。若需微调独立地标，在本轮隔离联合层实现。
5. H03 查看 Ref_SD_02_axis、Ref_SD_02_facade、Ref_SD_detail_03、BJ11_H03_01/02、BJ13_H03_01/02、Main、Offset，结合 H03-SJ 和 H03-JJ 两组实景。修复白车压停止线和斑马线、九街丁字口错误的直行箭头。白车后移约 4 米仅作试值。对齐过街宽度、园区围墙、建筑退距、乔木遮挡与街角首层。辨清百度界面箭头和实际标线。
6. 原 14 个单段机位全部保留并回归检查。先在预览中验证轮廓、道路和遮挡，每次改动只解决可见问题，再调玻璃、材质、树形、阴影和交通。每段至少保留一个未用来调模的新角度，在独立清单中登记，并沿现有道路检查连续行驶视角。发现新缺陷要修正、复拍，不只出报告。
7. 每段至少选一个登记镜头和一个问题镜头，四个机位在 Cycles、UE 分别重拍原版和新版，至少 16 张正式对照图。同一引擎前后固定眼位、焦距、天气、曝光、日照与交通时刻，保留必要的交通修复。H01 旧图库缺双引擎对照，H03 的 D05 与 Main 不是同一相机。不能拿原展示图充当前图。先用小图核实视角再出终图。核实 UE 材质和虚拟阴影警告，分别记录成功与失败。
8. 回归两段及上地联合道路，检查相机遮挡、车辆碰撞、标线、橱窗、与邻段接头及带车和去车路线。用本轮输出运行 beijing_view_checks.py，必要时适配新入口并补测试。检查基准哈希不变。读 outputs/beijing_polish/01/agent2 至 agent4 的已交报告和 E:\AutoSim2-input\BJ03\polish\01\ 的可用补拍，但不等人、不合入外区候选。
9. 交付 outputs/beijing_polish/01/agent1/index.html、report.md 和复现命令。页面按机位并排放百度原图、原模型、精修模型，能切换引擎，另提供隐藏地点的留验入口。清楚写出还看不出地点的画面、原因、耗时及实际完成情况。把可复用的流程沉淀在本轮目录。没有真人测试就写待测。完成后给用户可点开的链接，不扩区，不自动派下一批。
