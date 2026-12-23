# 🤖 OZON AI Team — ИИ-коллектив для маркетплейса

Система ИИ-агентов для автоматизации работы с маркетплейсом OZON.  
Разработано для компании **Замок 31** (Белгород).

---

## 📋 Возможности

### 🤖 Агенты системы

| Агент | Задачи | LLM |
|-------|--------|-----|
| 🧠 **Оркестратор** | Координация всех агентов, распределение задач | Gemini Pro |
| 📝 **Контент** | Генерация карточек, SEO, описания, картинки, A/B тесты | Gemini Pro |
| 📊 **Аналитик** | Продажи, ABC/XYZ анализ, тренды, прогнозы | Gemini Flash |
| 💰 **Ценообразование** | Динамические цены, мониторинг конкурентов | Gemini Pro |
| 📢 **Реклама** | Управление кампаниями через OZON Performance API, оптимизация ставок, бюджетов, ROI | Gemini Flash |
| 💬 **Отзывы** | Автоответы на вопросы, обработка отзывов | Gemini Flash |
| 🚚 **Логистика** | Остатки, поставки, прогнозирование | Gemini Pro |
| 🔍 **Конкуренты** | Мониторинг конкурентов, бенчмаркинг | Gemini Pro |
| 📈 **SEO** | Позиции в поиске, ключевые слова | Gemini Flash |
| 💵 **Финансы** | P&L, юнит-экономика, комиссии | Gemini Pro |

### 🖥️ Панель управления

- **Дашборд** — обзор продаж, статус агентов, live-логи
- **Управление агентами** — запуск/пауза, настройка, мониторинг в реальном времени
- **Отчёты** — детальные отчёты по каждому агенту, экспорт PDF/Excel
- **Настройки** — API ключи, база данных, уведомления, браузер

### 🔧 Технические возможности

- Real-time обновления через WebSocket
- OZON Seller API интеграция
- Playwright для задач без API (парсинг, Premium-функции)
- Локальная база данных SQLite
- Полное логирование всех действий
- JWT авторизация

---

## 🛠️ Технологический стек

### Frontend
- React 18 + TypeScript
- Vite (сборка)
- Tailwind CSS 4 (стилизация)
- Recharts (графики)
- Framer Motion (анимации)
- Zustand (state management)
- Socket.io-client (WebSocket)

### Backend
- Python 3.11+
- FastAPI (веб-фреймворк)
- SQLAlchemy + SQLite (база данных)
- Playwright (автоматизация браузера)
- Google Gemini API (LLM)
- structlog (логирование)

---

## 📦 Установка

### Системные требования

- **ОС:** Windows 10/11
- **Python:** 3.11+
- **Node.js:** 20+
- **RAM:** 16 GB (рекомендуется)
- **CPU:** 2+ ядра

### API ключи

