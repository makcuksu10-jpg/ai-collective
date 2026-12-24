"""
OZON AI Team — API Routes: Dashboard
"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()
_cache = {}


@router.get("/sales")
async def get_sales(date_from: str, date_to: str):
    """Заказы и выручка по дням за период"""
    import time
    from fastapi import HTTPException
    from app.tools.ozon_api import ozon_api

    key = (date_from, date_to)
    if key in _cache and time.time() - _cache[key][0] < 300:
        return _cache[key][1]
    try:
        response = await ozon_api.get_analytics_data(
            date_from=date_from, date_to=date_to,
            metrics=["revenue", "ordered_units"], dimension=["day"],
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    days = sorted(
        ({"date": r["dimensions"][0]["id"], "revenue": r["metrics"][0], "orders": r["metrics"][1]}
         for r in response.get("result", {}).get("data", [])),
        key=lambda x: x["date"],
    )
    _cache[key] = (time.time(), {"days": days})
    return _cache[key][1]


@router.get("/stats")
async def get_stats():
    """Получить статистику для дашборда из реального OZON API"""
    from app.main import orchestrator
    from app.tools.ozon_api import ozon_api
    from app.core.logger import get_logger
    from datetime import datetime, timedelta, timezone
    import time

    logger = get_logger("api.dashboard")
    
    logger.info("📊 Запрос статистики дашборда")

    errors = []
    total_sku = total_categories = 0

    try:
        total_sku = (await ozon_api.get_product_list(limit=1000)).get("total", 0)
    except Exception as e:
        errors.append(f"Товары: {e}")

    try:
        total_categories = len((await ozon_api.get_category_tree()).get("result", []))
    except Exception as e:
        errors.append(f"Категории: {e}")

    for error in errors:
        logger.error(error)

    return {
        "totalSku": total_sku,
        "totalCategories": total_categories,
        "revenue24h": 0,
        "revenueChange": 0,
        "ordersToday": 0,
        "agentsActive": orchestrator.active_count if orchestrator else 0,
        "agentsTotal": len(orchestrator.agents) if orchestrator else 0,
        "tasksCompletedToday": 0,
        "systemHealth": 0 if errors else 100,
        "lastUpdated": datetime.utcnow().isoformat(),
        "error": "; ".join(errors),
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
