"""
OZON AI Team — Главный файл приложения (FastAPI)
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.core.logger import setup_logging
from app.core.event_bus import event_bus
from app.orchestrator.core import Orchestrator
from app.api.routes import agents, dashboard, reports, auth
from app.api.websocket import websocket_endpoint
from app.database.models import init_db


# Глобальный оркестратор
orchestrator: Orchestrator | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / Shutdown"""
    global orchestrator

    # Setup
    setup_logging()
    await init_db()

    # Create and start orchestrator
    orchestrator = Orchestrator()
    await orchestrator.initialize()
    await orchestrator.start()

    print("=" * 50)
    print("  🤖 OZON AI Team — Запущен!")
    print(f"  📡 API: http://{settings.host}:{settings.port}")
    print(f"  🌐 Frontend: http://localhost:5173")
    print("=" * 50)

    yield

    # Shutdown
    if orchestrator:
        await orchestrator.stop()
    print("👋 OZON AI Team — Остановлен")


# Create app
app = FastAPI(
    title="OZON AI Team",
    description="ИИ-коллектив для управления маркетплейсом OZON",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])

# Import settings router
from app.api.routes import settings as settings_router
app.include_router(settings_router.router, prefix="/api/settings", tags=["Settings"])

# Import products router
from app.api.routes import products as products_router
app.include_router(products_router.router, prefix="/api/products", tags=["Products"])

# Import tasks router (УПРАВЛЕНИЕ ЗАДАЧАМИ АГЕНТОВ)
from app.api.routes import tasks as tasks_router
app.include_router(tasks_router.router, prefix="/api/tasks", tags=["Tasks"])

# WebSocket
app.add_api_websocket_route("/ws", websocket_endpoint)

# Static files
app.mount("/data/exports", StaticFiles(directory="./data/exports"), name="exports")


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "agents_active": orchestrator.active_count if orchestrator else 0,
        "uptime": "running",
    }
