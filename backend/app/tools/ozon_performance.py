"""
OZON AI Team — OZON Performance API Client (OAuth2)
Рабочие эндпоинты из реального проекта
Документация: https://docs.ozon.ru/api/performance/
"""
import aiohttp
from typing import Any, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.ozon_performance")

OZON_PERFORMANCE_API_BASE = "https://api-performance.ozon.ru"


class OzonPerformanceAPIError(Exception):
    """Ошибка OZON Performance API"""
    def __init__(self, status_code: int, message: str, response_data: dict = None):
        self.status_code = status_code
        self.message = message
        self.response_data = response_data or {}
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
            self._session = None

    async def _ensure_token(self):
        """Получить или обновить OAuth2 токен"""
        if self._access_token and self._token_expires_at:
            if datetime.utcnow() < self._token_expires_at - timedelta(minutes=5):
                return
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
            # Эндпоинт: /api/client/token
            async with session.post(
                f"{self.base_url}/api/client/token",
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

                logger.info("✅ OAuth2 токен Performance API получен успешно")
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
                    logger.warning("Rate limit hit, waiting 3s...")
                    import asyncio
                    await asyncio.sleep(3)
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
                                result.get("message", "Unknown error"),
                                result
                            )
                        return result

                # Получаем текст ответа
                response_text = await response.text()
                
                # Пытаемся парсить JSON из текста
                import json
                try:
                    result = json.loads(response_text) if response_text.strip() else {}
                except json.JSONDecodeError:
                    # Если не JSON, используем текст
                    result = {"raw_response": response_text[:500]}

                if response.status >= 400:
                    error_msg = "Unknown error"
                    if isinstance(result, dict):
                        error_msg = result.get("message", "") or result.get("raw_response", str(result))[:200]
                    else:
                        error_msg = str(result)[:200]
                    
                    raise OzonPerformanceAPIError(
                        response.status,
                        error_msg,
                        result
                    )

                return result

        except aiohttp.ClientError as e:
            logger.error(f"Connection error: {e}")
            raise

    # ============================================
    # Campaigns (Кампании)
    # Эндпоинт: /api/client/campaign/
    # ============================================

    async def get_campaigns(self, status: str = None, limit: int = 100) -> dict:
        """Получить список рекламных кампаний"""
        # Performance API использует POST для получения списка
        payload = {"limit": limit}
        if status:
            payload["status"] = status
        
        return await self._request("POST", "/api/client/campaign/list", payload)

    async def get_campaign_info(self, campaign_id: int) -> dict:
        """Получить информацию о кампании"""
        return await self._request("GET", f"/api/client/campaign/{campaign_id}")

    async def create_campaign(self, campaign_data: dict) -> dict:
        """Создать новую рекламную кампанию"""
        return await self._request("POST", "/api/client/campaign/", campaign_data)

    async def update_campaign(self, campaign_id: int, update_data: dict) -> dict:
        """Обновить кампанию"""
        return await self._request("PUT", f"/api/client/campaign/{campaign_id}", update_data)

    async def delete_campaign(self, campaign_id: int) -> dict:
        """Удалить кампанию"""
        return await self._request("DELETE", f"/api/client/campaign/{campaign_id}")

    async def activate_campaign(self, campaign_id: int) -> dict:
        """Активировать кампанию"""
        return await self._request("POST", f"/api/client/campaign/{campaign_id}/activate")

    async def stop_campaign(self, campaign_id: int) -> dict:
        """Остановить кампанию"""
        return await self._request("POST", f"/api/client/campaign/{campaign_id}/stop")

    # ============================================
    # Statistics (Статистика)
    # Эндпоинт: /api/client/statistics/
    # ============================================

    async def get_campaign_statistics(
        self,
        campaign_id: int,
        date_from: str,
        date_to: str,
        metrics: list[str] = None
    ) -> dict:
        """Получить статистику кампании"""
        if metrics is None:
            metrics = ["views", "clicks", "spend", "orders", "revenue"]
        
        return await self._request("POST", f"/api/client/statistics/{campaign_id}", {
            "date_from": date_from,
            "date_to": date_to,
            "metrics": metrics
        })

    async def get_campaign_stats(self, campaign_id: int, days: int = 7) -> dict:
        """Получить статистику кампании за период"""
        date_to = datetime.utcnow()
        date_from = date_to - timedelta(days=days)
        
        return await self.get_campaign_statistics(
            campaign_id,
            date_from.strftime("%Y-%m-%d"),
            date_to.strftime("%Y-%m-%d")
        )

    # ============================================
    # Test connection
    # ============================================

    async def test_connection(self) -> dict:
        """Проверить подключение к Performance API"""
        try:
            # Сбрасываем токен и сессию
            self._access_token = None
            self._token_expires_at = None
            await self.close()
            
            logger.info(f"Тест Performance API: Client-Id={self.client_id}")
            
            # Пытаемся получить токен
            await self._get_access_token()
            
            logger.info("✅ Токен получен успешно")
            
            # Пытаемся получить список кампаний
            result = await self.get_campaigns(limit=1)
            
            logger.info(f"Ответ API: {list(result.keys()) if isinstance(result, dict) else type(result)}")
            
            return {
                "success": True,
                "message": "✅ Подключение к Performance API успешно!",
                "details": {
                    "token_valid": True,
                    "campaigns_accessible": True,
                    "endpoint": "/api/client/campaign/list"
                }
            }
        except OzonPerformanceAPIError as e:
            error_msg = f"Performance API ошибка {e.status_code}: {e.message}"
            logger.error(error_msg)
            
            if e.status_code == 401:
                return {
                    "success": False,
                    "message": "❌ Неверные Client ID или Client Secret для Performance API",
                    "details": {"status_code": 401, "hint": "Проверьте ключи в разделе Реклама → API"}
                }
            elif e.status_code == 403:
                return {
                    "success": False,
                    "message": "❌ Доступ к Performance API запрещён",
                    "details": {"status_code": 403, "hint": "Нет прав доступа"}
                }
            else:
                return {
                    "success": False,
                    "message": error_msg,
                    "details": {"status_code": e.status_code}
                }
        except Exception as e:
            error_msg = f"Ошибка подключения: {str(e)}"
            logger.error(f"Performance API test failed: {e}")
            return {
                "success": False,
                "message": error_msg,
                "details": {"error_type": "unknown"}
            }


# Singleton
ozon_performance = OzonPerformanceClient()
