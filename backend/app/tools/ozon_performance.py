"""
OZON AI Team — OZON Performance API Client (OAuth2)
API для управления рекламными кампаниями
Документация: https://docs.ozon.ru/api/performance/
"""
import aiohttp
from typing import Any, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.ozon_performance")

OZON_PERFORMANCE_API_BASE = "https://api-performance.ozon.ru"
OZON_PERFORMANCE_AUTH_URL = "https://api-performance.ozon.ru/api/client/token"


class OzonPerformanceAPIError(Exception):
    """Ошибка OZON Performance API"""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"OZON Performance API Error {status_code}: {message}")


class OzonPerformanceClient:
    """Клиент OZON Performance API с OAuth2 авторизацией"""

    def __init__(self):
        self.client_id = settings.ozon_performance_client_id
        self.client_secret = settings.ozon_performance_client_secret
        self._access_token: Optional[str] = settings.ozon_performance_token or None
        self._token_expires_at: Optional[datetime] = None
        self.base_url = OZON_PERFORMANCE_API_BASE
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

    async def _ensure_token(self):
        """Получить или обновить OAuth2 токен"""
        # Проверяем есть ли токен и не истёк ли он
        if self._access_token and self._token_expires_at:
            if datetime.utcnow() < self._token_expires_at - timedelta(minutes=5):
                return  # Токен действителен

        # Получаем новый токен
        await self._get_access_token()

    async def _get_access_token(self) -> str:
        """Получить OAuth2 токен через Client Credentials"""
        if not self.client_id or not self.client_secret:
            raise OzonPerformanceAPIError(
                401,
                "Не указаны Client ID или Client Secret для Performance API"
            )

        session = await self._get_session()

        try:
            # OAuth2 Client Credentials flow
            async with session.post(
                OZON_PERFORMANCE_AUTH_URL,
                json={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "client_credentials",
                }
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise OzonPerformanceAPIError(
                        response.status,
                        f"Ошибка получения токена: {error_text}"
                    )

                data = await response.json()
                self._access_token = data.get("access_token")
                
                # Токен действителен 24 часа (стандартно)
                expires_in = data.get("expires_in", 86400)
                self._token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)

                # Сохраняем токен в настройки
                settings.ozon_performance_token = self._access_token

                logger.info("OAuth2 токен Performance API получен успешно")
                return self._access_token

        except aiohttp.ClientError as e:
            logger.error(f"Ошибка подключения к Performance API: {e}")
            raise

    async def _get_headers(self) -> dict:
        """Получить заголовки с актуальным токеном"""
        await self._ensure_token()
        return {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json",
        }

    async def _request(self, method: str, path: str, data: dict = None) -> dict:
        """Выполнить запрос к Performance API"""
        headers = await self._get_headers()
        session = await self._get_session()
        url = f"{self.base_url}{path}"

        try:
            async with session.request(method, url, json=data, headers=headers) as response:
                if response.status == 429:
                    logger.warning("Rate limit hit, waiting...")
                    import asyncio
                    await asyncio.sleep(2)
                    return await self._request(method, path, data)

                if response.status == 401:
                    # Токен истёк, получаем новый
                    logger.warning("Токен истёк, обновляю...")
                    self._access_token = None
                    await self._get_access_token()
                    headers = await self._get_headers()
                    # Повторяем запрос с новым токеном
                    async with session.request(method, url, json=data, headers=headers) as retry_response:
                        result = await retry_response.json()
                        if retry_response.status >= 400:
                            raise OzonPerformanceAPIError(
                                retry_response.status,
                                result.get("message", "Unknown error")
                            )
                        return result

                result = await response.json()

                if response.status >= 400:
                    raise OzonPerformanceAPIError(
                        response.status,
                        result.get("message", "Unknown error")
                    )

                return result

        except aiohttp.ClientError as e:
            logger.error(f"Connection error: {e}")
            raise

    # ============================================
    # Campaigns (Кампании)
    # ============================================

    async def get_campaigns(self, status: str = None, limit: int = 100) -> dict:
        """Получить список рекламных кампаний"""
        params = {"limit": limit}
        if status:
            params["status"] = status
        
        return await self._request("GET", "/api/v1/campaigns", params)

    async def get_campaign_info(self, campaign_id: int) -> dict:
        """Получить информацию о кампании"""
        return await self._request("GET", f"/api/v1/campaigns/{campaign_id}")

    async def create_campaign(self, campaign_data: dict) -> dict:
        """Создать новую рекламную кампанию"""
        return await self._request("POST", "/api/v1/campaigns", campaign_data)

    async def update_campaign(self, campaign_id: int, update_data: dict) -> dict:
        """Обновить кампанию"""
        return await self._request("PUT", f"/api/v1/campaigns/{campaign_id}", update_data)

    async def delete_campaign(self, campaign_id: int) -> dict:
        """Удалить кампанию"""
        return await self._request("DELETE", f"/api/v1/campaigns/{campaign_id}")

    async def activate_campaign(self, campaign_id: int) -> dict:
        """Активировать кампанию"""
        return await self._request("POST", f"/api/v1/campaigns/{campaign_id}/activate")

    async def stop_campaign(self, campaign_id: int) -> dict:
        """Остановить кампанию"""
        return await self._request("POST", f"/api/v1/campaigns/{campaign_id}/stop")

    # ============================================
    # Bids (Ставки)
    # ============================================

    async def get_campaign_bids(self, campaign_id: int) -> dict:
        """Получить ставки кампании"""
        return await self._request("GET", f"/api/v1/campaigns/{campaign_id}/bids")

    async def update_bids(self, campaign_id: int, bids: list[dict]) -> dict:
        """Обновить ставки кампании"""
        return await self._request("PUT", f"/api/v1/campaigns/{campaign_id}/bids", {
            "bids": bids
        })

    async def set_bid(self, campaign_id: int, product_id: int, bid: float) -> dict:
        """Установить ставку для товара"""
        return await self._request("PUT", f"/api/v1/campaigns/{campaign_id}/bids", {
            "bids": [{
                "product_id": product_id,
                "bid": bid
            }]
        })

    # ============================================
    # Budget (Бюджет)
    # ============================================

    async def get_campaign_budget(self, campaign_id: int) -> dict:
        """Получить бюджет кампании"""
        return await self._request("GET", f"/api/v1/campaigns/{campaign_id}/budget")

    async def update_budget(self, campaign_id: int, budget: float) -> dict:
        """Обновить бюджет кампании"""
        return await self._request("PUT", f"/api/v1/campaigns/{campaign_id}/budget", {
            "budget": budget
        })

    # ============================================
    # Analytics (Аналитика)
    # ============================================

    async def get_campaign_analytics(
        self,
        campaign_id: int,
        date_from: str,
        date_to: str,
        metrics: list[str] = None
    ) -> dict:
        """Получить аналитику кампании"""
        if metrics is None:
            metrics = ["views", "clicks", "spend", "orders", "revenue"]
        
        return await self._request("POST", f"/api/v1/campaigns/{campaign_id}/analytics", {
            "date_from": date_from,
            "date_to": date_to,
            "metrics": metrics
        })

    async def get_campaign_stats(self, campaign_id: int, days: int = 7) -> dict:
        """Получить статистику кампании за период"""
        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        return await self.get_campaign_analytics(
            campaign_id,
            date_from.strftime("%Y-%m-%d"),
            date_to.strftime("%Y-%m-%d")
        )

    # ============================================
    # Products in Campaign (Товары в кампании)
    # ============================================

    async def get_campaign_products(self, campaign_id: int) -> dict:
        """Получить товары в кампании"""
        return await self._request("GET", f"/api/v1/campaigns/{campaign_id}/products")

    async def add_products_to_campaign(self, campaign_id: int, product_ids: list[int]) -> dict:
        """Добавить товары в кампанию"""
        return await self._request("POST", f"/api/v1/campaigns/{campaign_id}/products", {
            "product_ids": product_ids
        })

    async def remove_products_from_campaign(self, campaign_id: int, product_ids: list[int]) -> dict:
        """Удалить товары из кампании"""
        return await self._request("DELETE", f"/api/v1/campaigns/{campaign_id}/products", {
            "product_ids": product_ids
        })

    # ============================================
    # Campaign Types (Типы кампаний)
    # ============================================

    async def get_campaign_types(self) -> dict:
        """Получить доступные типы кампаний"""
        return await self._request("GET", "/api/v1/campaign-types")

    async def create_search_campaign(self, name: str, product_ids: list[int], budget: float) -> dict:
        """Создать кампанию поиска"""
        return await self.create_campaign({
            "name": name,
            "type": "search",
            "products": product_ids,
            "budget": {
                "amount": budget,
                "period": "daily"
            }
        })

    async def create_product_campaign(self, name: str, product_ids: list[int], budget: float) -> dict:
        """Создать кампанию продвижения товаров"""
        return await self.create_campaign({
            "name": name,
            "type": "product_shelf",
            "products": product_ids,
            "budget": {
                "amount": budget,
                "period": "daily"
            }
        })

    # ============================================
    # Optimization (Оптимизация)
    # ============================================

    async def get_optimization_recommendations(self, campaign_id: int) -> dict:
        """Получить рекомендации по оптимизации"""
        return await self._request("GET", f"/api/v1/campaigns/{campaign_id}/recommendations")

    async def auto_optimize_campaign(self, campaign_id: int, strategy: str = "balanced") -> dict:
        """Автоматическая оптимизация кампании"""
        return await self._request("POST", f"/api/v1/campaigns/{campaign_id}/optimize", {
            "strategy": strategy  # balanced, aggressive, conservative
        })

    # ============================================
    # Test connection
    # ============================================

    async def test_connection(self) -> dict:
        """Проверить подключение к Performance API"""
        try:
            # Пытаемся получить токен
            await self._get_access_token()
            
            # Пытаемся получить список кампаний
            result = await self.get_campaigns(limit=1)
            
            return {
                "success": True,
                "message": "Подключение к OZON Performance API успешно",
                "token_valid": True,
                "campaigns_accessible": True
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Ошибка подключения: {str(e)}",
                "token_valid": False,
                "campaigns_accessible": False
            }


# Singleton
ozon_performance = OzonPerformanceClient()
