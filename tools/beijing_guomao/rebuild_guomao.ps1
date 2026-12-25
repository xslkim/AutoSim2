param(
    [string]$PythonExe = "D:\tvgun\.venv\Scripts\python.exe",
    [string]$BlenderExe = "E:\tools\blender-4.2.9-windows-x64\blender.exe",
    [string]$UECmdExe = "E:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe",
    [int]$CyclesSamples = 72,
    [switch]$SkipRouteB
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$OutRoot = Join-Path $RepoRoot "outputs\beijing_guomao"
$LogsDir = Join-Path $OutRoot "logs"
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null

Write-Host "[1/5] Compiling Beijing Guomao CBD pure-Python metric geometry IR..."
& $PythonExe (Join-Path $PSScriptRoot "compile_city.py")
if ($LASTEXITCODE -ne 0) { throw "compile_city.py failed" }

Write-Host "[2/5] Route A: Assembling Guomao_CBD.blend & rendering 4K Cycles shots + 360° panorama..."
& $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "route_a_blender.py") -- --samples $CyclesSamples --res-scale 100
if ($LASTEXITCODE -ne 0) { throw "route_a_blender.py failed" }

Write-Host "[3/5] Running automated BVHTree ground-contact & camera-clearance audit..."
& $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "audit_scene.py")
if ($LASTEXITCODE -ne 0) { throw "audit_scene.py failed" }

if (-not $SkipRouteB -and (Test-Path $UECmdExe)) {
    Write-Host "[4/5] Route B: Exporting modular SM_GM_*.fbx, packed CC0 PBR textures & instances.json..."
    & $BlenderExe -b --factory-startup --python-exit-code 1 -P (Join-Path $PSScriptRoot "route_b_export_fbx.py")
    if ($LASTEXITCODE -ne 0) { throw "route_b_export_fbx.py failed" }

    $UProject = Join-Path $RepoRoot "ue\GuomaoCBD\GuomaoCBD.uproject"
    Write-Host "[5/5] Route B: Importing into UE 5.8 GuomaoCBD, building HISM city level & rendering 4K Lumen views..."
    & $UECmdExe $UProject "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'route_b_ue_assemble.py')" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_assemble.log')"
    if ($LASTEXITCODE -ne 0) { throw "route_b_ue_assemble.py failed" }

    $RawDir = (Join-Path $OutRoot "route_b\raw") -replace '\\', '/'
    $SeqList = "/Game/CityGen/Guomao/Sequences/SEQ_CAM_01_Overview,/Game/CityGen/Guomao/Sequences/SEQ_CAM_02_3rdRing_CCTV_Zun,/Game/CityGen/Guomao/Sequences/SEQ_CAM_03_GuomaoBridge_Intersection,/Game/CityGen/Guomao/Sequences/SEQ_CAM_04_CBDPark_Canyon,/Game/CityGen/Guomao/Sequences/SEQ_CAM_05_ChangAn_Yintai"
    & $UECmdExe $UProject "/Game/CityGen/Guomao/Maps/Guomao_CBD" -game "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelinePythonHostExecutor" "-ExecutorPythonClass=/Engine/PythonTypes.GMRuntimeRenderExecutor" "-Sequences=$SeqList" "-OutDir=$RawDir" "-ResX=3840" "-ResY=2160" "-WarmupFrames=24" "-CustomStartFrame=30" "-CustomEndFrame=31" -windowed -resx=1280 -resy=720 -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_guomao_render.log')"
    if ($LASTEXITCODE -ne 0) { throw "UE 5.8 4K Movie Render Queue capture failed" }
}

Write-Host "[rebuild_guomao.ps1] All requested tracks completed cleanly."
