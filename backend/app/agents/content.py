"""
OZON AI Team — Content Agent (Агент контента)
Генерация карточек, SEO, описания, картинки
Работает через OZON Seller API + Playwright для парсинга
"""
from app.agents.base import BaseAgent
from app.tools.ozon_api import ozon_api
from app.tools.llm_pool import llm_pool
from app.tools.browser import browser_manager


class ContentAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="content-1",
            name="Контент-агент",
            description="Генерация карточек, SEO, описания, картинки",
            llm_model="gemini-3.8-flash",
            max_concurrent=2,
            priority=8,
        )

    async def execute(self, task: dict) -> dict:
        """Выполнить задачу по генерации контента"""
        task_type = task["type"]

        if task_type == "generate_seo":
            return await self._generate_seo(task)
        elif task_type == "generate_description":
            return await self._generate_description(task)
        elif task_type == "generate_title":
            return await self._generate_title(task)
        elif task_type == "optimize_card":
            return await self._optimize_card(task)
        elif task_type == "batch_optimize":
            return await self._batch_optimize(task)
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")

    async def _generate_seo(self, task: dict) -> dict:
        """Генерация SEO-оптимизации для товара"""
        product_id = task["params"].get("product_id")
        
        if not product_id:
            raise ValueError("Не указан product_id")

        await self.update_progress(10)
        await self._log("info", f"Загружаю товар {product_id} из OZON...")

        # Получаем информацию о товаре из OZON API
        try:
            product_info_response = await ozon_api.get_product_info_list([product_id])
            items = product_info_response.get("items", [])
            if not items:
                raise ValueError(f"Товар {product_id} не найден")
            product_info = items[0]
            await self.update_progress(20)
            await self._log("info", "Товар загружен, анализирую...")
        except Exception as e:
            await self._log("error", f"Ошибка загрузки товара: {e}")
            raise

        await self.update_progress(30)
        await self._log("info", "Генерирую SEO-ключи через LLM...")

        # Генерируем SEO через LLM
        product_name = product_info.get("name", "")
        category = product_info.get("category", "")

        seo_result = await llm_pool.generate_seo_description(
            product_name=product_name,
            category=category,
            keywords=[],  # LLM сам подберёт ключи
        )

        await self.update_progress(70)
        await self._log("info", "SEO сгенерирован, обновляю карточку...")

        # Обновляем описание товара в OZON
        try:
            await ozon_api.update_product(product_id, {
                "description": seo_result
            })
            await self.update_progress(100)
            await self._log("success", f"✓ Товар {product_id} обновлён")
        except Exception as e:
            await self._log("error", f"Ошибка обновления товара: {e}")
            raise

        return {"status": "completed", "product_id": product_id, "seo": seo_result}

    async def _generate_description(self, task: dict) -> dict:
        """Генерация описания для товара"""
        product_id = task["params"].get("product_id")
        
        if not product_id:
            raise ValueError("Не указан product_id")

        await self.update_progress(20)
        await self._log("info", f"Загружаю товар {product_id}...")

        try:
            product_info_response = await ozon_api.get_product_info_list([product_id])
            items = product_info_response.get("items", [])
            if not items:
                raise ValueError(f"Товар {product_id} не найден")
            product_info = items[0]
        except Exception as e:
            await self._log("error", f"Ошибка загрузки товара: {e}")
            raise

        await self.update_progress(50)
        await self._log("info", "Генерирую описание через LLM...")

        description = await llm_pool.generate_seo_description(
            product_name=product_info.get("name", ""),
            category=product_info.get("category", ""),
            keywords=[],
        )

        await self.update_progress(80)
        await self._log("info", "Обновляю описание в OZON...")

        # Обновляем описание товара в OZON
        try:
            await ozon_api.update_product(product_id, {
                "description": description
            })
        except Exception as e:
            await self._log("error", f"Ошибка обновления описания: {e}")
            raise

        await self.update_progress(100)
        await self._log("success", f"✓ Описание для {product_id} создано")

        return {"status": "completed", "product_id": product_id, "description": description, "length": len(description)}

    async def _generate_title(self, task: dict) -> dict:
        """Генерация SEO-заголовка"""
        product_id = task["params"].get("product_id")
        
        if not product_id:
            raise ValueError("Не указан product_id")

        await self.update_progress(30)
        await self._log("info", f"Загружаю товар {product_id}...")

        try:
            product_info_response = await ozon_api.get_product_info_list([product_id])
            items = product_info_response.get("items", [])
            if not items:
                raise ValueError(f"Товар {product_id} не найден")
            product_info = items[0]
        except Exception as e:
            await self._log("error", f"Ошибка загрузки товара: {e}")
            raise

        await self.update_progress(60)
        await self._log("info", "Генерирую SEO-заголовок...")

        title = await llm_pool.generate_product_title(
            product_name=product_info.get("name", ""),
            category=product_info.get("category", ""),
            keywords=[],
        )

        await self.update_progress(90)
        await self._log("info", "Обновляю заголовок в OZON...")

        # Обновляем название товара в OZON
        try:
            await ozon_api.update_product(product_id, {
                "name": title
            })
            await self.update_progress(100)
            await self._log("success", f"✓ Заголовок для {product_id} обновлён")
        except Exception as e:
            await self._log("error", f"Ошибка обновления заголовка: {e}")
            raise

        return {"status": "completed", "product_id": product_id, "title": title}

    async def _optimize_card(self, task: dict) -> dict:
        """Полная оптимизация карточки товара"""
        product_id = task["params"].get("product_id")
        
        if not product_id:
            raise ValueError("Не указан product_id")

        await self.update_progress(5)
        await self._log("info", f"Начинаю оптимизацию карточки {product_id}...")

        # Загружаем товар
        await self.update_progress(10)
        try:
            product_info_response = await ozon_api.get_product_info_list([product_id])
            items = product_info_response.get("items", [])
            if not items:
                raise ValueError(f"Товар {product_id} не найден")
            product_info = items[0]
        except Exception as e:
            await self._log("error", f"Ошибка загрузки товара: {e}")
            raise

        # Парсим конкурентов через браузер
        await self.update_progress(20)
        await self._log("info", "Анализирую конкурентов через браузер...")

        try:
            competitor_data = await browser_manager.get_competitor_prices(
                f"https://www.ozon.ru/product/{product_id}/"
            )
            await self._log("info", f"Найдено {len(competitor_data.get('competitors', []))} конкурентов")
        except Exception as e:
            await self._log("warning", f"Не удалось загрузить конкурентов: {e}")
            competitor_data = {"competitors": []}

        # Анализируем с помощью LLM
        await self.update_progress(40)
        await self._log("info", "Анализирую карточку с помощью LLM...")

        analysis = await llm_pool.analyze_competitor(
            competitor_data=competitor_data,
            our_product=product_info
        )

        # Генерируем оптимизированный контент
        await self.update_progress(60)
        await self._log("info", "Генерирую оптимизированный контент...")

        optimized_description = await llm_pool.generate_seo_description(
            product_name=product_info.get("name", ""),
            category=product_info.get("category", ""),
            keywords=[],
        )

        await self.update_progress(80)
        await self._log("info", "Обновляю карточку в OZON...")

        # Обновляем описание товара в OZON
        try:
            await ozon_api.update_product(product_id, {
                "description": optimized_description
            })
            await self.update_progress(100)
            await self._log("success", f"✓ Карточка {product_id} оптимизирована")
        except Exception as e:
            await self._log("error", f"Ошибка обновления карточки: {e}")
            raise

        return {"status": "completed", "product_id": product_id, "analysis": analysis, "description": optimized_description}

    async def _batch_optimize(self, task: dict) -> dict:
        """Массовая оптимизация карточек"""
        category_id = task["params"].get("category_id")
        limit = task["params"].get("limit", 10)
        
        await self.update_progress(5)
        await self._log("info", f"Загружаю товары категории {category_id}...")

        # Получаем список товаров
        products = await ozon_api.get_product_list(limit=limit)
        items = products.get("items", [])

        await self.update_progress(10)
        await self._log("info", f"Загружено {len(items)} товаров")

        optimized_count = 0
        for idx, item in enumerate(items):
            product_id = item.get("product_id")
            if not product_id:
                continue

            progress = 10 + int((idx / max(len(items), 1)) * 90)
            await self.update_progress(progress)
            await self._log("info", f"Оптимизирую товар {idx + 1}/{len(items)}: {product_id}")

            try:
                # Получаем информацию о товаре
                product_info_response = await ozon_api.get_product_info_list([product_id])
                product_items = product_info_response.get("items", [])
                if not product_items:
                    await self._log("warning", f"Товар {product_id} не найден, пропускаю")
                    continue
                product_info = product_items[0]

                # Генерируем описание
                description = await llm_pool.generate_seo_description(
                    product_name=product_info.get("name", ""),
                    category=product_info.get("category", ""),
                    keywords=[],
                )

                # Обновляем описание товара в OZON
                try:
                    await ozon_api.update_product(product_id, {
                        "description": description
                    })
                except Exception as e:
                    await self._log("error", f"Ошибка обновления {product_id}: {e}")
                    continue

                optimized_count += 1
                await self._log("success", f"✓ Товар {product_id} оптимизирован")

            except Exception as e:
                await self._log("error", f"Ошибка оптимизации {product_id}: {e}")
                continue

        await self.update_progress(100)
        await self._log("success", f"✓ Оптимизировано {optimized_count}/{len(items)} товаров")

        return {"status": "completed", "optimized": optimized_count, "total": len(items)}
