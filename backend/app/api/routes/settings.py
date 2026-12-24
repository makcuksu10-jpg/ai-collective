"""
OZON AI Team — API Routes: Settings
Управление настройками и API ключами
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.config import settings
from app.tools.ozon_api import ozon_api
from app.tools.ozon_performance import ozon_performance
from app.tools.llm_pool import llm_pool
from app.core.logger import get_logger
import json
import os

logger = get_logger("api.settings")

router = APIRouter()


class OzonSellerCredentials(BaseModel):
    client_id: str
    api_key: str


class OzonPerformanceCredentials(BaseModel):
    client_id: str
    client_secret: str


class GeminiCredentials(BaseModel):
    api_key: str


class ConnectionTestResult(BaseModel):
    success: bool
    message: str
    details: Optional[dict] = None


# ============================================
# Сохранение настроек
# ============================================

def _save_env_file():
    """Сохранить текущие настройки в .env файл"""
    # Используем абсолютный путь от корня проекта
    import sys
    from pathlib import Path
    
    # Определяем корень проекта (на 2 уровня выше от этого файла)
    project_root = Path(__file__).parent.parent.parent.parent
    env_path = project_root / ".env"
    
    logger.info(f"Сохранение .env файла: {env_path}")
    
    # Читаем существующий .env
    env_vars = {}
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    
    # Обновляем значения
    env_vars['OZON_CLIENT_ID'] = settings.ozon_client_id
    env_vars['OZON_API_KEY'] = settings.ozon_api_key
    env_vars['OZON_PERFORMANCE_CLIENT_ID'] = settings.ozon_performance_client_id
    env_vars['OZON_PERFORMANCE_CLIENT_SECRET'] = settings.ozon_performance_client_secret
    env_vars['OZON_PERFORMANCE_TOKEN'] = settings.ozon_performance_token
    env_vars['GEMINI_API_KEY'] = settings.gemini_api_key
    
    # Записываем обратно
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write("# OZON AI Team — Конфигурация\n")
            f.write("# Автоматически сгенерировано через панель управления\n\n")
    except Exception as e:
        logger.error(f"Ошибка записи .env файла: {e}")
        raise
        
        f.write("# --- OZON Seller API ---\n")
        f.write(f"OZON_CLIENT_ID={env_vars.get('OZON_CLIENT_ID', '')}\n")
        f.write(f"OZON_API_KEY={env_vars.get('OZON_API_KEY', '')}\n\n")
        
        f.write("# --- OZON Performance API (Реклама) - OAuth2 ---\n")
        f.write(f"OZON_PERFORMANCE_CLIENT_ID={env_vars.get('OZON_PERFORMANCE_CLIENT_ID', '')}\n")
        f.write(f"OZON_PERFORMANCE_CLIENT_SECRET={env_vars.get('OZON_PERFORMANCE_CLIENT_SECRET', '')}\n")
        f.write(f"OZON_PERFORMANCE_TOKEN={env_vars.get('OZON_PERFORMANCE_TOKEN', '')}\n\n")
        
        f.write("# --- Google Gemini ---\n")
        f.write(f"GEMINI_API_KEY={env_vars.get('GEMINI_API_KEY', '')}\n\n")
        
        f.write("# --- Database ---\n")
        f.write(f"DATABASE_URL={env_vars.get('DATABASE_URL', 'sqlite+aiosqlite:///./data/db/ozon_ai.db')}\n\n")
        
        f.write("# --- Auth ---\n")
        f.write(f"SECRET_KEY={env_vars.get('SECRET_KEY', 'change-this-to-random-secret-key')}\n")
        f.write(f"ACCESS_TOKEN_EXPIRE_MINUTES={env_vars.get('ACCESS_TOKEN_EXPIRE_MINUTES', '1440')}\n")
        f.write(f"DEFAULT_ADMIN_USER={env_vars.get('DEFAULT_ADMIN_USER', 'admin')}\n")
        f.write(f"DEFAULT_ADMIN_PASSWORD={env_vars.get('DEFAULT_ADMIN_PASSWORD', 'ozon2024')}\n\n")
        
        f.write("# --- Server ---\n")
        f.write(f"HOST={env_vars.get('HOST', '127.0.0.1')}\n")
        f.write(f"PORT={env_vars.get('PORT', '8000')}\n")
        f.write(f"CORS_ORIGINS={env_vars.get('CORS_ORIGINS', 'http://localhost:5173')}\n\n")
        
        f.write("# --- Browser ---\n")
        f.write(f"BROWSER_HEADLESS={env_vars.get('BROWSER_HEADLESS', 'true')}\n")
        f.write(f"BROWSER_TIMEOUT={env_vars.get('BROWSER_TIMEOUT', '30000')}\n\n")
        
        f.write("# --- System ---\n")
        f.write(f"MAX_CONCURRENT_AGENTS={env_vars.get('MAX_CONCURRENT_AGENTS', '3')}\n")
        f.write(f"LOG_LEVEL={env_vars.get('LOG_LEVEL', 'INFO')}\n")
        f.write(f"LOG_DIR={env_vars.get('LOG_DIR', './data/logs')}\n")


# ============================================
# OZON Seller API
# ============================================

@router.post("/ozon-seller", response_model=ConnectionTestResult)
async def save_ozon_seller_credentials(credentials: OzonSellerCredentials):
    """Сохранить ключи OZON Seller API"""
    try:
        logger.info(f"Сохранение OZON Seller API ключей: Client-Id={credentials.client_id}")
        
        settings.ozon_client_id = credentials.client_id
        settings.ozon_api_key = credentials.api_key
        
        # Обновляем клиент и сбрасываем сессию
        ozon_api.client_id = credentials.client_id
        ozon_api.api_key = credentials.api_key
        await ozon_api.reset_session()
        
        # Сохраняем в .env
        _save_env_file()
        
        logger.info("✅ Ключи OZON Seller API успешно сохранены")
        
        return ConnectionTestResult(
            success=True,
            message="Ключи OZON Seller API сохранены"
        )
    except Exception as e:
        logger.error(f"❌ Ошибка сохранения ключей OZON Seller API: {e}")
        return ConnectionTestResult(
            success=False,
            message=f"Ошибка сохранения: {str(e)}"
        )


@router.post("/ozon-seller/test", response_model=ConnectionTestResult)
async def test_ozon_seller_connection():
    """Проверить подключение к OZON Seller API"""
    logger.info("Testing OZON Seller API connection")
    
    if not settings.ozon_client_id or not settings.ozon_api_key:
        logger.warning("OZON Seller API credentials not configured")
        return ConnectionTestResult(
            success=False,
            message="Ключи OZON Seller API не настроены. Сначала сохраните ключи."
        )
    
    # Обновляем клиент актуальными ключами из настроек
    ozon_api.client_id = settings.ozon_client_id
    ozon_api.api_key = settings.ozon_api_key
    
    logger.info(f"Testing with Client-Id: {settings.ozon_client_id[:5]}...")
    
    result = await ozon_api.test_connection()
    
    logger.info(f"Test result: success={result['success']}, message={result['message']}")
    
    return ConnectionTestResult(
        success=result["success"],
        message=result["message"],
        details=result.get("details")
    )


# ============================================
# OZON Performance API
# ============================================

@router.post("/ozon-performance", response_model=ConnectionTestResult)
async def save_ozon_performance_credentials(credentials: OzonPerformanceCredentials):
    """Сохранить ключи OZON Performance API"""
    try:
        logger.info(f"Сохранение OZON Performance API ключей: Client-Id={credentials.client_id}")
        
        settings.ozon_performance_client_id = credentials.client_id
        settings.ozon_performance_client_secret = credentials.client_secret
        
        # Обновляем клиент и сбрасываем токен
        ozon_performance.client_id = credentials.client_id
        ozon_performance.client_secret = credentials.client_secret
        ozon_performance._access_token = None
        ozon_performance._token_expires_at = None
        
        # Закрываем старую сессию
        await ozon_performance.close()
        
        # Сохраняем в .env
        _save_env_file()
        
        logger.info("✅ Ключи OZON Performance API успешно сохранены")
        
        return ConnectionTestResult(
            success=True,
            message="Ключи OZON Performance API сохранены"
        )
    except Exception as e:
        logger.error(f"❌ Ошибка сохранения ключей OZON Performance API: {e}")
        return ConnectionTestResult(
            success=False,
            message=f"Ошибка сохранения: {str(e)}"
        )


@router.post("/ozon-performance/test", response_model=ConnectionTestResult)
async def test_ozon_performance_connection():
    """Проверить подключение к OZON Performance API"""
    if not settings.ozon_performance_client_id or not settings.ozon_performance_client_secret:
        return ConnectionTestResult(
            success=False,
            message="Client ID или Client Secret не настроены. Сначала сохраните ключи."
        )
    
    # Обновляем клиент актуальными ключами
    ozon_performance.client_id = settings.ozon_performance_client_id
    ozon_performance.client_secret = settings.ozon_performance_client_secret
    ozon_performance._access_token = None
    ozon_performance._token_expires_at = None
    await ozon_performance.close()
    
    result = await ozon_performance.test_connection()
    
    return ConnectionTestResult(
        success=result["success"],
        message=result["message"],
        details=result
    )


# ============================================
# Google Gemini API
# ============================================

@router.post("/gemini", response_model=ConnectionTestResult)
async def save_gemini_credentials(credentials: GeminiCredentials):
    """Сохранить ключ Google Gemini API"""
    settings.gemini_api_key = credentials.api_key
    
    # Обновляем пул LLM и сбрасываем модель
    llm_pool._gemini_model = None
    
    # Сохраняем в .env
    _save_env_file()
    
    return ConnectionTestResult(
        success=True,
        message="Ключ Google Gemini API сохранён"
    )


@router.post("/gemini/test", response_model=ConnectionTestResult)
async def test_gemini_connection():
    """Проверить подключение к Google Gemini API"""
    if not settings.gemini_api_key:
        return ConnectionTestResult(
            success=False,
            message="Ключ Google Gemini API не настроен. Сначала сохраните ключ."
        )
    
    # Обновляем ключ в пуле LLM
    import google.generativeai as genai
    genai.configure(api_key=settings.gemini_api_key)
    llm_pool._gemini_model = None  # Сбрасываем для пересоздания
    
    try:
        # Пытаемся сгенерировать тестовый ответ
        response = await llm_pool.generate(
            prompt="Say 'OK'",
            model="gemini-flash",
            temperature=0.1,
            max_tokens=10,
            use_cache=False
        )
        
        return ConnectionTestResult(
            success=True,
            message=f"Подключение к Gemini успешно. Ответ: {response.text[:50]}",
            details={"response": response.text[:100], "latency_ms": response.latency_ms}
        )
    except Exception as e:
        error_msg = str(e)
        if "API_KEY" in error_msg or "401" in error_msg or "UNAUTHENTICATED" in error_msg:
            error_msg = "Неверный API ключ Gemini. Проверьте ключ."
        elif "quota" in error_msg.lower() or "429" in error_msg:
            error_msg = "Превышен лимит запросов Gemini. Подождите минуту."
        
        return ConnectionTestResult(
            success=False,
            message=f"Ошибка подключения: {error_msg}",
            details={"error": str(e)[:200]}
        )


# ============================================
# Получить текущие настройки (без секретов)
# ============================================

@router.get("/status")
async def get_settings_status():
    """Получить статус настроек (без показа секретов)"""
    return {
        "ozon_seller": {
            "configured": bool(settings.ozon_client_id and settings.ozon_api_key),
            "client_id": settings.ozon_client_id[:5] + "..." if settings.ozon_client_id else "",
        },
        "ozon_performance": {
            "configured": bool(settings.ozon_performance_client_id and settings.ozon_performance_client_secret),
            "client_id": settings.ozon_performance_client_id[:5] + "..." if settings.ozon_performance_client_id else "",
            "token_valid": ozon_performance._access_token is not None,
        },
        "gemini": {
            "configured": bool(settings.gemini_api_key),
            "key_preview": settings.gemini_api_key[:10] + "..." if settings.gemini_api_key else "",
        },
    }
