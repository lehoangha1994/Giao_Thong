@echo off
rem ==================================================================
rem  Traffic AI - file chay chung (tac gia: LE HOANG HA)
rem  Nhap dup de mo menu, hoac go: run.bat check | test | api | video
rem  | evaluate | ui | setup --force   (chi tiet: run.bat --help)
rem  Lan dau: tu tao .venv va cai thu vien trong requirements.txt.
rem ==================================================================
setlocal EnableExtensions
cd /d "%~dp0"
title Traffic AI - LE HOANG HA

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if exist "%VENV_PY%" goto deps

echo Chua co moi truong .venv, dang tim Python 3.12 tro len...
set "BASE_PY="
call :try py -3
call :try python
call :try python3
if exist "%USERPROFILE%\anaconda3\python.exe" call :try "%USERPROFILE%\anaconda3\python.exe"
if exist "%USERPROFILE%\miniconda3\python.exe" call :try "%USERPROFILE%\miniconda3\python.exe"
for %%V in (313 312) do if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" call :try "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"

if not defined BASE_PY (
    echo [LOI] Khong tim thay Python 3.12 tro len.
    echo Cai Python tai https://www.python.org/downloads/ roi chay lai run.bat
    goto fail
)
echo Dung Python: %BASE_PY%
echo Dang tao moi truong ao .venv ...
"%BASE_PY%" -m venv "%~dp0.venv"
if errorlevel 1 (
    echo [LOI] Tao .venv that bai.
    goto fail
)

:deps
rem Chi cai thu vien khi requirements.txt thay doi so voi lan cai truoc.
"%VENV_PY%" "%~dp0run.py" setup
if errorlevel 1 goto fail
"%VENV_PY%" "%~dp0run.py" %*
exit /b %ERRORLEVEL%

:fail
pause
exit /b 1

rem ------------------------------------------------------------------
rem :try <lenh python>  -> dat BASE_PY neu lenh do la Python >= 3.12
rem ------------------------------------------------------------------
:try
if defined BASE_PY exit /b 0
set "PROBE=%TEMP%\traffic_ai_python_probe.txt"
%* -c "import sys;sys.hexversion>=0x30C0000 and print(sys.executable)" > "%PROBE%" 2>nul
if exist "%PROBE%" (
    set /p BASE_PY=<"%PROBE%"
    del "%PROBE%" >nul 2>&1
)
exit /b 0
