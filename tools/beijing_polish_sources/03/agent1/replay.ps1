# From E:\AutoSim2:
# pwsh -File outputs/beijing_polish/03/agent1/replay.ps1
# Optional -Render rebuilds this review's isolated packages and review images.
[CmdletBinding()]
param([switch]$Render)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..\..')).Path
$blender='C:\Program Files\Blender Foundation\Blender 4.2\blender.exe'
function Invoke-ReviewPython {
    param([string]$Suffix,[string[]]$Options)
    & python -B -X utf8 (Join-Path $PSScriptRoot "tools/beijing_polish03$Suffix.py") @Options
    if($LASTEXITCODE -ne 0){throw "Failed $Suffix $Options"}
}
function Invoke-ReviewBlender {
    param([string]$Suffix)
    & $blender -b --factory-startup --python-exit-code 1 --python (Join-Path $PSScriptRoot "tools/beijing_polish03_$Suffix.py") --
    if($LASTEXITCODE -ne 0){throw "Failed $Suffix"}
}
Push-Location -LiteralPath $root
try {
    if($Render){
        Invoke-ReviewPython -Suffix '' -Options @('build')
        Invoke-ReviewPython -Suffix '' -Options @('render')
        Invoke-ReviewBlender -Suffix 'rays'
        Invoke-ReviewBlender -Suffix 'added'
        Invoke-ReviewPython -Suffix '_engine' -Options @('export','proof')
        Invoke-ReviewPython -Suffix '' -Options @('detail')
        Invoke-ReviewPython -Suffix '_engine' -Options @('UE')
    }
    Invoke-ReviewPython -Suffix '_check'
    Invoke-ReviewPython -Suffix '_verify'
    Invoke-ReviewPython -Suffix '_change'
    Invoke-ReviewPython -Suffix '_page'
} finally { Pop-Location }
