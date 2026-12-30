[CmdletBinding()]
param([ValidateSet('Check','Queue','After','All','Proof','Final','Publish')][string]$Run='Check',
      [string]$Blender='C:\Program Files\Blender Foundation\Blender 4.2\blender.exe')
$ErrorActionPreference='Stop'
$tools = Join-Path $PSScriptRoot 'tools'
function Invoke-PolishCheck([string]$Name,[string[]]$ParamsIn=@()) {
    & python -B -u -X utf8 (Join-Path $tools $Name) @ParamsIn
    if($LASTEXITCODE -ne 0){throw "$Name failed ($LASTEXITCODE)"}
}
function Invoke-PolishBlender([string]$Name,[string[]]$ParamsIn) {
    & $Blender -b --factory-startup --python-exit-code 1 --python (Join-Path $tools $Name) -- @ParamsIn
    if($LASTEXITCODE -ne 0){throw "$Name failed ($LASTEXITCODE)"}
}
Push-Location (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..'))
try{
    if($Run -eq 'Check'){
        Invoke-PolishCheck 'register.py'
        Invoke-PolishCheck 'verify.py' @('--check')
        return
    }
    Invoke-PolishCheck 'handoffs.py'
    if($Run -eq 'Queue'){return}
    Invoke-PolishCheck 'r4.py' @('baseline')
    Invoke-PolishCheck 'register.py'
    $passes=if($Run -eq 'All'){@('before','after')}else{@('after')}
    if($Run -in @('After','All','Proof')){
        foreach($v in $passes){
            Invoke-PolishCheck 'r4.py' @('build',$v)
            if($v -eq 'after'){
                Invoke-PolishCheck 'r4.py' @('one','H02','union')
                Invoke-PolishCheck 'r4.py' @('build','structure')
                Invoke-PolishBlender 'render.py' @('structure','structure')
                Invoke-PolishBlender 'lane.py' @($v)
            }
            Invoke-PolishCheck 'geometry.py' @($v)
            foreach($script in @('ray.py','drive.py','sky.py','flowcheck.py')){Invoke-PolishBlender $script @($v)}
            Invoke-PolishBlender 'render.py' @('proof',$v)
            Invoke-PolishCheck 'engine.py' @('export',$v)
            Invoke-PolishCheck 'engine.py' @('proof',$v)
        }
        Invoke-PolishCheck 'lines.py'
        if($Run -eq 'Proof'){return}
    }
    if($Run -ne 'Publish'){
        foreach($v in $passes){
            $modes=if($v -eq 'before'){'Cycles,review,missing,flow,empty'}else{'Cycles,review,flow,empty,hold'}
            Invoke-PolishBlender 'render.py' @($modes,$v)
            Invoke-PolishCheck 'engine.py' @('UE',$v)
        }
        Invoke-PolishBlender 'extra.py' @('shoot')
        Invoke-PolishBlender 'seam.py' @('all')
    }
    if($Run -ne 'Publish'){& (Join-Path $PSScriptRoot 'recheck.ps1') -Blender $Blender}
    Invoke-PolishCheck 'verify.py'
    # verify.py publishes and fingerprints both pages after all image checks.
}finally{Pop-Location}

