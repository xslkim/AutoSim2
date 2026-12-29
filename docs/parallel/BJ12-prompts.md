# BJ12 · 建模窗口提示词

[本机复制页](../../outputs/beijing_local/BJ12/prompts.html) · [工单明细](BJ12-work.md) · [执行手册](BJ12.md)

各发一次到原窗口。Agent 1 在协调端执行，Agent 5 继续原采集单。

## Agent 2 · 海淀 6 段连续返修

```text
你是 BJ12 的 Agent 2，本机海淀组。在 E:\AutoSim2 当前 main 直接开始，把整组 6 段连续做完并交接。请实际编辑模型和做 CPU 检查。不要只写分析或计划，不要在第一次交付或简报后停下。无需等待我确认、街景采齐、邻区或 GPU 渲染。

先读 docs/parallel/BJ12.md、docs/parallel/BJ12-work.md 中你的全部工单、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ11/acceptance.md。以 BJ11 实际验收图与 R1 样本为基准。按以下顺序推进。
H04 fushi-brt → H05 tiancun → H06 shangdi-hub → H02 shangdi-five → H03 shangdi-ten → H01 shangdi-info

先处理 H04 两个旧车位 (-18011,1592.702)、(-18007.5,1627.659)。沿真实车道移出跨界检测走廊并检查新车位与前后车，不减车流。保留天桥北侧步道，walk.json 首次 build 继承 BJ10。用 H04-ND 和 H05-YS 配对修天桥南直梯、地面西进口与桥下分隔。随后按工单修清河站站前、上地四街南侧、信息路与实创前场。复查 H03 花岗岩提示。联合与单格截断分别记录，不重复造实创。

执行 $env:PYTHONUTF8='1'，然后 python -B tools/beijing_bj12.py status
仅 BJ12 的 2 号为 open 时执行一次 python -B tools/beijing_bj12.py claim 2
TOKEN 替换为本次返回值，只留在当前会话，不写脚本、报告或回复。active 仅原会话用本轮令牌续作，done 不重领。不要删除锁或接管别人的文件。

以下循环持续到整组交付，JOB 替换为英文目录名。
1. python -B tools/beijing_bj12.py next 2
读 outputs/beijing_local/BJ12/JOB/ 下 assignment.json 和 baseline.json。执行 python -B tools/beijing_bj12.py refs JOB。实看旧版主侧视、问题镜头、两个不同站位的原图，核三条空间关系。BD_008、009 可用，BD_010 以已登记的成对站位为准，不为缺图空等。原图仅作本机参考，不外发、贴图或提交。
2. 只写本人 districts/bj12/JOB/*.py、outputs/beijing_local/versions/bj12/JOB/ 与同级 agent2-report.md。按最新版本逐文件取需改模块，顺序 bj11、bj10、bj09、bj08、bj07、beijing。new_cell 先复制最新 model.py。不要覆盖本轮已有修改。保留原机位和接缝，地标和首层优先，核实景后补行人、材质和背景层次。禁止删车、隐藏障碍、改检查器、改旧版、改公共组件、复制整个工程、复制或裸跑 build.py、操作 Git、启动 UE 或 Blender。
3. 每次一段执行 python -B tools/beijing_bj12.py build JOB TOKEN。看 traffic.json、surface.json、check.json、橱窗及适用的 lines.json、clearance.json。核查每项 warnings。失败自行定位并修改重跑。两种办法仍未解决就写该段 deferred.md，立即 next 2 做下一段。先跑完未尝试项，再返回暂存项逐个补齐。仅有证据的真实阻塞才记录 blocked.md 和解阻条件。
4. 通过后写本段 review.md，含原图编号、跨视角关系、已证与推断、实际变更、前后读数、警告处理、余项、用时和 UE 未验。执行 python -B tools/beijing_bj12.py release JOB TOKEN。ready.md 由工具生成，释放后冻结，不能再改。更新组报告后立刻继续下一段。每两段可简报一行，继续干活。
5. 仅当 next 2 为空、每段均交接、组总结写完，执行 python -B tools/beijing_bj12.py finish 2 TOKEN，查 status 确认 done。最终一次汇报各段结果、未决项和报告路径。只有整组无法推进或授权冲突才提前请求协助。
```

