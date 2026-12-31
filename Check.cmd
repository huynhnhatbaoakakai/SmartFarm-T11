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
"%PY%" -X utf8 -B -m unittest discover -s tests -v
set "RC=%ERRORLEVEL%"
pause
popd
exit /b %RC%
