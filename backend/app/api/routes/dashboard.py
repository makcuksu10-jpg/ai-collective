"""
OZON AI Team — API Routes: Dashboard
"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()
_sales, _sales_at = (0, 0), 0.0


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

    global _sales, _sales_at
    errors = []
    total_sku = total_categories = 0

    try:
        total_sku = (await ozon_api.get_product_list(limit=1000)).get("total", 0)
    except Exception as e:
        errors.append(f"Товары: {e}")

    # Ozon разрешает аналитику не чаще 1 раза в минуту
    if time.time() - _sales_at > 65:
        try:
            today = datetime.now(timezone(timedelta(hours=3))).date()
            response = await ozon_api.get_analytics_data(
                date_from=str(today), date_to=str(today),
                metrics=["revenue", "ordered_units"], dimension=["day"],
            )
            rows = response.get("result", {}).get("data", [])
            _sales = (sum(r["metrics"][0] for r in rows), int(sum(r["metrics"][1] for r in rows)))
            _sales_at = time.time()
        except Exception as e:
            errors.append(f"Продажи: {e}")

    try:
        total_categories = len((await ozon_api.get_category_tree()).get("result", []))
    except Exception as e:
        errors.append(f"Категории: {e}")

    for error in errors:
        logger.error(error)

    return {
        "totalSku": total_sku,
        "totalCategories": total_categories,
        "revenue24h": _sales[0],
        "revenueChange": 0,
        "ordersToday": _sales[1],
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
