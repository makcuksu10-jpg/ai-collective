"""
OZON AI Team — Универсальный клиент OZON Seller API
Основан на РАБОЧЕМ коде из Google Sheets
Все эндпоинты проверены в продакшене
"""
import aiohttp
import asyncio
import json
from typing import Any, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.ozon_client")

OZON_API_BASE = "https://api-seller.ozon.ru"


class OzonClient:
    """Универсальный клиент OZON Seller API"""

    def __init__(self):
        self.client_id = settings.ozon_client_id
        self.api_key = settings.ozon_api_key
        self._session: Optional[aiohttp.ClientSession] = None

    def _get_headers(self) -> dict:
        return {
            "Client-Id": str(self.client_id),
            "Api-Key": str(self.api_key),
            "Content-Type": "application/json",
        }

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=60),
            )
        return self._session

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def reset_session(self):
        await self.close()

    async def _post(self, path: str, payload: dict) -> dict:
        """POST запрос к OZON API"""
        session = await self._get_session()
        url = f"{OZON_API_BASE}{path}"
        headers = self._get_headers()

        logger.info(f"📤 OZON API: POST {path}")

        for attempt in range(3):
            try:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status == 429:
                        logger.warning(f"⚠️ Rate limit, ждём 3 сек... (попытка {attempt+1})")
                        await asyncio.sleep(3)
                        continue

                    text = await response.text()

                    if response.status >= 400:
                        logger.error(f"❌ OZON API error {response.status}: {text[:300]}")
                        raise Exception(f"OZON API {response.status}: {text[:200]}")

                    try:
                        result = json.loads(text)
                    except json.JSONDecodeError:
                        result = {"raw": text}

                    logger.info(f"📥 OZON API: {response.status} OK ({path})")
                    return result

            except aiohttp.ClientError as e:
                logger.error(f"❌ Connection error: {e}")
                if attempt < 2:
                    await asyncio.sleep(2)
                    continue
                raise

        raise Exception(f"OZON API: все попытки исчерпаны для {path}")

    async def _get(self, path: str) -> dict:
        """GET запрос к OZON API"""
        session = await self._get_session()
        url = f"{OZON_API_BASE}{path}"
        headers = self._get_headers()

        logger.info(f"📤 OZON API: GET {path}")

        async with session.get(url, headers=headers) as response:
            text = await response.text()
            if response.status >= 400:
                raise Exception(f"OZON API GET {response.status}: {text[:200]}")
            return json.loads(text) if text.strip() else {}

    # ============================================
    # ТОВАРЫ
    # ============================================

    async def get_product_list(self, limit: int = 1000, last_id: str = "") -> dict:
        """v3/product/list — список товаров"""
        return await self._post("/v3/product/list", {
            "filter": {"visibility": "ALL"},
            "last_id": last_id,
            "limit": limit,
        })

    async def get_all_products(self) -> list:
        """Получить ВСЕ товары с пагинацией"""
        all_products = []
        last_id = ""
        page = 0

        while True:
            page += 1
            result = await self.get_product_list(limit=1000, last_id=last_id)

            items = result.get("result", {}).get("items", [])
            if not items:
                break

            all_products.extend(items)
            logger.info(f"📄 Страница {page}: +{len(items)} (всего: {len(all_products)})")

            if len(items) < 1000:
                break

            last_id = result.get("result", {}).get("last_id", "")
            if not last_id:
                break

            await asyncio.sleep(0.3)

        logger.info(f"✅ Всего товаров: {len(all_products)}")
        return all_products

    async def get_product_info_list(self, product_ids: list) -> dict:
        """v3/product/info/list — детальная информация"""
        return await self._post("/v3/product/info/list", {
            "product_id": [str(pid) for pid in product_ids],
        })

    async def get_product_attributes(self, product_ids: list, limit: int = 100, last_id: str = "") -> dict:
        """v4/product/info/attributes — характеристики и габариты"""
        return await self._post("/v4/product/info/attributes", {
            "filter": {"product_id": product_ids, "visibility": "ALL"},
            "limit": limit,
            "last_id": last_id,
            "sort_dir": "ASC",
        })

    async def get_product_rating(self, skus: list) -> dict:
        """v1/product/rating-by-sku — контент-рейтинг"""
        return await self._post("/v1/product/rating-by-sku", {
            "skus": skus,
        })

    async def update_prices(self, prices: list) -> dict:
        """v1/product/import/prices — массовое обновление цен"""
        return await self._post("/v1/product/import/prices", {
            "prices": prices,
        })

    # ============================================
    # ОСТАТКИ
    # ============================================

    async def get_stocks(self, limit: int = 1000, cursor: str = "") -> dict:
        """v4/product/info/stocks — остатки FBS/FBO"""
        return await self._post("/v4/product/info/stocks", {
            "filter": {},
            "cursor": cursor,
            "limit": limit,
        })

    async def get_all_stocks(self) -> dict:
        """Получить ВСЕ остатки с пагинацией"""
        fbs_map = {}  # {offer_id: qty}
        cursor = ""
        page = 0

        while True:
            page += 1
            result = await self.get_stocks(limit=1000, cursor=cursor)

            items = result.get("items", [])
            if not items:
                break

            for item in items:
                offer_id = item.get("offer_id", "")
                fbs_qty = 0
                for stock in item.get("stocks", []):
                    if stock.get("type") == "fbs":
                        fbs_qty = stock.get("present", 0)
                fbs_map[offer_id] = fbs_qty

            logger.info(f"📦 Остатки: страница {page}, +{len(items)} (всего: {len(fbs_map)})")

            cursor = result.get("cursor", "")
            if not cursor or page >= 20:
                break

            await asyncio.sleep(0.3)

        return fbs_map

    async def get_stock_on_warehouses(self, limit: int = 1000, offset: int = 0) -> dict:
        """v2/analytics/stock_on_warehouses — FBO остатки по складам"""
        return await self._post("/v2/analytics/stock_on_warehouses", {
            "limit": limit,
            "offset": offset,
            "warehouse_type": "FBO",
        })

    async def get_all_fbo_stocks(self) -> dict:
        """Получить ВСЕ FBO остатки по складам"""
        fbo_map = {}  # {offer_id: {warehouse: qty}}
        warehouses = set()
        offset = 0
        page = 0

        while True:
            page += 1
            result = await self.get_stock_on_warehouses(limit=1000, offset=offset)

            rows = result.get("result", {}).get("rows", [])
            if not rows:
                break

            for row in rows:
                offer_id = row.get("item_code", "")
                warehouse = row.get("warehouse_name", "")
                qty = row.get("free_to_sell_amount", 0) or 0

                warehouses.add(warehouse)
                if offer_id not in fbo_map:
                    fbo_map[offer_id] = {}
                fbo_map[offer_id][warehouse] = fbo_map[offer_id].get(warehouse, 0) + qty

            logger.info(f"🏭 FBO: страница {page}, +{len(rows)} строк")

            offset += len(rows)
            if len(rows) < 1000 or page >= 50:
                break

            await asyncio.sleep(0.3)

        return {"fbo_map": fbo_map, "warehouses": sorted(warehouses)}

    # ============================================
    # ЗАКАЗЫ
    # ============================================

    async def get_fbs_postings(self, since: str, to: str, cursor: str = "", limit: int = 100) -> dict:
        """v4/posting/fbs/list — заказы FBS"""
        return await self._post("/v4/posting/fbs/list", {
            "cursor": cursor,
            "filter": {
                "since": since,
                "to": to,
                "statuses": [
                    "acceptance_in_progress", "awaiting_approve", "awaiting_deliver",
                    "awaiting_packaging", "awaiting_registration", "cancelled",
                    "delivered", "delivering", "driver_pickup", "not_accepted",
                    "arbitration", "client_arbitration"
                ],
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
        })

    async def get_fbo_postings(self, since: str, to: str, cursor: str = "", limit: int = 100) -> dict:
        """v3/posting/fbo/list — заказы FBO"""
        return await self._post("/v3/posting/fbo/list", {
            "cursor": cursor,
            "filter": {
                "since": since,
                "to": to,
                "statuses": [
                    "awaiting_deliver", "awaiting_packaging",
                    "cancelled", "delivered", "delivering"
                ],
            },
            "limit": limit,
            "sort_dir": "ASC",
            "translit": False,
            "with": {
                "analytics_data": False,
                "financial_data": True,
                "legal_info": False,
            },
        })

    async def get_all_postings(self, scheme: str, date_from: datetime, date_to: datetime) -> list:
        """Получить ВСЕ постинги (FBS или FBO) с пагинацией"""
        url_func = self.get_fbs_postings if scheme == "fbs" else self.get_fbo_postings
        since = date_from.strftime("%Y-%m-%dT%H:%M:%S%z") or date_from.isoformat()
        to = date_to.strftime("%Y-%m-%dT%H:%M:%S%z") or date_to.isoformat()

        all_postings = []
        cursor = ""
        page = 0

        while True:
            page += 1
            result = await url_func(since=since, to=to, cursor=cursor, limit=100)

            postings = result.get("postings", [])
            if not postings:
                break

            all_postings.extend(postings)
            logger.info(f"📦 {scheme.upper()}: страница {page}, +{len(postings)} (всего: {len(all_postings)})")

            has_next = result.get("has_next", False)
            cursor = result.get("cursor", "")

            if not has_next or not cursor or page >= 100:
                break

            await asyncio.sleep(0.3)

        return all_postings

    # ============================================
    # АНАЛИТИКА
    # ============================================

    async def get_analytics_data(self, date_from: str, date_to: str, metrics: list, dimension: list = None, limit: int = 1000, offset: int = 0) -> dict:
        """v3/analytics/data — отчёты аналитики"""
        return await self._post("/v3/analytics/data", {
            "date_from": date_from,
            "date_to": date_to,
            "metrics": metrics,
            "dimension": dimension or ["day"],
            "limit": limit,
            "offset": offset,
        })

    # ============================================
    # ФИНАНСЫ
    # ============================================

    async def get_finance_accruals(self, date: str, last_id: str = "", limit: int = 1000) -> dict:
        """v1/finance/accrual/by-day — дневные начисления"""
        return await self._post("/v1/finance/accrual/by-day", {
            "date": date,
            "last_id": last_id,
            "limit": limit,
        })

    # ============================================
    # КАТЕГОРИИ
    # ============================================

    async def get_category_tree(self, language: str = "DEFAULT") -> dict:
        """v1/description-category/tree — дерево категорий"""
        return await self._post("/v1/description-category/tree", {
            "language": language,
        })

    # ============================================
    # АКЦИИ
    # ============================================

    async def get_actions(self) -> dict:
        """v1/actions — глобальные акции Ozon"""
        return await self._post("/v1/actions", {})

    async def get_actions_products(self, action_id: int, limit: int = 1000, last_id: str = "") -> dict:
        """v1/actions/products — товары в акциях"""
        return await self._post("/v1/actions/products", {
            "action_id": action_id,
            "limit": limit,
            "last_id": last_id,
        })

    async def get_seller_actions(self) -> dict:
        """v1/seller-actions/list — мои акции"""
        return await self._post("/v1/seller-actions/list", {})

    # ============================================
    # ТЕСТ ПОДКЛЮЧЕНИЯ
    # ============================================

    async def test_connection(self) -> dict:
        """Проверить подключение через /v3/product/list"""
        try:
            await self.reset_session()
            logger.info(f"🔍 Тест подключения: Client-Id={self.client_id}")

            result = await self.get_product_list(limit=1)

            total = result.get("result", {}).get("total", 0)
            items = result.get("result", {}).get("items", [])

            return {
                "success": True,
                "message": f"✅ Подключение успешно! Товаров в системе: {total}",
                "details": {"total_products": total}
            }

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg:
                return {"success": False, "message": "❌ Неверный Api-Key", "details": {}}
            elif "403" in error_msg:
                return {"success": False, "message": f"❌ Доступ запрещён. Client-Id: {self.client_id}", "details": {}}
            else:
                return {"success": False, "message": f"❌ Ошибка: {error_msg[:200]}", "details": {}}


# Singleton
ozon_client = OzonClient()
