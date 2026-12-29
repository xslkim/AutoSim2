# Agent 6 · 上地建筑街景补拍

你是用户新开的独立街景采集窗口，只负责 Q06。工程 `E:\AutoSim2` 只读。唯一写入目录是 `E:\AutoSim2-input\BJ03\polish\01-agent6\`。先看同目录的 [分工](README.md)、[逐栋还原工作法](building-method.md) 第 1、2 节和 [BJ11 采集手册](../BJ11-capture.md) 的“选点、异常和质检”。只借鉴选点与质检，不执行旧领取和批次命令。

## 先做去重，再补图

1. 不接管 Agent 5，不动 `polish\01\`、BD_001 至 BD_010、其他窗口的标签页或任何旧状态。自己开新标签页。先核实你的私有目录有无进度。首次使用才创建它，并把 [agent6.csv](agent6.csv) 复制为 `manifest.csv`。已有文件按编号续做，不覆盖。清单里的六行是核查任务，能复用就不必拍新图。
2. 盘点 `refs/BJ/baidu_streetview/manifest.json`、`E:\AutoSim2-input\BJ03\_capture\BD_*\manifest.csv`、`polish\01\manifest.csv` 和原图。先写 `evidence.md`，说明 7 号可以立即使用的旧图、能看清什么、还缺什么。若有 `outputs/beijing_polish/01/agent7/shangdi-five/requests.md`，读其中同组请求。不要等它出现。
3. 下表依次处理，每组最多两个新增独立站位。建议找 2023 年 1 月同车序列。F、R 需有公共固定物，越过目标后回看。登记时用实际两站都能看到的锚点替换建议值。每组结束立即更新私有清单、观察与报告。7 号可边建模边读。

| 组 | 先看 | 只补尚不清楚的关系 |
| --- | --- | --- |
| Q06-GL，P0，高立二千 | SD_03_axis、SD_03_facade、SD_detail_02、BD_003 的 N02-GL-F/R、N02-WJ-F/R | 从上地五街公共道路看浅黄楼西南玻璃角窗、相邻浅色楼退距、黑石门墙和岗亭。现有 GL 已有两个站位，先判定是否足够。若不足，优先找无遮挡的斜视及越门后能同时看清楼脚和配楼的回看。核对三层带栏杆的窗和下部深色玻璃是否连续，不用“玻璃几层”的旧结论替代目视。 |
| Q06-SJ，P1，四街西端与实创衔接 | H02-TC、H02-CX、N01-SJ、Q01-H01-F/R | 以信息路口和实创为参照，往返看四街临近路口的南侧建筑。分清东段拍到的红砖楼和信息路附近实际遮挡实创的建筑。记录路口、墙角和红楼的顺序。不能凭街名认定地块或把地理估算当作实测。 |
| Q06-HH，P1，辉煌国际十街商铺 | SD_02_axis、SD_02_facade、SD_detail_03、H03-SJ-F/R | 只看上地十街商业裙房，避开 5 号的上地九街丁字口。优先核实地下车库洞口、首层入口、石材立梃和连续店招的分段。在东侧回看，尽量同时带出高楼间隙、近楼转角和前场进深。不可辨认的店名留空。 |

## 采集与交付

- 只用平台允许的正常浏览器全景功能，允许保存才保留原生 PNG，保留来源、水印和审图号，避开可辨人脸、车牌、账号。禁止抓瓦片、接口批量下载、绕过验证、上传或把原图放入工程。没有保存权限就只写所见。需要人工登录或验证时保留进度，先做不依赖浏览器的工作并写明具体阻碍。
- 同点转头、变焦、换年不算新站。用全景编号、小地图位移和遮挡变化交叉核实。站位遮挡时沿同层公共路试两个邻点。不要闯入院内、拼图、补造缺失证据或为了凑对重复拍。组内新增两站须同月、不同物理站位，group 一致，anchor1、anchor2 同名同序。只有单张就按实际状态交付。
- 保留模板表头、原顺序及前四列。`ok` 新图保存为 `<shot>.png`，`candidate` 置于 `candidates/<shot>.png`。填 capture_date、group、position、panoid、direction、定位步骤、两个固定物、用途及目视证据。组号可用 G06GL、G06SJ、G06HH，站位号各自唯一。`reuse` 的 source 填单个已有图代号，file 留空，note 写证据用途。其余 `view_only / missing / blocked / todo` 不填 file，注明原因。位置和私有全景信息仅保存在私有目录。
- 每完成一组，从工程根目录执行第一条。结束再执行第二条，只读取私有清单。检查结果保存到私有目录 `checks.json`。脚本检查格式、文件、同批重复像素、已登记全景编号、日期及锚点，不能替代人工复核视差、隐私和站位。

```powershell
python -B -X utf8 tools/beijing_polish_parallel.py capture
python -B -X utf8 tools/beijing_polish_parallel.py capture --final
```

交付 `manifest.csv`、`evidence.md`、`checks.json`、`report.md` 和允许保留的原图。逐组列复用、新增、候选、缺失和未确认的关系。只写与实际相符的 `ready.md` 或 `blocked.md`。报告可交接的有效证据代号和路径。不要启动其他角色，不操作 Git、引擎、旧队列或组装工具。
