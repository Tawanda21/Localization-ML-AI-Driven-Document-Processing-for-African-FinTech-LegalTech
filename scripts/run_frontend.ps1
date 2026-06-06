param(
    [int]$Port = 8501,
    [string]$Host = "0.0.0.0"
)

$ErrorActionPreference = "Stop"

$root = (Resolve-Path "$PSScriptRoot\..").Path
Set-Location $root

$pythonExe = Join-Path $root ".venv-frontend\Scripts\python.exe"
if (-not (Test-Path $pythonExe)) {
    throw "Missing .venv-frontend. Run .\scripts\setup_frontend_env.ps1 first."
}

& $pythonExe -m streamlit run frontend/streamlit_app.py --server.port $Port --server.address $Host
