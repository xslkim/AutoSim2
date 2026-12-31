@echo off
setlocal
cd /d "%~dp0..\..\.."
if "%~1"=="" (
  python -B tools\beijing_sim01\live.py H03 --coachwork
) else (
  python -B tools\beijing_sim01\live.py %* --coachwork
)
if errorlevel 1 pause
