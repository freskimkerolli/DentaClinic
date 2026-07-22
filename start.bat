@echo off
echo ============================================
echo   Klinika Dentare - Sistem Menaxhimi
echo ============================================
echo.

echo [1/4] Duke kontrolluar Python...
python --version >nul 2>&1 || (echo ERROR: Python nuk u gjet. Instaloni Python 3.11+ & pause & exit)

echo [2/4] Duke instaluar varësitë e backend...
cd backend
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
echo.

echo [3/4] Duke inicializuar databazën...
python seed.py
echo.

echo [4/4] Duke nisur serverin backend...
start "Backend API" cmd /k "cd /d %~dp0backend && venv\Scripts\activate.bat && python run.py"

echo.
echo Duke pritur që backend të startohet (5 sekonda)...
timeout /t 5 /nobreak >nul

echo Duke hapur frontend...
cd ..\frontend
if not exist node_modules (
    echo Duke instaluar node modules...
    call npm install
)
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ============================================
echo   Aplikacioni u nis me sukses!
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo ============================================
echo.
pause
