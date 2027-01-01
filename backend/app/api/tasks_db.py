from typing import Dict
from app.models.task import Task
from app.agent.state import AgentState

# In-memory store for MVP sessions
tasks_db: Dict[str, Task] = {}
agent_states_db: Dict[str, AgentState] = {}
