import logging
from typing import Dict, Any, Optional
from app.agent.state import AgentState
from app.agent.planner import AgentPlanner
from app.agent.executor import ActionExecutor
from app.models.task import PageState, TaskStatus

logger = logging.getLogger(__name__)


class AgentRuntime:
    """Orchestrates the Observe -> Reason -> Act loop for a given task."""

    def __init__(self, planner: AgentPlanner):
        self.planner = planner
        self.executor = ActionExecutor()

    async def step(self, state: AgentState, incoming_page_state: Optional[PageState] = None) -> Dict[str, Any]:
        """Runs a single ReAct step."""
        if incoming_page_state:
            state.current_page_state = incoming_page_state
            state.current_url = incoming_page_state.url
            state.current_page = incoming_page_state.title

        # Check step limit
        if state.current_step >= state.max_steps:
            state.status = TaskStatus.FAILED
            state.is_completed = True
            return {
                "type": "task_failed",
                "error": f"Exceeded maximum allowed steps ({state.max_steps})."
            }

        # Reason & Plan
        decision = await self.planner.plan_next_step(state)
        logger.info(f"Task {state.task_id} decision: {decision}")

        # Prepare Action
        payload, _ = self.executor.prepare_action(decision, state)
        return payload
