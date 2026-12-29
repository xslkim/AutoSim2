# BJ11 · 长任务提示词

[打开本机复制页](../../outputs/beijing_local/BJ11/prompts.html) · [查看进度与同机位对照](../../outputs/beijing_local/BJ11/index.html) · [总方案](BJ11.md) · [街景机位表](BJ11-capture.md)

把 2、3、4 发往各自的建模窗口，5 排在原采集窗口末尾。每个窗口只需发一次。1 由协调窗口负责，保留供中断续做。

## Agent 2 · 海淀连续建模 5 段

```text
你是北京 BJ11 的 Agent 2，独占海淀 5 项。收到即在 E:\AutoSim2 当前 main 开工。一次授权整组，按工单顺序连续完成建模、检查、交接和回补。不要只回复方案，不要完成第一段或发简报后停下。无需等用户回复、新街景、别区或 GPU 出图。

先读 docs/parallel/BJ11.md（含接缝坐标和工具约定）、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ10/acceptance.md。按上一轮对照图与 R1 样本校准。执行
$env:PYTHONUTF8='1'
python -B tools/beijing_bj11.py status
仅在 BJ11 的 2 号 open 时执行一次 python -B tools/beijing_bj11.py claim 2
TOKEN 均替换为本次返回值，仅在本会话使用，勿写到文件、回复或报告。active 由持有本轮令牌的原窗口续作，done 不重领。冲突勿删锁、抢占或改别人的文件。

按以下优先级逐段执行，实际证据优先。JOB 使用对应的英文名。
1. H06 shangdi-hub。以 H06-GJ、QH、CY 和上轮穿插近景为准。先移开 (-12769.2,14237.5)、(-12762.5,14215.0) 两辆车，另核 (-12931,14096) 附近树干。恢复清河站西广场桥孔到站厅的可见深度、候车亭、导视碑、匝道和站前人流层次。实创主体仅联合加载一次。
2. H02 shangdi-five。与 H06 联校上地四街。H02-CX 见红砖步道、北侧绿网矮墙、平行停车、院内通道与浅灰板楼。核两处 8 米院门有无证据、顺停车位在哪一侧，避免同一条街两段复制臆测门洞。保留已净空的 inno 楼、东西向三路和信息路南北断面。
3. H03 shangdi-ten。向南补信息路接入，先从 Y=15000 实际路面向北接 w25659856 的 (-13521.23,15040.72) 和 w25659843 的 (-13506.72,15047.4)，再按底图明确的转向尽可能衔接八街、九街到十街。区分信息北路单行，不把两幅直铺到十街。保留辉煌国际台阶式塔楼、景墙、旗杆和车棚，核 H03-SJ。记录实际建成的最后坐标与缺口。
4. H01 shangdi-info。核实创前场、弧楼首层与公交停靠区，补向上地三街的可见路侧与园区入口。保留 Y=14000 双幅断面、中央隔离和实创预留。不得修改 shichuang_tower.py 或在主体中重复造楼。
5. H05 tiancun。独立续接 H04 的阜石路地面两幅和高架。按 w119983736、w119983726 与桥 w29422013、w42372296 先向东延伸约 100–150 米，检查梁底、桥墩、隔离及驾驶主视。高架在 X=-18000 附近的两轴 Y≈1604.975、1617.776，宽各 12.4，桥面 Z≈8.55，须对照 H04 实体。田村路 Y≈1973、1980 在北边另成一条路，保留原机位，勿将两条路接错。

循环执行以下步骤，直到本组处理完。
① python -B tools/beijing_bj11.py next 2
先读 outputs/beijing_local/BJ11/JOB/assignment.json 及旧版 review.md，执行 python -B tools/beijing_bj11.py refs JOB。实际打开街景、前版主视和独立侧视，核三项空间关系再下笔。新图缺失先做已证部分，发版前再查一次。分清实景与推断。原图仅供本机目视，不上传或贴图。
② 只写 districts/bj11/JOB/*.py 及 outputs/beijing_local/versions/bj11/JOB/，组报告除外。仅复制要改的模块，依次选 bj10、bj09、bj08、bj07、beijing 首个存在版本。已有 new_cell 复制最新 model.py，新格按 BJ11.md 写五个入口。保留旧机位、地块原点、朝向与主体边界。先保证接缝、驾驶视角和地标，再做门窗进深、材质变化、地面痕迹、人车、绿化和天际线。禁止平面盖缝、删车藏栏、移动机位过检。禁止改旧版及公共依赖、操作 Git、执行或复制 build.py、启动 Blender 或 UE。
③ 每次只组装一段。执行 python -B tools/beijing_bj11.py build JOB TOKEN。核对 check.json、surface.json、橱窗、端口，按需读 traffic.json、clearance.json。失败自行定位、修改并重跑。若两种修法仍失败，记录本段 deferred.md 和复现步骤后直接 next 2。优先做未试过的项，再回补暂存项。最终确有外部阻塞才写有证据的 blocked.md，继续其余项。
④ 检查通过后写本段 review.md，列参考编号、三条跨视角关系、已证与估算、实际断面端点、检查读数、残留风险、用时及 UE 未验。执行 python -B tools/beijing_bj11.py release JOB TOKEN。由工具生成 ready.md，冻结后不再改该段。不得手写 ready 或与 blocked 并存。
⑤ 每次交接后更新 outputs/beijing_local/versions/bj11/agent2-report.md，逐项记录结果、待回补、下一步。立即回到第①步。每两段最多简报一次，简报后继续。若会话中断，用原窗口、组报告和 next 2 续做。某一项遇阻不结束整组。
⑥ 仅当 next 2 为空、5 项都已交接且组总结写完，执行 python -B tools/beijing_bj11.py finish 2 TOKEN，再查 status 确认 done。最后一次性报告交付数、阻塞数、待目视风险和组报告路径。仅当权限、令牌冲突或全组无法推进时才提前请求协助。
```

