@echo off
setlocal
cd /d "%~dp0"
echo === Krikbuzz Live V4.1 Final Edition ===
where python >nul 2>&1
if errorlevel 1 (
 echo Python not found. Install Python 3.11 or newer and enable Add Python to PATH.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 python -m venv .venv
 if errorlevel 1 goto :failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :failed
echo.
echo Website: http://127.0.0.1:8000/
echo Open the Website URL above (not /docs).
echo Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto :failed
exit /b 0
:failed
echo Startup failed. Check the error above.
pause
exit /b 1
