@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0"
set "PY=runtime\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Chay Setup.cmd de tao .venv. Xem ENVIRONMENT.md neu thieu Python 3.12.
  pause
  popd
  exit /b 1
)
"%PY%" -X utf8 -B lab.py astar --map cider --trace --compare
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto finish
"%PY%" -X utf8 -B -m algorithms.ac3
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto finish
"%PY%" -X utf8 -B examples_class.py
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto finish
"%PY%" -X utf8 -B -m simulation.scenarios S04 --trace
set "RC=%ERRORLEVEL%"
:finish
pause
popd
exit /b %RC%
