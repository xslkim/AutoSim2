@echo off
setlocal
cd /d "%~dp0..\..\.."
set "ROUTE=%~1"
set "FAMILY=%~2"
if not defined ROUTE set "ROUTE=H03"
if not defined FAMILY set "FAMILY=select"
python -B tools\beijing_sim01\live.py "%ROUTE%" --width 1920 --fleet "%FAMILY%" --series V03
if errorlevel 1 pause
