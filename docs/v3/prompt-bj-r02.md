# 给本机建模 Agent 的执行指令 · 北京 A1 第二轮

你在 `E:/AutoSim2` 工作，独占北京生成器和 UE 的写入、构建与渲染。**现在开始做模型、跑 UE、看图、修正并复拍，完成后再交付。** 只做北京亦庄荣京东街站 A1 口及门前几米。目标是从站前走近、横移两米时，遮住站名仍能凭桥下空间、玻璃、红格栅和入口辨认地点。优先消除门厅像样板间、上窗像黑板、石阶像整条塑料的观感。

## 先看这几张图

- [实拍](../../refs/BJ/bj_125656430.jpg)和[同张原片](../../outputs/v3/evidence/commons/bj_125656430.jpg)来自 [Air7538，CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Exit_A1_of_Rongjing_Dongjie_Station.jpg)。看玻璃右侧的亮楼倒影、门内暗部和远端亮口、廊柱不锈钢包边、台阶石材分块、广场浅色分带。
- 主控已经从当前存盘地图复拍了 [fit64 彩色基准](../../outputs/v3/r02/before/fit64.png) 和 [右移两米基准](../../outputs/v3/r02/before/right2m.png)。[机位与文件校验值](../../outputs/v3/r02/before/camera.json)已冻结。右移图用于查视差，没有独立实拍可供对位。原有 [A1 宽屏镜头](../../outputs/v3/r02/before/A1.png) 相机后退 2.1 米，水平视角 66°，单独比较。
- 读 [R01 复核](../../outputs/a1/r01/review.md)、[逐点误差](../../outputs/a1/r01/errors.csv)和[协作边界](dispatch.md)。看[原有步行预览](../../outputs/a1/walk/A1-walk.mp4)。主控继续做影像核验，无需等待新照片。

### 主控实测补充

[门厅第二版复核](../../outputs/v3/r02/foyer-pass02/review.md)已出。与[第一版](../../outputs/v3/r02/foyer-pass01/review.md)相比，闸机区域灰阶低于 12 的像素占比由 99.54% 降到 50.82%。保留远端亮口和第二层，可继续玻璃与格栅。主控已做独立单车试样，本轮不在门厅对照中接入。

先打开[可拖动分界线的实拍对照](../../outputs/v3/r02/index.html)和[测量与影像说明](../../outputs/v3/r02/review.md)。上窗右半部和门洞内灰阶中位数，实拍约为 202 和 27，UE 约为 45 和 64。重点改两者明暗次序和门内层次。两套 [M2 试样](../../assets/materials/M2-v01/README.md)已放入新目录，可按说明单独试铺，不要覆盖 M1。

在 960 宽画面中，左翼上部横向重复周期实拍约 9 px、当前约 19 px，右翼约 4.2 px 对 7.4 px。先试近景专用的 0.13 m 左右中心距，配合缩窄叶片和调整深度，观察横移摩尔纹。它只是由原 0.255 m 反推的试样值。重点检查左侧 4.35 米以上的 `brick_red_trim` 实心背板，实拍这里是浅色透光面。不要把立面全部加密后沿用红背板。另有[2020 年路口斜远景](../../outputs/v3/r02/commons/bj_92237742.jpg)，[钉钉，CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Rongjingdongjie_Station.jpg)，可核挂牌顺序和站房转角，出口编号尚待确认。

## 开工顺序

