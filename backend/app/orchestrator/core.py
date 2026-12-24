"""
OZON AI Team — Оркестратор (координатор агентов)
"""
import asyncio
from datetime import datetime
from typing import Optional

from app.core.event_bus import event_bus, Event, EventType
from app.core.logger import get_logger
from app.agents.base import BaseAgent, AgentStatus
from app.config import settings


class Orchestrator:
    """
    Оркестратор — управляет всеми агентами,
    распределяет задачи, контролирует ресурсы
    """

    def __init__(self):
        self.agents: dict[str, BaseAgent] = {}
        self._running = False
        self._logger = get_logger("orchestrator")
        self._monitor_task: Optional[asyncio.Task] = None

    async def initialize(self):
        """Инициализация — регистрация всех агентов"""
        self._logger.info("Инициализация оркестратора...")

        # Import and register agents
        from app.agents.stocks import StocksAgent
        from app.agents.orders import OrdersAgent
        from app.agents.products import ProductsAgent
        from app.agents.content import ContentAgent
        from app.agents.analytics import AnalyticsAgent
        from app.agents.pricing import PricingAgent
        from app.agents.advertising import AdvertisingAgent
        from app.agents.reviews import ReviewsAgent
        from app.agents.seo import SeoAgent
        from app.agents.finance import FinanceAgent

        # Register agents (РАБОЧИЕ агенты на основе реального кода)
        self.register_agent(StocksAgent())      # Остатки FBS/FBO
        self.register_agent(OrdersAgent())      # Заказы FBS/FBO
        self.register_agent(ProductsAgent())    # Товары с юнит-экономикой
        self.register_agent(ContentAgent())     # Контент
        self.register_agent(AnalyticsAgent())   # Аналитика
        self.register_agent(PricingAgent())     # Ценообразование
        self.register_agent(AdvertisingAgent()) # Реклама (Performance API)
        self.register_agent(ReviewsAgent())     # Отзывы
        self.register_agent(SeoAgent())         # SEO
        self.register_agent(FinanceAgent())     # Финансы

        self._logger.info(f"✅ Зарегистрировано {len(self.agents)} агентов")

    def register_agent(self, agent: BaseAgent):
        """Зарегистрировать агента"""
        self.agents[agent.id] = agent
        self._logger.info(f"Агент зарегистрирован: {agent.name} ({agent.id})")

    async def start(self):
        """Запустить оркестратор и всех агентов"""
        self._running = True
        self._logger.info("Оркестратор запущен")

        # Start agents (respecting max_concurrent_agents limit)
        active_count = 0
        for agent in self.agents.values():
            if active_count >= settings.max_concurrent_agents:
                self._logger.info(f"Лимит агентов ({settings.max_concurrent_agents}) достигнут")
                break
            await agent.start()
            active_count += 1

        # Start monitoring
        self._monitor_task = asyncio.create_task(self._monitor_loop())

    async def stop(self):
        """Остановить всё"""
        self._running = False
        if self._monitor_task:
            self._monitor_task.cancel()

        for agent in self.agents.values():
            await agent.stop()

        self._logger.info("Оркестратор остановлен")

    async def start_agent(self, agent_id: str):
        """Запустить конкретного агента"""
        if agent_id in self.agents:
            await self.agents[agent_id].start()

    async def stop_agent(self, agent_id: str):
        """Остановить конкретного агента"""
        if agent_id in self.agents:
            await self.agents[agent_id].stop()

    async def assign_task(self, agent_id: str, task_type: str, description: str, params: dict = None):
        """Назначить задачу агенту"""
        if agent_id in self.agents:
            await self.agents[agent_id].add_task(task_type, description, params)
            self._logger.info(f"Задача назначена агенту {agent_id}: {description}")

    @property
    def active_count(self) -> int:
        """Количество активных агентов"""
        return sum(1 for a in self.agents.values() if a.status == AgentStatus.RUNNING)

    def get_all_agents_status(self) -> list[dict]:
        """Получить статус всех агентов"""
        return [agent.to_dict() for agent in self.agents.values()]

    async def _monitor_loop(self):
        """Цикл мониторинга системы"""
        while self._running:
            try:
                # Check for errors
                for agent in self.agents.values():
                    if agent.status == AgentStatus.ERROR:
                        await self._logger.warning(
                            f"Агент {agent.name} в состоянии ошибки"
                        )

                # Log system stats periodically
                await asyncio.sleep(30)

            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Ошибка мониторинга: {e}")
                await asyncio.sleep(5)
