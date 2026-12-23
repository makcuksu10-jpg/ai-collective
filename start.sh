#!/bin/bash

echo "============================================"
echo "  OZON AI Team - Запуск системы"
echo "  Замок 31 - Белгород"
echo "============================================"
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "[ОШИБКА] Python 3 не найден! Установите Python 3.11+"
    echo "Скачать: https://www.python.org/downloads/"
    exit 1
fi

# Проверка Node.js
if ! command -v node &> /dev/null; then
    echo "[ОШИБКА] Node.js не найден! Установите Node.js 20+"
    echo "Скачать: https://nodejs.org/"
    exit 1
fi

echo "[OK] Python и Node.js найдены"
echo ""

# Создание виртуального окружения если нужно
if [ ! -d "backend/venv" ]; then
    echo "[1/5] Создаю виртуальное окружение Python..."
    cd backend
    python3 -m venv venv
    cd ..
    echo "[OK] Виртуальное окружение создано"
else
    echo "[1/5] Виртуальное окружение уже существует"
fi

# Установка Python зависимостей
echo "[2/5] Проверка зависимостей Python..."
cd backend
source venv/bin/activate
pip install -r requirements.txt --quiet
cd ..

# Проверка .env
if [ ! -f "backend/.env" ]; then
    echo "[ВНИМАНИЕ] Файл .env не найден. Создаю из примера..."
    cp backend/.env.example backend/.env
    echo ""
    echo "[ВАЖНО] Откройте backend/.env и заполните API ключи:"
    echo "  - OZON_CLIENT_ID"
    echo "  - OZON_API_KEY"
    echo "  - OZON_PERFORMANCE_CLIENT_ID"
    echo "  - OZON_PERFORMANCE_CLIENT_SECRET"
    echo "  - GEMINI_API_KEY"
    echo ""
    read -p "Нажмите Enter для продолжения..."
fi

# Установка npm пакетов если нужно
if [ ! -d "node_modules" ]; then
    echo "[3/5] Установка npm пакетов..."
    npm install
else
    echo "[3/5] npm пакеты уже установлены"
fi

# Создание директорий для данных
echo "[4/5] Создание директорий для данных..."
mkdir -p data/db data/logs data/cache data/exports

echo "[5/5] Запуск системы..."
echo ""

# Запуск Backend в фоне
echo "[Backend] Запуск FastAPI сервера на порту 8000..."
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
cd ..

# Пауза для запуска backend
echo "[Backend] Ожидание запуска сервера..."
sleep 3

# Запуск Frontend
echo "[Frontend] Запуск React приложения на порту 5173..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "============================================"
echo "  [OK] Система запущена!"
echo ""
echo "  Frontend: http://localhost:5173"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "  Логин: admin"
echo "  Пароль: ozon2024"
echo ""
echo "  ВАЖНО: Сначала настройте API ключи в настройках!"
echo "============================================"
echo ""
echo "Нажмите Ctrl+C для остановки..."

# Ожидание сигнала остановки
trap "echo ''; echo '[Остановка] Завершение работы системы...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '[OK] Система остановлена'; exit" INT TERM

wait
