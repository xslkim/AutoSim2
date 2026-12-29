# 北京街区双引擎出图与交通层

[同机位对照](../../outputs/beijing_show/BJ13/index.html) · [交通样片](../../outputs/beijing_show/BJ13/traffic.mp4) · [原街段验收](../../outputs/beijing_local/BJ13/acceptance.md) · [检查记录](../../outputs/beijing_show/BJ13/checks.json)

## 交付边界

本机原始街段在 `outputs/beijing_local/versions/bj13-final`，保留发布签名。展示目录为 `outputs/beijing_show/BJ13`。从三个区挑选 10 个街段，4 张不同景别和 10 张驾驶位各渲染两次，共 28 张独立 PNG，3200 × 1800。全景为丰科路街区高空广角。它不代表全北京市域的覆盖率，也不是可环视的球面图。全景停车场中的远景车辆模型不计入动态角色。

- `cameras.json` 以工程 ENU 米制坐标记录眼位、目标点和水平视角。车载图使用 1.45 米高、75° 水平视角和独立车头几何。D03、D06、D08 根据车道调整取景。四个景别按 P01 至 P04 排列。
- `Cycles` 内为 Blender 4.2 Cycles / OptiX 离线渲染，使用日光天空、AgX、材质微表面和按距离计算的雾。每图 JSON 给出采样上限与场景层。
- `UE` 内为本机 Unreal Engine 5.9 在临时空关卡加载真实几何后的 SceneCapture2D 出图。使用 Lumen、天空大气、云、虚拟阴影与固定曝光。经纬方向转换为局部坐标后再乘 100 并翻转 Y。含玻璃的批次使用完整网格，以免半透明材质触发简化回退。两端共用眼位、相机朝向、视野、太阳方位和交通时刻，各自使用原生材质及曝光。UE 没有覆盖 A1 关卡，生成的网格缓存在 `/Game/CityGen/BJ13Show/Meshes`。没有保存成可驾驶的新关卡，也没有进行实机帧率验收。
- `actors` 只放额外参与者。每个角色一个批次，位置与速度写在各段 tracks.json。合计 67 名步行者、14 名自行车骑手、10 名电动车骑手、17 辆轿车、10 辆 SUV、9 辆出租车、1 辆公交车。人物和车辆来自本项目程序化模型库。新增车辆、骑手和行人按通行面、障碍物、扫掠范围分配。原场景仍有既有静态角色。样片为丰科路 16 个新增角色的短轨迹演示，36 帧，1280 × 720，静音。轨迹时间为 −0.75 至 +0.75 秒，不包含信号控制或长距离寻路。
- `surround` 为镜头补景层。依据本地 © OpenStreetMap contributors 数据（[ODbL 说明](https://www.openstreetmap.org/copyright)）和部分估算的楼群、绿化、窗带和屋顶设施生成。补景不参与道路里程、连通性或实景还原精度统计。丰科路展示使用独立补景替代原有预览体块。原始街景未随图发布。

## 复现

在项目根目录运行。只需要查看时直接打开对照页即可。复现会重写本轮展示输出，先结束同一队列的其他任务。新交通批次仅修改本轮图层，勿修改签名地块。

```powershell
$env:PYTHONUTF8='1'
python -B tools/beijing_show.py
python -B tools/beijing_show_actors.py
python -B tools/beijing_show_hood.py
python -B tools/beijing_show_surround.py
$blender='C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_show_cycles.py -- 3200 48 D03 D04 D05 D06 D07 D08 D09 D10 P03
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_show_cycles.py -- 3200 56 P01 D01
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_show_cycles.py -- 3200 64 P02 D02
& $blender -b --factory-startup --python-exit-code 1 --python tools/beijing_show_cycles.py -- 3200 80 P04
python -B tools/beijing_show_motion.py
python -B tools/beijing_show_export.py
python -B tools/beijing_show_launch.py rerun --width 3200 --warmup 156
python -B tools/beijing_show_gallery.py --check
```

只重出单张时，导出命令选对应 D 编号，渲染命令选实际图片编号。P01 使用 D01 的网格，P02 与 P04 使用 D02，P03 使用 D03。模型转换中的 OBJ 可由导出命令重建。验证相机和图片时还须目视检查商铺、站台、树冠和车辆，尤其留意材质加载延迟、远景几何简化与阴影队列警告。