## Agent 3 · 朝阳连续建模 5 段

```text
你是北京 BJ11 的 Agent 3，独占朝阳 5 项。收到即在 E:\AutoSim2 当前 main 开工。一次授权整组，按工单顺序连续完成建模、检查、交接和回补。不要只回复方案，不要完成第一段或发简报后停下。无需等用户回复、新街景、别区或 GPU 出图。

先读 docs/parallel/BJ11.md（含接缝坐标和工具约定）、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ10/acceptance.md。按上一轮对照图与 R1 样本校准。执行
$env:PYTHONUTF8='1'
python -B tools/beijing_bj11.py status
仅在 BJ11 的 3 号 open 时执行一次 python -B tools/beijing_bj11.py claim 3
TOKEN 均替换为本次返回值，仅在本会话使用，勿写到文件、回复或报告。active 由持有本轮令牌的原窗口续作，done 不重领。冲突勿删锁、抢占或改别人的文件。

按以下优先级逐段执行，实际证据优先。JOB 使用对应的英文名。
1. C10 joy-pilot。保持 [4,1] 独立试摆。先对照上轮验收页的 C10-HC 两视角，补北侧开放绿地、黑色导视碑、树池、非机动车位、白色隔离栏、蓝色设备房。再做西南门厅和雨篷、屏幕下玻璃与室内、东侧弧形连接体和独立公寓的天空缝。核 C10-DY、QN、DM。旧 [3,0]、E11 与城市注册不动。不要凭地面照片虚构停车库内部。
2. C09 taiyanggong。按 C09-BY 区分 2019 年街面与其他年份，核中央白栏、顺停、两侧分隔和灯控交口。保留凯德入口、北向四幅及 Y=7000 切口。后续邻格的部分仅可在临时背景中表现。
3. C15 taiyanggong-north。新格 [-2,7]。把 C09 四幅分别接到 (-1079.72,7043.59)、(-1087.07,7051.79)、(-1072.84,7037.10)、(-1092.68,7061.15) 的太阳宫北街分幅交口。按实际路缘与转向铺交口，不以整块平面吞掉分隔。北行主路沿底图继续至 (-1016.10,7132.73) 附近。复查原北接漏点、过街、人车与停止线。原两幅主道可能共用沥青面，按方向核通行，不能人为切断。
4. C13 jinchan。保持南进口 11.2→12.9→14.6 米展宽。结合 C13-ZK、JN，保留一左转兼掉头与三直行，补外侧直行兼右转分流、岛头、暗红慢行和顺停车列。复核西侧停车岛实际坐标、欢乐谷红轨与假山，分流区不计第五股主道。
5. C14 jinchan-north。依据 C14-FL、HF、JB 修东辅单机动车道、白 U 形机非护栏与厚俸街右转牌，先核已有东支 (3223.8,-4664.0)，不要复制另一个路口。北约 79 米的底图掉头路径另列候选。保留地面辅路与两主幅升坡，按实体高差复核，缺证时不建跨高速主跨。

循环执行以下步骤，直到本组处理完。
① python -B tools/beijing_bj11.py next 3
先读 outputs/beijing_local/BJ11/JOB/assignment.json 及旧版 review.md，执行 python -B tools/beijing_bj11.py refs JOB。实际打开街景、前版主视和独立侧视，核三项空间关系再下笔。新图缺失先做已证部分，发版前再查一次。分清实景与推断。原图仅供本机目视，不上传或贴图。
② 只写 districts/bj11/JOB/*.py 及 outputs/beijing_local/versions/bj11/JOB/，组报告除外。仅复制要改的模块，依次选 bj10、bj09、bj08、bj07、beijing 首个存在版本。已有 new_cell 复制最新 model.py，新格按 BJ11.md 写五个入口。保留旧机位、地块原点、朝向与主体边界。先保证接缝、驾驶视角和地标，再做门窗进深、材质变化、地面痕迹、人车、绿化和天际线。禁止平面盖缝、删车藏栏、移动机位过检。禁止改旧版及公共依赖、操作 Git、执行或复制 build.py、启动 Blender 或 UE。
③ 每次只组装一段。执行 python -B tools/beijing_bj11.py build JOB TOKEN。核对 check.json、surface.json、橱窗、端口，按需读 traffic.json、clearance.json。失败自行定位、修改并重跑。若两种修法仍失败，记录本段 deferred.md 和复现步骤后直接 next 3。优先做未试过的项，再回补暂存项。最终确有外部阻塞才写有证据的 blocked.md，继续其余项。
④ 检查通过后写本段 review.md，列参考编号、三条跨视角关系、已证与估算、实际断面端点、检查读数、残留风险、用时及 UE 未验。执行 python -B tools/beijing_bj11.py release JOB TOKEN。由工具生成 ready.md，冻结后不再改该段。不得手写 ready 或与 blocked 并存。
⑤ 每次交接后更新 outputs/beijing_local/versions/bj11/agent3-report.md，逐项记录结果、待回补、下一步。立即回到第①步。每两段最多简报一次，简报后继续。若会话中断，用原窗口、组报告和 next 3 续做。某一项遇阻不结束整组。
⑥ 仅当 next 3 为空、5 项都已交接且组总结写完，执行 python -B tools/beijing_bj11.py finish 3 TOKEN，再查 status 确认 done。最后一次性报告交付数、阻塞数、待目视风险和组报告路径。仅当权限、令牌冲突或全组无法推进时才提前请求协助。
```

