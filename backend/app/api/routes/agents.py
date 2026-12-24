"""
OZON AI Team — API Routes: Agents
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class TaskRequest(BaseModel):
    agent_id: str
    task_type: str
    description: str
    params: Optional[dict] = None


class AgentAction(BaseModel):
    action: str  # start, stop, pause, resume


@router.get("/")
async def get_agents():
    """Получить список всех агентов и их статус"""
    from app.main import orchestrator
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Оркестратор не запущен")
    return {
        "agents": orchestrator.get_all_agents_status(),
        "active_count": orchestrator.active_count,
    }


@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    """Получить статус конкретного агента"""
    from app.main import orchestrator
    if not orchestrator or agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Агент не найден")
    return orchestrator.agents[agent_id].to_dict()


@router.post("/{agent_id}/action")
async def agent_action(agent_id: str, action: AgentAction):
    """Управление агентом (старт/стоп/пауза)"""
    from app.main import orchestrator
    if not orchestrator or agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Агент не найден")

    agent = orchestrator.agents[agent_id]

    if action.action == "start":
        await agent.start()
    elif action.action == "stop":
        await agent.stop()
    elif action.action == "pause":
        await agent.pause()
    elif action.action == "resume":
        await agent.resume()
    else:
        raise HTTPException(status_code=400, detail="Неизвестное действие")

    return {"status": "ok", "agent": agent.to_dict()}


@router.post("/task")
async def assign_task(task: TaskRequest):
    """Назначить задачу агенту"""
    from app.main import orchestrator
    if not orchestrator or task.agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Агент не найден")

    await orchestrator.assign_task(
        task.agent_id, task.task_type, task.description, task.params
    )
    return {"status": "ok", "message": "Задача назначена"}
