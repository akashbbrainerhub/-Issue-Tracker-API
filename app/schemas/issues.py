from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class IssueCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "open"
    priority: Optional[str] = "medium"
    assignee_id: Optional[str] = None

class IssueUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[str] = None

class IssueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    created_by: str
    assigned_to: Optional[str] = None
    created_at: datetime

class IssueListResponse(BaseModel):
    issues: list[IssueResponse]
    total: int
    page: int
    size: int
    pages: int

class IssueStatusUpdate(BaseModel):
    status: str  # Only status can be updated by regular users