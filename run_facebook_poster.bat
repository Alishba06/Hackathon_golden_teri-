@echo off
REM Facebook Auto Poster - Daily Scheduler
REM Run this script daily to post automatically to Facebook

cd /d "%~dp0"

echo ========================================
echo Facebook Auto Poster - Daily Run
echo ========================================
echo.

python scripts\fb_auto_poster.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Post successful!
) else (
    echo.
    echo Post failed. Check error message above.
)

echo.
echo ========================================
