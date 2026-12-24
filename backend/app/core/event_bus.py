"""
OZON AI Team — Шина событий (Event Bus)
"""
import asyncio
from datetime import datetime
from typing import Callable, Any
from dataclasses import dataclass, field
from enum import Enum


class EventType(str, Enum):
    AGENT_STARTED = "agent_started"
    AGENT_STOPPED = "agent_stopped"
    AGENT_STATUS_CHANGED = "agent_status_changed"
    TASK_STARTED = "task_started"
    TASK_COMPLETED = "task_completed"
    TASK_FAILED = "task_failed"
    TASK_PROGRESS = "task_progress"
    LOG_ENTRY = "log_entry"
    STATS_UPDATED = "stats_updated"
    SYSTEM_ALERT = "system_alert"


@dataclass
class Event:
    type: EventType
    source: str  # agent_id
    data: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    id: str = field(default_factory=lambda: f"evt-{datetime.utcnow().timestamp()}")


class EventBus:
    """Централизованная шина событий для коммуникации между агентами и UI"""

    def __init__(self):
        self._subscribers: dict[EventType | None, list[Callable]] = {}
        self._history: list[Event] = []
        self._max_history = 1000
        self._websocket_connections: list = []

    def subscribe(self, event_type: EventType | None, callback: Callable):
        """Подписаться на события"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def unsubscribe(self, event_type: EventType | None, callback: Callable):
        """Отписаться"""
        if event_type in self._subscribers:
            self._subscribers[event_type] = [
                cb for cb in self._subscribers[event_type] if cb != callback
            ]

    async def publish(self, event: Event):
        """Опубликовать событие"""
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

        # Notify subscribers for specific type
        if event.type in self._subscribers:
            for callback in self._subscribers[event.type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(event)
                    else:
                        callback(event)
                except Exception as e:
                    print(f"Error in event subscriber: {e}")

        # Notify subscribers for all events (None = subscribe to all)
        if None in self._subscribers:
            for callback in self._subscribers[None]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(event)
                    else:
                        callback(event)
                except Exception as e:
                    print(f"Error in event subscriber: {e}")

        # Broadcast to WebSocket connections
        await self._broadcast_ws(event)

    async def _broadcast_ws(self, event: Event):
        """Отправить событие через WebSocket"""
        message = {
            "type": event.type.value,
            "payload": {
                "id": event.id,
                "source": event.source,
                "data": event.data,
                "timestamp": event.timestamp,
            }
        }
        disconnected = []
        # Итерируем по копии списка, чтобы избежать пропуска элементов при удалении
        for ws in list(self._websocket_connections):
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)

        # Clean up disconnected
        for ws in disconnected:
            if ws in self._websocket_connections:
                self._websocket_connections.remove(ws)

    def register_ws(self, ws):
        """Зарегистрировать WebSocket подключение"""
        self._websocket_connections.append(ws)

    def unregister_ws(self, ws):
        """Удалить WebSocket подключение"""
        if ws in self._websocket_connections:
            self._websocket_connections.remove(ws)

    def get_history(self, limit: int = 50, event_type: EventType | None = None) -> list[Event]:
        """Получить историю событий"""
        events = self._history
        if event_type:
            events = [e for e in events if e.type == event_type]
        return events[-limit:]


# Singleton
event_bus = EventBus()
