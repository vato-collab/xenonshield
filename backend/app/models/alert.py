from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Index
from sqlalchemy.sql import func

from ..db.base import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(String, index=True, nullable=False)
    event_id = Column(String, index=True, nullable=False)
    risk_score = Column(Float, nullable=False)
    severity = Column(String, nullable=False)
    reasons = Column(JSON, nullable=False)
    model_scores = Column(JSON, nullable=True)
    status = Column(String, default="open")
    assignee = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


Index("ix_alerts_tenant_created", Alert.tenant_id, Alert.created_at)
