@echo off
setlocal
cd /d %~dp0
echo Starting Smart Farm Web Portal...
start http://127.0.0.1:5000
call "%~dp0tools\python_launcher.bat" web\app.py
pause
