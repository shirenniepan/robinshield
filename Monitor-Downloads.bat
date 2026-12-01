@echo off
cd /d %~dp0
echo Monitoring your Downloads folder. New files will be scanned automatically.
echo Keep this window open. Press Ctrl+C to stop.
python -m robinshield.cli monitor "%USERPROFILE%\Downloads" --quarantine
pause
