@echo off
setlocal
cd /d "%~dp0..\..\.."
set "SITE=%~1"
if "%SITE%"=="" set "SITE=F01"
python -B tools\beijing_sim01\live.py "%SITE%" --city5 --seed 5901 --density survey --width 1280
if errorlevel 1 pause
