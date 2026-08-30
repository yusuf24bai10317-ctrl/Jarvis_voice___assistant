@echo off
REM Launches Jarvis and logs any errors to jarvis_log.txt in this folder.
REM Used by Task Scheduler for reliable auto-start.

cd /d "%~dp0"
echo ===== Launch attempt: %date% %time% ===== >> jarvis_log.txt
pythonw.exe main.py >> jarvis_log.txt 2>&1
