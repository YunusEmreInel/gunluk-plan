# One-step setup: creates .venv, installs dependencies, adds the desktop shortcut.
$ErrorActionPreference = "Stop"
$dir = $PSScriptRoot
$venv = Join-Path $dir ".venv"
if (-not (Test-Path (Join-Path $venv "Scripts\python.exe"))) {
    Write-Host "Creating virtual environment..."
    py -3 -m venv $venv 2>$null
    if (-not (Test-Path (Join-Path $venv "Scripts\python.exe"))) { python -m venv $venv }
}
Write-Host "Installing dependencies..."
& (Join-Path $venv "Scripts\python.exe") -m pip install --disable-pip-version-check -q -r (Join-Path $dir "requirements.txt")
& (Join-Path $dir "create_shortcut.ps1")
Write-Host "Done. Open 'Günlük Plan' from your desktop."
