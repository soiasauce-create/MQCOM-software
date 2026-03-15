@echo off
title Sabvoton Controller
echo Starting Sabvoton Controller...
cd /d "%~dp0"
start "" "chrome.exe" --new-window "http://localhost:5000"
timeout /t 2 /noredirect > nul
python server.py
pause