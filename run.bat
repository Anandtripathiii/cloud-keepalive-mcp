@echo off
title CloudKeepAlive - Keep Your Deployment Awake
cls
echo ======================================================================
echo  CloudKeepAlive: Anti-Cold-Start Guard (Render, Fly.io, Glitch, etc.)
echo ======================================================================
echo.
python "%~dp0server.py" %*
pause
