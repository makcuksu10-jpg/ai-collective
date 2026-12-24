"""
OZON AI Team — SEO Agent (Агент SEO и позиций)
Отслеживание позиций, ключевые слова
Работает через Playwright для парсинга поиска OZON
"""
from app.agents.base import BaseAgent
from app.tools.ozon_api import ozon_api, OzonSubscriptionError
from app.tools.browser import browser_manager
from app.tools.llm_pool import llm_pool


class SeoAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="seo-1",
            name="SEO и позиции",
            description="Отслеживание позиций, ключевые слова",
            llm_model="gemini-3.8-flash",
            max_concurrent=1,
            priority=6,
        )

    async def execute(self, task: dict) -> dict:
        task_type = task["type"]
        
        if task_type == "check_positions":
            return await self._check_positions(task)
        elif task_type == "keyword_research":
            return await self._keyword_research(task)
        elif task_type == "search_analysis":
            return await self._search_analysis(task)
        elif task_type == "batch_check_positions":
            return await self._batch_check_positions(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _check_positions(self, task: dict) -> dict:
        """Проверить позиции товара по ключевым словам"""
        product_id = task["params"].get("product_id")
        keywords = task["params"].get("keywords", [])
        
        if not product_id:
            raise ValueError("Не указан product_id")
        
        if not keywords:
            # Получаем товар для определения ключевых слов
            await self.update_progress(10)
            await self._log("info", f"Загружаю товар {product_id}...")
            
            product_info = None
            product_name = ""
            data_source = "api"

            try:
                product_info_response = await ozon_api.get_product_info_list([product_id])
                product_items = product_info_response.get("items", [])
                if not product_items:
                    raise ValueError(f"Товар {product_id} не найден")
                product_info = product_items[0]
                product_name = product_info.get("name", "")

            except OzonSubscriptionError as e:
                await self._log("warning", f"OZON API недоступен (требуется Premium Plus): {e}")
                await self._log("info", "Пытаюсь получить данные товара через браузер (ozon.ru)...")
                page_data = await browser_manager.get_product_page_data(str(product_id))
                if page_data and not page_data.get("error"):
                    product_name = page_data.get("title", "")
                    product_info = {"name": product_name, "id": product_id}
                    data_source = "browser"
                else:
                    await self._log("error", f"Не удалось загрузить товар через браузер: {page_data.get('error')}")
                    raise

            except Exception as e:
                await self._log("error", f"Ошибка загрузки товара: {e}")
                raise

            await self.update_progress(20)
            await self._log("info", f"Товар загружен (источник: {data_source}). Генерирую ключевые слова...")

            if product_name:
                prompt = f"""Для товара "{product_name}" предложи 10 основных поисковых запросов,
                которые покупатели используют для поиска таких товаров на OZON.

                Верни JSON: {{"keywords": ["запрос1", "запрос2", ...]}}"""

                result = await llm_pool.generate(
                    prompt=prompt,
                    model="gemini-flash",
                    temperature=0.5
                )

                import json
                try:
                    keywords_data = json.loads(result.text)
                    keywords = keywords_data.get("keywords", [])[:10]
                except:
                    keywords = [product_name]

        await self.update_progress(30)
        await self._log("info", f"Проверяю позиции по {len(keywords)} ключевым словам...")

        positions = []
        for idx, keyword in enumerate(keywords):
            progress = 30 + int((idx / len(keywords)) * 60)
            await self.update_progress(progress)
            await self._log("info", f"Парсинг выдачи по '{keyword}'...")

            try:
                # Ищем позицию товара через браузер на ozon.ru
                position_data = await browser_manager.get_product_position_on_ozon_ru(
                    keyword=keyword,
                    product_id=str(product_id),
                    max_pages=2,
                )

                position = position_data.get("position")
                found = position_data.get("found", False)

                positions.append({
                    "keyword": keyword,
                    "position": position,
                    "found": found,
                    "source": "ozon.ru browser",
                })

                if found:
                    await self._log("success", f"✓ '{keyword}': позиция {position}")
                else:
                    await self._log("info", f"✗ '{keyword}': не найден в ТОП-72")

            except Exception as e:
                await self._log("warning", f"Ошибка парсинга '{keyword}': {e}")
                positions.append({
                    "keyword": keyword,
                    "position": None,
                    "found": False,
                    "error": str(e)
                })

        await self.update_progress(100)
        found_count = sum(1 for p in positions if p["found"])
        await self._log("success", f"✓ Найдено {found_count}/{len(keywords)} позиций")
        
        return {
            "status": "completed",
            "product_id": product_id,
            "positions": positions,
            "found": found_count,
            "total": len(keywords)
        }

    async def _keyword_research(self, task: dict) -> dict:
        """Исследование ключевых слов для категории"""
        category_id = task["params"].get("category_id")
        product_name = task["params"].get("product_name", "")
        
        if not product_name and category_id:
            # Получаем товары категории для анализа
            await self.update_progress(10)
            await self._log("info", f"Загружаю товары категории {category_id}...")
            
            try:
                products = await ozon_api.get_product_list(limit=20)
                items = products.get("items", [])
                
                if items:
                    # Берём название первого товара
                    first_product_response = await ozon_api.get_product_info_list([items[0].get("product_id")])
                    first_product_items = first_product_response.get("items", [])
                    if first_product_items:
                        first_product = first_product_items[0]
                        product_name = first_product.get("name", "")
                
            except Exception as e:
                await self._log("error", f"Ошибка загрузки товаров: {e}")
                raise

        await self.update_progress(30)
        await self._log("info", "Генерирую ключевые слова через LLM...")

        # Генерируем ключевые слова через LLM
        prompt = f"""Для товара/категории "{product_name}" проведи исследование ключевых слов.

Предложи:
1. 20 основных поисковых запросов (высокочастотные)
2. 15 длинных хвостовых запросов (низкочастотные, но целевые)
3. 10 запросов с вопросами

Верни JSON:
{{
  "high_frequency": ["запрос1", "запрос2", ...],
  "long_tail": ["запрос1", "запрос2", ...],
  "questions": ["запрос1", "запрос2", ...],
  "total": число
}}"""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.6
        )

        await self.update_progress(100)
        await self._log("success", "✓ Ключевые слова сгенерированы")
        
        return {"status": "completed", "keywords": result.text}

    async def _search_analysis(self, task: dict) -> dict:
        """Анализ поисковой выдачи по ключевому слову"""
        keyword = task["params"].get("keyword")
        
        if not keyword:
            raise ValueError("Не указано ключевое слово")

        await self.update_progress(20)
        await self._log("info", f"Парсю поисковую выдачу по '{keyword}'...")

        try:
            # Парсим поиск через браузер
            search_results = await browser_manager.get_search_positions(
                keyword=keyword,
                max_pages=3
            )
            
            await self.update_progress(60)
            await self._log("info", f"Найдено {len(search_results)} результатов, анализирую...")
            
        except Exception as e:
            await self._log("error", f"Ошибка парсинга: {e}")
            raise

        # Анализ через LLM
        prompt = f"""Проанализируй поисковую выдачу OZON по запросу "{keyword}".

Результаты поиска:
{search_results}

Предоставь:
1. Анализ конкурентов (цены, рейтинги)
2. Средние характеристики товаров
3. Рекомендации по оптимизации карточки
4. Ценовой диапазон

Ответь структурированно на русском языке."""

        result = await llm_pool.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.5
        )

        await self.update_progress(100)
        await self._log("success", f"✓ Анализ выдачи по '{keyword}' завершён")
        
        return {"status": "completed", "keyword": keyword, "analysis": result.text}

    async def _batch_check_positions(self, task: dict) -> dict:
        """Массовая проверка позиций для нескольких товаров"""
        product_ids = task["params"].get("product_ids", [])
        keywords = task["params"].get("keywords", [])
        
        if not product_ids:
            raise ValueError("Не указаны product_ids")
        
        if not keywords:
            raise ValueError("Не указаны keywords")

        await self.update_progress(5)
        await self._log("info", f"Проверяю позиции {len(product_ids)} товаров по {len(keywords)} ключевым словам...")

        all_positions = {}
        for idx, product_id in enumerate(product_ids):
            progress = 5 + int((idx / len(product_ids)) * 90)
            await self.update_progress(progress)
            await self._log("info", f"Товар {idx + 1}/{len(product_ids)}: {product_id}")

            try:
                positions = []
                for keyword in keywords:
                    try:
                        position_data = await browser_manager.get_product_position_on_ozon_ru(
                            keyword=keyword,
                            product_id=str(product_id),
                            max_pages=2,
                        )

                        positions.append({
                            "keyword": keyword,
                            "position": position_data.get("position"),
                            "found": position_data.get("found", False),
                        })
                    except Exception as e:
                        positions.append({
                            "keyword": keyword,
                            "position": None,
                            "error": str(e)
                        })
                
                all_positions[str(product_id)] = positions
                
            except Exception as e:
                await self._log("error", f"Ошибка проверки товара {product_id}: {e}")
                continue

        await self.update_progress(100)
        await self._log("success", f"✓ Проверено {len(all_positions)} товаров")
        
        return {
            "status": "completed",
            "positions": all_positions,
            "products_checked": len(all_positions)
        }
