@echo off
echo ========================================
echo  Poultry Farm API - Setup
echo ========================================

cd /d %~dp0

REM تثبيت المكتبات
call "%~dp0..\tools\python_launcher.bat" -m pip install -r requirements_api.txt

echo.
echo ========================================
echo  تم التثبيت. لتشغيل الـ API:
echo  run_api.bat
echo ========================================
pause
