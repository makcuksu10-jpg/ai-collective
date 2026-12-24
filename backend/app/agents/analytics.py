"""
OZON AI Team — Analytics Agent (Агент аналитики)
Мониторинг продаж, ABC/XYZ анализ, тренды
Работает через OZON Seller API
"""
from app.agents.base import BaseAgent
from app.tools.ozon_api import ozon_api
from app.tools.llm_pool import llm_pool
from datetime import datetime, timedelta


class AnalyticsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="analytics-1",
            name="Аналитик",
            description="Мониторинг продаж, ABC/XYZ анализ, тренды",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=7,
        )

    async def execute(self, task: dict) -> dict:
        task_type = task["type"]
        
        if task_type == "abc_analysis":
            return await self._abc_analysis(task)
        elif task_type == "sales_report":
            return await self._sales_report(task)
        elif task_type == "demand_forecast":
            return await self._demand_forecast(task)
        elif task_type == "trend_analysis":
            return await self._trend_analysis(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _abc_analysis(self, task: dict) -> dict:
        """ABC-анализ ассортимента"""
        category_id = task["params"].get("category_id")
        days = task["params"].get("days", 30)
        
        await self.update_progress(10)
        await self._log("info", "Загружаю данные о продажах из OZON...")

        # Получаем аналитику из OZON
        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        try:
            analytics = await ozon_api.get_analytics_data(
                date_from=date_from.strftime("%Y-%m-%d"),
                date_to=date_to.strftime("%Y-%m-%d"),
                metrics=["revenue", "ordered_units"],
                dimension=["sku"]
            )
            
            await self.update_progress(40)
            await self._log("info", f"Загружено {len(analytics.get('data', []))} записей")
            
        except Exception as e:
            await self._log("error", f"Ошибка загрузки аналитики: {e}")
            raise

        await self.update_progress(60)
        await self._log("info", "Выполняю ABC-классификацию...")

        # ABC-анализ через LLM
        prompt = f"""Проведи ABC-анализ ассортимента на основе данных о продажах.

Данные:
{analytics}

Классифицируй товары по группам:
- A: ТОП-20% товаров дающих 80% выручки
- B: Следующие 30% товаров дающих 15% выручки
- C: Остальные 50% товаров дающих 5% выручки

Верни JSON:
{{
  "group_a": [список SKU],
  "group_b": [список SKU],
  "group_c": [список SKU],
  "summary": "краткие выводы"
}}"""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.3
        )

        await self.update_progress(100)
        await self._log("success", "✓ ABC-анализ завершён")
        
        return {"status": "completed", "analysis": result.text}

    async def _sales_report(self, task: dict) -> dict:
        """Отчёт о продажах"""
        days = task["params"].get("days", 7)
        
        await self.update_progress(15)
        await self._log("info", f"Собираю данные о продажах за {days} дней...")

        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        try:
            analytics = await ozon_api.get_analytics_data(
                date_from=date_from.strftime("%Y-%m-%d"),
                date_to=date_to.strftime("%Y-%m-%d"),
                metrics=["revenue", "ordered_units", "returns"],
                dimension=["day"]
            )
            
            await self.update_progress(50)
            await self._log("info", "Анализирую данные с помощью LLM...")
            
        except Exception as e:
            await self._log("error", f"Ошибка загрузки данных: {e}")
            raise

        # Анализ через LLM
        prompt = f"""Проанализируй данные о продажах и создай краткий отчёт.

Данные за {days} дней:
{analytics}

Предоставь:
1. Общая выручка и количество заказов
2. Динамика продаж (рост/падение)
3. Топ-5 товаров по выручке
4. Рекомендации

Ответь на русском языке."""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.5
        )

        await self.update_progress(100)
        await self._log("success", "✓ Отчёт о продажах готов")
        
        return {"status": "completed", "report": result.text}

    async def _demand_forecast(self, task: dict) -> dict:
        """Прогнозирование спроса"""
        product_id = task["params"].get("product_id")
        days = task["params"].get("days", 30)
        
        await self.update_progress(15)
        await self._log("info", f"Собираю исторические данные для товара {product_id}...")

        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        try:
            analytics = await ozon_api.get_analytics_data(
                date_from=date_from.strftime("%Y-%m-%d"),
                date_to=date_to.strftime("%Y-%m-%d"),
                metrics=["ordered_units"],
                dimension=["day", "sku"]
            )
            
            await self.update_progress(50)
            await self._log("info", "Строю прогноз спроса...")
            
        except Exception as e:
            await self._log("error", f"Ошибка загрузки данных: {e}")
            raise

        # Прогноз через LLM
        prompt = f"""На основе исторических данных о продажах сделай прогноз спроса на следующие 7 дней.

Исторические данные:
{analytics}

Предоставь:
1. Прогноз продаж на каждый день (7 дней)
2. Общая ожидаемая выручка
3. Уровень уверенности прогноза (%)
4. Рекомендации по пополнению запасов

Верни JSON:
{{
  "forecast": [{{"date": "YYYY-MM-DD", "units": число}}],
  "total_units": число,
  "confidence": число,
  "recommendations": "текст"
}}"""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.4
        )

        await self.update_progress(100)
        await self._log("success", "✓ Прогноз спроса готов")
        
        return {"status": "completed", "forecast": result.text}

    async def _trend_analysis(self, task: dict) -> dict:
        """Анализ трендов"""
        days = task["params"].get("days", 14)
        
        await self.update_progress(20)
        await self._log("info", f"Анализирую тренды за {days} дней...")

        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        try:
            analytics = await ozon_api.get_analytics_data(
                date_from=date_from.strftime("%Y-%m-%d"),
                date_to=date_to.strftime("%Y-%m-%d"),
                metrics=["revenue", "ordered_units"],
                dimension=["sku", "day"]
            )
            
            await self.update_progress(60)
            await self._log("info", "Выявляю тренды с помощью LLM...")
            
        except Exception as e:
            await self._log("error", f"Ошибка загрузки данных: {e}")
            raise

        # Анализ трендов через LLM
        prompt = f"""Проанализируй данные о продажах и выяви основные тренды.

Данные за {days} дней:
{analytics}

Предоставь:
1. Товары с растущим спросом (ТОП-5)
2. Товары с падающим спросом (ТОП-5)
3. Сезонные паттерны
4. Рекомендации по ассортименту

Ответь структурированно на русском языке."""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.5
        )

        await self.update_progress(100)
        await self._log("success", "✓ Тренды выявлены")
        
        return {"status": "completed", "trends": result.text}
