@echo off
echo ========================================
echo   OZON AI Team — Запуск системы
echo   Замок 31, Белгород
echo ========================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден! Установите Python 3.11+
    pause
    exit /b 1
)

REM Проверка Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Node.js не найден! Установите Node.js 20+
    pause
    exit /b 1
)

REM Создание директорий
if not exist "data\db" mkdir "data\db"
if not exist "data\logs" mkdir "data\logs"
if not exist "data\cache" mkdir "data\cache"
if not exist "data\exports" mkdir "data\exports"

REM Копирование .env если нет
if not exist "backend\.env" (
    echo [INFO] Создаю .env из шаблона...
    copy "backend\.env.example" "backend\.env"
    echo [ВНИМАНИЕ] Заполните backend\.env своими API ключами!
    echo.
)

echo [1/3] Установка Python зависимостей...
cd backend
pip install -r requirements.txt --quiet
cd ..

echo [2/3] Установка Playwright браузеров...
cd backend
python -m playwright install chromium
cd ..

echo [3/3] Установка Frontend зависимостей...
cd frontend
npm install --silent
cd ..

echo.
echo ========================================
echo   Запуск Backend (FastAPI)...
echo ========================================
cd backend
start "OZON AI - Backend" cmd /c "python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
cd ..

timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo   Запуск Frontend (Vite)...
echo ========================================
cd frontend
start "OZON AI - Frontend" cmd /c "npm run dev"
cd ..

echo.
echo ========================================
echo   СИСТЕМА ЗАПУЩЕНА!
echo.
echo   Frontend: http://localhost:5173
echo   Backend API: http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo   Логин: admin
echo   Пароль: ozon2024
echo ========================================
echo.
pause
