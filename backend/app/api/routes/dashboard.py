"""
OZON AI Team — API Routes: Dashboard
"""
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()


@router.get("/stats")
async def get_stats():
    """Получить статистику для дашборда"""
    from app.main import orchestrator

    # TODO: Replace with real data from OZON API
    return {
        "totalSku": 2147,
        "totalCategories": 72,
        "revenue24h": 1247830,
        "revenueChange": 12.4,
        "ordersToday": 342,
        "agentsActive": orchestrator.active_count if orchestrator else 0,
        "agentsTotal": len(orchestrator.agents) if orchestrator else 0,
        "tasksCompletedToday": 156,
        "systemHealth": 98.2,
        "lastUpdated": datetime.utcnow().isoformat(),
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
