"""
OZON AI Team — Агент остатков
Основан на РАБОЧЕМ коде getOzonStocks() из Google Sheets
"""
from app.agents.base import BaseAgent
from app.tools.ozon_client import ozon_client
from app.core.logger import get_logger
from datetime import datetime

logger = get_logger("agent.stocks")


class StocksAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="stocks-1",
            name="Остатки",
            description="Выгрузка остатков FBS/FBO через OZON API",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=9,
        )

    async def execute(self, task: dict) -> dict:
        """Выполнить задачу по выгрузке остатков"""
        task_type = task.get("type", "get_stocks")

        if task_type == "get_stocks":
            return await self._get_all_stocks(task)
        elif task_type == "get_fbs_stocks":
            return await self._get_fbs_stocks(task)
        elif task_type == "get_fbo_stocks":
            return await self._get_fbo_stocks(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _get_all_stocks(self, task: dict) -> dict:
        """Получить ВСЕ остатки (FBS + FBO)"""
        await self.update_progress(5)
        await self._log("info", "🚀 Начинаю выгрузку остатков...")

        # ШАГ 1: FBS остатки
        await self.update_progress(10)
        await self._log("info", "📦 ШАГ 1: Загрузка FBS остатков...")

        try:
            fbs_map = await ozon_client.get_all_stocks()
            await self._log("success", f"✅ FBS: загружено {len(fbs_map)} товаров")
        except Exception as e:
            await self._log("error", f"❌ Ошибка загрузки FBS: {e}")
            fbs_map = {}

        await self.update_progress(40)

        # ШАГ 2: FBO остатки по складам
        await self.update_progress(45)
        await self._log("info", "🏭 ШАГ 2: Загрузка FBO остатков по складам...")

        try:
            fbo_data = await ozon_client.get_all_fbo_stocks()
            fbo_map = fbo_data["fbo_map"]
            warehouses = fbo_data["warehouses"]
            await self._log("success", f"✅ FBO: загружено {len(fbo_map)} товаров, {len(warehouses)} складов")
        except Exception as e:
            await self._log("error", f"❌ Ошибка загрузки FBO: {e}")
            fbo_map = {}
            warehouses = []

        await self.update_progress(80)

        # ШАГ 3: Объединяем данные
        await self.update_progress(85)
        await self._log("info", "🔗 ШАГ 3: Объединение данных...")

        all_offer_ids = set(fbs_map.keys()) | set(fbo_map.keys())

        result_data = []
        for offer_id in sorted(all_offer_ids):
            fbs_qty = fbs_map.get(offer_id, 0)
            fbo_by_warehouse = fbo_map.get(offer_id, {})
            fbo_total = sum(fbo_by_warehouse.values())

            result_data.append({
                "offer_id": offer_id,
                "fbs": fbs_qty,
                "fbo_total": fbo_total,
                "fbo_by_warehouse": fbo_by_warehouse,
                "total": fbs_qty + fbo_total,
            })

        await self.update_progress(100)
        await self._log("success", f"✅ ГОТОВО! Всего товаров: {len(result_data)}")

        return {
            "status": "completed",
            "total_products": len(result_data),
            "fbs_products": len(fbs_map),
            "fbo_products": len(fbo_map),
            "warehouses": warehouses,
            "data": result_data,
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def _get_fbs_stocks(self, task: dict) -> dict:
        """Получить только FBS остатки"""
        await self.update_progress(10)
        await self._log("info", "📦 Загрузка FBS остатков...")

        try:
            fbs_map = await ozon_client.get_all_stocks()
            await self.update_progress(100)
            await self._log("success", f"✅ FBS: загружено {len(fbs_map)} товаров")

            return {
                "status": "completed",
                "type": "fbs",
                "total_products": len(fbs_map),
                "data": [{"offer_id": k, "qty": v} for k, v in fbs_map.items()],
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            await self._log("error", f"❌ Ошибка: {e}")
            raise

    async def _get_fbo_stocks(self, task: dict) -> dict:
        """Получить только FBO остатки"""
        await self.update_progress(10)
        await self._log("info", "🏭 Загрузка FBO остатков по складам...")

        try:
            fbo_data = await ozon_client.get_all_fbo_stocks()
            fbo_map = fbo_data["fbo_map"]
            warehouses = fbo_data["warehouses"]

            await self.update_progress(100)
            await self._log("success", f"✅ FBO: загружено {len(fbo_map)} товаров, {len(warehouses)} складов")

            return {
                "status": "completed",
                "type": "fbo",
                "total_products": len(fbo_map),
                "warehouses": warehouses,
                "data": [{"offer_id": k, "by_warehouse": v} for k, v in fbo_map.items()],
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            await self._log("error", f"❌ Ошибка: {e}")
            raise
