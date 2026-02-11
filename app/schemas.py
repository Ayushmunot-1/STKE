# Pydantic schemas for request/response validation

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Optional[str] = "member"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TaskCreate(BaseModel):
    title: str
    normalized_title: Optional[str] = None
    description: Optional[str] = None
    owner_id: Optional[int] = None
    owner_name: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: Optional[str] = "medium"
    status: Optional[str] = "pending"
    sentiment: Optional[str] = "neutral"
    urgency: Optional[str] = "normal"

class TaskResponse(BaseModel):
    id: int
    title: str
    normalized_title: Optional[str] = None
    description: Optional[str] = None
    owner_id: Optional[int] = None
    owner_name: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: str
    status: str
    sentiment: Optional[str] = None
    urgency: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DecisionCreate(BaseModel):
    decision_text: str

class DecisionResponse(BaseModel):
    id: int
    decision_text: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ExtractRequest(BaseModel):
    source: str
    content: str

class SummaryResponse(BaseModel):
    total_tasks: int
    pending_tasks: int
    completed_tasks: int
    overdue_tasks: int
    total_decisions: int

class DependencyResponse(BaseModel):
    id: int
    task_id: int
    task_title: str
    depends_on_task_id: int
    depends_on_task_title: str
