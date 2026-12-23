#!/bin/bash

echo "============================================"
echo "  🤖 OZON AI Team — Запуск системы"
echo "  Замок 31 • Белгород"
echo "============================================"
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден! Установите Python 3.11+"
    exit 1
fi

# Проверка Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js не найден! Установите Node.js 20+"
    exit 1
fi

echo "✓ Python и Node.js найдены"
echo ""

# Проверка .env
if [ ! -f backend/.env ]; then
    echo "⚠️  Файл .env не найден. Создаю из примера..."
    cp backend/.env.example backend/.env
    echo "⚠️  ВАЖНО: Заполните backend/.env своими API ключами!"
    echo ""
    read -p "Нажмите Enter для продолжения..."
fi

# Создание виртуального окружения если нужно
if [ ! -d backend/venv ]; then
    echo "📦 Создаю виртуальное окружение Python..."
    cd backend
    python3 -m venv venv
    cd ..
    echo "✓ Виртуальное окружение создано"
fi

# Активация venv и установка зависимостей
echo "📦 Проверка зависимостей Python..."
cd backend
source venv/bin/activate
pip install -r requirements.txt --quiet
cd ..

# Установка npm пакетов если нужно
if [ ! -d node_modules ]; then
    echo "📦 Установка npm пакетов..."
    npm install
fi

echo ""
echo "🚀 Запуск системы..."
echo ""

# Запуск Backend в фоне
echo "[1/2] Запуск Backend (FastAPI)..."
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
cd ..

# Пауза для запуска backend
sleep 3

# Запуск Frontend
echo "[2/2] Запуск Frontend (React)..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "============================================"
echo "  ✅ Система запущена!"
echo ""
echo "  🌐 Frontend: http://localhost:5173"
echo "  📡 API:      http://localhost:8000"
echo "  📚 API Docs: http://localhost:8000/docs"
echo ""
echo "  Логин: admin"
echo "  Пароль: ozon2024"
echo "============================================"
echo ""
echo "Нажмите Ctrl+C для остановки..."

# Ожидание сигнала остановки
trap "echo '🛑 Остановка системы...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '👋 Система остановлена'; exit" INT TERM

wait
