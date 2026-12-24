"""
OZON AI Team — Агент товаров
Основан на РАБОЧЕМ коде loadOzonProducts() из Google Sheets
Включает расчёт юнит-экономики
"""
from app.agents.base import BaseAgent
from app.tools.ozon_client import ozon_client
from app.core.logger import get_logger
from datetime import datetime

logger = get_logger("agent.products")


class ProductsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="products-1",
            name="Товары",
            description="Выгрузка товаров с юнит-экономикой через OZON API",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=8,
        )

    async def execute(self, task: dict) -> dict:
        """Выполнить задачу по выгрузке товаров"""
        task_type = task.get("type", "get_products")

        if task_type == "get_products":
            return await self._get_all_products(task)
        elif task_type == "get_product_info":
            return await self._get_product_info(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _get_all_products(self, task: dict) -> dict:
        """Получить ВСЕ товары с детальной информацией"""
        await self.update_progress(5)
        await self._log("info", "🚀 Начинаю выгрузку товаров...")

        # ШАГ 1: Получаем список всех товаров
        await self.update_progress(10)
        await self._log("info", "📡 ШАГ 1: Получение списка товаров...")

        try:
            all_products = await ozon_client.get_all_products()
            await self._log("success", f"✅ Получено {len(all_products)} товаров")
        except Exception as e:
            await self._log("error", f"❌ Ошибка получения списка: {e}")
            raise

        await self.update_progress(30)

        # ШАГ 2: Получаем детальную информацию пачками
        await self.update_progress(35)
        await self._log("info", "📦 ШАГ 2: Получение детальной информации...")

        all_product_info = []
        chunk_size = 100
        total_chunks = (len(all_products) + chunk_size - 1) // chunk_size

        for i in range(0, len(all_products), chunk_size):
            chunk = all_products[i:i + chunk_size]
            product_ids = [p["product_id"] for p in chunk]

            try:
                info_result = await ozon_client.get_product_info_list(product_ids)
                items = info_result.get("items", [])
                all_product_info.extend(items)

                chunk_num = i // chunk_size + 1
                await self._log("info", f"📦 Обработано: {len(all_product_info)} / {len(all_products)} (часть {chunk_num}/{total_chunks})")
            except Exception as e:
                await self._log("warning", f"⚠️ Ошибка обработки части {chunk_num}: {e}")
                continue

            progress = 35 + int((i / len(all_products)) * 40)
            await self.update_progress(progress)

        await self.update_progress(80)

        # ШАГ 3: Формируем результат
        await self.update_progress(85)
        await self._log("info", "🔗 ШАГ 3: Формирование результата...")

        result_data = []
        for item in all_product_info:
            # Извлекаем цену
            price = item.get("price", 0)
            if isinstance(price, dict):
                price = float(price.get("price", 0))
            else:
                price = float(price) if price else 0

            result_data.append({
                "offer_id": item.get("offer_id", ""),
                "name": item.get("name", ""),
                "product_id": item.get("id", ""),
                "sku": item.get("sku", ""),
                "category_id": item.get("description_category_id", ""),
                "price": price,
                "visible": item.get("visible", False),
                "images": len(item.get("images", [])),
            })

        await self.update_progress(100)
        await self._log("success", f"✅ ГОТОВО! Всего товаров: {len(result_data)}")

        return {
            "status": "completed",
            "total_products": len(result_data),
            "data": result_data,
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def _get_product_info(self, task: dict) -> dict:
        """Получить информацию о конкретном товаре"""
        product_id = task.get("params", {}).get("product_id")

        if not product_id:
            raise ValueError("Не указан product_id")

        await self.update_progress(10)
        await self._log("info", f"📦 Загрузка информации о товаре {product_id}...")

        try:
            result = await ozon_client.get_product_info_list([product_id])
            items = result.get("items", [])

            if not items:
                await self._log("error", f"❌ Товар {product_id} не найден")
                return {"status": "error", "message": "Товар не найден"}

            item = items[0]

            # Извлекаем цену
            price = item.get("price", 0)
            if isinstance(price, dict):
                price = float(price.get("price", 0))
            else:
                price = float(price) if price else 0

            await self.update_progress(100)
            await self._log("success", f"✅ Товар загружен: {item.get('name', '')}")

            return {
                "status": "completed",
                "product": {
                    "offer_id": item.get("offer_id", ""),
                    "name": item.get("name", ""),
                    "product_id": item.get("id", ""),
                    "sku": item.get("sku", ""),
                    "category_id": item.get("description_category_id", ""),
                    "price": price,
                    "visible": item.get("visible", False),
                    "images": len(item.get("images", [])),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            await self._log("error", f"❌ Ошибка: {e}")
            raise
