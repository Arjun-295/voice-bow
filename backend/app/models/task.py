from enum import Enum
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_CONFIRMATION = "waiting_confirmation"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ElementInfo(BaseModel):
    id: str  # e.g., "e1", "e2"
    role: str
    name: Optional[str] = ""
    tag: Optional[str] = ""
    placeholder: Optional[str] = None
    value: Optional[str] = None
    is_interactive: bool = True


class PageState(BaseModel):
    url: str
    title: str
    elements: List[ElementInfo] = Field(default_factory=list)
    text_summary: Optional[str] = None


class ActionStep(BaseModel):
    step: int
    action: str
    params: Dict[str, Any] = Field(default_factory=dict)
    status: str = "success"
    result: Optional[Any] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TaskCreate(BaseModel):
    instruction: str
    initial_url: Optional[str] = None


class Task(BaseModel):
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    instruction: str
    status: TaskStatus = TaskStatus.PENDING
    current_step: int = 0
    max_steps: int = 20
    action_history: List[ActionStep] = Field(default_factory=list)
    current_page_state: Optional[PageState] = None
    pending_confirmation: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
