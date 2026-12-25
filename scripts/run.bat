@echo off
REM One-command local start (Windows). Backend: http://localhost:5000  Frontend: http://localhost:5173
cd /d "%~dp0.."
where python >nul 2>nul || (echo Python 3 is required: https://www.python.org/downloads/ & pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js is required: https://nodejs.org/ & pause & exit /b 1)
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
if not exist .env copy .env.example .env >nul
pushd frontend
call npm install --silent
popd
start "CineSense API" cmd /k ".venv\Scripts\python.exe backend\app.py"
echo Open http://localhost:5173  (log in with any username, e.g. demo)
start "" http://localhost:5173
cd frontend
call npm run dev
