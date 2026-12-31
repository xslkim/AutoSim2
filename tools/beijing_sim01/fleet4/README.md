# AutoSim2 北京车辆实测

[查看同机位对照](../../../outputs/beijing_sim/01/lab/fleet4/index.html) · [启动辉煌国际](start.cmd) · [启动南苑路](nanyuan.cmd)

本机使用 UE 5.9 编辑器、RTX 5090、D3D12、Lumen 硬件光追和前视 SceneCapture2D。所有正式道路、旧验收文件和默认地图保持原样。只在临时 Entry 场景中装载。新车位于 /Game/CityGen/BJ13Sim01/Fleet4V02 与 Fleet4V03。旧车辆开关 --coachwork 仍可用。

## 如何复看

在 E:/AutoSim2 打开 PowerShell。也可双击本目录的两个 cmd。命令行支持选择试验车队。stock 使用上一轮改模，tad 使用腾讯开源仿真资产，meshy 使用生成后修整的三辆车，select 组合使用 TAD Sim 汉 EV、荣威 MARVEL X 和 Meshy 福田风格公交。所有版本的背景车沿用上轮成果。

~~~powershell
Set-Location E:/AutoSim2
$b = 'tools/beijing_sim01'
$c = "$b/fleet4"
python -B "$b/live.py" H03 --fleet select --series V03 --width 1920
python -B "$b/live.py" F01 --fleet select --series V03 --width 1920
~~~

选用组合经过双路段交互命令测试。窗口随屏幕缩放，传感器保持指定分辨率。显示窗口同步回读图像，速度和异步交付基准不同。运行环境依赖当前本机项目的上轮导入资产、街景工程及对应版本的 UE 编辑器。用户无需登录 Meshy 即可运行。

## 资产来源及修改

