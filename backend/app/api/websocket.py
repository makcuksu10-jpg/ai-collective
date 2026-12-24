"""
OZON AI Team — WebSocket endpoint
"""
from fastapi import WebSocket, WebSocketDisconnect
from app.core.event_bus import event_bus


async def websocket_endpoint(websocket: WebSocket):
    """WebSocket для real-time обновлений"""
    await websocket.accept()
    event_bus.register_ws(websocket)

    try:
        while True:
            # Keep connection alive, receive any client messages
            data = await websocket.receive_text()
            # Handle client commands if needed
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    finally:
        event_bus.unregister_ws(websocket)
