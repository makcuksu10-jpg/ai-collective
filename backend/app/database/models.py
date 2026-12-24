"""
OZON AI Team — Database Models (SQLite)
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, JSON
from datetime import datetime

from app.config import settings

# Engine
engine = create_async_engine(settings.database_url, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class AgentLogModel(Base):
    """Логи агентов"""
    __tablename__ = "agent_logs"

    id = Column(String, primary_key=True)
    agent_id = Column(String, index=True)
    agent_type = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String)  # info, warning, error, success
    message = Column(Text)
    details = Column(JSON, nullable=True)
    task_id = Column(String, nullable=True)


class TaskModel(Base):
    """Задачи агентов"""
    __tablename__ = "tasks"

    id = Column(String, primary_key=True)
    agent_id = Column(String, index=True)
    agent_type = Column(String)
    type = Column(String)
    description = Column(Text)
    status = Column(String, default="pending")  # pending, running, completed, failed
    progress = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)


class ProductModel(Base):
    """Кэш товаров"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    ozon_id = Column(String, unique=True, index=True)
    name = Column(String)
    category = Column(String)
    price = Column(Float)
    status = Column(String)
    last_updated = Column(DateTime, default=datetime.utcnow)
    data = Column(JSON)


class PositionModel(Base):
    """Позиции в поиске"""
    __tablename__ = "positions"

    id = Column(String, primary_key=True)
    product_id = Column(String, index=True)
    keyword = Column(String)
    position = Column(Integer)
    checked_at = Column(DateTime, default=datetime.utcnow)


async def init_db():
    """Создать таблицы"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    """Получить сессию БД"""
    async with async_session() as session:
        yield session
