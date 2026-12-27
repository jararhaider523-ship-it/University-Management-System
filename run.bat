@echo off
setlocal
cd /d "%~dp0"
title University Management System - Launcher

where python >nul 2>&1
if errorlevel 1 ( echo [ERROR] Python not found. Install Python 3.10+ from python.org and tick "Add to PATH". & pause & exit /b 1 )
where npm >nul 2>&1
if errorlevel 1 ( echo [ERROR] Node.js/npm not found. Install Node.js LTS from nodejs.org. & pause & exit /b 1 )

if not exist "venv\Scripts\python.exe" (
  echo [1/3] Creating virtual environment...
  python -m venv venv
  if errorlevel 1 ( echo [ERROR] Could not create virtual environment. & pause & exit /b 1 )
)
if not exist "venv\.deps_ok" (
  echo [2/3] Installing Python packages ^(first run only^)...
  "venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 ( echo [ERROR] pip install failed. Check your internet connection. & pause & exit /b 1 )
  echo ok> "venv\.deps_ok"
)
if not exist "frontend\node_modules\.deps_ok" (
  echo [3/3] Installing frontend packages ^(first run only^)...
  pushd frontend
  call npm install
  if errorlevel 1 ( popd & echo [ERROR] npm install failed. Check your internet connection. & pause & exit /b 1 )
  echo ok> "node_modules\.deps_ok"
  popd
)

echo Starting backend and frontend...
start "UMS Backend" /D "%~dp0backend" "%~dp0venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
start "UMS Frontend" /D "%~dp0frontend" cmd /c npm run dev
timeout /t 6 /nobreak >nul
start "" http://localhost:5173
echo.
echo   Frontend : http://localhost:5173
echo   Backend  : http://127.0.0.1:8000
echo   API docs : http://127.0.0.1:8000/docs
echo   Stop     : run stop.bat
echo.
pause
