"""
Тестовый скрипт для проверки работы агентов
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("ТЕСТ РАБОТЫ АГЕНТОВ")
print("=" * 60)

# 1. Проверяем health
print("\n1. Проверка backend...")
try:
    r = requests.get(f"{BASE_URL}/api/health")
    print(f"   ✅ Backend работает: {r.json()}")
except Exception as e:
    print(f"   ❌ Backend не отвечает: {e}")
    exit(1)

# 2. Получаем список агентов
print("\n2. Получаем список агентов...")
try:
    r = requests.get(f"{BASE_URL}/api/agents/")
    agents = r.json()
    print(f"   ✅ Найдено агентов: {len(agents['agents'])}")
    for agent in agents['agents'][:5]:
        print(f"      - {agent['name']} ({agent['id']}): {agent['status']}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")
    exit(1)

# 3. Проверяем доступные задачи
print("\n3. Проверяем доступные задачи...")
try:
    r = requests.get(f"{BASE_URL}/api/tasks/available-tasks")
    tasks = r.json()
    print(f"   ✅ Доступно задач: {sum(len(v) for v in tasks.values())}")
    for agent_id, agent_tasks in list(tasks.items())[:3]:
        print(f"      {agent_id}: {len(agent_tasks)} задач")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 4. Пробуем запустить задачу для агента остатков
print("\n4. Запускаем задачу для StocksAgent...")
try:
    r = requests.post(
        f"{BASE_URL}/api/tasks/run",
        json={
            "agent_id": "stocks-1",
            "task_type": "get_stocks",
            "description": "Тест: получить все остатки"
        }
    )
    result = r.json()
    print(f"   ✅ Задача запущена: {result}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 5. Ждём 5 секунд и проверяем статус
print("\n5. Ждём 5 секунд...")
time.sleep(5)

# 6. Проверяем статус агента
print("\n6. Проверяем статус StocksAgent...")
try:
    r = requests.get(f"{BASE_URL}/api/agents/stocks-1")
    agent = r.json()
    print(f"   Статус: {agent['status']}")
    print(f"   Текущая задача: {agent.get('currentTask', 'нет')}")
    print(f"   Прогресс: {agent.get('progress', 0)}%")
    print(f"   Выполнено задач: {agent.get('tasksCompleted', 0)}")
    print(f"   Ошибок: {agent.get('tasksFailed', 0)}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 7. Пробуем запустить задачу для агента заказов
print("\n7. Запускаем задачу для OrdersAgent...")
try:
    r = requests.post(
        f"{BASE_URL}/api/tasks/run",
        json={
            "agent_id": "orders-1",
            "task_type": "get_orders",
            "description": "Тест: получить заказы за 7 дней",
            "params": {"days": 7}
        }
    )
    result = r.json()
    print(f"   ✅ Задача запущена: {result}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

# 8. Ждём 5 секунд
print("\n8. Ждём 5 секунд...")
time.sleep(5)

# 9. Проверяем статус OrdersAgent
print("\n9. Проверяем статус OrdersAgent...")
try:
    r = requests.get(f"{BASE_URL}/api/agents/orders-1")
    agent = r.json()
    print(f"   Статус: {agent['status']}")
    print(f"   Текущая задача: {agent.get('currentTask', 'нет')}")
    print(f"   Прогресс: {agent.get('progress', 0)}%")
    print(f"   Выполнено задач: {agent.get('tasksCompleted', 0)}")
    print(f"   Ошибок: {agent.get('tasksFailed', 0)}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

print("\n" + "=" * 60)
print("ТЕСТ ЗАВЕРШЁН")
print("=" * 60)
