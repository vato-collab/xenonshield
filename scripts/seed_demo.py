import argparse
import asyncio
from sqlalchemy.orm import Session

from backend.app.db.session import SessionLocal
from backend.app.models.event import Event
from backend.app.services.demo_generator import generate_events
from backend.app.services.pipeline import pipeline


async def seed():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant", default="orion-bank")
    parser.add_argument("--count", type=int, default=300)
    parser.add_argument("--fraud", type=float, default=0.25)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    db: Session = SessionLocal()
    events = generate_events(args.tenant, args.count, args.fraud, args.seed)
    alerts = 0
    for payload in events:
        event = Event(**payload)
        db.add(event)
        db.commit()
        db.refresh(event)
        alert = await pipeline.process_event(db, event)
        if alert:
            alerts += 1

    db.close()
    print(f"Seeded {len(events)} events with {alerts} alerts")


if __name__ == "__main__":
    asyncio.run(seed())
