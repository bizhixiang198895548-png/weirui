@echo off
setlocal ENABLEEXTENSIONS

rem Fast launcher for WeiRui Painter GUI
rem Edit this path if your environment changes.
set "PYTHONW_EXE=c:\Users\19889\.conda\envs\pytorch\pythonw.exe"

set "PROJECT_ROOT=%~dp0"
set "MAIN_PY=%PROJECT_ROOT%main.py"

if not exist "%MAIN_PY%" (
    echo [ERROR] main.py not found: %MAIN_PY%
    pause
    exit /b 1
)

if not exist "%PYTHONW_EXE%" (
    echo [ERROR] pythonw.exe not found: %PYTHONW_EXE%
    echo Please edit PYTHONW_EXE in this file.
    pause
    exit /b 1
)

rem start detached so the cmd window can close immediately
start "" /D "%PROJECT_ROOT%" "%PYTHONW_EXE%" "%MAIN_PY%"

exit /b 0