Вам понадобятся:
1. **OZON Seller API** — [Получить в личном кабинете](https://seller.ozon.ru/app/settings/api-keys)
2. **OZON Performance API** — [Получить в разделе Реклама](https://seller.ozon.ru/app/reports) (для рекламного агента)
3. **Google Gemini API** — [Получить бесплатно](https://makersuite.google.com/app/apikey)
4. *(Опционально)* Image Generation API — для генерации картинок

**Подробная документация по Performance API:** [docs/OZON_PERFORMANCE_API.md](docs/OZON_PERFORMANCE_API.md)

---

## 🚀 Быстрый запуск

### 1. Клонировать / скачать проект

```bash
# Если из git
git clone <repository-url>
cd ozon-ai-team
```

### 2. Запустить скрипт установки

**Windows:**
```cmd
scripts\start.bat
```

Скрипт автоматически:
- Создаст виртуальное окружение Python
- Установит все зависимости
- Создаст файл `.env` из шаблона
- Запустит Backend и Frontend

### 3. Настроить API ключи

Откройте `backend/.env` и заполните:

```env
OZON_CLIENT_ID=ваш_client_id
OZON_API_KEY=ваш_api_key
OZON_PERFORMANCE_API_KEY=ваш_performance_api_key
GEMINI_API_KEY=ваш_gemini_api_key
```

### 4. Открыть панель

Перейдите на **http://localhost:5173**

**Логин:** `admin`  
**Пароль:** `ozon2024`

---

## 📁 Структура проекта

```
ozon-ai-team/
├── src/                          # Frontend (React)
│   ├── components/
│   │   ├── Auth/                 # Страница входа
│   │   ├── Dashboard/            # Дашборд
│   │   ├── Agents/               # Панель агентов
│   │   ├── Reports/              # Отчёты
│   │   └── Settings/             # Настройки
│   ├── store/                    # Zustand store
│   ├── types/                    # TypeScript типы
│   └── App.tsx                   # Главный компонент
│
├── backend/                      # Backend (Python)
│   ├── app/
│   │   ├── agents/               # ИИ-агенты
│   │   ├── orchestrator/         # Оркестратор
│   │   ├── api/                  # REST + WebSocket API
│   │   ├── core/                 # Ядро (event bus, logger)
│   │   ├── database/             # Модели БД
│   │   ├── tools/                # OZON API, Playwright, LLM
│   │   └── main.py               # Точка входа
│   ├── requirements.txt
│   └── .env.example
│
├── data/                         # Данные (не в git)
│   ├── db/                       # SQLite
│   ├── logs/                     # Логи
│   ├── cache/                    # Кэш
│   └── exports/                  # Экспорты
│
├── scripts/
│   ├── start.bat                 # Запуск на Windows
│   └── start.sh                  # Запуск на Linux/Mac
│
├── ARCHITECTURE.md               # Полная архитектура
└── README.md                     # Этот файл
```

---

## 🔌 API Endpoints

### Auth
- `POST /api/auth/login` — Авторизация

### Dashboard
- `GET /api/dashboard/stats` — Статистика
- `GET /api/dashboard/events` — События

### Agents
- `GET /api/agents/` — Список агентов
- `GET /api/agents/{id}` — Статус агента
- `POST /api/agents/{id}/action` — Управление (start/stop/pause)
- `POST /api/agents/task` — Назначить задачу

### Reports
- `GET /api/reports/` — Отчёты
- `GET /api/reports/summary` — Сводка

### WebSocket
- `ws://localhost:8000/ws` — Real-time обновления

**Полная документация API:** http://localhost:8000/docs

---

## 🎯 Использование

### Запуск агентов

1. Откройте вкладку **"Агенты"**
2. Нажмите ▶️ для запуска нужного агента
3. Наблюдайте за live-логами в реальном времени

### Назначение задач

Через API:
```bash
curl -X POST http://localhost:8000/api/agents/task \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "content-1",
    "task_type": "generate_seo",
    "description": "SEO-оптимизация категории Электроника",
    "params": {"category_id": 5, "count": 15}
  }'
```

### Получение отчётов

1. Откройте вкладку **"Отчёты"**
2. Выберите агента и период
3. Нажмите **"Экспорт PDF"** или **"Экспорт Excel"**

---

## ⚙️ Конфигурация

### Ограничение ресурсов

В `backend/.env`:
```env
MAX_CONCURRENT_AGENTS=3  # Макс. одновременных агентов
```

Рекомендуется 2-3 для вашей конфигурации (2 ядра / 16 GB RAM).

### Уровень логирования

```env
LOG_LEVEL=INFO  # DEBUG | INFO | WARNING | ERROR
```

### Браузер (Playwright)

Для задач без API (парсинг конкурентов, Premium-функции):
```env
BROWSER_HEADLESS=true
OZON_COOKIES=ваши_cookies_ozon
```

---

## 📊 Мониторинг

### Логи

Все логи сохраняются в `data/logs/` в структурированном формате.

### Метрики

- Статус каждого агента (running/idle/paused/error)
- Количество выполненных задач
- Количество ошибок
- Прогресс текущей задачи
- Использование LLM

### Уведомления

Настройте в разделе **"Настройки → Уведомления"**:
- Telegram (скоро)
- Email (скоро)
- Критические остатки
- Ошибки агентов

---

## 🐛 Troubleshooting

### Backend не запускается

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend не запускается

```bash
npm install
npm run dev
```

### Ошибка подключения к OZON API

Проверьте в `backend/.env`:
- `OZON_CLIENT_ID` — ваш Client ID
- `OZON_API_KEY` — ваш API Key
- Ключи действительны

### Playwright не работает

```bash
cd backend
venv\Scripts\activate
playwright install chromium
```

---

## 📈 Roadmap

### Этап 1: Инфраструктура ✅
- [x] Backend: FastAPI + WebSocket + SQLite
- [x] Frontend: Dashboard + Auth
- [x] Base Agent class
- [x] Orchestrator (базовый)
- [x] Логирование

### Этап 2: Первые агенты 🚧
- [ ] Content Agent (реальная генерация через Gemini)
- [ ] Analytics Agent (реальная аналитика через OZON API)
- [ ] Reviews Agent (реальные автоответы)
- [ ] Панель управления агентами (улучшения)
- [ ] Real-time логи (WebSocket)

### Этап 3: Расширение
- [ ] Pricing Agent
- [ ] SEO Agent
- [ ] Competitor Agent (Playwright)
- [ ] Finance Agent
- [ ] Система отчётов (реальные данные)

### Этап 4: Продвинутые функции
- [ ] Advertising Agent
- [ ] Logistics Agent
- [ ] A/B тестирование
- [ ] Генерация картинок
- [ ] Экспорт отчётов (PDF/Excel)
- [ ] Уведомления (Telegram)

---

## 🔐 Безопасность

- API ключи хранятся только в `.env` (не в коде)
- JWT авторизация для панели
- Локальное хранение всех данных
- Полное логирование действий агентов
- Rate limiting для API запросов

---

## 📄 Лицензия

Внутренний проект компании **Замок 31** (Белгород).

---

## 👥 Контакты

По вопросам разработки и поддержки обращайтесь к команде разработки.

---

**Версия:** 0.1.0  
**Последнее обновление:** 2025
