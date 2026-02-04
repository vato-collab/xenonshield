from typing import Any, Dict, List

from fastapi import WebSocket


class TriageStream:
    def __init__(self) -> None:
        self.connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.connections:
            self.connections.remove(websocket)

    async def broadcast(self, payload: Dict[str, Any]) -> None:
        for connection in list(self.connections):
            try:
                await connection.send_json(payload)
            except Exception:  # noqa: BLE001
                self.disconnect(connection)


triage_stream = TriageStream()
