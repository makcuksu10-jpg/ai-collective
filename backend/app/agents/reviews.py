"""
OZON AI Team — Reviews Agent (Агент отзывов и вопросов)
Автоответы, мониторинг рейтинга
Работает через OZON Seller API
"""
from app.agents.base import BaseAgent
from app.tools.ozon_api import ozon_api, OzonSubscriptionError
from app.tools.llm_pool import llm_pool
from app.tools.browser import browser_manager


class ReviewsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="reviews-1",
            name="Отзывы и вопросы",
            description="Автоответы, мониторинг рейтинга",
            llm_model="gemini-3.8-flash",
            max_concurrent=2,
            priority=9,
        )

    async def execute(self, task: dict) -> dict:
        task_type = task["type"]
        
        if task_type == "answer_question":
            return await self._answer_question(task)
        elif task_type == "process_review":
            return await self._process_review(task)
        elif task_type == "monitor_rating":
            return await self._monitor_rating(task)
        elif task_type == "batch_answer":
            return await self._batch_answer(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _answer_question(self, task: dict) -> dict:
        """Ответить на вопрос покупателя"""
        question_id = task["params"].get("question_id")
        
        if not question_id:
            raise ValueError("Не указан question_id")

        await self.update_progress(20)
        await self._log("info", f"Загружаю вопрос {question_id}...")

        # Получаем список вопросов (с fallback на браузер при ошибке подписки)
        question_data = None
        data_source = "api"

        try:
            questions = await ozon_api.get_questions(status="new", limit=50)

        except OzonSubscriptionError as e:
            await self._log("warning", f"OZON API недоступен (требуется Premium Plus): {e}")
            await self._log("info", "Переключаюсь на парсинг вопросов через браузер (seller.ozon.ru)...")
            questions = await browser_manager.get_seller_questions(limit=50)
            data_source = "browser"

        except Exception as e:
            await self._log("error", f"Ошибка загрузки вопроса: {e}")
            raise

        for q in questions.get("questions", []):
            if q.get("id") == question_id:
                question_data = q
                break

        if not question_data:
            raise ValueError(f"Вопрос {question_id} не найден (источник: {data_source})")

        await self.update_progress(40)
        await self._log("info", f"Вопрос найден (источник: {data_source}). Генерирую ответ через LLM...")

        # Получаем информацию о товаре
        product_id = question_data.get("product_id")
        product_info = {}

        if product_id:
            try:
                product_info = await ozon_api.get_product_info(product_id)
            except Exception as e:
                await self._log("warning", f"Не удалось загрузить товар: {e}")

        # Генерируем ответ через LLM
        question_text = question_data.get("text", "")

        answer = await llm_pool.answer_customer_question(
            question=question_text,
            product_info=product_info
        )

        await self.update_progress(70)
        await self._log("info", "Отправляю ответ в OZON...")

        # Отправляем ответ
        try:
            await ozon_api.answer_question(question_id, answer)
            await self.update_progress(100)
            await self._log("success", f"✓ Ответ на вопрос {question_id} отправлен")
        except Exception as e:
            await self._log("error", f"Ошибка отправки ответа: {e}")
            raise

        return {"status": "completed", "question_id": question_id}

    async def _process_review(self, task: dict) -> dict:
        """Обработать отзыв"""
        review_id = task["params"].get("review_id")
        
        await self.update_progress(30)
        await self._log("info", f"Анализирую отзыв {review_id}...")

        # Получаем список отзывов (с fallback на браузер при ошибке подписки)
        review_data = None
        data_source = "api"

        try:
            reviews = await ozon_api.get_reviews(limit=50)

        except OzonSubscriptionError as e:
            await self._log("warning", f"OZON API недоступен (требуется Premium Plus): {e}")
            await self._log("info", "Переключаюсь на парсинг отзывов через браузер (seller.ozon.ru)...")
            reviews = await browser_manager.get_seller_reviews(limit=50)
            data_source = "browser"

        except Exception as e:
            await self._log("error", f"Ошибка загрузки отзыва: {e}")
            raise

        for r in reviews.get("reviews", []):
            if r.get("id") == review_id:
                review_data = r
                break

        if not review_data:
            raise ValueError(f"Отзыв {review_id} не найден (источник: {data_source})")

        await self.update_progress(60)
        await self._log("info", f"Отзыв найден (источник: {data_source}). Классифицирую тональность...")

        # Анализ отзыва через LLM
        review_text = review_data.get("text", "")
        rating = review_data.get("rating", 0)
        
        prompt = f"""Проанализируй отзыв покупателя и классифицируй его.

Отзыв: {review_text}
Рейтинг: {rating}/5

Предоставь:
1. Тональность (positive/negative/neutral)
2. Основные темы (качество, доставка, цена и т.д.)
3. Краткое резюме
4. Рекомендации по улучшению

Верни JSON:
{{
  "sentiment": "positive/negative/neutral",
  "topics": ["тема1", "тема2"],
  "summary": "краткое резюме",
  "recommendations": "рекомендации"
}}"""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.3
        )

        await self.update_progress(100)
        await self._log("success", f"✓ Отзыв {review_id} обработан")
        
        return {"status": "completed", "review_id": review_id, "analysis": result.text}

    async def _monitor_rating(self, task: dict) -> dict:
        """Мониторинг рейтинга магазина"""
        await self.update_progress(30)
        await self._log("info", "Проверяю рейтинг магазина...")

        # Получаем отзывы для расчёта рейтинга (с fallback на браузер)
        data_source = "api"

        try:
            reviews = await ozon_api.get_reviews(limit=100)

        except OzonSubscriptionError as e:
            await self._log("warning", f"OZON API недоступен (требуется Premium Plus): {e}")
            await self._log("info", "Переключаюсь на парсинг отзывов через браузер (seller.ozon.ru)...")
            reviews = await browser_manager.get_seller_reviews(limit=100)
            data_source = "browser"

        except Exception as e:
            await self._log("error", f"Ошибка проверки рейтинга: {e}")
            raise

        await self.update_progress(60)
        await self._log("info", f"Источник отзывов: {data_source}")

        # Рассчитываем средний рейтинг
        review_list = reviews.get("reviews", [])
        if review_list:
            avg_rating = sum(r.get("rating", 0) for r in review_list) / len(review_list)
        else:
            avg_rating = 0

        await self.update_progress(100)
        await self._log("success", f"✓ Рейтинг магазина: {avg_rating:.1f}/5.0")

        return {"status": "completed", "rating": avg_rating, "reviews_count": len(review_list), "source": data_source}

    async def _batch_answer(self, task: dict) -> dict:
        """Массовая обработка вопросов"""
        limit = task["params"].get("limit", 10)
        
        await self.update_progress(5)
        await self._log("info", f"Загружаю новые вопросы (до {limit})...")

        # Получаем новые вопросы (с fallback на браузер при ошибке подписки)
        data_source = "api"

        try:
            questions = await ozon_api.get_questions(status="new", limit=limit)
            question_list = questions.get("questions", [])

        except OzonSubscriptionError as e:
            await self._log("warning", f"OZON API недоступен (требуется Premium Plus): {e}")
            await self._log("info", "Переключаюсь на парсинг вопросов через браузер (seller.ozon.ru)...")
            questions = await browser_manager.get_seller_questions(limit=limit)
            question_list = questions.get("questions", [])
            data_source = "browser"

        except Exception as e:
            await self._log("error", f"Ошибка загрузки вопросов: {e}")
            raise

        await self.update_progress(10)
        await self._log("info", f"Найдено {len(question_list)} новых вопросов (источник: {data_source})")

        answered_count = 0
        for idx, question in enumerate(question_list):
            question_id = question.get("id")
            if not question_id:
                continue

            progress = 10 + int((idx / max(len(question_list), 1)) * 90)
            await self.update_progress(progress)
            await self._log("info", f"Отвечаю на вопрос {idx + 1}/{len(question_list)}: {question_id}")

            try:
                # Получаем информацию о товаре
                product_id = question.get("product_id")
                product_info = {}

                if product_id:
                    try:
                        product_info = await ozon_api.get_product_info(product_id)
                    except Exception:
                        pass

                # Генерируем ответ
                question_text = question.get("text", "")
                answer = await llm_pool.answer_customer_question(
                    question=question_text,
                    product_info=product_info
                )

                # Отправляем ответ
                await ozon_api.answer_question(question_id, answer)
                answered_count += 1
                await self._log("success", f"✓ Ответ на вопрос {question_id} отправлен")

            except Exception as e:
                await self._log("error", f"Ошибка ответа на вопрос {question_id}: {e}")
                continue

        await self.update_progress(100)
        await self._log("success", f"✓ Обработано {answered_count}/{len(question_list)} вопросов (источник: {data_source})")

        return {"status": "completed", "answered": answered_count, "total": len(question_list), "source": data_source}
