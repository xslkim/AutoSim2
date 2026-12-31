# 北京六段仿真 01
## 当前版本

从 [City5 使用说明](city5/README.md) 开始。双击 [city5/start.cmd](city5/start.cmd) 以街景时点配置进入南苑路和义南站。已有本地数据时可直接打开[六段道路对照页](../../outputs/beijing_sim/01/lab/city5/index.html)。

仓库保存运行、组装和测试工具。UE 生成资产、街景原图、模型原件和视频按仓库规则留在本机。单独克隆代码后需恢复相应本地数据。

| 入口 | 用途 |
| --- | --- |
| [city5](city5/README.md) | 六段车流、专业车型、铰接公交和行人动画 |
| [fleet4](fleet4/README.md) | 腾讯与 Meshy 三组样车的对照 |
| [car_lab](car_lab/README.md) | 车漆、车牌和近景试验 |
| [start.cmd](start.cmd) | 基础版，保留原始交通和光照回归路径 |

## 基础版

从 E:\AutoSim2 运行。双击 start.cmd 进入 H03。也可以在 PowerShell 运行以下命令选择路段。首次启动时等 UE 完成预热，窗口显示前视画面、时间和车速。行驶键释放制动。暂停后可以单步，复位后停在第 0 帧。每段到达终点后自动退出 UE，窗口保留末帧。

~~~powershell
Set-Location E:\AutoSim2
$b = "tools/beijing_sim01"
python -B "$b/live.py" H03 --density busy --seed 5901
python -B "$b/live.py" F01 --density normal --seed 5901 --width 1920
~~~

## 依赖与回退

- 使用现有 UE 5.9 Win64 工程及 Python 编辑器插件、D3D12、SM6、NVIDIA 驱动与 nvidia-smi。引擎路径可以用 UE_EDITOR_CMD 环境变量指定。宿主机 Python 3.12 使用 NumPy、OpenCV、Pillow、SciPy、Tk。视频使用 FFmpeg 与 ffprobe。网页离线可直接打开。自动浏览检查使用本机 Edge 和 Playwright，可设置 PLAYWRIGHT_ROOT 指向 Playwright 包。
- 入口用临时 Entry 世界，只读引用第五轮正式 Mesh 与 A1 材质。每段独立加载，关闭即释放启动参数、曝光、灯光和材质实例。没有保存 Entry、改启动地图或改 DefaultEngine.ini。关闭本入口后按原方式打开 AutoSim2City 即可。不要把第五轮生成脚本用作本轮入口。
- 已有本机资产可直接使用。以下前四条用于缺少生成数据时的重建。第 2 条用 Blender 做网格预处理，画面全部来自 UE。导入器只写入 BJ13Sim01/Vehicles，对已有包校验并复用。若变更网格结构需新建版本目录，避免误用缓存。

~~~powershell
python -B "$b/sources.py"
& "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" --background --factory-startup --python "$b/fleet.py"
python -B "$b/survey.py"
python -B "$b/run.py" import --hw
~~~

## 分组复跑

工具默认读写 outputs/beijing_sim/01。以下整套命令会刷新本轮相应结果。试跑可使用单独路径，例如最后的 lab/try。日志在 logs，每次新增时间戳。硬件性能测试请串行运行并避免同时占用显卡。

~~~powershell
python -B "$b/run.py" ab --out ab --width 1280 --warm 64
python -B "$b/run.py" ab H03 F01 --hw --out hardware --width 1280 --warm 80
python -B "$b/run.py" check --hw --width 1280 --out check --warm 64
python -B "$b/run.py" calibrate F01 C09 --hw --width 1280 --out check --warm 64
python -B "$b/run.py" mainview H03 F01 --hw --out mainview --warm 96
python -B "$b/lighting.py"
python -B "$b/visibility.py"
python -B "$b/test_sim.py"
python -B "$b/variation.py"
python -B "$b/run.py" film --hw --out film --warm 96
python -B "$b/run.py" bench --hw --out bench --warm 96
python -B "$b/run.py" stream --hw --out stream --warm 96 --frames 180
python -B "$b/run.py" pipe --hw --out pipe --warm 96 --frames 180
python -B "$b/run.py" bench H03 F01 --hw --out stop --event stop --warm 96
python -B "$b/run.py" replay --hw --out replay --warm 96
python -B "$b/live.py" H03 --test
python -B "$b/png_tail.py" film check ab hardware bench stream pipe stop replay mainview
python -B "$b/movie.py"
python -B "$b/labels.py"
python -B "$b/audit.py"
python -B "$b/dataset.py"
python -B "$b/publish.py"
python -B "$b/report.py"
node "$b/webtest.cjs"
python -B "$b/run.py" film F01 --hw --out lab/try --density normal --seed 5902 --frames 90
~~~

- 可选代码依次为 H03、F01、H01、H02、H06、C09。省略则跑全部。除单向 H02 外，可用 --reverse 把相机换到现有对向车上，仅用于来向复测。制动对照使用正向标准自车。--width 指图像宽度。--frames 上限为本段时长。--warm 指每台相机的预热调用数。
- routes.py 内定义平峰基础位置和繁忙附加位置。traffic.py 中 World.step 每次推进 1/30 秒。survey 文件来自原始三角面投影，正 s 沿原 Run04_F1 到 F4，正 d 向右。改变模型、种子或位置后需要再跑几何回归。field.json 是本机实景人工读数。旧素材不进入视频。
- dataset.py 提供算法读取入口。Drive 类按路段帧号读取 RGB、内参、ENU 转相机矩阵和逐对象状态，未抽取辅助通道的帧返回 aux=None。read_latest 读取正在发布的图像和对应状态。可在仓库根目录用以下示例。

~~~python
from tools.beijing_sim01.dataset import Drive, read_latest
clip = Drive('H03')
frame = clip[80]
print(frame['rgb'].shape, frame['state']['t'], frame['K'])
print(frame['aux']['depth_m'].shape, frame['aux']['foreground_valid'].sum())
latest = read_latest('outputs/beijing_sim/01/pipe/H03')
~~~

- film 是全量 RGB、轨迹与相机。bench 每帧渲染，预热与末帧落盘。stream 额外同步交付三个轮换缓冲 BMP 及 status.json，外部消费者读取其中 rgb 和 frame 后再次核对 n，若已更新则重试。pipe 使用最多三个在途任务和四个轮转文件，通过完成回调按帧号发布。外部消费者如果读慢了会错过先前帧，可从 film 逐帧离线读。不能将输出吞吐视为无延迟的闭环。实时入口 live 接受目录中的 control.json，用同目录临时文件原子替换，字段 action 取 run、brake、pause、step、reset、quit，nonce 每次递增。内置客户端实现见 live.py。未提供网络服务。
- replay 从 film 读已经运行过的轨迹，在帧号 0、30、80、140、199、235 和末帧取有效帧，重放求深度、掩码和投影。档位、种子和分辨率必须与原片相同。png_tail.py 仅移除引擎导出 PNG 的 IEND 之后多余缓冲字节。movie.py 校验原帧顺序、逐帧解码和时间戳。
