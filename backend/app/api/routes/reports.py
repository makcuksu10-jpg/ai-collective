"""
OZON AI Team — API Routes: Reports
"""
from fastapi import APIRouter, Query
from typing import Optional

router = APIRouter()


@router.get("/")
async def get_reports(
    agent_type: Optional[str] = None,
    period: str = Query(default="week", enum=["day", "week", "month"]),
):
    """Получить отчёты"""
    # TODO: Generate real reports from DB
    return {
        "period": period,
        "agent_type": agent_type,
        "reports": [],
        "message": "Reports generation not yet implemented",
    }


@router.get("/summary")
async def get_summary():
    """Сводный отчёт"""
    from app.main import orchestrator

    if not orchestrator:
        return {"agents": []}

    agents_summary = []
    for agent in orchestrator.agents.values():
        agents_summary.append({
            "id": agent.id,
            "name": agent.name,
            "tasks_completed": agent.tasks_completed,
            "tasks_failed": agent.tasks_failed,
            "status": agent.status.value,
        })

    return {
        "total_tasks": sum(a["tasks_completed"] for a in agents_summary),
        "total_errors": sum(a["tasks_failed"] for a in agents_summary),
        "agents": agents_summary,
    }
