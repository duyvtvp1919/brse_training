@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -c "import openpyxl, pymysql" >nul 2>&1
if errorlevel 1 .venv\Scripts\python.exe -m pip install --no-index --find-links vendor -r requirements.txt
if errorlevel 1 goto fail
echo Use the exact URL printed by the server below. Default port: 8765.
echo Keep this window open while using the demo.
echo For the MariaDB course, run setup-mariadb.bat once before starting.
.venv\Scripts\python.exe server.py
pause
exit /b
:fail
echo Setup failed. Please install Python 3.10+ and check README.md.
pause
`
