@echo off
echo ========================================
echo  Poultry Farm API
echo  http://localhost:8000
echo  http://localhost:8000/docs
echo ========================================
cd /d %~dp0
call "%~dp0..\tools\python_launcher.bat" api.py
pause
