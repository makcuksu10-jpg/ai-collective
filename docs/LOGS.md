# 📋 Просмотр логов OZON AI Team

## 🎯 Что логируется

Система логирует:
- ✅ Все запросы к OZON Seller API (URL, метод, payload)
- ✅ Все ответы от OZON API (статус, тело ответа)
- ✅ Все запросы к OZON Performance API
- ✅ Все запросы к Google Gemini API
- ✅ Ошибки и исключения
- ✅ Действия агентов
- ✅ Сохранение настроек

## 📁 Где находятся логи

Логи хранятся в папке: `backend/data/logs/`

Файлы логов:
- `ozon_ai_YYYYMMDD.log` - основные логи системы
- `api_YYYYMMDD.log` - логи API запросов
- `agents_YYYYMMDD.log` - логи работы агентов

## 🔍 Как смотреть логи

### Способ 1: Через скрипт (рекомендуется)

**Windows:**
```bash
scripts\view_logs.bat
```

**Linux/Mac:**
```bash
chmod +x scripts/view_logs.sh
./scripts/view_logs.sh
```

Скрипт позволяет:
- Показать последние 50 строк
- Показать все логи с пагинацией
- Поиск по логам
- Следить за логами в реальном времени
- Очистить логи

### Способ 2: Вручную

**Windows:**
```bash
# Показать последние 50 строк
powershell -Command "Get-Content backend\data\logs\*.log -Tail 50"

# Следить за логами в реальном времени
powershell -Command "Get-Content backend\data\logs\*.log -Wait"

# Поиск по логам
findstr /i "OZON API" backend\data\logs\*.log
```

**Linux/Mac:**
```bash
# Показать последние 50 строк
tail -n 50 backend/data/logs/*.log

# Следить за логами в реальном времени
tail -f backend/data/logs/*.log

# Поиск по логам
grep -i "OZON API" backend/data/logs/*.log
```

### Способ 3: Через терминал backend

Если backend запущен в терминале, логи выводятся прямо там:
- 📤 Запросы к API
- 📥 Ответы от API
- ✅ Успешные операции
- ❌ Ошибки

## 🎨 Формат логов

### Логи API запросов:
```
📤 OZON API REQUEST: POST https://api-seller.ozon.ru/v3/product/list
📤 Payload: {"filter":{},"last_id":"","limit":1}
📥 OZON API RESPONSE: 200 OK
📥 Response body: {"items":[...],"total":2147,"last_id":"..."}
```

### Логи ошибок:
```
❌ Ошибка сохранения ключей OZON Seller API: [описание ошибки]
❌ OZON API error 401: Неавторизован. Проверьте Client-Id и Api-Key
```

### Логи дашборда:
```
📊 Запрос статистики дашборда
📤 Запрос списка товаров из OZON API...
✅ Получено товаров: 2147
📤 Запрос аналитики за последние 24 часа...
✅ Получена аналитика: выручка=1234567, заказы=342
✅ Статистика успешно собрана
```

## 🐛 Отладка проблем

### Проблема: "Internal Server Error" при сохранении API ключей

**Смотрим логи:**
```bash
# Windows
scripts\view_logs.bat
# Выбираем: 1 (последние 50 строк) или 4 (реальное время)

# Linux/Mac
./scripts/view_logs.sh
```

**Ищем в логах:**
```
❌ Ошибка сохранения ключей OZON Seller API: ...
```

**Возможные причины:**
1. Нет прав на запись в `backend/.env`
2. Путь к `.env` файлу неправильный
3. Файл `.env` заблокирован другим процессом

**Решение:**
```bash
# Проверить права на запись
# Windows: запустить от имени администратора
# Linux/Mac: chmod 644 backend/.env
```

### Проблема: Данные не обновляются на дашборде

**Смотрим логи:**
```bash
# Ищем логи дашборда
grep -i "dashboard" backend/data/logs/*.log
```

**Ищем в логах:**
```
📊 Запрос статистики дашборда
📤 Запрос списка товаров из OZON API...
❌ Ошибка получения статистики: ...
```

**Возможные причины:**
1. API ключи не настроены
2. API ключи неверные
3. Нет доступа к интернету
4. OZON API возвращает ошибку

**Решение:**
1. Проверить что API ключи сохранены в настройках
2. Проверить подключение к API через кнопку "Проверить подключение"
3. Смотреть логи API запросов

### Проблема: API возвращает ошибку 401/403

**Смотрим логи:**
```bash
# Ищем ошибки API
grep -i "OZON API error" backend/data/logs/*.log
```

**Ищем в логах:**
```
❌ OZON API error 401: Неавторизован. Проверьте Client-Id и Api-Key
```

**Решение:**
1. Проверить что Client-Id и Api-Key введены правильно
2. Проверить что ключи активны в кабинете продавца OZON
3. Попробовать перегенерировать ключи в кабинете OZON

## 📊 Примеры полезных команд

### Показать все ошибки:
```bash
# Windows
findstr /i "error" backend\data\logs\*.log

# Linux/Mac
grep -i "error" backend/data/logs/*.log
```

### Показать все успешные операции:
```bash
# Windows
findstr /i "✅" backend\data\logs\*.log

# Linux/Mac
grep "✅" backend/data/logs/*.log
```

### Показать все API запросы:
```bash
# Windows
findstr /i "OZON API REQUEST" backend\data\logs\*.log

# Linux/Mac
grep "OZON API REQUEST" backend/data/logs/*.log
```

### Показать все API ответы:
```bash
# Windows
findstr /i "OZON API RESPONSE" backend\data\logs\*.log

# Linux/Mac
grep "OZON API RESPONSE" backend/data/logs/*.log
```

## 🔄 Очистка логов

Логи автоматически ротируются (создаются новые файлы каждый день).

**Ручная очистка:**
```bash
# Через скрипт
scripts\view_logs.bat  # или ./scripts/view_logs.sh
# Выбираем: 5 (очистить логи)

# Вручную
# Windows
del /q backend\data\logs\*.log

# Linux/Mac
rm -f backend/data/logs/*.log
```

## 💡 Советы

1. **Следите за логами в реальном времени** при отладке:
   ```bash
   # В отдельном терминале
   tail -f backend/data/logs/*.log
   ```

2. **Используйте поиск** для быстрого нахождения проблем:
   ```bash
   grep -i "error" backend/data/logs/*.log | less
   ```

3. **Сохраняйте логи** при возникновении проблем для анализа

4. **Очищайте логи** периодически для экономии места на диске

5. **Настройте уровень логирования** в `backend/.env`:
   ```env
   LOG_LEVEL=DEBUG  # Подробные логи
   LOG_LEVEL=INFO   # Стандартные логи (по умолчанию)
   LOG_LEVEL=WARNING # Только предупреждения и ошибки
   ```

---

**Версия:** 1.0  
**Последнее обновление:** 2025
