@echo off
cd /d "%~dp0"
echo Open http://127.0.0.1:8765/ in your browser when Django starts.
venv\Scripts\python.exe manage.py runserver 127.0.0.1:8765
pause
