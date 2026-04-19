import json
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast_json(self, data: dict) -> None:
        payload = json.dumps(data)
        dead = []
        for conn in self.active_connections:
            try:
                await conn.send_text(payload)
            except Exception:
                dead.append(conn)
        for conn in dead:
            self.disconnect(conn)


manager = ConnectionManager()


async def broadcast_attendance_async(
    session_id: int,
    user_id: int,
    email: str,
    recognized_at: str,
    attendance_id: int,
) -> None:
    await manager.broadcast_json({
        "type": "attendance",
        "payload": {
            "session_id": session_id,
            "user_id": user_id,
            "email": email,
            "recognized_at": recognized_at,
            "attendance_id": attendance_id,
        },
    })
