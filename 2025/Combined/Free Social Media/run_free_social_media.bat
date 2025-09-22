@echo off
rem ------------------------------------------------------------------
rem  **EDIT THESE TWO LINES** to match the real, full paths
rem ------------------------------------------------------------------
set "VENV_DIR=C:\Users\...\.venv"
set "TASK_SCRIPT=C:\Users\...\free_social_media.py"

rem ------------------------------------------------------------------
rem  Launch
rem ------------------------------------------------------------------
"%VENV_DIR%\Scripts\python.exe"  "%TASK_SCRIPT%"
if errorlevel 1 (
    echo.
    echo The experiment script ended with errors.  Press any key to close…
    pause >nul
)
