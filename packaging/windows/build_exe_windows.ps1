$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectDir = (Resolve-Path (Join-Path $scriptDir '..\..')).Path
$parentDir = (Resolve-Path (Join-Path $projectDir '..')).Path
$outputDir = Join-Path $parentDir 'FinTrack_EXE_Output'
$venvDir = Join-Path $outputDir 'venv'

Write-Host "`n[1/5] Project dir: $projectDir"
Write-Host "[2/5] Output dir : $outputDir"
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

Write-Host "[3/5] Create venv..."
python -m venv "$venvDir"

$pythonExe = Join-Path $venvDir 'Scripts\python.exe'

Write-Host "[4/5] Install dependencies..."
& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -r (Join-Path $projectDir 'requirements.txt') pyinstaller

Write-Host "[5/5] Build FinTrack.exe..."
& $pythonExe -m PyInstaller `
  --noconfirm `
  --clean `
  --onefile `
  --windowed `
  --name FinTrack `
  --distpath (Join-Path $outputDir 'dist') `
  --workpath (Join-Path $outputDir 'build') `
  --specpath (Join-Path $outputDir 'spec') `
  --hidden-import matplotlib.backends.backend_qtagg `
  --hidden-import PyQt6.sip `
  --collect-data matplotlib `
  --collect-all reportlab `
  (Join-Path $projectDir 'main.py')

Write-Host "`nBuild selesai."
Write-Host "EXE: $(Join-Path $outputDir 'dist\FinTrack.exe')"
