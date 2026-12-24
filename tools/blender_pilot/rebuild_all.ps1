param(
    [string]$PythonExe = "D:\tvgun\.venv\Scripts\python.exe",
    [string]$BlenderExe = "E:\tools\blender-4.2.9-windows-x64\blender.exe",
    [string]$UECmdExe = "E:\unreal\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe",
    [switch]$SkipUE
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$OutBL = Join-Path $RepoRoot "outputs\parallel\bl"
$LogsDir = Join-Path $OutBL "logs"
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null

Write-Host "[1/8] Resolving shared YAML configurations..."
& $PythonExe (Join-Path $PSScriptRoot "resolve_config.py")
if ($LASTEXITCODE -ne 0) { throw "resolve_config.py failed" }

Write-Host "[2/8] Synthesizing deterministic PBR texture library (seed=108)..."
& $PythonExe (Join-Path $PSScriptRoot "generate_textures.py")
if ($LASTEXITCODE -ne 0) { throw "generate_textures.py failed" }

Write-Host "[3/8] Running Blender metric & handedness calibration export..."
& $BlenderExe --background --python (Join-Path $PSScriptRoot "calibrate_blender.py")
if ($LASTEXITCODE -ne 0) { throw "calibrate_blender.py failed" }

Write-Host "[4/8] Generating Sipo Bridge district in Blender (Run 1) & exporting modular FBX..."
& $BlenderExe --background --python (Join-Path $PSScriptRoot "build_sipo_district.py")
if ($LASTEXITCODE -ne 0) { throw "build_sipo_district.py (Run 1) failed" }
Copy-Item -Force (Join-Path $OutBL "export\instances.json") (Join-Path $LogsDir "instances_snapshot_run1.json")

Write-Host "[5/8] Re-running Blender build (Run 2) & clean-session FBX roundtrip verification..."
& $BlenderExe --background --python (Join-Path $PSScriptRoot "build_sipo_district.py")
if ($LASTEXITCODE -ne 0) { throw "build_sipo_district.py (Run 2) failed" }
& $BlenderExe --background --python (Join-Path $PSScriptRoot "verify_fbx_roundtrip.py")
if ($LASTEXITCODE -ne 0) { throw "verify_fbx_roundtrip.py failed" }

if (-not $SkipUE -and (Test-Path $UECmdExe)) {
    $UProject = Join-Path $RepoRoot "ue\BlenderPilot\BlenderPilot.uproject"

    Write-Host "[6/8] Running UE 5.8 basis calibration & double-rebuild level assembly..."
    & $UECmdExe $UProject "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'ue_calibrate.py')" -unattended -nop4 -nosplash -NullRHI "-abslog=$(Join-Path $LogsDir 'ue_calibrate.log')"
    if ($LASTEXITCODE -ne 0) { throw "ue_calibrate.py failed" }

    # Consecutive UE builds (run without -NullRHI so Lumen Cards, Distance Fields & SkyLight cubemap compile synchronously in DDC!)
    & $UECmdExe $UProject "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'ue_import_and_assemble.py')" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_import_run1.log')"
    if ($LASTEXITCODE -ne 0) { throw "ue_import_and_assemble.py (Run 1) failed" }
    & $UECmdExe $UProject "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'ue_import_and_assemble.py')" -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_import_run2.log')"
    if ($LASTEXITCODE -ne 0) { throw "ue_import_and_assemble.py (Run 2) failed" }

    & $PythonExe (Join-Path $PSScriptRoot "verify_rebuild_idempotence.py")
    if ($LASTEXITCODE -ne 0) { throw "verify_rebuild_idempotence.py failed" }

    Write-Host "[7/8] Re-opening saved Sipo_BL map in fresh UE 5.8 DX12 process & rendering 3840x2160 views A, C, shift..."
    $RawDir = (Join-Path $OutBL "raw") -replace '\\', '/'
    & $UECmdExe $UProject "/Game/CityGen/BL/Maps/Sipo_BL" -game "-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelinePythonHostExecutor" "-ExecutorPythonClass=/Engine/PythonTypes.BLRuntimeRenderExecutor" "-Sequences=/Game/CityGen/BL/Sequences/SEQ_A,/Game/CityGen/BL/Sequences/SEQ_C,/Game/CityGen/BL/Sequences/SEQ_shift" "-OutDir=$RawDir" "-ResX=3840" "-ResY=2160" "-WarmupFrames=16" -windowed -resx=1280 -resy=720 -unattended -nop4 -nosplash "-abslog=$(Join-Path $LogsDir 'ue_reopen_render.log')"
    if ($LASTEXITCODE -ne 0) { throw "UE 4K Movie Render Queue capture failed" }

    Write-Host "[8/8] Verifying ticks 64/96/128 exposure stability, Lanczos downsampling to 1920x1080, and writing manifest.json..."
    & $PythonExe (Join-Path $PSScriptRoot "postprocess_and_verify_renders.py")
    if ($LASTEXITCODE -ne 0) { throw "postprocess_and_verify_renders.py failed" }
}

& $PythonExe (Join-Path $PSScriptRoot "generate_manifest.py")
if ($LASTEXITCODE -ne 0) { throw "generate_manifest.py failed" }

Write-Host "[rebuild_all.ps1] Completed cleanly."
