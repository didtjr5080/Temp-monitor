$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectDir

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "가상환경이 없습니다. 먼저 python -m venv .venv 를 실행하세요."
    exit 1
}

if (-not (Test-Path "serviceAccountKey.json")) {
    Write-Host "serviceAccountKey.json 파일이 없습니다. exe 내부에 포함하려면 pyqt_monitor 폴더에 파일을 배치하세요."
    exit 1
}

.venv\Scripts\python.exe -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --add-data "serviceAccountKey.json;." `
    --name PatientEnvironmentMonitor `
    main.py

Write-Host ""
Write-Host "빌드 완료: dist\PatientEnvironmentMonitor.exe"
Write-Host "serviceAccountKey.json이 exe 내부에 포함되었습니다."
