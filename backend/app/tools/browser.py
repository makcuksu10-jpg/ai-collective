"""
OZON AI Team — Browser Automation (Playwright)
Для задач без API: парсинг, Premium-функции, мониторинг
"""
import asyncio
from typing import Optional, Any
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.browser")


class BrowserManager:
    """
    Менеджер браузера — управляет Playwright для автоматизации
    задач, которые нельзя выполнить через OZON API
    """

    def __init__(self):
        self._browser = None
        self._context = None
        self._page = None
        self._playwright = None
        self._initialized = False

    async def initialize(self):
        """Инициализация браузера"""
        if self._initialized:
            return

        try:
            from playwright.async_api import async_playwright

            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=settings.browser_headless,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                ],
            )

            # Create context with cookies (для Premium доступа)
            context_options = {
                "viewport": {"width": 1920, "height": 1080},
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "locale": "ru-RU",
            }

            # Add cookies if available
            if settings.ozon_cookies:
                try:
                    import json
                    cookies = json.loads(settings.ozon_cookies)
                    context_options["storage_state"] = {"cookies": cookies, "origins": []}
                except (json.JSONDecodeError, Exception) as e:
                    logger.warning(f"Failed to parse cookies: {e}")

            self._context = await self._browser.new_context(**context_options)
            self._page = await self._context.new_page()
            self._page.set_default_timeout(settings.browser_timeout)

            self._initialized = True
            logger.info("Browser initialized successfully")

        except ImportError:
            logger.error("Playwright not installed. Run: pip install playwright && playwright install chromium")
            raise
        except Exception as e:
            logger.error(f"Browser initialization failed: {e}")
            raise

    async def close(self):
        """Закрыть браузер"""
        if self._page:
            await self._page.close()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

        self._initialized = False
        logger.info("Browser closed")

    async def _ensure_page(self):
        """Убедиться что страница доступна"""
        if not self._initialized:
            await self.initialize()
        return self._page

    # ============================================
    # OZON Specific Methods
    # ============================================

    async def get_search_positions(self, keyword: str, max_pages: int = 3) -> list[dict]:
        """
        Получить позиции товаров в поиске OZON
        (требует Premium или парсинг)
        """
        page = await self._ensure_page()

        positions = []
        try:
            for page_num in range(1, max_pages + 1):
                url = f"https://www.ozon.ru/search/?text={keyword}&page={page_num}"
                await page.goto(url, wait_until="domcontentloaded")
                await page.wait_for_timeout(2000)  # Ждём загрузки

                # Parse search results
                items = await page.query_selector_all('[data-widget="searchResultsV2"] .tile-root')

                for idx, item in enumerate(items):
                    try:
                        title_el = await item.query_selector('.tile-title')
                        price_el = await item.query_selector('.price')

                        title = await title_el.inner_text() if title_el else ""
                        price = await price_el.inner_text() if price_el else ""

                        positions.append({
                            "position": (page_num - 1) * 36 + idx + 1,
                            "title": title.strip(),
                            "price": price.strip(),
                            "keyword": keyword,
                        })
                    except Exception as e:
                        logger.debug(f"Error parsing item: {e}")
                        continue

                logger.info(f"Page {page_num}: found {len(items)} items for '{keyword}'")

        except Exception as e:
            logger.error(f"Search positions error: {e}")

        return positions

    async def get_competitor_prices(self, product_url: str) -> dict:
        """Получить цены конкурентов со страницы товара"""
        page = await self._ensure_page()

        try:
            await page.goto(product_url, wait_until="domcontentloaded")
            await page.wait_for_timeout(2000)

            # Get product info
            title = await page.text_content('h1') or ""
            price = await page.text_content('.price-card-price') or ""

            # Get similar products (competitors)
            similar = await page.query_selector_all('.card-grid .tile-root')
            competitors = []

            for item in similar[:10]:
                try:
                    comp_title = await item.query_selector('.tile-title')
                    comp_price = await item.query_selector('.price')

                    competitors.append({
                        "title": (await comp_title.inner_text()).strip() if comp_title else "",
                        "price": (await comp_price.inner_text()).strip() if comp_price else "",
                    })
                except Exception:
                    continue

            return {
                "title": title.strip(),
                "price": price.strip(),
                "competitors": competitors,
            }

        except Exception as e:
            logger.error(f"Competitor prices error: {e}")
            return {"error": str(e)}

    async def get_product_page_data(self, product_id: str) -> dict:
        """Получить данные со страницы товара"""
        page = await self._ensure_page()
        url = f"https://www.ozon.ru/product/{product_id}/"

        try:
            await page.goto(url, wait_until="domcontentloaded")
            await page.wait_for_timeout(2000)

            data = {
                "title": await page.text_content('h1') or "",
                "price": await page.text_content('.price-card-price') or "",
                "rating": await page.text_content('.rating-number') or "",
                "reviews_count": await page.text_content('.review-count') or "",
                "description": await page.text_content('.description') or "",
            }

            return {k: v.strip() for k, v in data.items()}

        except Exception as e:
            logger.error(f"Product page data error: {e}")
            return {"error": str(e)}

    async def check_premium_features(self) -> bool:
        """Проверить доступ к Premium-функциям"""
        page = await self._ensure_page()

        try:
            await page.goto("https://seller.ozon.ru/app/analytics", wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)

            # Check if premium content is visible
            premium_indicator = await page.query_selector('.premium-badge, .plus-badge')
            return premium_indicator is not None

        except Exception as e:
            logger.error(f"Premium check error: {e}")
            return False

    # ============================================
    # Seller.ozon.ru — обход ограничений API (Premium Plus)
    # ============================================

    async def get_seller_analytics(self, date_from: str, date_to: str) -> dict:
        """
        Парсинг аналитики продаж из seller.ozon.ru через браузер.
        Используется когда OZON API недоступен из-за отсутствия Premium Plus подписки.
        """
        page = await self._ensure_page()

        try:
            await page.goto("https://seller.ozon.ru/app/analytics", wait_until="domcontentloaded")
            await page.wait_for_timeout(5000)

            # Устанавливаем диапазон дат (попытка)
            try:
                date_from_input = await page.query_selector('input[placeholder*="Дата с"], input[name="dateFrom"], [data-widget="datePicker"] input')
                if date_from_input:
                    await date_from_input.fill(date_from)
            except Exception:
                pass

            await page.wait_for_timeout(3000)

            # Собираем видимые карточки с метриками
            analytics = {
                "revenue": 0,
                "orders": 0,
                "units": 0,
                "source": "seller.ozon.ru browser",
                "date_from": date_from,
                "date_to": date_to,
                "note": "Парсинг через браузер, данные могут быть неполными",
            }

            # Пытаемся найти выручку и заказы по общим селекторам
            try:
                revenue_els = await page.query_selector_all('[data-widget="statistic"] .value, .revenue-value, [data-testid="revenue"]')
                if revenue_els:
                    text = await revenue_els[0].inner_text()
                    analytics["revenue"] = self._parse_number(text)
            except Exception:
                pass

            return analytics

        except Exception as e:
            logger.error(f"Seller analytics browser error: {e}")
            return {"error": str(e), "source": "seller.ozon.ru browser"}

    async def get_seller_reviews(self, limit: int = 50) -> dict:
        """
        Парсинг отзывов из seller.ozon.ru через браузер.
        """
        page = await self._ensure_page()

        try:
            await page.goto("https://seller.ozon.ru/app/reviews", wait_until="domcontentloaded")
            await page.wait_for_timeout(5000)

            reviews = []
            review_items = await page.query_selector_all('.review-item, [data-widget="reviewRow"], .reviews-list__item')

            for item in review_items[:limit]:
                try:
                    text_el = await item.query_selector('.review-text, .text, [data-widget="reviewText"]')
                    rating_el = await item.query_selector('.rating, .stars, [data-widget="rating"]')
                    date_el = await item.query_selector('.date, .created-at, [data-widget="date"]')

                    review_text = await text_el.inner_text() if text_el else ""
                    rating = await rating_el.inner_text() if rating_el else "0"
                    review_date = await date_el.inner_text() if date_el else ""

                    reviews.append({
                        "text": review_text.strip(),
                        "rating": self._parse_number(rating),
                        "date": review_date.strip(),
                    })
                except Exception:
                    continue

            return {
                "reviews": reviews,
                "total": len(reviews),
                "source": "seller.ozon.ru browser",
            }

        except Exception as e:
            logger.error(f"Seller reviews browser error: {e}")
            return {"error": str(e), "reviews": [], "total": 0, "source": "seller.ozon.ru browser"}

    async def get_seller_questions(self, limit: int = 50) -> dict:
        """
        Парсинг вопросов покупателей из seller.ozon.ru через браузер.
        """
        page = await self._ensure_page()

        try:
            await page.goto("https://seller.ozon.ru/app/questions", wait_until="domcontentloaded")
            await page.wait_for_timeout(5000)

            questions = []
            question_items = await page.query_selector_all('.question-item, [data-widget="questionRow"], .questions-list__item')

            for item in question_items[:limit]:
                try:
                    text_el = await item.query_selector('.question-text, .text, [data-widget="questionText"]')
                    product_el = await item.query_selector('.product-name, .offer, [data-widget="productName"]')
                    date_el = await item.query_selector('.date, .created-at, [data-widget="date"]')

                    question_text = await text_el.inner_text() if text_el else ""
                    product_name = await product_el.inner_text() if product_el else ""
                    question_date = await date_el.inner_text() if date_el else ""

                    questions.append({
                        "text": question_text.strip(),
                        "product_name": product_name.strip(),
                        "date": question_date.strip(),
                    })
                except Exception:
                    continue

            return {
                "questions": questions,
                "total": len(questions),
                "source": "seller.ozon.ru browser",
            }

        except Exception as e:
            logger.error(f"Seller questions browser error: {e}")
            return {"error": str(e), "questions": [], "total": 0, "source": "seller.ozon.ru browser"}

    async def get_product_position_on_ozon_ru(
        self,
        keyword: str,
        product_id: str = None,
        offer_id: str = None,
        max_pages: int = 5,
    ) -> dict:
        """
        Ищет позицию конкретного товара в выдаче ozon.ru по ключевому слову.
        product_id / offer_id — искомый товар.
        """
        page = await self._ensure_page()

        result = {
            "keyword": keyword,
            "position": None,
            "found": False,
            "pages_checked": 0,
            "source": "ozon.ru browser",
        }

        try:
            for page_num in range(1, max_pages + 1):
                url = f"https://www.ozon.ru/search/?text={keyword}&page={page_num}"
                await page.goto(url, wait_until="domcontentloaded")
                await page.wait_for_timeout(3000)

                result["pages_checked"] = page_num

                items = await page.query_selector_all('[data-widget="searchResultsV2"] .tile-root, .tile-root')

                for idx, item in enumerate(items):
                    try:
                        title_el = await item.query_selector('.tile-title, .tile-header')
                        link_el = await item.query_selector('a')

                        title = await title_el.inner_text() if title_el else ""
                        href = await link_el.get_attribute("href") if link_el else ""

                        match = False
                        if product_id and product_id in href:
                            match = True
                        if offer_id and offer_id.lower() in title.lower():
                            match = True

                        if match:
                            position = (page_num - 1) * len(items) + idx + 1
                            result["position"] = position
                            result["found"] = True
                            result["title"] = title.strip()
                            result["href"] = href
                            return result

                    except Exception:
                        continue

        except Exception as e:
            logger.error(f"Ozon.ru position search error: {e}")
            result["error"] = str(e)

        return result

    def _parse_number(self, text: str) -> float:
        """Извлечь число из строки (рубли, пробелы, символы валюты)"""
        import re
        if not text:
            return 0.0
        cleaned = re.sub(r"[^\d.,\-]", "", text)
        cleaned = cleaned.replace(" ", "").replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    async def take_screenshot(self, name: str = "screenshot") -> str:
        """Сделать скриншот"""
        page = await self._ensure_page()
        path = f"./data/exports/{name}.png"
        await page.screenshot(path=path, full_page=False)
        logger.info(f"Screenshot saved: {path}")
        return path

    async def execute_on_page(self, url: str, script: str) -> Any:
        """Выполнить произвольный скрипт на странице"""
        page = await self._ensure_page()

        try:
            await page.goto(url, wait_until="domcontentloaded")
            await page.wait_for_timeout(1000)
            result = await page.evaluate(script)
            return result
        except Exception as e:
            logger.error(f"Script execution error: {e}")
            return None


# Singleton
browser_manager = BrowserManager()