- 腾讯 [TAD Sim 车辆目录](https://github.com/Tencent/TAD_Sim/tree/d9437bd130e55e087e8933d31dc53a36d68e3577/simcore/sensors/display/Content/Art/Library/Vehicle) 中的 BYD2、DaZhong_Marvel、Bus_B。下载原件保存在 raw/Unpack，Git LFS 内容逐项比对发布方散列。引擎在单独的解包项目导出 FBX 和材质贴图。首次 NullRHI 启动失败，切到离屏 D3D12 后完成。原仓库版权和第三方清单见 [LICENSE](https://github.com/Tencent/TAD_Sim/blob/d9437bd130e55e087e8933d31dc53a36d68e3577/LICENSE) 以及交付目录 raw/TAD_LICENSE.txt。驾驶员来自本项目上一轮 Tevy 车辆库。这里只做本机仿真实验，正式分发和训练用途需要另核对第三方资产、品牌及素材适用条款。
- Meshy 7.5 采用[文字生成三维模型](https://docs.meshy.ai/en/api/v2/text-to-3d)，使用 4K PBR 纹理，目标 155000 面。只提交英文车型描述，无街景、项目图或本地模型上传。meshy/tasks.json 记录请求、任务编号和每笔消耗，四个任务各 30 积分，共 120，调用前后余额 406 和 286。首轮 bus.glb 是四个相互独立的展示面，检验后弃用。补试 urban.glb 得到连贯车体和内饰。轿车合并的前轮及公交与底盘相连的轮子通过空间与连通性分离。全程未购买外部模型，复现使用已落盘的 GLB。meshy.py 单独运行会要求输入凭据及操作，生成不属于本地复现流程。
- 三个车型统一了轮轴方向、接地半径、前后轴距、车身中心、接近实车尺寸的外形和合成新能源号牌。对比使用统一保守包围盒，物理行驶逻辑不依赖资产来源。以[汉 EV 规格](https://www.byd.com/content/dam/byd-site/us/product/han/HAN-EV-2022-Flyer-AWD-EN.pdf)、[荣威 MARVEL X 实拍和参数](https://www.xchuxing.com/article/17820)和[福田 BJ6123EVCA 参数](https://m.chinabuses.com/product/buses/9543.html)为尺寸参考。名义车长和轴距分别为 4.995 / 2.920、4.678 / 2.800 和 12.000 / 5.800 米。后视镜、牌照和灯具会使网格包围盒略大。模型没有经过原厂 CAD 核验。
- 三轮实机改模中，第一轮检出 Meshy 乘用车尾灯按三角面发光、专业汉 EV 前灯过白。第二轮通过射线求交让独立灯带贴合外壳，重做灯腔和驾驶员，增加公交窗面、百叶和电子牌。第三轮校正专业 SUV 的灯带高度和公交涂装。V03 只替换专业 SUV 及公交，余下沿用 V02。汉 EV 专业底模从约 150 万三角面降至带驾驶员约 40 万。实际网格和静止接地误差见 models.json。个别网格有退化三角形或切线提示，玻璃反射、树影有时域噪声。
- 本次每段置入三辆动态样车。H03 保留原有车道，把一个对向车位配置为公交会车测试。F01 用新公交替换北向进站车辆。使用 12 米级单车身进行受控测试。[北京快速公交 1 号线](https://zh.wikipedia.org/wiki/北京快速公交1号线) 的 18 米铰接车、专用门位、架线等尚未复现。TAD Sim 公交为中车车体改涂，Meshy 公交为福田风格，局部文字、品牌标识、车窗边缘和司机手势仍有误差。Meshy SUV 和汉 EV 的深色玻璃没有可透视的独立内饰。未将试验车队替换为六段默认配置。

## 实测

两段各四个版本，均为 1080p 的 450 次连续场景捕获，固定 1/30 秒，种子 5901，busy 配置。相机安装位置相对自车前移 0.7 米，高 1.47 米，俯仰 -1.3°。水平视场为 H03 96°、F01 89°。四版逐帧交通状态、光照、曝光、相机和 CVar 相符。检查全部 3600 帧的顺序和解码帧，视频为正常速度 H.264，无调色、变速或补帧。原始帧及逐帧状态位于 take/stock、take/meshy、final/tad、final/select，preview 和 take/tad 为开发中间版。每个目录均有 camera.json、frames.jsonl、delivery.json 及 timing.json。

| 路段 | 自车均速 | 场景渲染 | 异步 RGB 交付 | RGB 步时中位 / P95 | 交付延迟 P95 | 选用组合全量存盘 |
|---|---:|---:|---:|---:|---:|---:|
| 辉煌国际 | 24.22 km/h | 73.41 FPS | 41.83 FPS | 22.40 / 27.78 ms | 83.10 ms | 16.77 FPS |
| 南苑路 | 34.90 km/h | 92.02 FPS | 40.21 FPS | 20.39 / 46.05 ms | 86.96 ms | 12.13 FPS |

预热 96 帧，独立渲染 300 帧，异步 RGB 180 帧，系统峰值显存约 10.2 GiB。短测 RGB 零漏交，尚未加入算法推理。按每帧持续保存 BMP 的录制路径明显变慢，不能视为稳定的实时写盘能力。详见 perf.json。软件的 live 同步控制路径不等于 RGB 异步基准。

checks.json 记录两段各 450 步的复跑和自车制动测试。二维有向包围盒结合高度检测，未检出参与者相撞和越出采样行驶区域。自车制动后，后车累计行驶距离由 97.99 / 146.58 米下降到 25.36 / 46.32 米，最近车距 2.09 / 2.20 米。H03 的标线栅格在第 186、396 帧触发复核，均为横向人行道区域，过街人已离开对应车道。此项不能替代连续碰撞体或交通法规验收。交通为运动学交互模型，车轮角度由累计行程驱动，车辆几何体未开启 Chaos 刚体碰撞。

另在 F01 独立布置静态定距标定，名义距离由相机至目标名义车尾，保持各版车身中心一致。27 张原始 PNG 及每张的状态保存在 calibration。初次检查时独立静帧未跟随动态流程切换硬件追踪，已补齐运行时开关并重新拍摄全部 27 张。网页采用 calibration 中 r.Lumen.HardwareRayTracing=1 的结果，ranges 为未采用的早期试验。15 米的 9 个工况另有深度 EXR、实例及类别 PNG、调色板与编号表。深度取 EXR 红通道，厘米，沿相机光轴。透明件的深度与不透明实例轮廓可能不同。这些是独立的校验样本，不对应动态视频的真值。动态四版本共用帧状态 ID，按版本和模型表确定实际网格。

另按选用组合的实际行驶状态在 UE 重放 900 帧，在两个路段各取 11 帧。replay 下有 RGB、深度、语义、实例、框与状态，sensors.html 可逐张查看，sensors.json 收录每帧误差。重放图与成片原始输入按 8 位 RGB 计算，逐帧平均绝对差为 0.21 到 1.17。投影校验要求车辆八角点均在相机前方，且轮廓可见像素至少 100。在 43 个满足条件的样车观测中，实例像素均落在共同包围盒的二维投影范围内，边缘容差 2 像素。此项仅校验包含关系。未逐像素核验玻璃、遮挡边缘或实例边界精度，不应将独立重放标签直接当作编码视频逐像素真值。

## 本地重跑

使用新的输出子目录，避免覆盖已交付对照。完整保留一条 15 秒 1080p 的 BMP 序列约需 3.5 GiB。

~~~powershell
Set-Location E:/AutoSim2
$b = 'tools/beijing_sim01'
$c = "$b/fleet4"
$run = 'lab/fleet4/repeat-' + (Get-Date -Format yyyyMMdd-HHmmss)
foreach ($v in @('stock','tad','meshy','select')) {
  python -B "$b/run.py" pipe H03 F01 --hw --fleet $v --series V03 --warm 96 --frames 450 --record --out "$run/$v"
}
python -B "$b/run.py" replay H03 F01 --hw --fleet select --series V03 --warm 96 --frames 450 --out "$run/replay"
python -B "$b/run.py" fleet-stills F01 --hw --series V03 --warm 64 --out "$run/calibration"
python -B "$b/run.py" bench H03 F01 --hw --fleet select --series V03 --warm 96 --frames 300 --out "$run/render"
python -B "$b/run.py" pipe H03 F01 --hw --fleet select --series V03 --warm 96 --frames 180 --out "$run/rgb"
python -B "$b/live.py" H03 --fleet select --series V03 --width 1920 --test
python -B "$b/live.py" F01 --fleet select --series V03 --width 1920 --test
~~~

以下为资产管线说明。当前机器已完成导入，无须再运行。网格改动需使用新版本目录，避免使用过期的导入缓存。source.py 按 raw/tad.json 固定版本，Unpack 是隔离的临时解包项目。V02 中未改动的四种车身供 V03 复用。Python 依赖见本目录，meshoptimizer 和诊断工具 moderngl 已安装在输出 vendor 下。

~~~powershell
$m = 'outputs/beijing_sim/01/lab/fleet4'
python -B "$c/source.py"
$exe = 'C:/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$pr = (Resolve-Path "$m/raw/Unpack/Unpack.uproject").Path
$script = (Resolve-Path "$c/export.py").Path
& $exe $pr /Engine/Maps/Entry "-ExecutePythonScript=$script" -RenderOffscreen -d3d12 -unattended -NoSound -nop4 -nosplash -DDC=InstalledNoZenLocalFallback -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False
& 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe' --background --factory-startup --python-exit-code 1 --python "$c/extract.py"
python -B "$c/viz.py"
python -B "$c/build.py" V02
python -B "$b/run.py" fleet-import --hw --series V02 --out "$run/install02"
python -B "$c/build.py" V03
python -B "$b/run.py" fleet-import --hw --series V03 --out "$run/install03"
~~~

校验和网页脚本默认读取本次交付的固定目录。

~~~powershell
python -B "$c/verify.py"
python -B "$c/movies.py"
python -B "$c/sensors.py"
python -B "$c/publish.py"
node "$c/webtest.cjs"
~~~
