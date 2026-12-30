# BJ13 六段精修和交通模型资源

三至五轮均在实创大厦、辉煌国际、五街六街、清河站、太阳宫、南苑路原有边界内工作。以下区分生产版本、候选和单独测试，避免把交接时间不同的资产混在一起。

| 轮次 | 源码 | 本机验收 |
| --- | --- | --- |
| [第三轮](round03/README.md) | [建筑覆盖](../../../districts/polish03)和[联检工具](../../../tools/beijing_polish_sources/03) | [四段复核](../../../outputs/beijing_polish/03/agent1/report.md) |
| [第四轮](round04/README.md) | [两楼及已接收建筑](../../../districts/polish04/agent1)和[六段组装](../../../tools/beijing_polish_sources/04) | [六段合并与复拍](../../../outputs/beijing_polish/04/agent1/report.md) |
| [第五轮](round05/README.md) | [两楼和公共层](../../../districts/polish05/agent1/source)与[机位和检查程序](../../../tools/beijing_polish_sources/05) | [正式报告](../../../outputs/beijing_polish/05/agent1/report.md) · [实景对比](../../../outputs/beijing_polish/05/agent1/index.html) · [无提示盲测](../../../outputs/beijing_polish/05/agent1/blind.html) |
| 第五轮补交 | [四段独立候选](../../../districts/polish05/agent1/recheck-final01/accepted) | [独立补验](../../../outputs/beijing_polish/05/agent1/recheck-final01/report.md) |

第五轮正式版中，H01、H03 使用第五轮的两楼模型，另四段沿用第四轮验收主体并应用第五轮公共层。四个迟交件中的 `accepted` 目录表示补验所读的快照。它们尚未进入第五轮正式镜头。和义的接触网与桥梯侧墙需要复核。真人三秒辨识度仍待测。

## 源码与数据恢复

[固定清单](../../../tools/beijing_polish_sources/sources.json)按原输出相对路径、Git 文件、SHA-256 保存。归档源码按原路径运行，避免移动后改变工程根目录和层次优先级。命令从项目根目录执行。

```powershell
python -B tools/beijing_polish_sources/materialize.py
python -B tools/beijing_polish_sources/materialize.py --install
```

第一行仅复核。第二行只向 `outputs/beijing_polish` 补入缺失文件，如已存在内容不同则在写入前停止。加 `--traffic-only` 可仅恢复交通库。原图、定位、签名、验收页面、CPU 包、UE Content 及历次生成结果按[项目备份说明](../../resources.md)从私有快照恢复。仅有 Git 时可取回公开源码及交通原型，不能重建私有实景对照。轮次内的报告链接与旧工单路径均以恢复后的目录为准。

## 交通模型

- [48 份 CC0 原件](../../../assets/street/BJ13-traffic-v01)对应 16 个原型、每个三档，原始许可和文件来源见[资产清单](../../../tools/beijing_traffic/catalogue.json)。[工具](../../../tools/beijing_traffic)包含轮组、骨骼、骑行、出租车、生成试样及 UE 导入处理。
- [本地交互库](../../../outputs/beijing_polish/05/agent1/traffic-library/index.html)含加做的三款组合，共 19 款。[试验页](../../../outputs/beijing_polish/05/agent1/traffic-library/test.html)保留 51 人车次的四段独立短轨迹。UE 试导入七类中精度样件，尚未完成 UE 运行时控制器与光影联检。
- [复建流程](../../../tools/beijing_traffic/README.md)在恢复后的 `outputs/beijing_polish/05/agent1/traffic-library` 内运行。网页无需联网。外部生成与购买均为备选。
- [街段拍摄脚本](../../../tools/beijing_traffic_street.py)只读第五轮的 core 和 context。有轨迹的镜头只替换原有交通批次，未带入测试地板。成片是独立回看，不能作为正式验收图。拍摄计划见本机 `outputs/beijing_show/polish05/agent1/street-film/shots.json`，用 Blender 后台参数 `--python tools/beijing_traffic_street.py -- <计划路径> preview` 先看首、中、尾帧，改为 `full` 出完整序列。
