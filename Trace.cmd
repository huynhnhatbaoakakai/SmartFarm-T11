@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0"
set "PY=runtime\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Please follow ENVIRONMENT.md to create .venv first.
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
:finish
pause
popd
exit /b %RC%