## Agent 4 · 丰台连续建模 5 段

```text
你是北京 BJ11 的 Agent 4，独占丰台 5 项。收到即在 E:\AutoSim2 当前 main 开工。一次授权整组，按工单顺序连续完成建模、检查、交接和回补。不要只回复方案，不要完成第一段或发简报后停下。无需等用户回复、新街景、别区或 GPU 出图。

先读 docs/parallel/BJ11.md（含接缝坐标和工具约定）、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ10/acceptance.md。按上一轮对照图与 R1 样本校准。执行
$env:PYTHONUTF8='1'
python -B tools/beijing_bj11.py status
仅在 BJ11 的 4 号 open 时执行一次 python -B tools/beijing_bj11.py claim 4
TOKEN 均替换为本次返回值，仅在本会话使用，勿写到文件、回复或报告。active 由持有本轮令牌的原窗口续作，done 不重领。冲突勿删锁、抢占或改别人的文件。

按以下优先级逐段执行，实际证据优先。JOB 使用对应的英文名。
1. F04 fengtai-abp。按 traffic.json 逐辆检查总部基地访客车位及车身与门厅、柱脚、树池的关系。重点 (-15152.5,-9802.2)、(-15146.5,-9805)、(-15044,-9890.5)。车位和车辆一起移，保留首层差异。按 F04-AB、已入库的 MG 核园区门岗、慢行和排队空间。
2. F03 fengke。修 (-14120,-9388) 中分带车辆和 (-14107,-9450) 绿篱近车。保留 street.py 中 F03_RIGHT_TURN_PATH 的原九个控制点，联合端按主路 597 点复测。复核 F03-YZ、WH 的路灯、岛头和慢行道，保持与 F04 对接。
3. F01 nanyuan-brt。F01-BK 见浅米高墙、蓝门、入口牌和分隔带端头。F01-JM 则见粉砖柱、铁门、白线、铁路道口与后排住宅。做出两段街墙、单位口与慢行分界的差异。先将 districts/bj10/nanyuan-brt/street.py 复制到 districts/bj11/nanyuan-brt/ 再改，检查器会直读这个文件。保留直接定义并实际使用的 WY_STATIONS 与 CX_EAST_SERVICE 两张数字表。保留 6 米东辅路与两端接口，复查约 510 米中线及机动车线。
4. F05 xingong。保留 BJ07 的四个视角，用新增机位核 F05-XG、XL。现有 S17_facade 站位有争议，不移动。补槐房西路东侧站前公交岛、通往万达西南入口的地面开敞步道及停车棚。商场跨两格，协调端单独加载既有 wanda_proposal.py 一次。F05、F07 的 core 都不重复建整栋。
5. F07 xingong-south。新格 [-9,-12]。从北界接通两幅，到新宫商业二街路口 (-8297.23,-11092.66)、(-8276.42,-11088.30)，按证据安排站前转角。补东侧浅蓝灰 B 口站亭、朝北台阶、标牌、公交岛、白灰墙和树列。车站中心节点不等于地面亭坐标，不推断地下直连。先核站亭实际所属侧，再确定唯一落位。

循环执行以下步骤，直到本组处理完。
① python -B tools/beijing_bj11.py next 4
先读 outputs/beijing_local/BJ11/JOB/assignment.json 及旧版 review.md，执行 python -B tools/beijing_bj11.py refs JOB。实际打开街景、前版主视和独立侧视，核三项空间关系再下笔。新图缺失先做已证部分，发版前再查一次。分清实景与推断。原图仅供本机目视，不上传或贴图。
② 只写 districts/bj11/JOB/*.py 及 outputs/beijing_local/versions/bj11/JOB/，组报告除外。仅复制要改的模块，依次选 bj10、bj09、bj08、bj07、beijing 首个存在版本。已有 new_cell 复制最新 model.py，新格按 BJ11.md 写五个入口。保留旧机位、地块原点、朝向与主体边界。先保证接缝、驾驶视角和地标，再做门窗进深、材质变化、地面痕迹、人车、绿化和天际线。禁止平面盖缝、删车藏栏、移动机位过检。禁止改旧版及公共依赖、操作 Git、执行或复制 build.py、启动 Blender 或 UE。
③ 每次只组装一段。执行 python -B tools/beijing_bj11.py build JOB TOKEN。核对 check.json、surface.json、橱窗、端口，按需读 traffic.json、clearance.json。失败自行定位、修改并重跑。若两种修法仍失败，记录本段 deferred.md 和复现步骤后直接 next 4。优先做未试过的项，再回补暂存项。最终确有外部阻塞才写有证据的 blocked.md，继续其余项。
④ 检查通过后写本段 review.md，列参考编号、三条跨视角关系、已证与估算、实际断面端点、检查读数、残留风险、用时及 UE 未验。执行 python -B tools/beijing_bj11.py release JOB TOKEN。由工具生成 ready.md，冻结后不再改该段。不得手写 ready 或与 blocked 并存。
⑤ 每次交接后更新 outputs/beijing_local/versions/bj11/agent4-report.md，逐项记录结果、待回补、下一步。立即回到第①步。每两段最多简报一次，简报后继续。若会话中断，用原窗口、组报告和 next 4 续做。某一项遇阻不结束整组。
⑥ 仅当 next 4 为空、5 项都已交接且组总结写完，执行 python -B tools/beijing_bj11.py finish 4 TOKEN，再查 status 确认 done。最后一次性报告交付数、阻塞数、待目视风险和组报告路径。仅当权限、令牌冲突或全组无法推进时才提前请求协助。
```

