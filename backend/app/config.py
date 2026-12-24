"""
OZON AI Team — Конфигурация приложения
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Загрузка .env
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_FILE)


class Settings(BaseSettings):
    # OZON Seller API
    ozon_client_id: str = ""
    ozon_api_key: str = ""
    
    # OZON Performance API (Реклама) - OAuth2
    ozon_performance_client_id: str = ""
    ozon_performance_client_secret: str = ""
    ozon_performance_token: str = ""  # Автоматически получаемый токен

    # Gemini
    gemini_api_key: str = ""

    # Image Generation
    image_gen_api_key: str = ""
    image_gen_provider: str = "gemini"

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/db/ozon_ai.db"

    # Auth
    secret_key: str = "change-this-to-random-secret-key-min-32-chars"
    access_token_expire_minutes: int = 1440
    default_admin_user: str = "admin"
    default_admin_password: str = "ozon2024"

    # Server
    host: str = "127.0.0.1"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # Browser
    browser_headless: bool = True
    browser_timeout: int = 30000
    ozon_cookies: str = ""

    # System
    max_concurrent_agents: int = 3
    log_level: str = "INFO"
    log_dir: str = "./data/logs"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    class Config:
        env_file = ENV_FILE
        env_file_encoding = "utf-8"


# Глобальный объект настроек
settings = Settings()

# Создание необходимых директорий
Path("./data/db").mkdir(parents=True, exist_ok=True)
Path("./data/logs").mkdir(parents=True, exist_ok=True)
Path("./data/cache").mkdir(parents=True, exist_ok=True)
Path("./data/exports").mkdir(parents=True, exist_ok=True)
