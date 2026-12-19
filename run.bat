@echo off
title CloudKeepAlive

REM Find Python: try "python", then "py"
set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=py"
where %PY% >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install it from https://python.org
  echo Tick "Add Python to PATH" during install.
  pause
  exit /b 1
)

if not "%~1"=="" (
  %PY% "%~dp0server.py" %*
  pause
  exit /b %ERRORLEVEL%
)

echo.
echo === CloudKeepAlive ===
set "URL="
set "HOURS="
set /p URL="Your website URL (e.g. https://my-app.onrender.com): "
if "%URL%"=="" (
  echo Error: URL cannot be empty.
  pause
  exit /b 1
)
set /p HOURS="How many hours to keep it awake? (press Enter for 4): "
if "%HOURS%"=="" set "HOURS=4"

%PY% "%~dp0server.py" "%URL%" --duration %HOURS%
pause
