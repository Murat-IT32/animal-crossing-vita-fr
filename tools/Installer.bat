@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
 python patch.py %1
) else (
 py -3 patch.py %1
)
pause
