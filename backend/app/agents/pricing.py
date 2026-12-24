"""
OZON AI Team — Pricing Agent (Агент ценообразования)
"""
from app.agents.base import BaseAgent


class PricingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="pricing-1",
            name="Ценообразование",
            description="Динамические цены, мониторинг конкурентов",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=9,
        )

    async def execute(self, task: dict) -> dict:
        raise NotImplementedError("Расчёт ещё не реализован")
