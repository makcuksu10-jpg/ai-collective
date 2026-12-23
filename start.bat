@echo off
chcp 65001 >nul
echo ============================================
echo   OZON AI Team - Запуск системы
echo   Замок 31 - Белгород
echo ============================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден! Установите Python 3.11+
    echo Скачать: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Проверка Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Node.js не найден! Установите Node.js 20+
    echo Скачать: https://nodejs.org/
    pause
    exit /b 1
)

echo [OK] Python и Node.js найдены
echo.

REM Создание виртуального окружения если нужно
if not exist backend\venv (
    echo [1/5] Создаю виртуальное окружение Python...
    cd backend
    python -m venv venv
    cd ..
    echo [OK] Виртуальное окружение создано
) else (
    echo [1/5] Виртуальное окружение уже существует
)

REM Установка Python зависимостей
echo [2/5] Проверка зависимостей Python...
cd backend
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
cd ..

REM Проверка .env
if not exist backend\.env (
    echo [ВНИМАНИЕ] Файл .env не найден. Создаю из примера...
    copy backend\.env.example backend\.env
    echo.
    echo [ВАЖНО] Откройте backend\.env и заполните API ключи:
    echo   - OZON_CLIENT_ID
    echo   - OZON_API_KEY
    echo   - OZON_PERFORMANCE_CLIENT_ID
    echo   - OZON_PERFORMANCE_CLIENT_SECRET
    echo   - GEMINI_API_KEY
    echo.
    pause
)

REM Установка npm пакетов если нужно
if not exist node_modules (
    echo [3/5] Установка npm пакетов...
    call npm install
) else (
    echo [3/5] npm пакеты уже установлены
)

REM Создание директорий для данных
echo [4/5] Создание директорий для данных...
if not exist data\db mkdir data\db
if not exist data\logs mkdir data\logs
if not exist data\cache mkdir data\cache
if not exist data\exports mkdir data\exports

echo [5/5] Запуск системы...
echo.

REM Запуск Backend в фоне
echo [Backend] Запуск FastAPI сервера на порту 8000...
cd backend
start "OZON AI Backend" cmd /c "call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
cd ..

REM Пауза для запуска backend
echo [Backend] Ожидание запуска сервера...
timeout /t 3 /nobreak >nul

REM Запуск Frontend
echo [Frontend] Запуск React приложения на порту 5173...
start "OZON AI Frontend" cmd /c "npm run dev"

echo.
echo ============================================
echo   [OK] Система запущена!
echo.
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo   Логин: admin
echo   Пароль: ozon2024
echo.
echo   ВАЖНО: Сначала настройте API ключи в настройках!
echo ============================================
echo.
echo Нажмите любую клавишу для остановки...
pause >nul

REM Остановка всех процессов
echo.
echo [Остановка] Завершение работы системы...
taskkill /FI "WINDOWTITLE eq OZON AI Backend*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq OZON AI Frontend*" /T /F >nul 2>&1
echo [OK] Система остановлена
