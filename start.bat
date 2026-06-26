@echo off
setlocal

echo ============================================================
echo  USMLE Prep Platform - Dev Startup
echo ============================================================

:: ── Backend setup ──────────────────────────────────────────
set BACKEND=%~dp0backend
set VENV=%BACKEND%\.venv\Scripts\activate.bat

if not exist "%BACKEND%\.venv" (
    echo [1/4] Creating Python virtual environment...
    python -m venv "%BACKEND%\.venv"
) else (
    echo [1/4] Virtual environment found.
)

echo [2/4] Installing/updating backend dependencies...
call "%VENV%" && pip install -r "%BACKEND%\requirements.txt" -q

:: ── Frontend setup ──────────────────────────────────────────
set FRONTEND=%~dp0frontend

if not exist "%FRONTEND%\node_modules" (
    echo [3/4] Installing frontend dependencies...
    cd /d "%FRONTEND%" && npm install --silent
) else (
    echo [3/4] node_modules found.
)

:: ── Launch both servers in separate windows ─────────────────
echo [4/4] Starting servers...

start "USMLE Backend (port 8000)" cmd /k "cd /d "%BACKEND%" && call .venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

start "USMLE Frontend (port 3000)" cmd /k "cd /d "%FRONTEND%" && npm run dev"

echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo  API docs: http://localhost:8000/docs
echo.
echo  Both servers are starting in separate windows.
echo  Close those windows to stop the servers.
echo ============================================================

endlocal
