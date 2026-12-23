@echo off
chcp 65001 >nul
echo ============================================
echo   🤖 OZON AI Team — Запуск системы
echo   Замок 31 • Белгород
echo ============================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден! Установите Python 3.11+
    echo Скачать: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Проверка Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js не найден! Установите Node.js 20+
    echo Скачать: https://nodejs.org/
    pause
    exit /b 1
)

echo ✓ Python и Node.js найдены
echo.

REM Проверка .env
if not exist backend\.env (
    echo ⚠️  Файл .env не найден. Создаю из примера...
    copy backend\.env.example backend\.env
    echo ⚠️  ВАЖНО: Заполните backend\.env своими API ключами!
    echo.
    pause
)

REM Создание виртуального окружения если нужно
if not exist backend\venv (
    echo 📦 Создаю виртуальное окружение Python...
    cd backend
    python -m venv venv
    cd ..
    echo ✓ Виртуальное окружение создано
)

REM Активация venv и установка зависимостей
echo 📦 Проверка зависимостей Python...
cd backend
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
cd ..

REM Установка npm пакетов если нужно
if not exist node_modules (
    echo 📦 Установка npm пакетов...
    npm install
)

echo.
echo 🚀 Запуск системы...
echo.

REM Запуск Backend в фоне
echo [1/2] Запуск Backend (FastAPI)...
cd backend
start "OZON AI Backend" cmd /c "call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
cd ..

REM Пауза для запуска backend
timeout /t 3 /nobreak >nul

REM Запуск Frontend
echo [2/2] Запуск Frontend (React)...
start "OZON AI Frontend" cmd /c "npm run dev"

echo.
echo ============================================
echo   ✅ Система запущена!
echo.
echo   🌐 Frontend: http://localhost:5173
echo   📡 API:      http://localhost:8000
echo   📚 API Docs: http://localhost:8000/docs
echo.
echo   Логин: admin
echo   Пароль: ozon2024
echo ============================================
echo.
echo Нажмите любую клавишу для остановки...
pause >nul

REM Остановка всех процессов
echo 🛑 Остановка системы...
taskkill /FI "WINDOWTITLE eq OZON AI Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq OZON AI Frontend*" /T /F >nul 2>&1
echo 👋 Система остановлена
