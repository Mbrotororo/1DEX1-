@echo off
chcp 65001 >nul
setlocal EnableExtensions
rem Film "Dragon Egg" - final render on your own PC (Blender + video card).
rem Downloads portable Blender once into _blender, then runs pc\render_pc.py
cd /d "%~dp0.."
set "BLVER=5.2.5"
set "BLDIR=%CD%\_blender\blender-%BLVER%-windows-x64"
set "BLEXE=%BLDIR%\blender.exe"
if exist "%BLEXE%" goto have_blender

echo.
echo === Downloading Blender %BLVER% - about 400 MB, only the first time ===
if not exist "_blender" mkdir "_blender"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri 'https://download.blender.org/release/Blender5.2/blender-%BLVER%-windows-x64.zip' -OutFile '_blender\blender.zip'"
if not exist "_blender\blender.zip" goto fail_download
echo === Unpacking Blender ===
tar -xf "_blender\blender.zip" -C "_blender"
if not exist "%BLEXE%" powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Path '_blender\blender.zip' -DestinationPath '_blender' -Force"
if not exist "%BLEXE%" goto fail_download
del "_blender\blender.zip"

:have_blender
set PYTHONIOENCODING=utf-8
"%BLEXE%" -b --factory-startup --python "pc\render_pc.py" -- %*
echo.
echo Log file: renders\log_*.txt
pause
exit /b 0

:fail_download
echo.
echo Could not download Blender. Check the internet connection and run again.
pause
exit /b 1
