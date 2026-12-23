"""
OZON AI Team — OZON Seller API Client
Документация: https://docs.ozon.ru/api/seller/
"""
import aiohttp
from typing import Any, Optional
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.ozon_api")

OZON_API_BASE = "https://api-seller.ozon.ru"


class OzonAPIError(Exception):
    """Ошибка OZON API"""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"OZON API Error {status_code}: {message}")


class OzonAPIClient:
    """Клиент OZON Seller API"""

    def __init__(self):
        self.client_id = settings.ozon_client_id
        self.api_key = settings.ozon_api_key
        self.base_url = OZON_API_BASE
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers={
                    "Client-Id": self.client_id,
                    "Api-Key": self.api_key,
                    "Content-Type": "application/json",
                },
                timeout=aiohttp.ClientTimeout(total=30),
            )
        return self._session

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def reset_session(self):
        """Сбросить сессию для пересоздания с новыми ключами"""
        await self.close()
        logger.info("OZON API сессия сброшена")

    async def _request(self, method: str, path: str, data: dict = None) -> dict:
        """Выполнить запрос к API"""
        session = await self._get_session()
        url = f"{self.base_url}{path}"
        
        # Явно передаём headers в каждом запросе
        headers = {
            "Client-Id": self.client_id,
            "Api-Key": self.api_key,
            "Content-Type": "application/json",
        }
        
        logger.debug(f"OZON API request: {method} {url}")

        try:
            async with session.request(method, url, json=data, headers=headers) as response:
                if response.status == 429:
                    # Rate limit
                    logger.warning("Rate limit hit, waiting...")
                    import asyncio
                    await asyncio.sleep(2)
                    return await self._request(method, path, data)

                # Пытаемся получить JSON ответ
                try:
                    result = await response.json()
                except Exception:
                    result = {}

                if response.status >= 400:
                    # OZON API может возвращать ошибки в разных форматах
                    error_message = "Unknown error"
                    
                    if isinstance(result, dict):
                        # Формат 1: {"message": "...", "code": "..."}
                        if "message" in result:
                            error_message = result["message"]
                        # Формат 2: {"error": "..."}
                        elif "error" in result:
                            error_message = result["error"]
                        # Формат 3: {"details": "..."}
                        elif "details" in result:
                            error_message = str(result["details"])
                    
                    # Специальная обработка для 403
                    if response.status == 403:
                        error_message = f"Доступ запрещён. Проверьте Client-Id и Api-Key. Детали: {error_message}"
                    elif response.status == 401:
                        error_message = f"Неавторизован. Проверьте Client-Id и Api-Key. Детали: {error_message}"
                    
                    logger.error(f"OZON API error {response.status}: {error_message}")
                    raise OzonAPIError(response.status, error_message)

                return result

        except aiohttp.ClientError as e:
            logger.error(f"Connection error: {e}")
            raise

    # ============================================
    # Products (Товары)
    # ============================================

    async def get_product_list(self, limit: int = 100, last_id: str = "") -> dict:
        """Получить список товаров"""
        return await self._request("POST", "/v2/product/list", {
            "filter": {},
            "last_id": last_id,
            "limit": limit,
        })

    async def get_product_info(self, product_id: int) -> dict:
        """Получить информацию о товаре"""
        return await self._request("POST", "/v2/product/info", {
            "product_id": product_id,
        })

    async def get_product_info_list(self, product_ids: list[int]) -> dict:
        """Получить информацию о нескольких товарах"""
        return await self._request("POST", "/v3/product/info/list", {
            "product_id": product_ids,
        })

    async def update_product(self, product_id: int, data: dict) -> dict:
        """Обновить товар"""
        return await self._request("POST", "/v1/product/update", {
            "product_id": product_id,
            **data,
        })

    async def get_product_description(self, product_id: int) -> dict:
        """Получить описание товара"""
        return await self._request("POST", "/v4/product/info/description", {
            "product_id": product_id,
        })

    async def import_products(self, items: list[dict]) -> dict:
        """Импорт/создание товаров"""
        return await self._request("POST", "/v3/product/import", {
            "items": items,
        })

    # ============================================
    # Analytics (Аналитика)
    # ============================================

    async def get_analytics_data(self, date_from: str, date_to: str, metrics: list[str], dimension: list[str] = None) -> dict:
        """Получить аналитические данные"""
        return await self._request("POST", "/v1/analytics/data", {
            "date_from": date_from,
            "date_to": date_to,
            "metrics": metrics,
            "dimension": dimension or ["day"],
            "limit": 1000,
            "offset": 0,
        })

    # ============================================
    # Finance (Финансы)
    # ============================================

    async def get_transactions(self, date_from: str, date_to: str, transaction_type: int = 0) -> dict:
        """Получить транзакции"""
        return await self._request("POST", "/v3/finance/transaction/list", {
            "filter": {
                "date": {
                    "from": date_from,
                    "to": date_to,
                },
                "transaction_type": transaction_type,
            },
            "page": 1,
            "page_size": 100,
        })

    # ============================================
    # Reviews & Questions (Отзывы и вопросы)
    # ============================================

    async def get_questions(self, status: str = "new", limit: int = 50) -> dict:
        """Получить вопросы покупателей"""
        return await self._request("POST", "/v1/question/list", {
            "filter": {"status": status},
            "limit": limit,
            "last_id": 0,
        })

    async def answer_question(self, question_id: int, text: str) -> dict:
        """Ответить на вопрос"""
        return await self._request("POST", "/v1/question/accept", {
            "question_id": question_id,
            "answer": text,
        })

    async def get_reviews(self, limit: int = 50) -> dict:
        """Получить отзывы"""
        return await self._request("POST", "/v1/reviews/list", {
            "limit": limit,
        })

    # ============================================
    # Advertising (Реклама)
    # ============================================

    async def get_ad_campaigns(self) -> dict:
        """Получить рекламные кампании"""
        return await self._request("POST", "/v1/advertising/campaigns/list", {})

    async def update_campaign_bid(self, campaign_id: int, bid: float) -> dict:
        """Обновить ставку кампании"""
        return await self._request("POST", "/v1/advertising/campaigns/update", {
            "campaign_id": campaign_id,
            "bid": bid,
        })

    # ============================================
    # Stocks (Остатки)
    # ============================================

    async def get_stocks(self, limit: int = 100, last_id: str = "") -> dict:
        """Получить остатки товаров"""
        return await self._request("POST", "/v1/warehouse/stock/list", {
            "limit": limit,
            "last_id": last_id,
        })

    async def update_stocks(self, stocks: list[dict]) -> dict:
        """Обновить остатки"""
        return await self._request("POST", "/v2/products/stocks", {
            "stocks": stocks,
        })

    # ============================================
    # Categories (Категории)
    # ============================================

    async def get_categories(self, language: str = "DEFAULT") -> dict:
        """Получить дерево категорий"""
        return await self._request("POST", "/v1/description-category/tree", {
            "language": language,
        })

    # ============================================
    # Test connection
    # ============================================

    async def test_connection(self) -> dict:
        """Проверить подключение к OZON API
        
        Returns:
            dict с полями:
            - success: bool
            - message: str
            - details: dict (опционально)
        """
        try:
            # Сбрасываем сессию чтобы использовать актуальные ключи
            await self.reset_session()
            
            # Пробуем получить список товаров
            result = await self.get_product_list(limit=1)
            
            # OZON API возвращает {"items": [...], "total": N, "last_id": "..."}
            if "items" in result or "total" in result:
                total = result.get("total", 0)
                return {
                    "success": True,
                    "message": f"Подключение успешно. Товаров в системе: {total}",
                    "details": {"total_products": total}
                }
            else:
                return {
                    "success": False,
                    "message": "Неожиданный формат ответа от OZON API",
                    "details": {"response": str(result)[:200]}
                }
                
        except OzonAPIError as e:
            error_msg = f"OZON API вернул ошибку {e.status_code}: {e.message}"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "details": {"status_code": e.status_code, "error": e.message}
            }
        except aiohttp.ClientError as e:
            error_msg = f"Ошибка сети: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "details": {"error_type": "network"}
            }
        except Exception as e:
            error_msg = f"Ошибка подключения: {str(e)}"
            logger.error(f"Connection test failed: {e}")
            return {
                "success": False,
                "message": error_msg,
                "details": {"error_type": "unknown"}
            }


# Singleton
ozon_api = OzonAPIClient()
