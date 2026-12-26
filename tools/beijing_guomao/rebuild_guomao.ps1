param(
    [string]$PythonExe = "D:\tvgun\.venv\Scripts\python.exe",
    [string]$BlenderExe = "E:\tools\blender-4.2.9-windows-x64\blender.exe",
    [string]$UECmdExe = "E:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe",
    [int]$CyclesSamples = 64,
    [switch]$SkipRouteB
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$OutRoot = Join-Path $RepoRoot "outputs\beijing_guomao"
$LogsDir = Join-Path $OutRoot "logs"
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null

Write-Host "[0/5] Ensuring all CC0 3D vehicles, Poly Haven props & surface scans are cached..."
& $PythonExe (Join-Path $PSScriptRoot "fetch_cc0_street_assets.py")
if ($LASTEXITCODE -ne 0) { throw "fetch_cc0_street_assets.py failed" }

Write-Host "[1/5] Compiling Beijing Guomao CBD v2.1 pure-Python metric geometry IR..."
& $PythonExe (Join-Path $PSScriptRoot "compile_city.py")
if ($LASTEXITCODE -ne 0) { throw "compile_city.py failed" }

Write-Host "[2/5] Route A: Assembling Guomao_CBD.blend & rendering 10 4K Cycles shots + 4 360° street panoramas..."
& $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "route_a_blender.py") -- --samples $CyclesSamples --res-scale 100
if ($LASTEXITCODE -ne 0) { throw "route_a_blender.py failed" }

Write-Host "[3/5] Running automated BVHTree ground-contact & camera-clearance audit..."
& $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "audit_scene.py")
if ($LASTEXITCODE -ne 0) { throw "audit_scene.py failed" }

if (-not $SkipRouteB -and (Test-Path $UECmdExe)) {
    Write-Host "[4/5] Route B: Exporting modular SM_GM_*.fbx, packed CC0/Authored PBR textures & instances.json..."
    & $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "route_b_export_fbx.py")
    if ($LASTEXITCODE -ne 0) { throw "route_b_export_fbx.py failed" }

    $UProject = Join-Path $RepoRoot "ue\GuomaoCBD\GuomaoCBD.uproject"
    $AssemblePy = Join-Path $PSScriptRoot "route_b_ue_assemble.py"
    $ExportDir = Join-Path $OutRoot "route_b\export"
    $SliceLines = & $PythonExe -c "import json, pathlib; exp=pathlib.Path(r'$ExportDir'); ms=json.loads((exp/'instances.json').read_text(encoding='utf-8'))['meshes']; n=len(ms); s=0
