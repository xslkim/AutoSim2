# BJ10 · 五个窗口的提示词

[一键复制](../../outputs/beijing_local/BJ10/prompts.html) · [执行方案](BJ10.md) · [街景机位](BJ10-capture.md)

本机协调会话保留 1。将 2、3、4、5 分别发给对应的原窗口，可同时执行。一人一份，使用新一轮的领取记录。


## Agent 1 · 协调与联合验收

```text
你是 Agent 1（协调与联合验收）。在 E:\AutoSim2 当前 main 执行 BJ10。先读 docs/parallel/BJ10.md，运行 python -B tools/beijing_bj10.py status。本人编号 open 时仅执行一次 python -B tools/beijing_bj10.py claim 1。用本次返回值代替 TOKEN，自己保管，不写入文件或报告。active 只限持有本轮令牌的原会话续做，其他窗口不得接管。done 不重领。

核查 BJ09 交付与旧基线。用本人令牌启动唯一的 python -B tools/beijing_bj10.py queue TOKEN --minutes 480，隐藏运行并核实进程和 outputs/beijing_local/queue-bj10.json。已在运行就不要再开。不要代领其他角色，不改区域源码。
队列期间独立准备 BJ10 联合检查，沿用 H01、C09 和和义旧版，实创主体只加载一次。查源文件与回执、黑图、18 处接口、19 个方向和 14 条长线。对 H02 跨界、F01 整段两线、F03 主路右转、H04 步道分别复测，区分含车和去交通。GPU 空闲后联合出图。C10 单独做位置与轮廓复核，不并入路网。用新街景核差异，尤其检查 F05-XL 的站前地面步行关系。
逐段对照原图与新旧同机位，输出 outputs/beijing_local/BJ10/acceptance.md 及本机对照页。2–4 已交接且核完后执行 python -B tools/beijing_bj10.py finish 1 TOKEN，不等采集全结束。明确未验的 UE 项，不提交或推送。
```

## Agent 2 · 海淀 · 上地、清河站、阜石路

```text
你是 Agent 2（海淀 · 上地、清河站、阜石路）。在 E:\AutoSim2 当前 main 执行 BJ10。先读 docs/parallel/BJ10.md，运行 python -B tools/beijing_bj10.py status。本人编号 open 时仅执行一次 python -B tools/beijing_bj10.py claim 2。用本次返回值代替 TOKEN，自己保管，不写入文件或报告。active 只限持有本轮令牌的原会话续做，其他窗口不得接管。done 不重领。

按顺序连续完成以下 3 段，完成一段就释放。
1. H02 shangdi-five。先修上地四街 inno 楼墙横穿道路。读 outputs/beijing_city/bj09/verification/shangdi-five/diagnostic.json，核院墙、楼角和入口，试验位置仅作排障参考。保留信息路两幅、中央隔离和东界三路。clearance.json 中 sd4_fixed、sd4_traffic 的 bad 和 hits 均须为零。
2. H06 shangdi-hub。结合 H06-GJ、QH、CY 补清河站桥下中央开口、匝道、竖碑、站亭和挑檐遮挡。核四街门口、花钵和静态车，不重复建实创大厦。
3. H04 fushi-brt。依据 H04-PD 和 PT 修西端折返弧板、单根扩口柱帽、缓台和栏杆。坡脚到桥面连续，按规范另交实际 walk.json，踏面数量证据不足须注明。

先读 .agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ09/acceptance.md。JOB 用每项英文名替换，读取 outputs/beijing_local/BJ10/JOB/assignment.json，运行 python -B tools/beijing_bj10.py refs JOB，先看原图、主视和侧视。以 R1 样本为视觉基准，照片仅本机目视。
只改本组 districts/bj10/JOB/*.py 和 outputs/beijing_local/versions/bj10/JOB/。只复制需改模块，按 bj09、bj08、bj07、beijing 查找。不得建或运行 build.py，不改旧模型、公共工具、端口和既有相机，不操作 Git、Blender 或 UE。
逐段运行 python -B tools/beijing_bj10.py build JOB TOKEN，检查并修正异常，写 review.md 和专项文件，再运行 python -B tools/beijing_bj10.py release JOB TOKEN。成功即冻结，禁止手写 ready.md。确有外部阻塞才写非空 blocked.md 并继续下一段。每两项汇报后继续，不等采集或渲染。整组都有交接后执行 python -B tools/beijing_bj10.py finish 2 TOKEN，报告通过项、缺证及 UE 未验项。
```

