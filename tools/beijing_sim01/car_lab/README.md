# 近车资产试验

[打开车辆对照](../../../outputs/beijing_sim/01/lab/car-review/index.html)　[辉煌国际](../../../outputs/beijing_sim/01/lab/car-review/H03-pilot.mp4)　[南苑路](../../../outputs/beijing_sim/01/lab/car-review/F01-pilot.mp4)

## 如何看结果

通过本目录 start.cmd 启动 H03。试验开关为 --coachwork，默认关闭，上一轮成片与交通配置不变。建议先看白色旅行车第 30 帧，再看蓝色轿车第 30 帧、公交第 80 帧及对向车辆第 140 帧。在本机 UE 里按下列命令切换。

~~~powershell
Set-Location E:/AutoSim2
$b = 'tools/beijing_sim01'
python -B "$b/live.py" H03 --coachwork --width 1920
python -B "$b/live.py" F01 --coachwork --width 1920
python -B "$b/live.py" H03
~~~

## 做了哪些验证

对原有 5 种车身进行三轮本地改模，包含旅行车、两厢车、SUV、三厢轿车和城市公交。改动位于 /Game/CityGen/BJ13Sim01/CoachStudy03。复用既有独立轮组、司机、道路和车辆轨迹。改用 UE Clear Coat 车漆，恢复车体遮蔽贴图。后灯导光条独立响应制动指令，车灯外壳保持暗红色。虚构牌照按段内车辆编号选取，不同路段仍可能重号。原有双色出租车和厢货的外观沿用原版。

- 第一轮复拍发现车漆调好后，后窗仍有与车身同色的边框。对模型作射线检查，玻璃下约 5 mm 还有车漆和不透明面。
- 第二轮移除封板并重建前格栅、日行灯。SUV 斜视能看到后窗边缘残留的三角形。
- 第三轮沿真实玻璃曲面切出黑色陶瓷边，保持中央透光，重新进 UE 检查。车身位置和车轮不随改模变动。车身纵向边缘约束在原交通包围盒中。
- 同一处车载镜头的曝光、内外参、CVar、光照配置与逐帧交通状态由 compare.py 比较。各 5 秒片段从仿真 0 秒起连续导出 150 次，不改变仿真时钟。对照图从各自的 1080p 原帧取相同矩形，不增亮或调色。新旧光照缓存不能逐像素复现。perf.py 另测每段 180 帧的异步交付，不含录像、预热或算法推理。

已知问题包括侧门和轮拱较平、玻璃反射与叶影时域噪声、轮胎相似、刹车灯未按实车光度标定、车身曲面和内饰仍有统一模板感。公交所用 BRT 为试验标识，轮廓、车型及涂装未按实车定制。UE 导入有局部近零切线提示。原来的深度和分割样本属于旧车身，不能直接作为新版的像素真值。试验只换外观，没有重新发布六段数据集。

## 可复现命令

以原有工程和上轮本地导入车辆为依赖。若资产已在本机，可从 pipe 开始。改几何后需提高 ue_setup.py 中 VER 对应的目录版本，避免覆盖或重复使用上次导入的模型。不要更改原始 /Vehicles 包。

~~~powershell
Set-Location E:/AutoSim2
$b = 'tools/beijing_sim01'
$blender = 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe'
python -B "$b/car_lab/plates.py"
& $blender --background --factory-startup --python-exit-code 1 --python "$b/car_lab/coachwork.py"
python -B "$b/run.py" car-import --hw --out lab/car-review/install03
python -B "$b/run.py" pipe H03 F01 H01 C09 --hw --coachwork --save-study-frames --warm 96 --out lab/car-review/v3 --frames 240
python -B "$b/run.py" pipe H03 F01 --coachwork --hw --warm 96 --out lab/car-review/benchmark --frames 180
python -B "$b/live.py" H03 --coachwork --test
python -B "$b/car_lab/compare.py"
python -B "$b/car_lab/perf.py"
node "$b/car_lab/webtest.cjs"
~~~

## 下一批模型怎么选

先在辉煌国际试一辆常见三厢轿车和一辆新能源 SUV。在南苑路单独对照一辆北京公交。优先寻找有尺寸依据、带独立车轮和分层内饰的实时模型。评估 [Epic City Sample Vehicles](https://www.fab.com/listings/2909157b-ddfa-4cef-a925-69dc2467021f) 作为 UE 驾驶材质及部件的参考。车型本地化和训练用图授权另行确认，该包没有在本轮导入。

[Meshy 多视图生成](https://docs.meshy.ai/en/webapp/image-to-3d) 可用同一辆车的自有或获授权照片做车身草模。建议一轮只做同一辆车，正面、侧面、后面、斜后各一张，保持轮圈、天窗与后视镜状态相同，使用前后牌照已遮挡的素材。项目百度街景仅限本地查看，不上传。网页 Split 与 Texture 需分步测试。选一个方案作近车测试后再决定采购。没有在本轮登录或调用外部生成服务。

| 检查 | 试验判断 |
|---|---|
| 尺寸 | 将已知车长、轴距和轮径与网格逐项比对。建议车长轴距误差先控制在 2% 以内，左右轮心同轴，轮胎接触地面 |
| 结构 | 四轮独立、转向枢轴正确。检查车门、窗框、水切、A/B 柱、轮拱、后视镜和保险杠是否融合 |
| 材质 | 拆分车漆、玻璃、轮胎、反射件、灯壳与发光件，去除贴图里烘焙的天空倒影和阴影 |
| 动作 | 匹配路程与轮速，实测跟停、刹车灯及前轮偏转，无遮挡穿插 |
| 算法 | 对新几何重跑实例掩码、深度与投影。分别检查 5、15、30 m 的正、侧、后向轮廓，并按同一交通初态比较吞吐及延迟 |
| 采购 | 核对允许在 UE 中修改、生成仿真数据、用于训练与内部共享的授权范围。保留模型来源、作者、版本、发票及限制条款 |

[Meshy 价格](https://help.meshy.ai/en/articles/12062933-which-meshy-plan-is-right-for-you-free-vs-pro-vs-premium-vs-ultra)　[API 积分表](https://docs.meshy.ai/en/api/pricing)　[输入数据说明](https://help.meshy.ai/zh-CN/articles/15724182-is-meshy-safe-and-private-data-and-training-faq)