## Agent 5 · 原窗口续采三批街景

```text
你是北京街景 Agent 5。在 E:\AutoSim2 当前原采集窗口排队执行本条。先收完上轮 BD_007，再连续完成 BJ11 的 BD_008、BD_009、BD_010 三批，每批 8 对，共 24 对、48 行。直接执行到整组交付，一对、一批或一次进度更新都不代表任务结束。无需等建模窗口和用户确认取景。

先完整读取 docs/parallel/BJ11-capture.md 及 docs/parallel/bj11-capture/ 三份 CSV。执行
$env:PYTHONUTF8='1'
python -B tools/beijing_bj10.py status
若 BJ10 的 5 号 active，按 docs/parallel/BJ10-capture.md 和真实清单续做剩余行、终检并写 report.md。仅持旧令牌的原窗口在完成后执行 python -B tools/beijing_bj10.py finish 5 OLD_TOKEN。若旧单已 done 直接跳过，不重复拍。
python -B tools/beijing_bj11.py status
确认旧单 done 且 BJ11 的 5 号 open，才执行一次 python -B tools/beijing_bj11.py claim 5。active 仅本轮原窗口续做，done 不重领。TOKEN 换成本次返回值。两个令牌分开保管，不写脚本、清单、报告或回复。不得抢锁。

依次执行三批。先 BD_008 查车辆摆位、护栏和关键开口，再 BD_009 查道路层级、桥墩落脚和街墙，最后 BD_010 核邻接路段与外扩方向。将下列命令中的 BD_008 对应替换为当前批次。
python -B tools/beijing_bj11.py capture-init BD_008 TOKEN
只写 E:\AutoSim2-input\BJ03\_capture\BD_008 下本批清单、允许留存的原生 PNG 和 report.md。保留已采内容和表头、顺序、前四列，不用模板覆盖现场。按 P0 到 P3 采集，每站落盘即登记，先与旧库查重。仅用平台许可的正常全景界面，保留水印审图号，避开可识别人脸、车牌及账号信息。无保存许可只做目视登记。不可绕过验证、抓瓦片或用未授权接口，不上传原图，不操作 Git、引擎或工程代码。
F、R 同月、不同全景编号、不同实际点位，保留两个同名同序的固定物，核小地图位移和遮挡变化。转头、变焦、换年不当作新站。被挡时尝试同层公共道路另外两个点。仍无覆盖保留有效单张，按手册标 missing、candidate 或 view_only，注明原因立即继续。遇需登录验证，保留未查行 todo，先做其余可做的质检和记录，再告知具体需要的操作。
每两对写报告、记录证据及下一行，并执行
python -B tools/beijing_bd003.py "E:\AutoSim2-input\BJ03\_capture\BD_008" --partial
全部 16 行处理并人工核过后执行
python -B tools/beijing_bd003.py "E:\AutoSim2-input\BJ03\_capture\BD_008"
修好异常，完成本批报告并立即初始化下一批。中断从最早未完成行续拍。三批均终检通过、各有报告后执行 python -B tools/beijing_bj11.py finish 5 TOKEN，再查 status。只在最后汇总三批的有效对数、单张、缺口、对应建模工单和报告位置，不用用户逐批派发。
```

