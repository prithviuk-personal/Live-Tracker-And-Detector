@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
python visual_main.py
pause
