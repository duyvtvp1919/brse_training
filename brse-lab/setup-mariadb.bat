@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install --no-index --find-links vendor -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe tools\configure_mariadb.py
if errorlevel 1 goto fail
docker compose up -d --wait
if errorlevel 1 goto fail
.venv\Scripts\python.exe tools\bootstrap_mariadb.py
if errorlevel 1 goto fail
.venv\Scripts\python.exe tools\select_database.py mariadb
if errorlevel 1 goto fail
echo Ready. DBeaver settings: data\dbeaver-connection.txt
echo Start the app using start.bat. Do not share credentials in screenshots.
pause
exit /b
:fail
echo Setup failed. Check Docker Desktop is running and port 3307 is free.
echo Existing application data is preserved. See README.md.
pause
