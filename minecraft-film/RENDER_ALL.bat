@echo off
chcp 65001 >nul
setlocal EnableExtensions
rem Whole film (~20 min): parts 1-7 one after another (1080p 60 fps, sound, music),
rem then joined into renders\film_final60.mp4. About 5 days on an RTX 5060.
rem You can close the window at any time: next run skips finished shots and parts.
rem Before each part, if this folder is a git clone, fresh changes are pulled from GitHub.
cd /d "%~dp0"
set "BLEXE=%CD%\_blender\blender-5.2.5-windows-x64\blender.exe"
if not exist "%BLEXE%" (
  echo Blender is not downloaded yet: run RENDER_TEST.bat once, then this file again.
  pause
  exit /b 1
)
set PYTHONIOENCODING=utf-8
if not exist "renders\logs" mkdir "renders\logs"

for %%P in (1 2 3 4 5 6 7) do call :part %%P

echo.
echo === Joining parts into renders\film_final60.mp4 ===
"%BLEXE%" -b --factory-startup --python "tools\join_parts.py" -- final60 > "renders\logs\join_film.txt" 2>&1
findstr /b "DONE ERROR" "renders\logs\join_film.txt"
echo.
echo Logs: renders\log_part*.txt, renders\logs\join_film.txt
pause
exit /b 0

:part
if exist "renders\part%1_final60.mp4" (
  echo === part%1: already done ^(renders\part%1_final60.mp4^) ===
  exit /b 0
)
if exist "..\.git" (
  echo === git pull ===
  git -C .. pull --rebase --autostash
)
echo.
echo === part%1 ===
"%BLEXE%" -b --factory-startup --python "pc\render_pc.py" -- part%1
if not exist "renders\part%1_final60.mp4" (
  echo === part%1: second try ^(shots that failed^) ===
  "%BLEXE%" -b --factory-startup --python "pc\render_pc.py" -- part%1
)
exit /b 0
