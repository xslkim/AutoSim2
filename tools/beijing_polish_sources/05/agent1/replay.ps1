param([ValidateSet('Check','Queue','Geometry','All','Publish','Site')][string]$Run='Check')
$ErrorActionPreference='Stop'
$env:PYTHONDONTWRITEBYTECODE='1'
$folder=Join-Path $PSScriptRoot 'tools'
$blender=if($env:BLENDER_EXE){$env:BLENDER_EXE}else{'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'}
function Invoke-PolishScript([string]$name) {
    & python -B -u -X utf8 (Join-Path $folder $name) @args
    if($LASTEXITCODE -ne 0){throw "$name exited with $LASTEXITCODE"}
}
function Invoke-PolishBlender([string]$name) {
    & $blender -b --factory-startup --python-exit-code 1 --python (Join-Path $folder $name) -- @args
    if($LASTEXITCODE -ne 0){throw "$name exited with $LASTEXITCODE"}
}
function Test-PolishPage {
    & node (Join-Path $folder 'sitecheck.cjs')
    if($LASTEXITCODE -ne 0){throw 'Page check failed'}
}
function Test-PolishGeometry {
    Invoke-PolishScript 'geometry.py' before after
    Invoke-PolishScript 'lines.py'
    Invoke-PolishScript 'contact.py'
    Invoke-PolishScript 'overlap.py'
    foreach ($stage in @('before','after')) {
        foreach ($item in @('drive.py','ray.py','flowcheck.py','north.py')) {Invoke-PolishBlender $item $stage}
    }
    Invoke-PolishBlender 'lane.py' after
    Invoke-PolishBlender 'anchors_check.py' all
    Invoke-PolishScript 'siteaudit.py'
    foreach ($stage in @('before','west','rear','trial','after')) {Invoke-PolishBlender 'sky.py' $stage}
    Invoke-PolishScript 'gap.py'
    Invoke-PolishBlender 'late.py' audit
    Invoke-PolishScript 'coverage05.py'
}
Push-Location (Resolve-Path (Join-Path $PSScriptRoot '../../../..'))
try {
    if($Run -eq 'Queue'){Invoke-PolishScript 'intake.py';return}
    if($Run -eq 'Check'){Invoke-PolishScript 'verify.py' '--check';return}
    if($Run -eq 'Site'){Test-PolishPage;return}
    if($Run -eq 'Geometry'){Test-PolishGeometry;return}
    if($Run -eq 'All'){
        Invoke-PolishScript 'freeze.py'
        Invoke-PolishScript 'stations.py'
        Invoke-PolishScript 'r5.py' calib
        foreach ($stage in @('west','rear','trial')){Invoke-PolishScript 'r5.py' $stage H03}
        Invoke-PolishScript 'r5.py' structure
        Invoke-PolishScript 'r5.py' after
        Invoke-PolishScript 'r5.py' union H02
        Test-PolishGeometry
        foreach ($stage in @('before','after')){
            Invoke-PolishBlender 'render.py' proof $stage
            Invoke-PolishScript 'engine.py' export $stage
            Invoke-PolishScript 'engine.py' proof $stage
            Invoke-PolishBlender 'render.py' 'Cycles,empty,hold,flow,review' $stage
            if($stage -eq 'before'){Invoke-PolishBlender 'render.py' missing before}
            Invoke-PolishScript 'engine.py' UE $stage
        }
        Invoke-PolishBlender 'render.py' structure structure
        Invoke-PolishBlender 'seam.py' all
        Invoke-PolishBlender 'extra.py' shoot
        Invoke-PolishBlender 'late.py' shoot
    }
    Invoke-PolishScript 'verify.py'
    Test-PolishPage
    Invoke-PolishScript 'verify.py' '--check'
} finally {
    Pop-Location
}
