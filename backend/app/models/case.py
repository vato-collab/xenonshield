from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Index
from sqlalchemy.sql import func

from ..db.base import Base


class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(String, index=True, nullable=False)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=False)
    status = Column(String, default="open")
    assignee = Column(String, nullable=True)
    notes = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


Index("ix_cases_tenant_status", Case.tenant_id, Case.status)