1. 运行 `git status -sb` 和 `python tools/beijing.py check`。工程为 `ue/AutoSim2City/AutoSim2City.uproject`，调整主图 `/Game/CityGen/A1/Maps/Beijing_Rongjing_A1`。先将要改的源码、A1 资源包和当前 day 场景文件备份至 `outputs/a1/r02/backup/`，包括未跟踪文件。已存在的备份和成片保留。勿重置、清理、推送、新建工程或工作树。保留旧 BJ 图、ManualLayer 与 Keep_Manual_A1，沿用工具互斥锁，串行运行 UE。
2. **先完成门厅。** 从 `src/autosim2/citygen/districts/beijing_assets/station_viaduct.py` 的 `foyer_d`、`u_foyer_back` 查起。当前 5.4 米处整墙封死，闸机像直立方块。给 A1 做有真实遮挡的第二层空间，保留近处框、栅栏和中柱，补柱脚、门套厚度、闸机壳和遮挡后的亮口与导向光。用真实几何形成近暗远亮和横向视差。未证实的深度记为视觉估计。保持外框和固定机位，先出一组图看效果。
3. **再做玻璃与红格栅。** 检查上窗、两翼背板及其遮挡，分开金属压条、玻璃表面、玻璃后空间。让玻璃在斜角能反射周围亮面、正视能看到透光或深度，格栅间隙透出环境。查锯齿、黑边和重叠面。禁止把实拍、假倒影或绘制的亮斑贴在立面上。固定曝光，不用全局调亮、景深或换天空掩盖问题。
4. **最后做石阶与到达区。** 按原图补踏步横向石板分段、错缝、边缘受光和细微磨损，衔接盲道、灰色人行砖和浅色分带。先核实门槛及两侧门柱落点，原投影约高 24–27 px，不能仅为压低像素误差整体拉伸。没有证据时保留道路及楼体位置。暂缓其他街区、远景扩建和占位人车。

## 每轮在实机上验证

- 改动按门厅、玻璃、地面分批。用 `python tools/beijing.py build` 检查生成，再用 `python tools/beijing.py day --views A1,C-near,C` 构建并保存，随后 `python tools/v3/a1_compare.py after` 只读复拍。它从 day 场景读取两台相机，生成 960×720、2 倍超采样的彩色图。命令行直接给 day 加 fit64 会走 16∶9，不能用来和实拍重叠比较。禁止运行 before。
- 每批把 `outputs/a1/r02/after/` 的图、camera.json 和 day 三张宽屏图存入 `outputs/a1/r02/01-foyer/`、`02-glass/`、`03-stone/` 各自目录。目视比较，检查右移时远近层错开、材质跟随视点、台阶落地。失败就修或回退该批，保留失败原因。固定机位和光照。需更新灰模或验证脚本时，先给灰模和误差表设置 r02 独立输出，现有 gray、fit 和 verify_beijing.py 会写 r01。
- 最终运行 `python tools/beijing.py day` 出六角度，`python tools/beijing.py replay` 验证重启，`python tools/v3/a1_compare.py after` 再出对照。复制 day 的 A1、C-near、C、A-near、A、B 六张 PNG 至 `outputs/a1/r02/after/`，保留两张 4∶3 和 camera.json。备份旧步行视频后运行 `python tools/beijing.py walk`，检查接近及横移过程的闪烁、穿帮和空间感。离线帧率与实时性能分开报告。
- 六张宽屏图和两张 4∶3 图全部就位后，执行 `python tools/v3/a1_review.py`。允许这条现成命令刷新主控对照页和取样记录，不手改主控文件。刷新页面，核对改动前后。
- 在 `outputs/a1/r02/review.md` 交付改动文件、复跑命令、同机位前后图、保存重启验证、未解决问题、哪些内容属于推测。通过自查后写 `outputs/a1/r02/READY` 通知主控复核。若受阻，写清具体日志和已能运行的部分，不伪造验收。

## 协作边界

你可修改北京相关生成代码、`tools/beijing.py`、`tools/ue_beijing.py`、必要的北京验证代码、UE 工程和 `outputs/a1/r02` 及上述命令的工作输出。保留 `outputs/baseline`、`outputs/a1/r01` 和历史归档。主控维护 refs、assets、configs、docs、tools/v3 和 outputs/v3，你可以读、按上述方式运行。需要新素材或改共享接口时，在报告单列需求，先完成不依赖它的部分。
