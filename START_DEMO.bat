@echo off
title FOILED! demo
cd /d "%~dp0"
set FOILED_SILENT=1
set PYTHONUTF8=1
start "" http://127.0.0.1:8011/studio/
python -m show.server
pause
