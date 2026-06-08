$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $PSScriptRoot
Set-Location $RootDir

Write-Host "Building frontend..."
npm run build:frontend

Write-Host "Copying frontend assets into backend/static..."
node scripts/copy-static.js

Write-Host "Installing PyInstaller if needed..."
uv pip install pyinstaller | Out-Null

Write-Host "Building Python sidecar..."
uv run pyinstaller --clean --noconfirm scripts/llm-council-api.spec

$TargetTriple = (rustc --print host-tuple).Trim()
$SidecarSrc = Join-Path $RootDir "dist\llm-council-api.exe"
$SidecarDest = Join-Path $RootDir "src-tauri\llm-council-api-$TargetTriple.exe"

if (-not (Test-Path $SidecarSrc)) {
  throw "Sidecar binary not found at $SidecarSrc"
}

Copy-Item $SidecarSrc $SidecarDest -Force
Write-Host "Sidecar ready at $SidecarDest"