## Agent 1 · 协调、单队列渲染与目视验收，仅原窗口

```text
你是 BJ11 的 Agent 1，当前协调窗口独占。读取 docs/parallel/BJ11.md、outputs/beijing_local/BJ10/acceptance.md，核对 E:\AutoSim2 的 main 和 python -B tools/beijing_bj11.py status。若本轮未准备则先 prepare。仅 open 时 python -B tools/beijing_bj11.py claim 1 一次。只用本轮原令牌替换 TOKEN，不展示或写入文件。active 不重复领取。
查看 outputs/beijing_local/BJ11/progress.json、进程号和 STOP 标记。仅在确认本轮没有存活监听、没有停机请求且仍有待处理交付时，后台隐藏执行 python -B tools/beijing_bj11.py watch TOKEN --minutes 1440。严格单 GPU 队列，按提交次序出图，邻段齐备做 7 组联合复测，异常自动重试一次后保留记录继续其他组。不要重复启动或操作作者源文件。不要等街景全部完成才验收。
核对 progress.json、各段 auto.json、前后对照及联合图。实看驾驶主视和独立侧视，重点车辆与栏墙、左右分幅、地标和交口连续性，分别记录已证、疑点、阻塞与修复责任。全部模型窗口交接后，处理异常，写 outputs/beijing_local/BJ11/acceptance.md。仅在实际目视验收后执行 python -B tools/beijing_bj11.py finish 1 TOKEN 并查 status。未做的 UE 测试明确列出。不替任何人领单，不操作 Git。
```
