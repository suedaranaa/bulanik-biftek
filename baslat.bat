@echo off
rem Bulanik Biftek: sunucuyu ve arayuzu iki ayri pencerede acar
cd /d "%~dp0"

set "PY=python"
if exist "backend\venv\Scripts\python.exe" (
    "backend\venv\Scripts\python.exe" -c "import flask, flask_cors, skfuzzy, sklearn" >nul 2>&1 && set "PY=%~dp0backend\venv\Scripts\python.exe"
)

"%PY%" -c "import flask, flask_cors, skfuzzy, sklearn" >nul 2>&1
if errorlevel 1 (
    echo Python paketleri eksik. README.md icindeki kurulum adimlarini uygulayin.
    pause
    exit /b 1
)

if not exist "frontend\node_modules" (
    echo Arayuz paketleri eksik: frontend klasorunde "npm install" calistirin.
    pause
    exit /b 1
)

start "Biftek API" cmd /k "cd /d "%~dp0backend" && "%PY%" app.py"
start "Biftek Arayuz" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --open"
