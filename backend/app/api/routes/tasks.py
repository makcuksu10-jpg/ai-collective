"""
OZON AI Team — API Routes: Tasks
Управление задачами агентов
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.core.logger import get_logger

logger = get_logger("api.tasks")

router = APIRouter()


class TaskRequest(BaseModel):
    agent_id: str
    task_type: str
    description: str
    params: Optional[dict] = None


class TaskResponse(BaseModel):
    success: bool
    message: str
    task_id: Optional[str] = None
    agent_id: str


@router.post("/run", response_model=TaskResponse)
async def run_task(task: TaskRequest):
    """Запустить задачу для агента"""
    from app.main import orchestrator

    if not orchestrator:
        raise HTTPException(status_code=503, detail="Оркестратор не запущен")

    # Проверяем существование агента
    if task.agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail=f"Агент {task.agent_id} не найден")

    agent = orchestrator.agents[task.agent_id]

    try:
        # Назначаем задачу агенту
        await agent.add_task(
            task_type=task.task_type,
            description=task.description,
            params=task.params or {}
        )

        logger.info(f"✅ Задача назначена агенту {task.agent_id}: {task.task_type}")

        return TaskResponse(
            success=True,
            message=f"Задача '{task.task_type}' назначена агенту {agent.name}",
            task_id=f"task-{task.agent_id}-{task.task_type}",
            agent_id=task.agent_id
        )

    except Exception as e:
        logger.error(f"❌ Ошибка назначения задачи: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка: {str(e)}")


@router.get("/agents/{agent_id}/status")
async def get_agent_status(agent_id: str):
    """Получить статус агента"""
    from app.main import orchestrator

    if not orchestrator:
        raise HTTPException(status_code=503, detail="Оркестратор не запущен")

    if agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail=f"Агент {agent_id} не найден")

    agent = orchestrator.agents[agent_id]
    return agent.to_dict()


@router.get("/available-tasks")
async def get_available_tasks():
    """Получить список доступных задач для каждого агента"""
    return {
        "stocks-1": [
            {"type": "get_stocks", "description": "Получить все остатки (FBS + FBO)"},
            {"type": "get_fbs_stocks", "description": "Получить только FBS остатки"},
            {"type": "get_fbo_stocks", "description": "Получить только FBO остатки по складам"},
        ],
        "orders-1": [
            {"type": "get_orders", "description": "Получить все заказы (FBS + FBO)", "params": {"days": 7}},
            {"type": "get_fbs_orders", "description": "Получить только FBS заказы", "params": {"days": 7}},
            {"type": "get_fbo_orders", "description": "Получить только FBO заказы", "params": {"days": 7}},
        ],
        "products-1": [
            {"type": "get_products", "description": "Получить все товары с юнит-экономикой"},
            {"type": "get_product_info", "description": "Получить информацию о товаре", "params": {"product_id": 123456}},
        ],
        "content-1": [
            {"type": "generate_seo", "description": "Генерация SEO для товара", "params": {"product_id": 123456}},
            {"type": "generate_description", "description": "Генерация описания", "params": {"product_id": 123456}},
            {"type": "batch_optimize", "description": "Массовая оптимизация", "params": {"category_id": 5, "limit": 10}},
        ],
        "analytics-1": [
            {"type": "abc_analysis", "description": "ABC-анализ ассортимента", "params": {"days": 30}},
            {"type": "sales_report", "description": "Отчёт о продажах", "params": {"days": 7}},
            {"type": "demand_forecast", "description": "Прогноз спроса", "params": {"days": 30}},
        ],
        "advertising-1": [
            {"type": "optimize_bids", "description": "Оптимизация ставок", "params": {"campaign_id": 123}},
            {"type": "analyze_campaign", "description": "Анализ кампании", "params": {"campaign_id": 123, "days": 7}},
            {"type": "create_campaign", "description": "Создать кампанию", "params": {"name": "Новая кампания", "budget": 10000}},
        ],
        "reviews-1": [
            {"type": "answer_question", "description": "Ответить на вопрос", "params": {"question_id": 123}},
            {"type": "process_review", "description": "Обработать отзыв", "params": {"review_id": 123}},
            {"type": "batch_answer", "description": "Массовая обработка вопросов", "params": {"limit": 10}},
        ],
        "seo-1": [
            {"type": "check_positions", "description": "Проверить позиции товара", "params": {"product_id": 123456}},
            {"type": "keyword_research", "description": "Исследование ключевых слов", "params": {"category_id": 5}},
        ],
        "finance-1": [
            {"type": "pnl_report", "description": "P&L отчёт", "params": {"days": 30}},
            {"type": "unit_economics", "description": "Юнит-экономика товара", "params": {"product_id": 123456}},
        ],
    }
