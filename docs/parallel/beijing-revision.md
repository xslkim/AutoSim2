# 北京街段同机位返修与验收

使用现有单工作区。建模 Agent 按街段独占模型 Python 文件，负责人独占公共组件、组装、渲染和验收。采集 Agent 只写外部私有目录。北京试点已确认五道口、万柳的画质方向。返修街段需另做验收。

## 普通街段的停止条件

本机 `outputs/beijing_local/samples/r1/index.html` 收录了用户认为整体可接受的四段静态参照，包含 27 张图及相机记录。按场景选择最接近的对照，交通商业街看丹棱街，老楼底商看知春路，校园辅路看学院路，商场前场看学清路。无需排出最佳街段。样片缺失的机器应注明无法同图比较。

达到同类样片的整体观感、驾驶视角可辨地点、另一角度无显著穿插或遮挡错误且技术检查没有未解释异常时，结束该段静态精修。剩余的轻微重复、未实测尺寸写入报告。优先减少返工和重复几何，不靠增加面数或采样追求难以感知的差别。实机帧时间、碰撞、连续驾驶和跨段衔接另验。

后续复核相同四段，使用 `--against outputs/beijing_local/samples/r1` 读取冻结参照和文件校验清单，选择新的版本名。不要覆盖 `samples` 和 `versions/r1`。新地点使用自己的原机位做回归，仅用相近样片目视比较。

## 先看什么

1. 先读 `outputs/beijing_refs/<job>/index.json` 和同目录对照页。尚未生成时用 `python -B tools/beijing_references.py`。补拍按月份、站位和共同可见的固定物配对。对比图中前后关系反转，保留标识，禁止将街景贴进模型、作为训练输入或纳入提交。
2. 一张驾驶主图和一张斜视图先判断识别度。把图缩到 400 像素宽，遮去文字，记录两处轮廓和一处遮挡。然后全尺寸查店铺门洞、玻璃后景、行人与车的接地、绿地边缘。驾驶主图看不见的精细化只在有明确近照需求时做。
3. 确认主图偏差来自视角或几何，再每次只试一种改动。侧移试验单独保存。保留原登记相机，禁止只为取景挪走单个障碍物。每段先限两轮草图，证据不足的尺寸保留估算标志。

## 版本化出图

运行目录为工程根目录。要求已有本机原交付的 `views.json`、`render-all.json` 和相应 PNG。默认从 `outputs/beijing_local/<job>/` 读取原交付。需要复核冻结副本可加 `--against outputs/beijing_local/A_review/baseline`，若存在 sha256.json 会先校验清单。

```powershell
python -B tools/beijing_quality.py --tag draft2 --job zhichun --draft --render
python -B tools/beijing_quality.py --tag run2 --job zgc --job zhichun --render
python -B tools/beijing_quality.py --tag run2 --job zgc --job zhichun
```

每次新返修选择新版本名。使用 `--render` 会重写该版本下指定街段，串行执行 Blender。草图为 960 宽、8 采样，终图为 1920 宽、32 采样。去掉 `--render` 仅重算报告和对照页。汇总时列出该版本需要展示的所有 `--job`。浏览 `outputs/beijing_local/versions/<版本名>/index.html`。点击“滑动对照”比较同机位，街景类镜头另有“查看实景”。先看本轮修正是否有收益，再评估和实景的差距。

## 自动检查的适用范围

- `quality.json` 逐街段记录原图同点分组、车道测量、橱窗遮挡、有效射线数和耗时。新旧相机必须相同。终版渲染参数变化、命中冲突或检测到漏点会返回非零。没有合适的双黄线或没有标准橱窗时该项无测量结果。
- `beijing_assets.storefront.display(..., clear_depth=值)` 的进深从陈列组件原点沿局部 +Y 计算，至少 1.40 m。每个橱窗在 3 列、3 个高度取样，排除玻璃和陈列物，9 条中至少 6 条被实墙等挡住才报警。具体材料和深度在每段的 `shop_checks.json`。该检查仅覆盖主地块内陈列组件的局部空间，需要另查视点遮挡、周边补景和反射。
- `python -B tools/beijing_view_checks.py <街段输出目录>` 可单独运行。仅在有近似平行连续黄线、接近零高程、朝向匹配的原登记轴向图上测量。正偏移为沿观察方向的右侧。坐标相同的图会分组，转向或变焦不能提供独立的测深基线。未报警不代表能通车。
- 近景冬树可使用 `winter_street_tree(..., trunk_sides=16, lime=涂白材料编号)`。涂白只在需要时启用。树干按弯曲中心线连续建面，避免额外直筒。原有默认细分和随机序列保持不变。
- 75 米向下抽样只检查是否碰到几何。最终还需人工复核侧移遮挡、地标、行车空间、地面接缝、玻璃内景及树与设施穿插。交付报告分别注明 Blender 与 UE 状态、明显剩余缺口、出图耗时和人工干预情况。

回归测试使用 `python -B -m unittest discover -s tools -p "test_beijing*.py"`。
