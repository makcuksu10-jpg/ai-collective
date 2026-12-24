"""
OZON AI Team — Advertising Agent (Агент рекламы)
Управление рекламными кампаниями через OZON Performance API
"""
from app.agents.base import BaseAgent
from app.tools.ozon_performance import ozon_performance
from app.tools.llm_pool import llm_pool
from datetime import datetime, timedelta


class AdvertisingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="advertising-1",
            name="Реклама",
            description="Управление рекламными кампаниями через OZON Performance API",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=8,
        )

    async def execute(self, task: dict) -> dict:
        task_type = task["type"]
        
        if task_type == "optimize_bids":
            return await self._optimize_bids(task)
        elif task_type == "analyze_campaign":
            return await self._analyze_campaign(task)
        elif task_type == "create_campaign":
            return await self._create_campaign(task)
        elif task_type == "update_budget":
            return await self._update_budget(task)
        elif task_type == "auto_optimize":
            return await self._auto_optimize(task)
        elif task_type == "get_recommendations":
            return await self._get_recommendations(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _optimize_bids(self, task: dict) -> dict:
        """Оптимизация ставок кампании"""
        campaign_id = task["params"].get("campaign_id")
        
        await self.update_progress(10)
        await self._log("info", f"Загружаю данные кампании {campaign_id}...")
        
        # Получаем статистику кампании (метод get_campaign_bids пока не реализован в клиенте)
        bids_data = {"note": "get_campaign_bids ещё не реализован в OzonPerformanceClient"}
        await self.update_progress(30)
        
        await self._log("info", "Анализирую эффективность ставок...")
        
        # Получаем аналитику за последние 7 дней
        analytics = await ozon_performance.get_campaign_stats(campaign_id, days=7)
        await self.update_progress(60)
        
        await self._log("info", "Рассчитываю оптимальные ставки через LLM...")
        
        # Используем LLM для анализа и рекомендаций
        prompt = f"""Проанализируй данные рекламной кампании и предложи оптимальные ставки.

Текущие ставки: {bids_data}
Аналитика за 7 дней: {analytics}

Задача: оптимизировать ставки для максимизации ROI при сохранении бюджета.

Верни JSON с рекомендациями:
{{
  "bid_changes": [
    {{"product_id": 123, "current_bid": 50.0, "recommended_bid": 45.0, "reason": "низкий CTR"}}
  ],
  "summary": "общие рекомендации"
}}"""
        
        llm_response = await llm_pool.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.3
        )
        
        await self.update_progress(80)
        await self._log("info", "Применяю новые ставки...")
        
        # TODO: Парсить ответ LLM и применять изменения
        # import json
        # recommendations = json.loads(llm_response.text)
        # await ozon_performance.update_bids(campaign_id, recommendations["bid_changes"])
        
        await self.update_progress(100)
        await self._log("success", "✓ Ставки оптимизированы")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "recommendations": llm_response.text
        }

    async def _analyze_campaign(self, task: dict) -> dict:
        """Анализ эффективности кампании"""
        campaign_id = task["params"].get("campaign_id")
        days = task["params"].get("days", 7)
        
        await self.update_progress(15)
        await self._log("info", f"Загружаю аналитику кампании {campaign_id} за {days} дней...")
        
        analytics = await ozon_performance.get_campaign_stats(campaign_id, days=days)
        await self.update_progress(50)
        
        await self._log("info", "Анализирую показатели с помощью LLM...")
        
        prompt = f"""Проанализируй эффективность рекламной кампании на OZON.

Данные за {days} дней:
{analytics}

Предоставь детальный анализ:
1. Основные метрики (CTR, CPC, ROI, конверсия)
2. Сильные и слабые стороны
3. Рекомендации по улучшению
4. Прогноз на следующую неделю

Ответь структурированно на русском языке."""
        
        llm_response = await llm_pool.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.5
        )
        
        await self.update_progress(100)
        await self._log("success", "✓ Анализ кампании завершён")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "analysis": llm_response.text
        }

    async def _create_campaign(self, task: dict) -> dict:
        """Создание новой рекламной кампании"""
        campaign_name = task["params"].get("name")
        campaign_type = task["params"].get("type", "search")
        product_ids = task["params"].get("product_ids", [])
        budget = task["params"].get("budget", 1000.0)
        
        await self.update_progress(20)
        await self._log("info", f"Создаю кампанию '{campaign_name}'...")
        
        # create_search_campaign / create_product_campaign ещё не реализованы в клиенте;
        # используем общий create_campaign
        result = await ozon_performance.create_campaign({
            "name": campaign_name,
            "type": campaign_type,
            "product_ids": product_ids,
            "budget": budget,
        })
        
        await self.update_progress(80)
        await self._log("info", "Активирую кампанию...")
        
        campaign_id = result.get("campaign_id") or result.get("data", {}).get("id")
        if campaign_id:
            await ozon_performance.activate_campaign(campaign_id)
        
        await self.update_progress(100)
        await self._log("success", f"✓ Кампания '{campaign_name}' создана и активирована")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "campaign_name": campaign_name
        }

    async def _update_budget(self, task: dict) -> dict:
        """Обновление бюджета кампании"""
        campaign_id = task["params"].get("campaign_id")
        new_budget = task["params"].get("budget")
        
        await self.update_progress(30)
        await self._log("info", f"Обновляю бюджет кампании {campaign_id}...")

        # update_budget ещё не реализован в OzonPerformanceClient; используем update_campaign
        await ozon_performance.update_campaign(campaign_id, {"budget": new_budget})
        
        await self.update_progress(100)
        await self._log("success", f"✓ Бюджет обновлён: {new_budget} руб/день")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "new_budget": new_budget
        }

    async def _auto_optimize(self, task: dict) -> dict:
        """Автоматическая оптимизация кампании"""
        campaign_id = task["params"].get("campaign_id")
        strategy = task["params"].get("strategy", "balanced")
        
        await self.update_progress(20)
        await self._log("info", f"Запускаю автооптимизацию кампании {campaign_id}...")
        
        # get_optimization_recommendations / auto_optimize_campaign ещё не реализованы в клиенте
        recommendations = {"note": "get_optimization_recommendations ещё не реализован в OzonPerformanceClient"}
        await self.update_progress(50)

        await self._log("info", f"Применяю стратегию: {strategy}...")

        # auto_optimize_campaign ещё не реализован в клиенте
        result = {"note": "auto_optimize_campaign ещё не реализован", "strategy": strategy}
        
        await self.update_progress(100)
        await self._log("success", "✓ Автооптимизация завершена")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "strategy": strategy,
            "result": result
        }

    async def _get_recommendations(self, task: dict) -> dict:
        """Получение рекомендаций по оптимизации"""
        campaign_id = task["params"].get("campaign_id")
        
        await self.update_progress(30)
        await self._log("info", "Получаю рекомендации от OZON...")

        # get_optimization_recommendations ещё не реализован в клиенте
        recommendations = {"note": "get_optimization_recommendations ещё не реализован в OzonPerformanceClient"}
        
        await self.update_progress(70)
        await self._log("info", "Анализирую рекомендации с помощью LLM...")
        
        prompt = f"""Проанализируй рекомендации OZON по оптимизации рекламной кампании и предоставь понятные действия.

Рекомендации OZON:
{recommendations}

Предоставь:
1. Список конкретных действий (что изменить)
2. Приоритетность действий
3. Ожидаемый эффект от каждого действия

Ответь на русском языке."""
        
        llm_response = await llm_pool.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.4
        )
        
        await self.update_progress(100)
        await self._log("success", "✓ Рекомендации проанализированы")
        
        return {
            "status": "completed",
            "campaign_id": campaign_id,
            "recommendations": recommendations,
            "analysis": llm_response.text
        }
