# 北京交通参与者模型库

打开 [本地模型库](index.html)、[动作试拍与轨迹](test.html) 或 [采购与在线生成](sourcing.html)。页面不依赖本地服务器。用 Edge 或 Chrome 打开，开启 WebGL 2 即可使用。ZIP 中包含两套模型、网页、短片、可编辑场景和脚本。解压后打开 index.html，复现脚本需要原项目和本机依赖。

## 内容与用途

- [Tevy 发布目录](https://tevy.dev/models.json) 提供 16 款 CC0 原型。原始 48 个文件来自该目录中的具体版本，已核对发布方的字节数和 SHA-256。详见 [来源清单](catalogue.json) 和 [授权记录](licenses/NOTICE.txt)。
- 另做 3 个组合。京城出租使用通用轿车、改制双色车漆、独立顶灯、虚构号牌和坐姿司机。配送骑手使用踏板车、改色运动服、头盔、固定握把和踏脚姿势。骑行组合调整坐垫高度，按曲柄角度重算两腿骨骼，一圈脚踏对应两圈车轮。
- `portable` 目录有 19 款 × 3 档 GLB 2.0，保留外观、轮组层级和原有骨骼，已解开 Meshopt 和 KTX2。近、中、远景分别用 lod0、lod1、lod2。单独打开 GLB 时汽车为分件静态模型，轮子由运行程序驱动。骑行组合的 pedal 是骑手原地动作。单车和踏板车各自保留了空车版本。
- `ue-ready` 为同一批模型的 UE 试导入版，辅助无 UV 的纯色件生成局部坐标。对出租车条纹区域另外展开。贴图和层级沿用原资产。部分顶点因纹理接缝被拆分，三角面数量不变。MPV 的原始顶棚带材质却缺少纹理坐标，此处原样保留，暂不选用于场景。
- 动态引擎接入从 [library.json](library.json)、[adapter.py](adapter.py) 和 [bake.py](bake.py) 开始。GLB 使用米、+Y 朝上、+Z 向前。转换到 Blender 后 +Z 朝上、−Y 向前，绕 Z 旋转 yaw + π/2。车轮按局部 X 正反方向和位移除以轮半径转动。步行用实际速度缩放周期，逐帧把最低鞋底贴到行人原始高程。网页使用简化玻璃效果，材质以离线渲染为准。
- 同一时段内的实测外廓和原道路规划外廓均按连续有向矩形检查。上地十街 15、上地五街 13、太阳宫 14、南苑路 9，共 51 人车次，310 对，时间为 −0.75 至 +0.75 秒。四个 `tracks/*.blend` 已烘焙平移、轮组和骨骼，24 fps，第 1 至 37 帧。每个场景保留原轨迹方向，以原摄像机地面投影为局部原点。测试平面只用于看动作。上地十街的 [短片](motion.mp4) 连续展示四个跟拍机位，每段 36 帧，不代表连续驾驶 6 秒。
- 两段没有对应旧轨迹，不新增路线。公交底模只做导入测试。现有出租样件仍是通用车型，配送车的风挡、运动短裤与北京街头有差别。人物风格偏游戏，手指没有逐根抓握，骑手和步态仍需校正。未做长距离寻路、交通灯响应、与正式建筑碰撞、街景同机位合成或真人辨识度测试。第五轮原有网页和模型保持不变。

## 引擎检查

[Blender 记录](verified-models.json) 逐档导入并检查几何、动作、贴图、轮轴和尺寸。[UE 记录](ue-import.json) 只在 Unreal 5.9 临时目录试导入中档出租车、SUV、两厢车、公交车、配送车、骑行组合和卫衣行人。导入没有保存资产或关卡。UE 输出多个静态网格，骑行和行人含蒙皮、骨架及动画。装配、控制器、玻璃、虚拟阴影和实际行驶仍待验证。首次试导入记录了 49 条退化切线基与 55 条近零副法线提示。修复缺少坐标的纯色件、车漆窄条带和锐角法线后，七类中档样件复测上述提示与近零切线均为 0。详见 [校验与剩余诊断](qa/final.json)。

## 复现

在此目录执行。使用 Python 3.12、requests、Pillow、NumPy、Node.js、Blender 4.2、FFmpeg。已有全部产物时仅验证可运行前两行。完整重建依次执行余下命令，需在当前项目目录和本机字体、依赖环境下运行。

```powershell
python -B acquire.py --offline
python -B verify.py
$blender = 'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe'
npm.cmd ci --prefix .dev --ignore-scripts --no-audit --no-fund
node .dev/portable.mjs --force
python -B livery.py
node .dev/taxi.mjs
& $blender -b --factory-startup --python-exit-code 1 --python seat.py
node .dev/assemble.mjs
& $blender -b --factory-startup --python-exit-code 1 --python inspect_assets.py
python -B library.py
python -B adapter.py
node .dev/uefix.mjs
& $blender -b --factory-startup --python-exit-code 1 --python bake.py
& $blender -b --factory-startup --python-exit-code 1 --python film.py -- full
ffmpeg.exe -y -framerate 24 -start_number 1 -i frames/%04d.png -frames:v 144 -an -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart motion.mp4
python -B probe_ue_host.py
.dev/node_modules/.bin/esbuild.cmd .dev/viewer.js --bundle --format=iife --minify --outfile=viewer.js
node .dev/test.cjs thumbs all *> browser-final.log
node .dev/pages.cjs *> pages-final.log
python -B verify.py --pack
```

如缺原始资产，执行 `python -B acquire.py` 只拉取清单中未缓存的文件。网页端使用本机 Edge 和 Codex 安装的 Playwright。原始证据保存在 sources/tevy.html，文件内容是发布方 JSON 索引。线上生成服务仅列为候选，未使用外部账号或上传项目资料。
