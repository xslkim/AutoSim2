@echo off
setlocal
cd /d "%~dp0..\.."
if "%~1"=="" (
  python -B tools\beijing_sim01\live.py H03
) else (
  python -B tools\beijing_sim01\live.py %*
)
if errorlevel 1 pause
