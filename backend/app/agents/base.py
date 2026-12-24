"""
OZON AI Team — Базовый класс агента
"""
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from app.core.event_bus import event_bus, Event, EventType
from app.core.logger import get_logger


class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    STARTING = "starting"


class BaseAgent(ABC):
    """Базовый класс для всех ИИ-агентов"""

    def __init__(
        self,
        agent_id: str,
        name: str,
        description: str,
        llm_model: str = "gemini-3.8-flash",
        max_concurrent: int = 1,
        priority: int = 5,
    ):
        self.id = agent_id
        self.name = name
        self.description = description
        self.llm_model = llm_model
        self.max_concurrent = max_concurrent
        self.priority = priority

        self.status = AgentStatus.IDLE
        self.current_task: Optional[str] = None
        self.last_result: Any = None
        self.progress: float = 0.0
        self.tasks_completed: int = 0
        self.tasks_failed: int = 0
        self.last_active: datetime = datetime.utcnow()

        self._running = False
        self._task_queue: asyncio.Queue = asyncio.Queue()
        self._current_tasks: set = set()
        self._logger = get_logger(f"agent.{agent_id}")

    async def start(self):
        """Запустить агента"""
        self._running = True
        self.status = AgentStatus.RUNNING
        await self._emit_status()
        await self._log("info", f"Агент '{self.name}' запущен")

        # Start processing loop
        asyncio.create_task(self._process_loop())

    async def stop(self):
        """Остановить агента"""
        self._running = False
        self.status = AgentStatus.IDLE
        self.current_task = None
        self.progress = 0.0
        await self._emit_status()
        await self._log("info", f"Агент '{self.name}' остановлен")

    async def pause(self):
        """Приостановить"""
        self.status = AgentStatus.PAUSED
        await self._emit_status()
        await self._log("info", f"Агент '{self.name}' на паузе")

    async def resume(self):
        """Возобновить"""
        self.status = AgentStatus.RUNNING
        await self._emit_status()
        await self._log("info", f"Агент '{self.name}' возобновлён")

    async def add_task(self, task_type: str, description: str, params: dict = None):
        """Добавить задачу в очередь"""
        task = {
            "id": f"task-{datetime.utcnow().timestamp()}",
            "type": task_type,
            "description": description,
            "params": params or {},
            "created_at": datetime.utcnow().isoformat(),
        }
        await self._task_queue.put(task)
        await self._log("info", f"Задача добавлена: {description}")

    async def _process_loop(self):
        """Основной цикл обработки задач"""
        while self._running:
            if self.status == AgentStatus.PAUSED:
                await asyncio.sleep(1)
                continue

            if len(self._current_tasks) >= self.max_concurrent:
                await asyncio.sleep(0.5)
                continue

            try:
                task = await asyncio.wait_for(self._task_queue.get(), timeout=2.0)
                asyncio.create_task(self._execute_task(task))
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                await self._log("error", f"Ошибка в цикле обработки: {e}")
                await asyncio.sleep(1)

    async def _execute_task(self, task: dict):
        """Выполнить задачу"""
        task_id = task["id"]
        self._current_tasks.add(task_id)
        self.current_task = task["description"]
        self.progress = 0.0

        await self._emit_status()
        await event_bus.publish(Event(
            type=EventType.TASK_STARTED,
            source=self.id,
            data={"task_id": task_id, "description": task["description"]}
        ))

        try:
            result = await self.execute(task)
            self.last_result = result
            self.tasks_completed += 1
            self.progress = 100.0

            await event_bus.publish(Event(
                type=EventType.TASK_COMPLETED,
                source=self.id,
                data={"task_id": task_id, "result": str(result)[:500]}
            ))
            await self._log("success", f"✓ Задача выполнена: {task['description']}")

        except Exception as e:
            self.tasks_failed += 1
            self.last_result = {"error": str(e)}
            await event_bus.publish(Event(
                type=EventType.TASK_FAILED,
                source=self.id,
                data={"task_id": task_id, "error": str(e)}
            ))
            await self._log("error", f"✗ Ошибка задачи: {e}")

        finally:
            self._current_tasks.discard(task_id)
            if not self._current_tasks:
                self.current_task = None
                self.progress = 0.0
            self.last_active = datetime.utcnow()
            await self._emit_status()

    @abstractmethod
    async def execute(self, task: dict) -> Any:
        """Выполнить задачу (переопределяется в наследниках)"""
        pass

    async def update_progress(self, progress: float):
        """Обновить прогресс"""
        self.progress = min(100.0, max(0.0, progress))
        await self._emit_status()
        await event_bus.publish(Event(
            type=EventType.TASK_PROGRESS,
            source=self.id,
            data={"progress": self.progress, "task": self.current_task}
        ))

    async def _emit_status(self):
        """Отправить обновление статуса"""
        await event_bus.publish(Event(
            type=EventType.AGENT_STATUS_CHANGED,
            source=self.id,
            data=self.to_dict()
        ))

    async def _log(self, level: str, message: str):
        """Логировать действие"""
        log_func = getattr(self._logger, level if level != "success" else "info", self._logger.info)
        log_func(message)

        await event_bus.publish(Event(
            type=EventType.LOG_ENTRY,
            source=self.id,
            data={
                "level": level,
                "message": message,
                "agent_name": self.name,
            }
        ))

    def to_dict(self) -> dict:
        """Сериализация"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "currentTask": self.current_task,
            "lastResult": self.last_result,
            "progress": self.progress,
            "tasksCompleted": self.tasks_completed,
            "tasksFailed": self.tasks_failed,
            "lastActive": self.last_active.isoformat(),
            "llmModel": self.llm_model,
        }
