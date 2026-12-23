# 🤖 OZON AI Team — ИИ-коллектив для маркетплейса

Автоматизированная система ИИ-агентов для управления маркетплейсом OZON.  
Разработано для компании **Замок 31** (Белгород).

---

## 🚀 Быстрый старт

### 1. Запуск системы

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

Скрипт автоматически:
- ✅ Создаст виртуальное окружение Python
- ✅ Установит все зависимости
- ✅ Запустит Backend (порт 8000)
- ✅ Запустит Frontend (порт 5173)

### 2. Открыть панель

Перейдите на **http://localhost:5173**

**Логин:** `admin`  
**Пароль:** `ozon2024`

### 3. Настроить API ключи

Перейдите в **"Настройки"** → **"API ключи"** и заполните:

#### OZON Seller API
- **Client ID** — из [Кабинета продавца](https://seller.ozon.ru/app/settings/api-keys)
- **API Key** — из [Кабинета продавца](https://seller.ozon.ru/app/settings/api-keys)

#### OZON Performance API (Реклама)
- **Client ID** — из раздела "Реклама" → "API"
- **Client Secret** — из раздела "Реклама" → "API"

#### Google Gemini API
- **API Key** — получить бесплатно на https://makersuite.google.com/app/apikey

Нажмите **"Проверить подключение"** для каждого API.

---

## 📋 Возможности

### 🤖 Агенты системы

| Агент | Задачи | API |
|-------|--------|-----|
| 🧠 **Оркестратор** | Координация всех агентов | — |
| 📝 **Контент** | Генерация карточек, SEO, описания | OZON Seller API + Gemini |
| 📊 **Аналитик** | Продажи, ABC/XYZ анализ, тренды | OZON Seller API + Gemini |
| 💰 **Ценообразование** | Динамические цены, мониторинг | OZON Seller API + Playwright |
| 📢 **Реклама** | Управление кампаниями, оптимизация | **OZON Performance API** + Gemini |
| 💬 **Отзывы** | Автоответы на вопросы, обработка отзывов | OZON Seller API + Gemini |
| 🚚 **Логистика** | Остатки, поставки, прогнозирование | OZON Seller API + Gemini |
| 🔍 **Конкуренты** | Мониторинг конкурентов, бенчмаркинг | **Playwright** + Gemini |
| 📈 **SEO** | Позиции в поиске, ключевые слова | **Playwright** + OZON API + Gemini |
| 💵 **Финансы** | P&L, юнит-экономика, комиссии | OZON Seller API + Gemini |

### 🖥️ Панель управления

- **Дашборд** — обзор продаж, статус агентов, live-логи в реальном времени
- **Управление агентами** — запуск/пауза, настройка, мониторинг
- **Отчёты** — детальные отчёты по каждому агенту
- **Настройки** — API ключи, проверка подключения

---

## 🛠️ Технологический стек

### Frontend
- React 18 + TypeScript
- Vite (сборка)
- Tailwind CSS 4 (стилизация)
- Recharts (графики)
- Zustand (state management)

### Backend
- Python 3.11+
- FastAPI (веб-фреймворк)
- SQLAlchemy + SQLite (база данных)
- **Playwright** (автоматизация браузера для парсинга seller.ozon.ru)
- **OZON Seller API** (товары, заказы, аналитика)
- **OZON Performance API** (реклама, кампании)
- **Google Gemini API** (LLM для генерации контента)

---

## 📦 Установка вручную

Если скрипт запуска не работает, установите вручную:

### Системные требования
- **ОС:** Windows 10/11, Linux, macOS
- **Python:** 3.11+
- **Node.js:** 20+
- **RAM:** 16 GB (рекомендуется)
- **CPU:** 2+ ядра

### Шаги установки

```bash
# 1. Установить Python зависимости
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt

# 2. Установить Playwright (для парсинга)
playwright install chromium

# 3. Установить npm пакеты
cd ..
npm install

# 4. Создать .env файл
cp backend/.env.example backend/.env
# Отредактировать backend/.env и заполнить API ключи

# 5. Запустить Backend
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 6. В другом терминале запустить Frontend
npm run dev
```

---

## 🔌 API Endpoints

### Auth
- `POST /api/auth/login` — Авторизация

### Dashboard
- `GET /api/dashboard/stats` — Статистика (реальные данные из OZON)
- `GET /api/dashboard/events` — События и логи

### Agents
- `GET /api/agents/` — Список агентов и их статус
- `GET /api/agents/{id}` — Статус конкретного агента
- `POST /api/agents/{id}/action` — Управление (start/stop/pause)
- `POST /api/agents/task` — Назначить задачу агенту

### Settings
- `POST /api/settings/ozon-seller` — Сохранить OZON Seller ключи
- `POST /api/settings/ozon-seller/test` — Проверить подключение
- `POST /api/settings/ozon-performance` — Сохранить Performance ключи
- `POST /api/settings/ozon-performance/test` — Проверить подключение
- `POST /api/settings/gemini` — Сохранить Gemini ключ
- `POST /api/settings/gemini/test` — Проверить подключение
- `GET /api/settings/status` — Статус всех настроек

### WebSocket
- `ws://localhost:8000/ws` — Real-time обновления

**Полная документация API:** http://localhost:8000/docs

---

## 🎯 Использование

### Запуск агентов

1. Откройте вкладку **"Агенты"**
2. Нажмите ▶️ для запуска нужного агента
3. Наблюдайте за live-логами в реальном времени

### Примеры задач

#### Content Agent — Оптимизация карточки
```json
POST /api/agents/task
{
  "agent_id": "content-1",
  "task_type": "optimize_card",
  "description": "Оптимизация карточки товара",
  "params": {
    "product_id": 123456
  }
}
```

#### Analytics Agent — ABC-анализ
```json
POST /api/agents/task
{
  "agent_id": "analytics-1",
  "task_type": "abc_analysis",
  "description": "ABC-анализ ассортимента",
  "params": {
    "days": 30
  }
}
```

#### SEO Agent — Проверка позиций
```json
POST /api/agents/task
{
  "agent_id": "seo-1",
  "task_type": "check_positions",
  "description": "Проверка позиций товара",
  "params": {
    "product_id": 123456,
    "keywords": ["кроссовки мужские", "кроссовки nike"]
  }
}
```

#### Reviews Agent — Массовая обработка вопросов
```json
POST /api/agents/task
{
  "agent_id": "reviews-1",
  "task_type": "batch_answer",
  "description": "Ответить на все новые вопросы",
  "params": {
    "limit": 20
  }
}
```

---

## 🌐 Браузер для парсинга

Некоторые агенты используют **Playwright** для парсинга данных напрямую с seller.ozon.ru:

- **SEO Agent** — парсинг поисковой выдачи для отслеживания позиций
- **Competitor Agent** — мониторинг цен и ассортимента конкурентов
- **Content Agent** — анализ карточек конкурентов

### Настройка браузера

1. Установите Playwright:
```bash
cd backend
venv\Scripts\activate  # или source venv/bin/activate
playwright install chromium
```

2. (Опционально) Добавьте cookies OZON для доступа к Premium-функциям:
   - Откройте seller.ozon.ru в браузере
   - Скопируйте cookies
   - Вставьте в настройках: **Настройки** → **Браузер** → **Cookies OZON**

---

## 📊 Как это работает

### Поток данных

```
1. Пользователь → [Задача через UI или API]
2. Orchestrator → [Проверка ресурсов, приоритет]
3. Agent → [Выполнение задачи]
   ├─ OZON Seller API → Получение данных
   ├─ Playwright → Парсинг seller.ozon.ru
   ├─ Gemini LLM → Генерация контента/анализ
   └─ OZON Performance API → Управление рекламой
4. Agent → [Обновление данных в OZON]
5. Event Bus → [Real-time обновление UI]
6. Frontend → [Отображение результатов]
```

### Пример: SEO-оптимизация карточки

```
1. Content Agent получает задачу: оптимизировать товар #123456
2. Загружает информацию о товаре через OZON Seller API
3. Парсит конкурентов через Playwright (seller.ozon.ru)
4. Анализирует с помощью Gemini LLM
5. Генерирует оптимизированное описание
6. Обновляет карточку через OZON Seller API
7. Логирует результат в реальном времени
```

---

## 🔐 Безопасность

- ✅ API ключи хранятся в `.env` (не в коде)
- ✅ JWT авторизация для панели
- ✅ Локальное хранение всех данных
- ✅ Полное логирование всех действий агентов
- ✅ Rate limiting для API запросов

---

## ⚡ Оптимизация под слабое железо

Учитывая 2 ядра / 16GB RAM:
- Все LLM через API (не локально)
- Async/await везде — неблокирующие операции
- Ограничение параллелизма — max 3 агента одновременно
- Playwright headless — без GUI браузера
- SQLite WAL mode — лучшая производительность
- Кэширование — in-memory + SQLite
- Batch processing — обработка пачками

---

## 🐛 Troubleshooting

### Backend не запускается
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### Ошибка подключения к OZON API
- Проверьте ключи в настройках
- Убедитесь что ключи действительны
- Проверьте что backend запущен

### Playwright не работает
```bash
cd backend
venv\Scripts\activate
playwright install chromium
```

### Frontend не загружается
```bash
npm install
npm run dev
```

---

## 📁 Структура проекта

```
ozon-ai-team/
├── src/                          # Frontend (React)
│   ├── components/
│   │   ├── Auth/                 # Страница входа
│   │   ├── Dashboard/            # Дашборд (реальные данные)
│   │   ├── Agents/               # Панель агентов (реальные данные)
│   │   ├── Reports/              # Отчёты (реальные данные)
│   │   └── Settings/             # Настройки API
│   ├── store/                    # Zustand store
│   ├── types/                    # TypeScript типы
│   └── App.tsx
│
├── backend/                      # Backend (Python)
│   ├── app/
│   │   ├── agents/               # ИИ-агенты (реальные API вызовы)
│   │   │   ├── content.py        # OZON API + Playwright + Gemini
│   │   │   ├── analytics.py      # OZON API + Gemini
│   │   │   ├── pricing.py        # OZON API + Playwright
│   │   │   ├── advertising.py    # OZON Performance API + Gemini
│   │   │   ├── reviews.py        # OZON API + Gemini
│   │   │   ├── seo.py            # Playwright + OZON API + Gemini
│   │   │   └── finance.py        # OZON API + Gemini
│   │   ├── orchestrator/         # Оркестратор
│   │   ├── api/                  # REST + WebSocket API
│   │   ├── core/                 # Ядро (event bus, logger)
│   │   ├── database/             # Модели БД
│   │   └── tools/                # Инструменты
│   │       ├── ozon_api.py       # OZON Seller API клиент
│   │       ├── ozon_performance.py  # OZON Performance API клиент
│   │       ├── browser.py        # Playwright для парсинга
│   │       └── llm_pool.py       # Gemini LLM
│   ├── requirements.txt
│   └── .env.example
│
├── data/                         # Данные (не в git)
│   ├── db/                       # SQLite
│   ├── logs/                     # Логи
│   └── exports/                  # Экспорты
│
├── start.bat                     # Запуск на Windows
├── start.sh                      # Запуск на Linux/Mac
├── README.md
└── ARCHITECTURE.md
```

---

## 📄 Лицензия

Внутренний проект компании **Замок 31** (Белгород).

---

**Версия:** 1.0.0  
**Последнее обновление:** 2025
