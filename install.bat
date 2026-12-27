@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" python -m venv venv || ( echo [ERROR] venv failed & pause & exit /b 1 )
"venv\Scripts\python.exe" -m pip install -r requirements.txt || ( echo [ERROR] pip failed & pause & exit /b 1 )
echo ok> "venv\.deps_ok"
pushd frontend
call npm install || ( popd & echo [ERROR] npm failed & pause & exit /b 1 )
echo ok> "node_modules\.deps_ok"
popd
echo Install complete. Now run run.bat
pause
