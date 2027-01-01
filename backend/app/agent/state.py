from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.models.task import PageState, ActionStep, TaskStatus


class AgentState(BaseModel):
    task_id: str
    user_instruction: str
    current_url: Optional[str] = None
    current_page: Optional[str] = None
    current_page_state: Optional[PageState] = None
    action_history: List[ActionStep] = Field(default_factory=list)
    current_step: int = 0
    max_steps: int = 20
    status: TaskStatus = TaskStatus.PENDING
    pending_confirmation: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    last_thought: Optional[str] = None
    is_completed: bool = False
