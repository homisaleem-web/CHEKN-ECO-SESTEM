@echo off
setlocal
cd /d %~dp0

set "PYTHON_CMD="

where py >nul 2>nul
if not errorlevel 1 set "PYTHON_CMD=py -3"

if not defined PYTHON_CMD (
    where python >nul 2>nul
    if not errorlevel 1 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    echo Python was not found.
    echo Install Python 3.8+ from python.org and enable "Add Python to PATH".
    pause
    exit /b 1
)

if exist "env\Scripts\python.exe" (
    "env\Scripts\python.exe" --version >nul 2>nul
    if errorlevel 1 (
        echo The existing env folder is broken.
        echo Rename env to env_old, then run setup_env.bat again.
        pause
        exit /b 1
    )
) else (
    echo Creating virtual environment...
    %PYTHON_CMD% -m venv env
    if errorlevel 1 (
        echo Failed to create the virtual environment.
        pause
        exit /b 1
    )
)

echo Installing desktop and web requirements...
"env\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo Failed to upgrade pip.
    pause
    exit /b 1
)

"env\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install requirements.txt.
    pause
    exit /b 1
)

echo Installing API requirements...
"env\Scripts\python.exe" -m pip install -r poultry_app\requirements_api.txt
if errorlevel 1 (
    echo Failed to install API requirements.
    pause
    exit /b 1
)

echo.
echo Environment is ready.
echo Run run.bat for desktop or run_web.bat for web.
pause
