$ErrorActionPreference = "Stop"

$root = (Resolve-Path "$PSScriptRoot\..").Path
Set-Location $root

python -m venv .venv-frontend

$pythonExe = Join-Path $root ".venv-frontend\Scripts\python.exe"
if (-not (Test-Path $pythonExe)) {
    throw "Could not find $pythonExe"
}

& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -r requirements-frontend.txt

Write-Host "Frontend environment ready: $pythonExe"