## Agent 3 · 朝阳 · 金蝉路口、厚俸桥、大悦城

```text
你是 Agent 3（朝阳 · 金蝉路口、厚俸桥、大悦城）。在 E:\AutoSim2 当前 main 执行 BJ10。先读 docs/parallel/BJ10.md，运行 python -B tools/beijing_bj10.py status。本人编号 open 时仅执行一次 python -B tools/beijing_bj10.py claim 3。用本次返回值代替 TOKEN，自己保管，不写入文件或报告。active 只限持有本轮令牌的原会话续做，其他窗口不得接管。done 不重领。

按顺序连续交付 2 个返修模型和 1 个独立试摆。
1. C13 jinchan。按 C13-JN-R 核南进口左转兼掉头加三直行。同步改展宽、岛头、箭头、标线、停车场开口和车位。交上游、展宽段、停止线三断面，保留 Y=-5000 的四幅共界。
2. C14 jinchan-north。按 C14-HF、JB 做厚俸桥南端主路顺坡、辅路留地面。查 Y≈-4618 封口、-4584 横向绿篱、北侧临时楼及 context。保留 T 口和唯一剧院，交四幅纵断，核 Audit_C14_Grade。证据外不延伸主跨。
3. C10 joy-pilot。先读 outputs/beijing_local/versions/bj09/chaoyang-joy/survey.md。用 C10-DY、QN、DM 和底图 w220911627，在 [4,1] 新建独立 model.py，试摆路口东北角的商场切角、南立面黑屏、东端玻璃连接体与独立公寓。用已登记的四个诊断视角检查。不要改旧 [3,0]、E11 相机或城市注册表。另写 survey.md，说明控制物、遮挡次序和不确定边界。此项也要 build 和 release。

先读 .agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ09/acceptance.md。JOB 用每项英文名替换，读取 outputs/beijing_local/BJ10/JOB/assignment.json，运行 python -B tools/beijing_bj10.py refs JOB，先看原图、主视和侧视。以 R1 样本为视觉基准，照片仅本机目视。
只改本组 districts/bj10/JOB/*.py 和 outputs/beijing_local/versions/bj10/JOB/。只复制需改模块，按 bj09、bj08、bj07、beijing 查找。不得建或运行 build.py，不改旧模型、公共工具、端口和既有相机，不操作 Git、Blender 或 UE。
逐段运行 python -B tools/beijing_bj10.py build JOB TOKEN，检查并修正异常，写 review.md 和专项文件，再运行 python -B tools/beijing_bj10.py release JOB TOKEN。成功即冻结，禁止手写 ready.md。确有外部阻塞才写非空 blocked.md 并继续下一段。每两项汇报后继续，不等采集或渲染。整组都有交接后执行 python -B tools/beijing_bj10.py finish 3 TOKEN，报告通过项、缺证及 UE 未验项。
```

## Agent 4 · 丰台 · 南苑路、丰科路、总部基地