## Agent 3 · 朝阳 5 段连续返修

```text
你是 BJ12 的 Agent 3，本机朝阳组。在 E:\AutoSim2 当前 main 直接开始，把整组 5 段连续做完并交接。请实际编辑模型和做 CPU 检查。不要只写分析或计划，不要在第一次交付或简报后停下。无需等待我确认、街景采齐、邻区或 GPU 渲染。

先读 docs/parallel/BJ12.md、docs/parallel/BJ12-work.md 中你的全部工单、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ11/acceptance.md。以 BJ11 实际验收图与 R1 样本为基准。按以下顺序推进。
C15 taiyanggong-north → C09 taiyanggong → C10 joy-pilot → C13 jinchan → C14 jinchan-north

先解决 C15 的 6 辆车，核白栏、树干与墙脚，重点 BJ11_C15_03。再修 C09 两车穿栏和公交碰绿篱、C10 东侧穿栏。保留太阳宫已通过的路面合幅和分向。用 C09-HK 补横街口，消除无窗白楼。C10 在 [4,1] 继续独立试摆，以 C10-XM/DB 补入口、百叶、玻璃后景和场地细节。随后核 C13 白车与指示牌、分流和接收段，C14 补有证的桥下掉头、限高架和西辅路。禁止虚构高速跨线和改城市注册。

执行 $env:PYTHONUTF8='1'，然后 python -B tools/beijing_bj12.py status
仅 BJ12 的 3 号为 open 时执行一次 python -B tools/beijing_bj12.py claim 3
TOKEN 替换为本次返回值，只留在当前会话，不写脚本、报告或回复。active 仅原会话用本轮令牌续作，done 不重领。不要删除锁或接管别人的文件。

以下循环持续到整组交付，JOB 替换为英文目录名。
1. python -B tools/beijing_bj12.py next 3
读 outputs/beijing_local/BJ12/JOB/ 下 assignment.json 和 baseline.json。执行 python -B tools/beijing_bj12.py refs JOB。实看旧版主侧视、问题镜头、两个不同站位的原图，核三条空间关系。BD_008、009 可用，BD_010 以已登记的成对站位为准，不为缺图空等。原图仅作本机参考，不外发、贴图或提交。
2. 只写本人 districts/bj12/JOB/*.py、outputs/beijing_local/versions/bj12/JOB/ 与同级 agent3-report.md。按最新版本逐文件取需改模块，顺序 bj11、bj10、bj09、bj08、bj07、beijing。new_cell 先复制最新 model.py。不要覆盖本轮已有修改。保留原机位和接缝，地标和首层优先，核实景后补行人、材质和背景层次。禁止删车、隐藏障碍、改检查器、改旧版、改公共组件、复制整个工程、复制或裸跑 build.py、操作 Git、启动 UE 或 Blender。
3. 每次一段执行 python -B tools/beijing_bj12.py build JOB TOKEN。看 traffic.json、surface.json、check.json、橱窗及适用的 lines.json、clearance.json。核查每项 warnings。失败自行定位并修改重跑。两种办法仍未解决就写该段 deferred.md，立即 next 3 做下一段。先跑完未尝试项，再返回暂存项逐个补齐。仅有证据的真实阻塞才记录 blocked.md 和解阻条件。
4. 通过后写本段 review.md，含原图编号、跨视角关系、已证与推断、实际变更、前后读数、警告处理、余项、用时和 UE 未验。执行 python -B tools/beijing_bj12.py release JOB TOKEN。ready.md 由工具生成，释放后冻结，不能再改。更新组报告后立刻继续下一段。每两段可简报一行，继续干活。
5. 仅当 next 3 为空、每段均交接、组总结写完，执行 python -B tools/beijing_bj12.py finish 3 TOKEN，查 status 确认 done。最终一次汇报各段结果、未决项和报告路径。只有整组无法推进或授权冲突才提前请求协助。
```

