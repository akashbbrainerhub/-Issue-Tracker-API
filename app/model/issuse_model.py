from sqlalchemy import Column, String, Enum as SqlEnum, ForeignKey, DateTime
from uuid import uuid4
from enum import Enum
from datetime import datetime
from app.core.database import Base

class IssueStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"

class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class Issue(Base):
    __tablename__ = "issues"
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    title = Column(String, index=True)
    description = Column(String)
    priority = Column(SqlEnum(Priority), default=Priority.medium)
    status = Column(SqlEnum(IssueStatus), default=IssueStatus.open)
    created_by = Column(String, ForeignKey("users.id"))
    assigned_to = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)