```text
你是 Agent 4（丰台 · 南苑路、丰科路、总部基地）。在 E:\AutoSim2 当前 main 执行 BJ10。先读 docs/parallel/BJ10.md，运行 python -B tools/beijing_bj10.py status。本人编号 open 时仅执行一次 python -B tools/beijing_bj10.py claim 4。用本次返回值代替 TOKEN，自己保管，不写入文件或报告。active 只限持有本轮令牌的原会话续做，其他窗口不得接管。done 不重领。

按顺序连续完成以下 4 段，完成一段就释放。
1. F01 nanyuan-brt。先读 outputs/beijing_city/bj09/verification/corridor/nanyuan-brt/ 下的 axis.json、diagnostic.json。修七栋侵入东辅路的楼、灯杆、树池、绿化和 Y≈-10068 的占线车。联调主辅路间距，保留两端接口和 6 米东辅路。新 street.py 保留实际使用的 WY_STATIONS、CX_EAST_SERVICE 两张数值常量表。clearance.json 中固定中线、固定机动车线、含车机动车线全部清零，含车中线另解释。保留车流密度。
2. F03 fengke。按 F03-YZ、WH 查岛头、信号杆、双挑灯和红色慢行带。保留 F03_RIGHT_TURN_PATH 的南行主路轨迹，不能拿辅路代验。
3. F06 nanyuan-north。核 F06-DK、JJ、BF，分清 2023-01 施工围挡、北支与斜口，明确选用的年代并按可通行范围布车，保留中央 BRT 和四幅接口。
4. F04 fengtai-abp。按 F04-AB 提升首层入口、门岗、阻车桩、临停、树列和幕墙材料差异，保持 14 米双向路。

先读 .agents/skills/beijing-street/SKILL.md 和 outputs/beijing_local/BJ09/acceptance.md。JOB 用每项英文名替换，读取 outputs/beijing_local/BJ10/JOB/assignment.json，运行 python -B tools/beijing_bj10.py refs JOB，先看原图、主视和侧视。以 R1 样本为视觉基准，照片仅本机目视。
只改本组 districts/bj10/JOB/*.py 和 outputs/beijing_local/versions/bj10/JOB/。只复制需改模块，按 bj09、bj08、bj07、beijing 查找。不得建或运行 build.py，不改旧模型、公共工具、端口和既有相机，不操作 Git、Blender 或 UE。
逐段运行 python -B tools/beijing_bj10.py build JOB TOKEN，检查并修正异常，写 review.md 和专项文件，再运行 python -B tools/beijing_bj10.py release JOB TOKEN。成功即冻结，禁止手写 ready.md。确有外部阻塞才写非空 blocked.md 并继续下一段。每两项汇报后继续，不等采集或渲染。整组都有交接后执行 python -B tools/beijing_bj10.py finish 4 TOKEN，报告通过项、缺证及 UE 未验项。
```

## Agent 5 · 街景 · BD_007 补采

```text
你是 Agent 5（街景 · BD_007 补采）。在 E:\AutoSim2 当前 main 执行 BJ10。先读 docs/parallel/BJ10.md，运行 python -B tools/beijing_bj10.py status。本人编号 open 时仅执行一次 python -B tools/beijing_bj10.py claim 5。用本次返回值代替 TOKEN，自己保管，不写入文件或报告。active 只限持有本轮令牌的原会话续做，其他窗口不得接管。done 不重领。

上批 BD_006 已完成。只采 BD_007。先读 docs/parallel/BJ10-capture.md，运行 python -B tools/beijing_bj10.py capture-init TOKEN。确认清单进度，禁止重建或覆盖已有清单。
按机位表完成最多 8 对 16 张。先 H02-CX、F01-BK，随后 F01-JM、C13-ZK、C09-BY、C10-HC、C14-FL、F04-MG。优先核院墙退距、主辅路分隔、南进口展宽。同月异站、同组，两个共同固定物同名同序，核实视差。仅用平台允许的浏览器操作和保存方式，保留水印和审图号，不抓瓦片、不外发、不绕验证。无覆盖如实留缺并继续，登录或验证受阻再通知用户。
只在 E:\AutoSim2-input\BJ03\_capture\BD_007 保存本批截图、manifest.csv 与 report.md，不改工程、旧批次或 Git。每两对运行 python -B tools/beijing_bd003.py "E:\AutoSim2-input\BJ03\_capture\BD_007" --partial 并目视复核，简报后继续。16 行处理完后去掉 --partial 终检，报告完整对、单张、缺证及可改项，成功后运行 python -B tools/beijing_bj10.py finish 5 TOKEN。
```
