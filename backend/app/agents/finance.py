"""
OZON AI Team — Finance Agent (Агент финансов)
"""
from app.agents.base import BaseAgent


class FinanceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="finance-1",
            name="Финансы",
            description="P&L, юнит-экономика, отчёты",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=6,
        )

    async def execute(self, task: dict) -> dict:
        raise NotImplementedError("Расчёт ещё не реализован")
