@echo off
setlocal
cd /d "%~dp0"
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo Replace CHANGE_ME with your PostgreSQL password. Check DB_PORT and DB_NAME.
    echo Save the file and close Notepad to continue.
    start /wait "" notepad.exe "%CD%\.env"
)
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import flask, dotenv, psycopg2" 2>nul || (
    "%PY%" -m pip install -r requirements.txt || goto fail
)
"%PY%" database.py || goto fail
if not exist "pocket.sqlite3" goto run
if exist ".imported" goto run
choice /C YN /M "Import pocket.sqlite3 into empty PostgreSQL tables now"
if errorlevel 2 goto run
"%PY%" migrate.py || goto fail
echo done >.imported
:run
echo Open http://127.0.0.1:5051
"%PY%" app.py
pause
exit /b
:fail
echo Check the error above. See README.md for help.
pause
exit /b 1
