# 北京 BJ03 百度街景补拍方案

[启动提示词](START.md) · [逐机位清单](shots.csv) · [交付模板](report-template.md) · [离线工具](check.py)

## 任务和批次

对照建模基线 `aff7fea` 的 24 个街段，已分配的 57 张图包括 48 张广角和 9 张特写。广角只有 37 处不同坐标，其中 14 个街段只有一处。优先增加不同位置的真实视角，帮助判断桥墩、入口、站台、立面和路缘的相对位置。计划 66 个机位，数量是目标，实际可用数以质检和人工复核为准。

| 阶段 | 数量 | 怎么做 |
|---|---:|---|
| P0 | 12 | A01 中关村天桥、B01 北四环辅路、C01 798，A02 知春路、B02 北沙滩、C02 751。每段 F、R 各一张，做完先报进度 |
| P1 | 4 | A01-K1、A01-K2 从主路向北，B01-K1、B01-K2 从辅路向交叉口，核对主辅路和桥下开口 |
| P2 | 24 | 其余 12 个只有一个广角坐标的街段各补 F、R。另两个单站位街段 B02、C02 已在 P0 |
| P3 | 12 | 其余 6 个街段各补 F、R |
| P4 | 14 | 原先仅一处广角坐标的 14 段各补一张 D，优先尚未覆盖的构造连接与接地 |

A 机共 21 项，B 机 23 项，C 机 22 项。F、R 是从不同位置观察同一目标的两张广角，不要求恰好相差 180°。K 是连接关系核对。D 是细节，可复用新广角位置，不计新增站位。全批最多预期 52 个广角及衔接新站位。仅对已获准的来源和用途操作。

## 拿到采集包

已解压的包可直接使用。另机有仓库时可以只导出这个目录。下列 PowerShell 命令用于首次取包，重复执行前先检查已有目录。没有 E 盘可改到本机仓库外的私有目录。

```powershell
$root = 'E:\AutoSim2-input\BJ03'
$kit = Join-Path $root 'kit-001'
$zip = Join-Path $root 'kit-001.zip'
if ((Test-Path -LiteralPath $kit) -or (Test-Path -LiteralPath $zip)) { throw '已存在采集包，请核查后复用' }
New-Item -ItemType Directory -Path $root -Force | Out-Null
git fetch origin integrate/bj03
if ($LASTEXITCODE -ne 0) { throw '获取分支失败' }
$rev = git rev-parse FETCH_HEAD
git archive --format=zip --output="$zip" "${rev}:docs/parallel/bj03-capture"
if ($LASTEXITCODE -ne 0) { throw '导出失败' }
Expand-Archive -LiteralPath $zip -DestinationPath $kit
```

工具只做离线登记检查，使用 Python 3.11+。图像检查需要 Pillow，缺少时执行 `python -m pip install Pillow`。在采集包目录打开 PowerShell。旧批次只续做，不重复初始化。

```powershell
$batch = 'E:\AutoSim2-input\BJ03\_capture\BD_001'
if (-not (Test-Path -LiteralPath $batch)) { python -B check.py $batch --init }
python -B check.py $batch --next
```

## 浏览器操作

1. 先读 `shots.csv` 的 shot、job、target 与 seed_place。seed_url 是从现有图集抄录的历史定位链接，未逐条在线验证。使用百度地图正常页面。链接失效时直接搜索路名、交叉口和地标，选全景覆盖点。不要访问未公开的接口、拼接瓦片、拦截请求或绕过访问限制。出现验证时留在当前页面请用户处理。
2. 确认是正确的主路、辅路、匝道或园区内街。每项从对应种子重新定位，移动距离只是找点提示。F、R 分别沿目标两侧找新点，优先同月同序列，在画面中留下两处可复认的固定物。记录哪一个物体从另一物体前方移动到侧面。周边没有路点时按实际可见情况登记，转向、放大、切换年份不算位移。优先以街景点号、小地图位置变化和近远遮挡联合判断。
3. K1、K2 按本侧先后次序前进。A01 与 B01 原始导航点东西相差约 430 米，不预设两点在同一条直线上。记录中途道路、分岔、匝道高差和共同固定物，不能把图像当作 Y=8000 米的测量控制点。中间缺失覆盖就写明断点。五道口、北辰西路、京密路的原始点靠近分格边界，采集允许向相邻位置观察，以实际地点登记，不能把种子坐标当新点坐标。
4. 每个 shot 只选一张最有价值的原生截图。优先横屏 1920×1080，广角尽量平视，保留路面、屋顶和两侧空间。用页面自带收起面板功能，保留来源、可见水印和审图号。禁止放大插值、覆盖标识、后期修图、拼图或用合成图补空。D 优先近处新画面，避免重拍既有特写，允许页面正常变焦。避免可辨个人信息。只看不存的资料记 view_only。截图仅作授权范围内的内部目视对照，禁止入公开 Git、贴图或训练。

## 登记、续做和质检

唯一写入位置是私有批次。不要编辑 shots.csv，也不要把新的图片混进 refs。初始化会创建 manifest.csv、report.md 和 candidates 目录。使用 UTF-8 CSV 写入，包含逗号的内容注意加引号。每完成一项即保存，--next 读取首个 todo。

| 字段 | 填写要求 |
|---|---|
| shot / stage / machine / job | 保留原值，与建模工单对应 |
| status / file | ok 放根目录，如 A01-F.png。candidate 放 candidates/A01-F.png 并写局限。可用 .png、.jpg、.jpeg。view_only、missing、blocked 不存文件，说明原因 |
| source / locator / usage | 图源、可复查的实际分享链接或文字检索步骤、已确认的使用范围。禁止账号、Cookie、AK 或会话令牌 |
| capture_date / group | 影像显示年月与同一拍摄序列编号，如 G01。看不到日期填 unknown 并说明。不同年份、不同序列分组 |
| position / panoid / direction | 实际位置唯一编号 V001 等，跨全批不重号，同地点同编号。全景编号以正常页面或分享信息为准，未知填 unknown，并在 note 写明位置变化证据。记录实际朝向和可见的俯仰信息，不能凭空补角度 |
| anchor1 / anchor2 / evidence / note | 两个不同固定物、相对遮挡和前后次序、异常或替代依据。运动物体不能作定位锚点。无法确认换点的归入候选 |

```powershell
python -B check.py $batch --through P0
# 后续逐批换成 P1、P2、P3。处理完 P4 后填写 report.md 再做全检。
python -B check.py $batch
```

离线检查只核对编号、文件、像素重复、已知旧全景编号、登记和缺口。known-panos.txt 来自基线的 96 张环带图，不覆盖全部可能的旧图。站位编号不等于真实移动证据。人工复核每一对 F、R 的共同固定物及年份，特别排除跨期同站位、同点旋转、无实景凭空推断。阶段检查通过不代表全部有图。被全局验证或访问拒绝中断时保留 todo，避免把所有未访问项标为 missing。只分享允许交付的文字结论，完整清单及图片留在私有批次。
