# OZON Performance API — Интеграция

## 📋 Обзор

OZON Performance API — отдельный API для управления рекламными кампаниями на маркетплейсе OZON.

**Документация:** https://docs.ozon.ru/api/performance/

**Базовый URL:** `https://api-performance.ozon.ru`

---

## 🔑 Аутентификация

### Заголовки запросов

```
Client-Id: <ваш_client_id>
Api-Key: <ваш_performance_api_key>
Content-Type: application/json
```

### Получение API ключа

1. Войдите в [Кабинет продавца OZON](https://seller.ozon.ru/)
2. Перейдите: **Реклама** → **API ключи**
3. Создайте новый ключ для Performance API
4. Скопируйте ключ в `backend/.env`:

```env
OZON_PERFORMANCE_API_KEY=ваш_ключ_тут
```

**Важно:** Performance API ключ отличается от Seller API ключа!

---

## 🎯 Основные возможности

### 1. Управление кампаниями

```python
# Получить список кампаний
campaigns = await ozon_performance.get_campaigns()

# Создать кампанию поиска
campaign = await ozon_performance.create_search_campaign(
    name="Продвижение электроники",
    product_ids=[12345, 67890],
    budget=5000.0
)

# Активировать/остановить кампанию
await ozon_performance.activate_campaign(campaign_id)
await ozon_performance.stop_campaign(campaign_id)
```

### 2. Управление ставками

```python
# Получить текущие ставки
bids = await ozon_performance.get_campaign_bids(campaign_id)

# Обновить ставки
await ozon_performance.update_bids(campaign_id, [
    {"product_id": 12345, "bid": 45.0},
    {"product_id": 67890, "bid": 38.5}
])

# Установить ставку для конкретного товара
await ozon_performance.set_bid(campaign_id, product_id=12345, bid=50.0)
```

### 3. Управление бюджетом

```python
# Получить бюджет кампании
budget = await ozon_performance.get_campaign_budget(campaign_id)

# Обновить бюджет
await ozon_performance.update_budget(campaign_id, budget=10000.0)
```

### 4. Аналитика

```python
# Получить аналитику кампании
analytics = await ozon_performance.get_campaign_analytics(
    campaign_id=123,
    date_from="2025-01-01",
    date_to="2025-01-07",
    metrics=["views", "clicks", "spend", "orders", "revenue"]
)

# Получить статистику за последние N дней
stats = await ozon_performance.get_campaign_stats(campaign_id, days=7)
```

### 5. Товары в кампании

```python
# Получить товары в кампании
products = await ozon_performance.get_campaign_products(campaign_id)

# Добавить товары
await ozon_performance.add_products_to_campaign(
    campaign_id,
    product_ids=[12345, 67890, 11111]
)

# Удалить товары
await ozon_performance.remove_products_from_campaign(
    campaign_id,
    product_ids=[12345]
)
```

### 6. Оптимизация

```python
# Получить рекомендации по оптимизации
recommendations = await ozon_performance.get_optimization_recommendations(campaign_id)

# Автоматическая оптимизация
await ozon_performance.auto_optimize_campaign(
    campaign_id,
    strategy="balanced"  # balanced | aggressive | conservative
)
```

---

## 🤖 Использование в Advertising Agent

Агент рекламы автоматически использует OZON Performance API для:

### Задачи агента

| Тип задачи | Описание |
|------------|----------|
| `optimize_bids` | Оптимизация ставок с помощью LLM |
| `analyze_campaign` | Анализ эффективности кампании |
| `create_campaign` | Создание новой кампании |
| `update_budget` | Обновление бюджета |
| `auto_optimize` | Автоматическая оптимизация |
| `get_recommendations` | Получение и анализ рекомендаций |

### Пример использования

```python
# Через API
POST /api/agents/task
{
    "agent_id": "advertising-1",
    "task_type": "optimize_bids",
    "description": "Оптимизация ставок кампании #123",
    "params": {
        "campaign_id": 123
    }
}
```

### Что делает агент

1. **Загружает данные кампании** через Performance API
2. **Получает аналитику** за последние 7 дней
3. **Анализирует с помощью LLM** (Gemini)
4. **Генерирует рекомендации** по оптимизации ставок
5. **Применяет изменения** через API
6. **Логирует все действия** в реальном времени

---

## 📊 Метрики и аналитика

### Доступные метрики

- `views` — показы
- `clicks` — клики
- `spend` — расходы
- `orders` — заказы
- `revenue` — выручка
- `ctr` — click-through rate
- `cpc` — cost per click
- `roi` — return on investment
- `conversion` — конверсия

### Пример ответа аналитики

```json
{
  "campaign_id": 123,
  "period": {
    "from": "2025-01-01",
    "to": "2025-01-07"
  },
  "metrics": {
    "views": 15420,
    "clicks": 892,
    "spend": 12450.50,
    "orders": 47,
    "revenue": 156780.00,
    "ctr": 5.78,
    "cpc": 13.96,
    "roi": 1159.5,
    "conversion": 5.27
  }
}
```

---

## ⚙️ Настройка

### В файле `.env`

```env
# OZON Performance API
OZON_PERFORMANCE_API_KEY=ваш_performance_api_key

# Опционально: лимиты и настройки
PERFORMANCE_API_TIMEOUT=30
PERFORMANCE_RATE_LIMIT=100  # запросов в минуту
```

### Проверка подключения

```python
# Через API
GET /api/health

# Или напрямую
is_connected = await ozon_performance.test_connection()
```

---

## 🔒 Ограничения и лимиты

### Rate Limits

- **100 запросов в минуту** на один API ключ
- **1000 запросов в день** для бесплатного тарифа
- Автоматическая пауза при превышении лимита (429 статус)

### Рекомендации

1. **Кэширование:** LLM Pool автоматически кэширует результаты
2. **Batch запросы:** Используйте batch API где возможно
3. **Мониторинг:** Следите за логами агента
4. **Бюджеты:** Установите дневные лимиты для контроля расходов

---

## 🐛 Troubleshooting

### Ошибка 401 Unauthorized

**Причина:** Неверный API ключ

**Решение:**
1. Проверьте ключ в `backend/.env`
2. Убедитесь что используете Performance API ключ (не Seller API)
3. Перезапустите backend

### Ошибка 429 Too Many Requests

**Причина:** Превышен rate limit

**Решение:**
1. Подождите 1 минуту
2. Уменьшите частоту запросов в настройках агента
3. Проверьте что другие процессы не используют API

### Ошибка 404 Campaign Not Found

**Причина:** Кампания не существует или недоступна

**Решение:**
1. Проверьте campaign_id
2. Убедитесь что кампания принадлежит вашему аккаунту
3. Проверьте статус кампании (не удалена ли)

---

## 📚 Дополнительные ресурсы

- [Официальная документация OZON Performance API](https://docs.ozon.ru/api/performance/)
- [Кабинет продавца OZON](https://seller.ozon.ru/)
- [Раздел "Реклама" в кабинете](https://seller.ozon.ru/app/reports)

---

## 💡 Советы по использованию

1. **Начните с малого:** Создайте тестовую кампанию с небольшим бюджетом
2. **Мониторьте ROI:** Используйте аналитику для оценки эффективности
3. **A/B тестирование:** Создавайте несколько кампаний с разными стратегиями
4. **Автоматизация:** Используйте агента для рутинных задач
5. **Контроль бюджета:** Установите дневные лимиты
6. **Анализ конкурентов:** Сравнивайте свои показатели с рыночными

---

**Версия:** 1.0  
**Последнее обновление:** 2025
