@echo off
setlocal
cd /d %~dp0
call "%~dp0tools\python_launcher.bat" main.py
pause
