@echo off
setlocal

set "ROOT_DIR=%~dp0.."
set "PYTHON_EXE="

if exist "%ROOT_DIR%\env\Scripts\python.exe" (
    "%ROOT_DIR%\env\Scripts\python.exe" --version >nul 2>nul
    if not errorlevel 1 set "PYTHON_EXE=%ROOT_DIR%\env\Scripts\python.exe"
)

if defined PYTHON_EXE (
    "%PYTHON_EXE%" %*
    exit /b %errorlevel%
)

where py >nul 2>nul
if not errorlevel 1 (
    py -3 %*
    exit /b %errorlevel%
)

where python >nul 2>nul
if not errorlevel 1 (
    python %*
    exit /b %errorlevel%
)

echo Python was not found. Install Python 3.8+ or rebuild the env folder.
exit /b 1
