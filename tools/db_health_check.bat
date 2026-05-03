@echo off
setlocal
cd /d %~dp0..
call "%~dp0python_launcher.bat" tools\db_health_check.py
pause
