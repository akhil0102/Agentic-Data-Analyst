@echo off
echo Starting Autonomous AI Data Analyst Backend...
start "FastAPI Backend" cmd /k ""%~dp0venv\Scripts\python.exe" "%~dp0backend\main.py""

echo Starting Vite React Frontend...
cd /d "%~dp0frontend"
start "React Frontend" cmd /k "npm run dev"

echo Application launching!
echo Backend API: http://127.0.0.1:8000
echo Frontend UI: http://localhost:3000
