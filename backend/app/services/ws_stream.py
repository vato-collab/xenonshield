from __future__ import annotations

from collections import defaultdict
from typing import Any, DefaultDict, Dict, Set

import structlog
from fastapi import WebSocket

logger = structlog.get_logger()


class TenantWebSocketStream:
    """
    In-memory tenant-scoped WebSocket fanout.

    Notes:
    - This is single-process. For multi-replica broadcast, bridge via Redis Pub/Sub.
    - We scope connections by tenant_id so events never leak cross-tenant.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._connections: DefaultDict[str, Set[WebSocket]] = defaultdict(set)

    def register(self, websocket: WebSocket, tenant_id: str) -> None:
        self._connections[tenant_id].add(websocket)
        logger.info("ws_connected", stream=self.name, tenant_id=tenant_id, count=len(self._connections[tenant_id]))

    def unregister(self, websocket: WebSocket, tenant_id: str) -> None:
        conns = self._connections.get(tenant_id)
        if not conns:
            return
        conns.discard(websocket)
        if not conns:
            del self._connections[tenant_id]
        logger.info("ws_disconnected", stream=self.name, tenant_id=tenant_id)

    async def broadcast(self, tenant_id: str, payload: Dict[str, Any]) -> None:
        conns = list(self._connections.get(tenant_id, set()))
        if not conns:
            return
        for connection in conns:
            try:
                await connection.send_json(payload)
            except Exception:  # noqa: BLE001
                self.unregister(connection, tenant_id)

