"""
OZON AI Team — OZON Seller API Client
Рабочие эндпоинты из реального проекта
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
    def __init__(self, status_code: int, message: str, response_data: dict = None):
        self.status_code = status_code
        self.message = message
        self.response_data = response_data or {}
        super().__init__(f"OZON API Error {status_code}: {message}")


class OzonSubscriptionError(OzonAPIError):
    """Ошибка подписки OZON (требуется Premium Plus)"""
    def __init__(self, message: str, response_data: dict = None):
        super().__init__(403, message, response_data)
        self.is_subscription = True


class OzonAPIClient:
    """Клиент OZON Seller API с рабочими эндпоинтами"""

    def __init__(self):
        self.client_id = settings.ozon_client_id
        self.api_key = settings.ozon_api_key
        self.base_url = OZON_API_BASE
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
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
        """Выполнить запрос к API с полным логированием"""
        import json as json_module
        
        session = await self._get_session()
        url = f"{self.base_url}{path}"
        
        # Заголовки передаём в каждом запросе
        headers = {
            "Client-Id": str(self.client_id),
            "Api-Key": str(self.api_key),
            "Content-Type": "application/json",
        }
        
        # ЛОГИРОВАНИЕ ЗАПРОСА
        logger.info(f"📤 OZON API REQUEST: {method} {url}")
        if data:
            logger.debug(f"📤 Payload: {json_module.dumps(data, ensure_ascii=False)[:500]}")

        try:
            async with session.request(method, url, json=data, headers=headers) as response:
                # ЛОГИРОВАНИЕ ОТВЕТА
                logger.info(f"📥 OZON API RESPONSE: {response.status} {response.reason}")
                
                # Получаем текст ответа для логирования
                response_text = await response.text()
                logger.debug(f"📥 Response body: {response_text[:500]}")
                if response.status == 429:
                    logger.warning("Rate limit hit, waiting 3s...")
                    import asyncio
                    await asyncio.sleep(3)
                    return await self._request(method, path, data)

                # Получаем ответ
                try:
                    result = json_module.loads(response_text)
                except Exception:
                    result = {}

                if response.status >= 400:
                    error_message = "Unknown error"

                    if isinstance(result, dict):
                        if "message" in result:
                            error_message = result["message"]
                        elif "error" in result:
                            error_message = result["error"]
                        elif "details" in result:
                            error_message = str(result["details"])

                    # Определяем ошибку подписки Premium Plus
                    is_subscription_error = (
                        response.status == 403
                        and any(
                            keyword in error_message.lower()
                            for keyword in [
                                "premium",
                                "подписка",
                                "subscription",
                                "plus",
                                "доступ ограничен",
                                "tariff",
                                "тариф",
                            ]
                        )
                    )

                    if is_subscription_error:
                        logger.warning(f"OZON API subscription error: {error_message} | path={path}")
                        raise OzonSubscriptionError(error_message, result)

                    if response.status == 403:
                        error_message = f"Доступ запрещён. Проверьте Client-Id ({self.client_id}) и Api-Key"
                    elif response.status == 401:
                        error_message = f"Неавторизован. Проверьте Client-Id и Api-Key"

                    logger.error(f"OZON API error {response.status}: {error_message} | path={path}")
                    raise OzonAPIError(response.status, error_message, result)

                return result

        except aiohttp.ClientError as e:
            logger.error(f"Connection error: {e}")
            raise

    # ============================================
    # Категории
    # ============================================

    async def get_category_tree(self, language: str = "DEFAULT") -> dict:
        """Дерево категорий"""
        return await self._request("POST", "/v1/description-category/tree", {
            "language": language,
        })

    # ============================================
    # Товары
    # ============================================

    async def get_product_list(self, limit: int = 100, last_id: str = "") -> dict:
        """Список товаров"""
        response = await self._request("POST", "/v3/product/list", {
            "filter": {},
            "last_id": last_id,
            "limit": limit,
        })
        return response.get("result", response)

    async def get_product_info_list(self, product_ids: list[int] = None, offer_ids: list[str] = None, sku: list[int] = None) -> dict:
        """Карточки товаров (массово)"""
        payload = {}
        if product_ids:
            payload["product_id"] = product_ids
        if offer_ids:
            payload["offer_id"] = offer_ids
        if sku:
            payload["sku"] = sku
        return await self._request("POST", "/v3/product/info/list", payload)

    async def get_product_attributes(self, product_id: int = None, offer_id: str = None, limit: int = 100, last_id: str = "") -> dict:
        """Характеристики и описание товаров"""
        payload = {"limit": limit, "last_id": last_id}
        if product_id:
            payload["filter"] = {"product_id": [product_id], "visibility": "ALL"}
        elif offer_id:
            payload["filter"] = {"offer_id": [offer_id], "visibility": "ALL"}
        else:
            payload["filter"] = {"visibility": "ALL"}
        return await self._request("POST", "/v4/product/info/attributes", payload)

    async def get_content_rating(self, product_ids: list[int] = None, offer_ids: list[str] = None) -> dict:
        """Контент-рейтинг карточек товаров"""
        payload = {}
        if product_ids:
            payload["product_ids"] = product_ids
        if offer_ids:
            payload["offer_ids"] = offer_ids
        return await self._request("POST", "/v1/product/rating-by-sku", payload)

    async def update_prices(self, prices: list[dict]) -> dict:
        """Массовое обновление цен"""
        return await self._request("POST", "/v1/product/import/prices", {
            "prices": prices
        })

    async def get_product_info(self, product_id: int) -> dict:
        """Получение информации о товаре по ID (обёртка над get_product_info_list)"""
        response = await self.get_product_info_list(product_ids=[product_id])
        items = response.get("items", [])
        if not items:
            return {}
        return items[0]

    async def get_product_description(self, product_id: int) -> dict:
        """Получение описания товара — POST /v2/product/info/description"""
        return await self._request("POST", "/v2/product/info/description", {
            "product_id": [product_id],
        })

    async def update_product(self, product_id: int, data: dict) -> dict:
        """Обновление карточки товара — POST /v2/product/info/update

        data может содержать: name, description, и другие поля карточки.
        """
        payload = {"product_id": product_id}
        payload.update(data)
        return await self._request("POST", "/v2/product/info/update", payload)

    # ============================================
    # Остатки
    # ============================================

    async def get_stocks(self, limit: int = 1000, cursor: str = "") -> dict:
        """Остатки товаров (FBS/FBO)"""
        return await self._request("POST", "/v4/product/info/stocks", {
            "filter": {},
            "cursor": cursor,
            "limit": limit,
        })

    async def get_stock_on_warehouses(self, limit: int = 1000, offset: int = 0, warehouse_type: str = "FBO") -> dict:
        """Аналитика остатков по складам"""
        return await self._request("POST", "/v2/analytics/stock_on_warehouses", {
            "limit": limit,
            "offset": offset,
            "warehouse_type": warehouse_type,
        })

    # ============================================
    # Аналитика
    # ============================================

    async def get_analytics_data(
        self,
        date_from: str,
        date_to: str,
        metrics: list[str],
        dimension: list[str] = None,
        limit: int = 1000,
        offset: int = 0,
    ) -> dict:
        """Отчеты аналитики"""
        return await self._request("POST", "/v1/analytics/data", {
            "date_from": date_from,
            "date_to": date_to,
            "metrics": metrics,
            "dimension": dimension or ["day"],
            "limit": limit,
            "offset": offset,
        })

    # ============================================
    # Финансы
    # ============================================

    async def get_finance_accruals(self, date_from: str, date_to: str) -> dict:
        """Дневные начисления"""
        return await self._request("POST", "/v1/finance/accrual/by-day", {
            "date_from": date_from,
            "date_to": date_to,
        })

    # ============================================
    # Заказы
    # ============================================

    async def get_fbo_postings(
        self,
        since: str,
        to: str,
        statuses: list[str] = None,
        cursor: str = "",
        limit: int = 100,
    ) -> dict:
        """Заказы FBO"""
        payload = {
            "cursor": cursor,
            "filter": {
                "since": since,
                "to": to,
            },
            "limit": limit,
            "sort_dir": "ASC",
            "translit": False,
            "with": {
                "analytics_data": False,
                "financial_data": True,
                "legal_info": False,
            },
        }
        if statuses:
            payload["filter"]["statuses"] = statuses
        return await self._request("POST", "/v3/posting/fbo/list", payload)

    async def get_fbs_postings(
        self,
        since: str,
        to: str,
        statuses: list[str] = None,
        cursor: str = "",
        limit: int = 100,
    ) -> dict:
        """Заказы FBS"""
        payload = {
            "cursor": cursor,
            "filter": {
                "since": since,
                "to": to,
            },
            "limit": limit,
            "sort_dir": "asc",
            "with": {
                "analytics_data": False,
                "financial_data": True,
                "barcodes": False,
                "translit": False,
                "legal_info": False,
            },
        }
        if statuses:
            payload["filter"]["statuses"] = statuses
        return await self._request("POST", "/v4/posting/fbs/list", payload)

    # ============================================
    # Акции
    # ============================================

    async def get_seller_actions(self) -> dict:
        """Список 'Моих акций' (seller-actions)"""
        return await self._request("POST", "/v1/seller-actions/list", {})

    async def get_seller_actions_products(self, action_id: int) -> dict:
        """Товары в 'Моих акциях'"""
        return await self._request("POST", "/v1/seller-actions/products/list", {
            "action_id": action_id,
        })

    async def get_global_actions(self) -> dict:
        """Глобальные акции Ozon"""
        return await self._request("POST", "/v1/actions", {})

    async def get_actions_products(self, action_id: int) -> dict:
        """Товары в глобальных акциях"""
        return await self._request("POST", "/v1/actions/products", {
            "action_id": action_id,
        })

    # ============================================
    # Вопросы покупателей
    # ============================================

    async def get_questions(self, status: str = "new", limit: int = 50) -> dict:
        """Список вопросов покупателей — POST /v2/questions/list"""
        return await self._request("POST", "/v2/questions/list", {
            "filter": {
                "status": status,
            },
            "last_id": "",
            "limit": limit,
        })

    async def answer_question(self, question_id: int, answer_text: str) -> dict:
        """Ответ на вопрос покупателя — POST /v2/questions/answer"""
        return await self._request("POST", "/v2/questions/answer", {
            "question_id": question_id,
            "text": answer_text,
        })

    # ============================================
    # Отзывы
    # ============================================

    async def get_reviews(self, limit: int = 50, last_id: str = "") -> dict:
        """Список отзывов — POST /v1/reviews/list"""
        return await self._request("POST", "/v1/reviews/list", {
            "filter": {},
            "last_id": last_id,
            "limit": limit,
        })

    # ============================================
    # Test connection
    # ============================================

    async def test_connection(self) -> dict:
        """Проверить подключение к OZON API
        
        Использует /v3/product/list — самый простой и надёжный эндпоинт
        """
        try:
            # Сбрасываем сессию чтобы использовать актуальные ключи
            await self.reset_session()
            
            logger.info(f"Тест подключения: Client-Id={self.client_id}, Api-Key={'*' * 10}")
            
            # Пробуем получить список товаров (1 шт)
            result = await self._request("POST", "/v3/product/list", {
                "filter": {},
                "last_id": "",
                "limit": 1,
            })
            
            logger.info(f"Ответ API: {list(result.keys())}")
            
            # OZON API v3/product/list возвращает {"items": [...], "total": N, "last_id": "..."}
            if "items" in result:
                total = result.get("total", len(result.get("items", [])))
                return {
                    "success": True,
                    "message": f"✅ Подключение успешно! Товаров в системе: {total}",
                    "details": {"total_products": total, "endpoint": "/v3/product/list"}
                }
            elif "result" in result:
                # Некоторые эндпоинты возвращают {"result": {...}}
                return {
                    "success": True,
                    "message": "✅ Подключение успешно!",
                    "details": {"endpoint": "/v3/product/list"}
                }
            else:
                return {
                    "success": False,
                    "message": f"Неожиданный формат ответа: {str(result)[:200]}",
                    "details": {"response_keys": list(result.keys())}
                }
                
        except OzonAPIError as e:
            error_msg = f"OZON API ошибка {e.status_code}: {e.message}"
            logger.error(error_msg)
            
            if e.status_code == 401:
                return {
                    "success": False,
                    "message": "❌ Неверный Api-Key. Проверьте ключ в кабинете продавца OZON.",
                    "details": {"status_code": 401, "hint": "Api-Key недействителен"}
                }
            elif e.status_code == 403:
                return {
                    "success": False,
                    "message": f"❌ Доступ запрещён. Проверьте Client-Id ({self.client_id}) и Api-Key.",
                    "details": {"status_code": 403, "hint": "Неверная пара Client-Id + Api-Key"}
                }
            elif e.status_code == 404:
                return {
                    "success": False,
                    "message": f"❌ Эндпоинт не найден. Проверьте Client-Id.",
                    "details": {"status_code": 404, "hint": "Client-Id не найден или неверный"}
                }
            else:
                return {
                    "success": False,
                    "message": error_msg,
                    "details": {"status_code": e.status_code, "response": str(e.response_data)[:200]}
                }
                
        except aiohttp.ClientError as e:
            error_msg = f"Ошибка сети: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "details": {"error_type": "network", "hint": "Нет доступа к api-seller.ozon.ru"}
            }
        except Exception as e:
            error_msg = f"Неизвестная ошибка: {str(e)}"
            logger.error(f"Connection test failed: {e}")
            return {
                "success": False,
                "message": error_msg,
                "details": {"error_type": "unknown"}
            }


# Singleton
ozon_api = OzonAPIClient()
