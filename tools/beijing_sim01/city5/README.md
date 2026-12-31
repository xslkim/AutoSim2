# City5 北京六段动态交通

以项目根目录为工作目录，在 Windows 上用 UE 5.9 加载第五轮六段道路。运行时临时组装 Entry 场景，退出后不改变默认地图。运行环境见[基础版依赖](../README.md)。

## 运行与切换

双击 [start.cmd](start.cmd) 默认进入 F01。以下命令分别进入两个样板。界面支持暂停、单步、复位、制动和恢复行驶。

~~~powershell
python -B tools/beijing_sim01/live.py F01 --city5 --density survey --seed 5901 --width 1280
python -B tools/beijing_sim01/live.py H03 --city5 --density busy --seed 5901 --width 1280
~~~

| 参数 | 含义 |
| --- | --- |
| H03、F01、H01、H02、H06、C09 | 辉煌国际、南苑路和义南站、实创大厦、上地五街六街、清河站、太阳宫凯德 |
| survey | 按本机登记街景的可见车辆和停车范围调整初始位置 |
| normal、busy | 普通及较繁忙流量，六段连播使用 busy |
| --seed | 固定车辆分配和相位，交付使用 5901 |

街景是单个时点的参考。新能源占比、车型分配和站点停留时间属于仿真参数。公交由腾讯客车网格改装，前后两节与折棚独立转动。行人使用两套生成角色的步行姿态和既有行人资产。场景按每秒 30 个固定步长推进。

## 本地数据

Git 保存工具，以下数据由本机备份恢复。使用原有模型和录像时不需要访问 Meshy 或提供密钥。

- 项目内的 outputs/beijing_sim/01 保留车辆、道路调查、标定、日志和测试数据。lab/city5 下的 S01 和 S02 保存网格与 UE 资产索引，lab/fleet4 下保存复用车辆的索引。
- ue/AutoSim2City/Content/CityGen 下需要 A1、BJ13Polish05/Agent1 和 BJ13Sim01。项目渲染设置位于本机的 Config/DefaultEngine.ini。
- outputs/beijing_show/polish05/agent1 和 outputs/beijing_polish/05/agent1 提供第五轮道路描述、原有交通源和对照资料。调查工具还引用 outputs/beijing_local/versions/polish05/agent1/after。
- 本机网页使用项目内 refs 以及项目同级 AutoSim2-input 目录中的登记照片。保持原相对路径和水印。照片仅供本机核对。

## 回归与采集

[world.py](world.py) 在 [基础交通模型](../traffic.py) 上分配车型、调整路段和计算铰接角。[actors5.py](actors5.py) 负责在 UE 内替换车体、应用车漆和号牌、更新车轮和行人姿态。逐帧记录的 asset 字段表示实际替换后的资产，model 是基础模型名。

以下命令在新目录采集，重复使用时另取输出目录。完整录盘会保留每帧 BMP，磁盘写入明显影响吞吐。

~~~powershell
$b = "tools/beijing_sim01"
python -B "$b/run.py" pipe H03 F01 --city5 --hw --density survey --warm 96 --record --out lab/city5/new-survey
python -B "$b/run.py" bench --city5 --hw --warm 96 --frames 180 --out lab/city5/new-bench
python -B "$b/run.py" pipe --city5 --hw --warm 96 --frames 180 --out lab/city5/new-rgb
~~~

[verify5.py](verify5.py) 在宿主机执行六段、五种组合的几何与行为检查，并在已有轨迹时逐帧比对。运行会更新 lab/city5 中的 checks.json、inventory.json 和 joint.json。replay 读取 drives 下较繁忙档的固定轨迹。测量、编码和发布工具同样使用固定交付路径，完整命令与结果见[实测报告](../../../outputs/beijing_sim/01/lab/city5/report.md)。

- [视频和街景对照](../../../outputs/beijing_sim/01/lab/city5/index.html)
- [传感器和标注](../../../outputs/beijing_sim/01/lab/city5/sensors.html)
- [腾讯 TAD Sim 车型源](https://github.com/Tencent/TAD_Sim/tree/d9437bd130e55e087e8933d31dc53a36d68e3577/simcore/sensors/display/Content/Art/Library/Vehicle)

模型生成工具 people.py 与上轮的 meshy.py 可能消耗积分。它们不属于日常启动、回归或备份恢复流程。
