import asyncio
from typing import Optional

from sqlalchemy.orm import Session

from ..db.session import SessionLocal
from ..models.event import Event
from .pipeline import pipeline
from .stream import alert_stream


class AsyncPipelineWorker:
    def __init__(self) -> None:
        self.queue: asyncio.Queue[Event] = asyncio.Queue()
        self._task: Optional[asyncio.Task] = None

    async def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._run())

    async def enqueue(self, event: Event) -> None:
        await self.queue.put(event)

    async def _run(self) -> None:
        while True:
            event = await self.queue.get()
            db: Session = SessionLocal()
            try:
                alert = await pipeline.process_event(db, event)
                if alert:
                    await alert_stream.broadcast(
                        {
                            "type": "alert",
                            "alert_id": alert.id,
                            "tenant_id": alert.tenant_id,
                            "risk_score": alert.risk_score,
                            "severity": alert.severity,
                            "reasons": alert.reasons,
                        }
                    )
            finally:
                db.close()
            self.queue.task_done()


async_worker = AsyncPipelineWorker()
