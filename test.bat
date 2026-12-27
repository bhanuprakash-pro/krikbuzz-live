@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
".venv\Scripts\python.exe" -m pip install -r requirements-test.txt
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" tests\load_test.py
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" tests\two_instance_test.py
if errorlevel 1 exit /b 1
where node >nul 2>&1
if not errorlevel 1 (
 ".venv\Scripts\python.exe" tests\frontend_events.py
 if errorlevel 1 exit /b 1
)
pause