while s < n:
    acc=0.0; e=s
    while e < n and (e - s) < 50:
        p = exp / ms[e]['fbx_relpath']
        mb = p.stat().st_size / 1048576.0 if p.is_file() else 1.0
        if e > s and (acc + mb) > 180.0: break
        acc += mb; e += 1
    print(f'{s},{e},{acc:.1f},{n}')
    s = e"
    if ($LASTEXITCODE -ne 0) { throw "Failed to compute UE FBX slices from instances.json" }

    Write-Host "[5/5] Route B: Dynamic MB-budgeted low-memory UE 5.8 import & 4K RTX 3090 Lumen renders..."
    & $UECmdExe $UProject "-ExecutePythonScript=$AssemblePy" "-GMStage=import_materials" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_import_materials.log')"
    if ($LASTEXITCODE -ne 0) { throw "route_b_ue_assemble.py (import_materials) failed" }

    foreach ($Line in $SliceLines) {
        $Parts = $Line.Trim().Split(",")
        $StartIdx = $Parts[0]; $EndIdx = $Parts[1]; $RoundMB = $Parts[2]; $TotalMeshes = $Parts[3]
        Write-Host "      -> Importing UE mesh slice $StartIdx..$EndIdx / $TotalMeshes ($RoundMB MB)..."
        & $UECmdExe $UProject "-ExecutePythonScript=$AssemblePy" "-GMStage=import_slice" "-GMSlice=$StartIdx,$EndIdx" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir "ue_guomao_slice_${StartIdx}_${EndIdx}.log")"
        if ($LASTEXITCODE -ne 0) { throw "route_b_ue_assemble.py (slice $StartIdx..$EndIdx) failed" }
    }

    & $UECmdExe $UProject "-ExecutePythonScript=$AssemblePy" "-GMStage=assemble" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_assemble.log')"
    if ($LASTEXITCODE -ne 0) { throw "route_b_ue_assemble.py (assemble) failed" }

    $RawDir = (Join-Path $OutRoot "route_b\raw") -replace '\\', '/'
    $DaySeqs = @(
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S01_GTA_Drive_3rdRing",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S02_Jinghui_Storefront_Walk",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S03_Subway_Guomao_Exit",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S04_CCTV_Guanghua_Street",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S05_Under_Guomao_Bridge",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S06_Yintai_BusStop_Street",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S07_CBDPark_GinkgoWalk",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_E01_ThePlace_SkyScreen",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_E02_WandaPlaza_JianguoRd",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_E03_WFC_Jingguang_Hujialou",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_E04_TonghuiRiver_Willows",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M01_Sanlitun_TaikooLi_Adidas",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M02_GalaxySOHO_ZahaCanyon",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M03_ParkviewGreen_Dongdaqiao",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M04_BeijingSKP_Huamao",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M05_Shuangjing_FuliPlaza",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_M06_Metro_36km2_Aerial",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_01_Overview",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R01_Changan_Tiananmen_Rostrum",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R02_Jingshan_ForbiddenCity_Axis",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R03_NCPA_Titanium_Dome_Pool",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R04_Qianmen_Zhengyangmen_Towers",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R05_Tiantan_Qiniandian_Altar",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R06_West3rdRing_CCTV_Tower",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R07_Olympic_BirdsNest_Plaza",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R08_WangjingSOHO_FutongSt",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R09_LeezaSOHO_SW3rdRing",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_R10_Beijing_400km2_FullRings_Aerial",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F01_Shougang_BigAir_CoolingTowers",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F02_Shougang_BlastFurnace3_Xiuchi",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F03_SummerPalace_Kunming_Foxiangge",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F04_798_ArtZone_Bauhaus_Street",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F05_Yizhuang_Rongjing_RedStation",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_F06_Beijing_1080km2_5thRing_Aerial",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C01_Yizhuang_ColleagueR46_A1_Forecourt",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C02_Yizhuang_ColleagueR46_Footbridge_HansPlaza",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C03_Tongzhou_BMC_GrandCanal_3CulturalIcons",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C04_CapitalAirport_T3_DragonRoof_Apron",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C05_LugouBridge_WanpingFortress_Yongding",
        "/Game/CityGen/Guomao/Sequences/SEQ_CAM_C06_Beijing_2862km2_All6Rings_Aerial"
    ) -join ","
    & $UECmdExe $UProject "/Game/CityGen/Guomao/Maps/Guomao_CBD" -game "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelinePythonHostExecutor" "-ExecutorPythonClass=/Engine/PythonTypes.GMRuntimeRenderExecutor" "-Sequences=$DaySeqs" "-OutDir=$RawDir" "-ResX=3840" "-ResY=2160" "-WarmupFrames=28" "-CustomStartFrame=30" "-CustomEndFrame=31" "-SunPreset=day" -windowed -resx=1280 -resy=720 -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_render_day.log')"
    if ($LASTEXITCODE -ne 0) { throw "UE 5.8 Day 4K Movie Render Queue capture failed" }

    $DuskSeqs = "/Game/CityGen/Guomao/Sequences/SEQ_CAM_S08_Dusk_Neon_Street,/Game/CityGen/Guomao/Sequences/SEQ_CAM_06_Dusk_GoldenSkyline"
    & $UECmdExe $UProject "/Game/CityGen/Guomao/Maps/Guomao_CBD" -game "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelinePythonHostExecutor" "-ExecutorPythonClass=/Engine/PythonTypes.GMRuntimeRenderExecutor" "-Sequences=$DuskSeqs" "-OutDir=$RawDir" "-ResX=3840" "-ResY=2160" "-WarmupFrames=28" "-CustomStartFrame=30" "-CustomEndFrame=31" "-SunPreset=dusk" -windowed -resx=1280 -resy=720 -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_render_dusk.log')"
    if ($LASTEXITCODE -ne 0) { throw "UE 5.8 Dusk 4K Movie Render Queue capture failed" }

    $RenDir = Join-Path $OutRoot "route_b\renders"
    New-Item -ItemType Directory -Force -Path $RenDir | Out-Null
    Get-ChildItem -Path (Join-Path $OutRoot "route_b\raw") -Filter "SEQ_*.0030.png" | ForEach-Object {
        $CamName = $_.Name -replace '^SEQ_', '' -replace '\.0030\.png$', '.png'
        Copy-Item $_.FullName (Join-Path $RenDir $CamName) -Force
    }
}

Write-Host "[rebuild_guomao.ps1] All requested v2.1 GTA Street-Level tracks completed cleanly."
