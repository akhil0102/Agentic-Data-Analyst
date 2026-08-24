# Autonomous AI Data Analyst Application Launcher
Write-Host "Starting Autonomous AI Data Analyst Backend & Frontend..." -ForegroundColor Green

$scriptDir = $PSScriptRoot

# Start FastAPI Backend in new window
Start-Process -FilePath "$scriptDir\venv\Scripts\python.exe" -ArgumentList "`"$scriptDir\backend\main.py`"" -WorkingDirectory "$scriptDir"

Write-Host "FastAPI Backend starting on http://127.0.0.1:8000..." -ForegroundColor Cyan

# Start Frontend Dev Server
Set-Location -Path "$scriptDir\frontend"
npm run dev
