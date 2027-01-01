@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0"
set "VENV=.venv\Scripts\python.exe"
if exist "%VENV%" goto install
for %%P in ("py -3.12" "python" "py -3") do (
  %%~P -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
  if not errorlevel 1 (
    %%~P -m venv .venv
    if errorlevel 1 goto failed
    goto install
  )
)
echo Khong tim thay Python 3.12. Cai Python 3.12 va Python Launcher theo ENVIRONMENT.md.
goto error
:install
"%VENV%" --version
if errorlevel 1 goto failed
"%VENV%" -X utf8 -m pip install -r requirements.txt
if errorlevel 1 goto failed
"%VENV%" -X utf8 -c "import pygame; print('pygame-ce', pygame.version.ver)"
if errorlevel 1 goto failed
echo Cai dat xong. Mo Play.cmd hoac Check.cmd.
popd
exit /b 0
:failed
echo Loi tao .venv hoac cai pygame-ce. Kiem tra Python, mang va quyen ghi thu muc.
echo Xem ENVIRONMENT.md va thong bao loi phia tren.
:error
pause
popd
exit /b 1
