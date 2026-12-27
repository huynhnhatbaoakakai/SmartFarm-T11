@echo off
setlocal
pushd "%~dp0"
set "PY=runtime\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Please follow ENVIRONMENT.md to create .venv first.
  pause
  popd
  exit /b 1
)
"%PY%" -B main.py
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" pause
popd
exit /b %RC%