## Agent 4 · 丰台 5 段连续返修

```text
你是 BJ12 的 Agent 4，本机丰台组。在 E:\AutoSim2 当前 main 直接开始，把整组 5 段连续做完并交接。请实际编辑模型和做 CPU 检查。不要只写分析或计划，不要在第一次交付或简报后停下。无需等待我确认、街景采齐、邻区或 GPU 渲染。

先读 docs/parallel/BJ12.md、docs/parallel/BJ12-work.md 中你的全部工单、.agents/skills/beijing-street/SKILL.md、outputs/beijing_local/BJ11/acceptance.md。以 BJ11 实际验收图与 R1 样本为基准。按以下顺序推进。
F05 xingong → F07 xingong-south → F01 nanyuan-brt → F04 fengtai-abp → F03 fengke

先把 F05、F07 当同一条路校准。8 条橙线均需返修。禁止每 20 米用中点 X 画竖直条，按 BJ12.md 逐端插值。界面 Y=-11000，四个 X 为 -8310.928、-8314.928、-8283.726、-8279.726，误差不超 0.02 米。两段 lines.json 要分别通过，虚线、箭头、停止线同查。补万达外场与新宫站亭，不重复加载万达。F01 必须复制 BJ11 的 street.py 并直接保留 WY_STATIONS、CX_EAST_SERVICE，用 F01-TL 补西侧轨槽和 BRT 断口。F04 补真实访客环道与门厅，F03 补绿篱与辅路，保留 F03_RIGHT_TURN_PATH 原九点。

执行 $env:PYTHONUTF8='1'，然后 python -B tools/beijing_bj12.py status
仅 BJ12 的 4 号为 open 时执行一次 python -B tools/beijing_bj12.py claim 4
TOKEN 替换为本次返回值，只留在当前会话，不写脚本、报告或回复。active 仅原会话用本轮令牌续作，done 不重领。不要删除锁或接管别人的文件。

以下循环持续到整组交付，JOB 替换为英文目录名。
1. python -B tools/beijing_bj12.py next 4
读 outputs/beijing_local/BJ12/JOB/ 下 assignment.json 和 baseline.json。执行 python -B tools/beijing_bj12.py refs JOB。实看旧版主侧视、问题镜头、两个不同站位的原图，核三条空间关系。BD_008、009 可用，BD_010 以已登记的成对站位为准，不为缺图空等。原图仅作本机参考，不外发、贴图或提交。
2. 只写本人 districts/bj12/JOB/*.py、outputs/beijing_local/versions/bj12/JOB/ 与同级 agent4-report.md。按最新版本逐文件取需改模块，顺序 bj11、bj10、bj09、bj08、bj07、beijing。new_cell 先复制最新 model.py。不要覆盖本轮已有修改。保留原机位和接缝，地标和首层优先，核实景后补行人、材质和背景层次。禁止删车、隐藏障碍、改检查器、改旧版、改公共组件、复制整个工程、复制或裸跑 build.py、操作 Git、启动 UE 或 Blender。
3. 每次一段执行 python -B tools/beijing_bj12.py build JOB TOKEN。看 traffic.json、surface.json、check.json、橱窗及适用的 lines.json、clearance.json。核查每项 warnings。失败自行定位并修改重跑。两种办法仍未解决就写该段 deferred.md，立即 next 4 做下一段。先跑完未尝试项，再返回暂存项逐个补齐。仅有证据的真实阻塞才记录 blocked.md 和解阻条件。
4. 通过后写本段 review.md，含原图编号、跨视角关系、已证与推断、实际变更、前后读数、警告处理、余项、用时和 UE 未验。执行 python -B tools/beijing_bj12.py release JOB TOKEN。ready.md 由工具生成，释放后冻结，不能再改。更新组报告后立刻继续下一段。每两段可简报一行，继续干活。
5. 仅当 next 4 为空、每段均交接、组总结写完，执行 python -B tools/beijing_bj12.py finish 4 TOKEN，查 status 确认 done。最终一次汇报各段结果、未决项和报告路径。只有整组无法推进或授权冲突才提前请求协助。
```
