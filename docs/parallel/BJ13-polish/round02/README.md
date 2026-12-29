# 北京街段第二轮 · 2–7 号任务与启动词

[逐窗口复制提示词](start.html) · [上轮 30 组实景对照](../../../../outputs/beijing_polish/01/agent1/review/index.html) · [复核记录](../../../../outputs/beijing_polish/01/agent1/review/report.md) · [逐栋方法](../building-method.md)

由用户手动启动六个窗口。建议先粘贴 5、6 号，再发 2、3、4、7 号，全部并行。第二轮采用各自新目录，上轮交付只读。第一轮 README 的启动命令不用于本轮。单独的启动页只复制文本。

## 先看这些差距

| 地点 | 最影响辨识度的差距 | 交给谁 | 复核重点 |
| --- | --- | --- | --- |
| 清河站 | 站亭落在错误柱跨前，白栏的远近与实景不同，广场过空 | 2 建模、6 补拍 | 同一亭体和灯杆在正反向是否同时对齐，雨篷不能掩盖桥上遮挡 |
| 凯德 | 近看黑屏与首层过暗，回看裙房与双塔轮廓错位 | 3 建模、5 补拍 | 门厅进深、大屏边框、两塔之间的空隙和辅路退距 |
| 和义农场 | 站棚靠得太近，天桥两侧的梯道、信号杆、白栏关系有疑问 | 4 建模、5 补拍 | 先分清哪一幅路及桥的哪一侧，再判桥梯方向 |
| 高立二千 | 灰楼贴镜头，弧形裙房不明显，黄楼西墙偏窄，门前铺装单一 | 7 建模、6 复核 | 从西驶入和从东回望，窗、屋顶、门墙与门岗的遮挡顺序 |
| 辉煌国际 | 商业裙房过于连续，停车场退界和两塔天空缝不足 | 6 补证交 1 | 两端都能看清入口与停车前场才调进深 |
| 实创、四街、九街 | 实创入口树列与灯笼、四街红楼基座与信号杆、九街街角首层和栏端仍有差距 | 1 保留 | 不并入 7 号五街模块。九街地面转向须有路面证据 |

1 号保留联合道路、原层树车、跨地块修改、碰撞及引擎验收。特别核对五街带车试线、太阳宫北界、凯德遮挡、清河站 road 与 greenery 分批装配、南苑路分幅及虚拟阴影警告。上一轮正式对照中的 6 个登记机位和 16 个补拍诊断视角作为四处主对照，另保留其余 21 个原机位做回归。下一次用 01 候选和 02 候选在同一光照、交通、镜头下比较，实景保持本机引用。真人辨识待测。

## 六段独立提示词

### [Agent 2 · 清河站西广场](agent2.md)

```text
你是 Agent 2，接第二轮清河站西广场精修。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent2.md，按此单直接执行。把公交站亭、灯杆、护栏与站房的相对位置对准，再修雨篷厚度、斜柱和门厅暗部。站亭属于 build_greenery，按任务书与建筑一起验证。只写 outputs/beijing_polish/02/agent2/shangdi-hub/。从 01 的 detail04 副本实改，交付可运行源码和前后 CPU 对照，不等补拍。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```

### [Agent 3 · 太阳宫凯德](agent3.md)

```text
你是 Agent 3，接第二轮太阳宫凯德精修。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent3.md，按此单直接执行。用两张反向街景锁定玻璃转角、后方双塔和屏幕比例，再细做双层柱廊、入口和真实进深的商铺。保留公交与遮挡。只写 outputs/beijing_polish/02/agent3/taiyanggong/。从 01 的 detail03 副本实改，交付可运行源码和前后 CPU 对照，不等补拍。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```

### [Agent 4 · 和义农场 BRT](agent4.md)

```text
你是 Agent 4，接第二轮和义农场 BRT精修。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent4.md，按此单直接执行。先打开上次交接后到的 Q01-F01-F/R，确认分幅、行向和桥梯左右，再修站棚占幅、天桥梯道、入口与桥前横杆。只写 outputs/beijing_polish/02/agent4/nanyuan-brt/。从 01 的 detail03 副本实改，交付可运行源码和前后 CPU 对照，不等补拍。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```

### [Agent 5 · 朝阳、丰台定向补拍](agent5.md)

```text
你是 Agent 5，接第二轮朝阳、丰台定向补拍。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent5.md，按此单直接执行。先查和义农场桥北分幅与西侧售票亭，再查太阳宫凯德转角和柱廊后入口。每组先复用，缺证再用百度地图正常街景补拍，交给 3、4 号。只写 E:\AutoSim2-input\BJ03\polish\02-agent5\。用自己的新标签页，每组随做随交，保留来源与水印。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```

### [Agent 6 · 海淀定向补拍](agent6.md)

```text
你是 Agent 6，接第二轮海淀定向补拍。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent6.md，按此单直接执行。优先查清河站亭、护栏与桥下门厅，再查辉煌国际停车前场和双塔空隙。五街先用已有图复核昊海和高立二千的遮挡。按缺口补拍，交给 2、7、1 号。只写 E:\AutoSim2-input\BJ03\polish\02-agent6\。用自己的新标签页，每组随做随交，保留来源与水印。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```

### [Agent 7 · 高立二千与昊海大厦](agent7.md)

```text
你是 Agent 7，接第二轮高立二千与昊海大厦精修。在 E:\AutoSim2 当前 main 先读 docs/parallel/BJ13-polish/round02/agent7.md，按此单直接执行。优先对准昊海灰楼的退距、弧形裙房与高立二千西墙露出量，再修角窗、门岗、伸缩门和门前铺装。不要把昊海门墙归给高立二千。只写 outputs/beijing_polish/02/agent7/shangdi-five/。从 01 的 polish03 副本实改，交付可运行源码和前后 CPU 对照，不等补拍。不覆盖旧成果，不做 Git 写操作，不启动 Blender、UE 或其他 Agent。
```
