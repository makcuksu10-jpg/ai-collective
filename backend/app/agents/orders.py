"""
OZON AI Team — Агент заказов
Основан на РАБОЧЕМ коде getOzonOrders() из Google Sheets
"""
from app.agents.base import BaseAgent
from app.tools.ozon_client import ozon_client
from app.core.logger import get_logger
from datetime import datetime, timedelta

logger = get_logger("agent.orders")


class OrdersAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="orders-1",
            name="Заказы",
            description="Выгрузка заказов FBS/FBO через OZON API",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=9,
        )

    async def execute(self, task: dict) -> dict:
        """Выполнить задачу по выгрузке заказов"""
        task_type = task.get("type", "get_orders")
        days = task.get("params", {}).get("days", 7)

        if task_type == "get_orders":
            return await self._get_all_orders(task, days)
        elif task_type == "get_fbs_orders":
            return await self._get_fbs_orders(task, days)
        elif task_type == "get_fbo_orders":
            return await self._get_fbo_orders(task, days)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _get_all_orders(self, task: dict, days: int) -> dict:
        """Получить ВСЕ заказы (FBS + FBO) за период"""
        await self.update_progress(5)
        await self._log("info", f"🚀 Начинаю выгрузку заказов за последние {days} дней...")

        # Определяем период
        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)

        await self.update_progress(10)
        await self._log("info", f"📅 Период: {date_from.date()} — {date_to.date()}")

        # ШАГ 1: FBS заказы
        await self.update_progress(15)
        await self._log("info", "📦 ШАГ 1: Загрузка FBS заказов...")

        try:
            fbs_postings = await ozon_client.get_all_postings("fbs", date_from, date_to)
            await self._log("success", f"✅ FBS: загружено {len(fbs_postings)} отправлений")
        except Exception as e:
            await self._log("error", f"❌ Ошибка загрузки FBS: {e}")
            fbs_postings = []

        await self.update_progress(45)

        # ШАГ 2: FBO заказы
        await self.update_progress(50)
        await self._log("info", "📦 ШАГ 2: Загрузка FBO заказов...")

        try:
            fbo_postings = await ozon_client.get_all_postings("fbo", date_from, date_to)
            await self._log("success", f"✅ FBO: загружено {len(fbo_postings)} отправлений")
        except Exception as e:
            await self._log("error", f"❌ Ошибка загрузки FBO: {e}")
            fbo_postings = []

        await self.update_progress(80)

        # ШАГ 3: Агрегируем данные
        await self.update_progress(85)
        await self._log("info", "🔗 ШАГ 3: Агрегация данных...")

        all_postings = fbs_postings + fbo_postings
        data_map = {}
        sku_names = {}

        for posting in all_postings:
            status = posting.get("status", "")
            in_process_at = posting.get("in_process_at", "")

            try:
                date_obj = datetime.fromisoformat(in_process_at.replace("Z", "+00:00"))
                date_str = date_obj.strftime("%Y-%m-%d")
            except:
                date_str = "unknown"

            products = posting.get("products", [])
            for product in products:
                offer_id = product.get("offer_id", "")
                qty = product.get("quantity", 1)
                name = product.get("name", "")
                price = product.get("price", 0)

                if isinstance(price, dict):
                    price = float(price.get("amount", 0))
                else:
                    price = float(price) if price else 0

                if offer_id not in sku_names:
                    sku_names[offer_id] = name

                key = f"{date_str}|{offer_id}|{status}"
                if key not in data_map:
                    data_map[key] = {"qty": 0, "revenue": 0}

                data_map[key]["qty"] += qty
                data_map[key]["revenue"] += price * qty

        await self.update_progress(95)

        # Формируем результат
        result_data = []
        for key, value in sorted(data_map.items()):
            parts = key.split("|")
            result_data.append({
                "date": parts[0],
                "offer_id": parts[1],
                "status": parts[2],
                "name": sku_names.get(parts[1], ""),
                "qty": value["qty"],
                "revenue": value["revenue"],
            })

        await self.update_progress(100)
        await self._log("success", f"✅ ГОТОВО! Всего записей: {len(result_data)}")

        # Статистика
        total_qty = sum(r["qty"] for r in result_data)
        total_revenue = sum(r["revenue"] for r in result_data)

        return {
            "status": "completed",
            "period": {"from": date_from.isoformat(), "to": date_to.isoformat()},
            "fbs_postings": len(fbs_postings),
            "fbo_postings": len(fbo_postings),
            "total_records": len(result_data),
            "total_qty": total_qty,
            "total_revenue": total_revenue,
            "data": result_data,
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def _get_fbs_orders(self, task: dict, days: int) -> dict:
        """Получить только FBS заказы"""
        await self.update_progress(10)
        await self._log("info", f"📦 Загрузка FBS заказов за {days} дней...")

        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)

        try:
            postings = await ozon_client.get_all_postings("fbs", date_from, date_to)
            await self.update_progress(100)
            await self._log("success", f"✅ FBS: загружено {len(postings)} отправлений")

            return {
                "status": "completed",
                "type": "fbs",
                "period": {"from": date_from.isoformat(), "to": date_to.isoformat()},
                "total_postings": len(postings),
                "data": postings,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            await self._log("error", f"❌ Ошибка: {e}")
            raise

    async def _get_fbo_orders(self, task: dict, days: int) -> dict:
        """Получить только FBO заказы"""
        await self.update_progress(10)
        await self._log("info", f"📦 Загрузка FBO заказов за {days} дней...")

        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)

        try:
            postings = await ozon_client.get_all_postings("fbo", date_from, date_to)
            await self.update_progress(100)
            await self._log("success", f"✅ FBO: загружено {len(postings)} отправлений")

            return {
                "status": "completed",
                "type": "fbo",
                "period": {"from": date_from.isoformat(), "to": date_to.isoformat()},
                "total_postings": len(postings),
                "data": postings,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            await self._log("error", f"❌ Ошибка: {e}")
            raise
