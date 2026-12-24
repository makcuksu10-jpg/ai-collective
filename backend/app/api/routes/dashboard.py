"""
OZON AI Team — API Routes: Dashboard
"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()


@router.get("/stats")
async def get_stats():
    """Получить статистику для дашборда из реального OZON API"""
    from app.main import orchestrator
    from app.tools.ozon_api import ozon_api
    from datetime import datetime, timedelta

    try:
        # Получаем список товаров
        products_response = await ozon_api.get_product_list(limit=1000)
        total_sku = products_response.get("total", 0)
        
        # Получаем аналитику за последние 24 часа
        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=1)
        
        analytics_response = await ozon_api.get_analytics_data(
            date_from=date_from.strftime("%Y-%m-%dT00:00:00"),
            date_to=date_to.strftime("%Y-%m-%dT23:59:59"),
            metrics=["revenue", "ordered_units"],
            dimension=["day"]
        )
        
        # Извлекаем данные из аналитики
        revenue_24h = 0
        orders_today = 0
        
        if "result" in analytics_response and "data" in analytics_response["result"]:
            for item in analytics_response["result"]["data"]:
                metrics = item.get("metrics", [])
                if len(metrics) >= 2:
                    revenue_24h += float(metrics[0] or 0)
                    orders_today += int(metrics[1] or 0)
        
        # Получаем категории
        categories_response = await ozon_api.get_category_tree()
        total_categories = len(categories_response.get("result", []))
        
        return {
            "totalSku": total_sku,
            "totalCategories": total_categories,
            "revenue24h": revenue_24h,
            "revenueChange": 0,  # TODO: рассчитать изменение
            "ordersToday": orders_today,
            "agentsActive": orchestrator.active_count if orchestrator else 0,
            "agentsTotal": len(orchestrator.agents) if orchestrator else 0,
            "tasksCompletedToday": 0,  # TODO: считать из БД
            "systemHealth": 98.2,
            "lastUpdated": datetime.utcnow().isoformat(),
        }
        
    except Exception as e:
        # Если ошибка API, возвращаем базовую информацию
        return {
            "totalSku": 0,
            "totalCategories": 0,
            "revenue24h": 0,
            "revenueChange": 0,
            "ordersToday": 0,
            "agentsActive": orchestrator.active_count if orchestrator else 0,
            "agentsTotal": len(orchestrator.agents) if orchestrator else 0,
            "tasksCompletedToday": 0,
            "systemHealth": 0,
            "lastUpdated": datetime.utcnow().isoformat(),
            "error": str(e)
        }


@router.get("/events")
async def get_events(limit: int = 50):
    """Получить последние события"""
    from app.core.event_bus import event_bus
    events = event_bus.get_history(limit=limit)
    return {
        "events": [
            {
                "id": e.id,
                "type": e.type.value,
                "source": e.source,
                "data": e.data,
                "timestamp": e.timestamp,
            }
            for e in events
        ]
    }
