@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title FLUX Kontext GTX1070 - Gradio

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Portable environment is missing.
  echo Run INSTALL.bat first.
  pause
  exit /b 1
)

if not exist "runtime\sdcpp\bin\sd-cli.exe" (
  echo [ERROR] stable-diffusion.cpp engine is missing.
  echo Run INSTALL.bat again.
  pause
  exit /b 1
)

if not exist "outputs" mkdir "outputs"
if not exist "temp" mkdir "temp"
if not exist "logs" mkdir "logs"
if not exist "cache" mkdir "cache"

set "PATH=%CD%\runtime\sdcpp\bin;%PATH%"
set "HF_HOME=%CD%\cache\huggingface"
set "HF_HUB_ENABLE_HF_TRANSFER=0"
set "UV_CACHE_DIR=%CD%\cache\uv"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

echo ============================================================
echo   FLUX.1 Kontext Q3_K_S / GTX 1070 / Gradio
echo   Browser: http://127.0.0.1:7860
echo ============================================================
echo.

".venv\Scripts\python.exe" app.py
set "ERR=%ERRORLEVEL%"
if not "%ERR%"=="0" (
  echo.
  echo [ERROR] The app closed with code %ERR%.
  echo Check the newest file in the logs folder.
  pause
)
exit /b %ERR%
