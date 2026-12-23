#!/bin/bash
echo "========================================"
echo "  OZON AI Team — Запуск системы"
echo "  Замок 31, Белгород"
echo "========================================"
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "[ОШИБКА] Python3 не найден!"
    exit 1
fi

# Проверка Node.js
if ! command -v node &> /dev/null; then
    echo "[ОШИБКА] Node.js не найден!"
    exit 1
fi

# Создание директорий
mkdir -p data/db data/logs data/cache data/exports

# Копирование .env
if [ ! -f "backend/.env" ]; then
    echo "[INFO] Создаю .env из шаблона..."
    cp backend/.env.example backend/.env
    echo "[ВНИМАНИЕ] Заполните backend/.env своими API ключами!"
fi

echo "[1/3] Установка Python зависимостей..."
cd backend
pip install -r requirements.txt --quiet
cd ..

echo "[2/3] Установка Playwright браузеров..."
cd backend
python3 -m playwright install chromium
cd ..

echo "[3/3] Установка Frontend зависимостей..."
cd frontend
npm install --silent
cd ..

echo ""
echo "========================================"
echo "  Запуск Backend (FastAPI)..."
echo "========================================"
cd backend
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload &
BACKEND_PID=$!
cd ..

sleep 3

echo ""
echo "========================================"
echo "  Запуск Frontend (Vite)..."
echo "========================================"
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "  СИСТЕМА ЗАПУЩЕНА!"
echo ""
echo "  Frontend: http://localhost:5173"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "  Логин: admin"
echo "  Пароль: ozon2024"
echo "========================================"
echo ""
echo "Нажмите Ctrl+C для остановки"
wait
