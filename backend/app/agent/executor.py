import logging
from typing import Dict, Any, Tuple
from app.agent.state import AgentState
from app.models.task import ActionStep, TaskStatus

logger = logging.getLogger(__name__)

# List of sensitive actions requiring human confirmation (Section 18)
SENSITIVE_ACTIONS = {"send_email", "purchase", "delete_data", "make_payment"}


class ActionExecutor:
    @staticmethod
    def is_sensitive(action: str, params: Dict[str, Any]) -> bool:
        if action in SENSITIVE_ACTIONS:
            return True
        # Check for dangerous click keywords if applicable
        return False

    @staticmethod
    def prepare_action(decision: Dict[str, Any], state: AgentState) -> Tuple[Dict[str, Any], bool]:
        """
        Validates the decision and determines if confirmation is needed.
        Returns: (event_payload, is_confirmation_required)
        """
        tool_name = decision.get("tool")
        params = decision.get("params", {})
        thought = decision.get("thought", "")

        state.last_thought = thought
        state.current_step += 1

        if tool_name == "task_complete":
            state.status = TaskStatus.COMPLETED
            state.is_completed = True
            return {
                "type": "task_completed",
                "summary": params.get("summary", "Task finished successfully."),
                "thought": thought
            }, False

        if ActionExecutor.is_sensitive(tool_name, params):
            state.status = TaskStatus.WAITING_CONFIRMATION
            state.pending_confirmation = {"tool": tool_name, "params": params}
            return {
                "type": "confirmation_required",
                "action": tool_name,
                "params": params,
                "thought": thought
            }, True

        action_event = {
            "type": "agent_action",
            "action": tool_name,
            "params": params,
            "thought": thought,
            "step": state.current_step
        }

        # Log pending step
        state.action_history.append(
            ActionStep(
                step=state.current_step,
                action=tool_name,
                params=params,
                status="pending"
            )
        )
        return action_event, False
