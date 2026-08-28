@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"
title FLUX Kontext GTX1070 - Installer

set "SDCPP_TAG=master-829-0a565f2"
set "SDCPP_COMMIT=0a565f2"
set "SDCPP_ZIP=sd-master-0a565f2-bin-win-cuda12-x64.zip"
set "CUDART_ZIP=cudart-sd-bin-win-cu12-x64.zip"
set "BASE_URL=https://github.com/leejet/stable-diffusion.cpp/releases/download/%SDCPP_TAG%"
set "UV_PYTHON_INSTALL_DIR=%CD%\runtime\python"
set "UV_CACHE_DIR=%CD%\cache\uv"
set "UV_MANAGED_PYTHON=1"
set "UV_PYTHON_INSTALL_REGISTRY=0"

cls
echo ============================================================
echo   FLUX.1 Kontext Q3_K_S - GTX 1070 Portable Installer
echo ============================================================
echo.
echo This installer keeps Python, cache, engine and models local.
echo Models are NOT downloaded here - the Gradio UI downloads them
echo on first use so interrupted downloads can resume cleanly.
echo.

if not exist "runtime" mkdir "runtime"
if not exist "runtime\downloads" mkdir "runtime\downloads"
if not exist "runtime\sdcpp" mkdir "runtime\sdcpp"
if not exist "models" mkdir "models"
if not exist "outputs" mkdir "outputs"
if not exist "temp" mkdir "temp"
if not exist "logs" mkdir "logs"
if not exist "cache" mkdir "cache"

where powershell.exe >nul 2>&1
if errorlevel 1 (
  echo [ERROR] PowerShell is required on Windows 10/11.
  pause
  exit /b 1
)

rem ------------------------------------------------------------
rem Bootstrap uv - a tiny package/Python manager kept locally.
rem ------------------------------------------------------------
if not exist "runtime\uv.exe" (
  echo [1/5] Downloading uv...
  powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; Invoke-WebRequest -UseBasicParsing 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile 'runtime\downloads\uv.zip'; Expand-Archive -Force 'runtime\downloads\uv.zip' 'runtime\uv_tmp'; $u=Get-ChildItem 'runtime\uv_tmp' -Recurse -Filter 'uv.exe' | Select-Object -First 1; if(-not $u){throw 'uv.exe not found'}; Copy-Item $u.FullName 'runtime\uv.exe' -Force; Remove-Item 'runtime\uv_tmp' -Recurse -Force; Remove-Item 'runtime\downloads\uv.zip' -Force"
  if errorlevel 1 goto :fail
) else (
  echo [1/5] uv already present.
)

rem ------------------------------------------------------------
rem Download a pinned CUDA12 stable-diffusion.cpp build.
rem CUDA12 build includes sm_61 support used by GTX 1070/Pascal.
rem ------------------------------------------------------------
if not exist "runtime\sdcpp\bin\sd-cli.exe" (
  echo [2/5] Downloading stable-diffusion.cpp CUDA12 engine...
  powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop'; Invoke-WebRequest -UseBasicParsing '%BASE_URL%/%SDCPP_ZIP%' -OutFile 'runtime\downloads\sdcpp.zip'; Invoke-WebRequest -UseBasicParsing '%BASE_URL%/%CUDART_ZIP%' -OutFile 'runtime\downloads\cudart.zip'; Remove-Item 'runtime\sdcpp\extract' -Recurse -Force -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force 'runtime\sdcpp\extract' | Out-Null; Expand-Archive -Force 'runtime\downloads\sdcpp.zip' 'runtime\sdcpp\extract'; Expand-Archive -Force 'runtime\downloads\cudart.zip' 'runtime\sdcpp\extract'; New-Item -ItemType Directory -Force 'runtime\sdcpp\bin' | Out-Null; $exe=Get-ChildItem 'runtime\sdcpp\extract' -Recurse -Filter 'sd-cli.exe' | Select-Object -First 1; if(-not $exe){throw 'sd-cli.exe not found in downloaded build'}; Get-ChildItem $exe.Directory.FullName -File | Copy-Item -Destination 'runtime\sdcpp\bin' -Force; Get-ChildItem 'runtime\sdcpp\extract' -Recurse -File -Filter '*.dll' | Copy-Item -Destination 'runtime\sdcpp\bin' -Force; Remove-Item 'runtime\downloads\sdcpp.zip','runtime\downloads\cudart.zip' -Force"
  if errorlevel 1 goto :fail
) else (
  echo [2/5] stable-diffusion.cpp already present.
)

rem ------------------------------------------------------------
rem Install a project-local Python 3.11 and virtual environment.
rem ------------------------------------------------------------
echo [3/5] Preparing local Python 3.11...
"runtime\uv.exe" python install 3.11
if errorlevel 1 goto :fail

if not exist ".venv\Scripts\python.exe" (
  "runtime\uv.exe" venv --python 3.11 --managed-python .venv
  if errorlevel 1 goto :fail
)

rem ------------------------------------------------------------
rem Install only the lightweight Gradio/download dependencies.
rem No PyTorch is needed: inference is native C++/CUDA.
rem ------------------------------------------------------------
echo [4/5] Installing Gradio and download helpers...
"runtime\uv.exe" pip install --python ".venv\Scripts\python.exe" -r requirements.txt
if errorlevel 1 goto :fail

rem ------------------------------------------------------------
rem Smoke test.
rem ------------------------------------------------------------
echo [5/5] Running environment check...
set "PATH=%CD%\runtime\sdcpp\bin;%PATH%"
set "HF_HOME=%CD%\cache\huggingface"
".venv\Scripts\python.exe" check_env.py
if errorlevel 1 (
  echo.
  echo [WARNING] Installation completed, but the environment check found an issue.
  echo Read the message above. You can still run START.bat after fixing it.
  pause
  exit /b 2
)

echo.
echo ============================================================
echo   INSTALLATION COMPLETE
echo ============================================================
echo Next: double-click START.bat
echo Then use "Download / check models" in the web UI.
echo.
pause
exit /b 0

:fail
echo.
echo ============================================================
echo   INSTALLATION FAILED
echo ============================================================
echo Check your internet connection and the messages above.
echo Nothing outside this folder was modified.
echo.
pause
exit /b 1
