import logging
from typing import Dict, Any, List
from app.agent.state import AgentState
from app.tools.browser import BROWSER_TOOL_SCHEMAS
from app.llm.provider import LLMProvider

logger = logging.getLogger(__name__)

AGENT_SYSTEM_PROMPT = """You are VoicePilot, a reliable browser automation AI assistant.
Your job is to complete the user's task using only the available browser tools.

Rules:
1. Never invent page elements.
2. Only interact with element IDs (e.g. e1, e2) provided in the current page state.
3. Observe the page after navigation or significant actions.
4. Do not execute arbitrary code or scripts.
5. Do not attempt to bypass authentication or CAPTCHAs.
6. When the user's goal has been achieved, invoke the `task_complete` tool.
7. If an element cannot be found after retrying, invoke `task_complete` explaining why you stopped.
8. Keep your thought brief and directly grounded in the visible page elements.
"""


class AgentPlanner:
    def __init__(self, llm_provider: LLMProvider):
        self.llm = llm_provider

    def build_context(self, state: AgentState) -> List[Dict[str, Any]]:
        """Construct a compact browser context as per requirements."""
        page_dict: Dict[str, Any] = {
            "url": state.current_url or "about:blank",
            "title": state.current_page or "Blank",
            "elements": []
        }
        
        if state.current_page_state:
            page_dict["url"] = state.current_page_state.url
            page_dict["title"] = state.current_page_state.title
            page_dict["elements"] = [
                {
                    "id": el.id,
                    "role": el.role,
                    "name": el.name or "",
                    "placeholder": el.placeholder or ""
                }
                for el in state.current_page_state.elements[:50]  # cap to top 50 relevant elements
            ]

        recent_history = [
            {
                "step": step.step,
                "action": step.action,
                "status": step.status,
                "params": step.params
            }
            for step in state.action_history[-5:]
        ]

        context_message = {
            "role": "user",
            "content": {
                "user_instruction": state.user_instruction,
                "current_step": state.current_step,
                "max_steps": state.max_steps,
                "page": page_dict,
                "recent_history": recent_history
            }
        }
        return [context_message]

    async def plan_next_step(self, state: AgentState) -> Dict[str, Any]:
        """Runs one ReAct reasoning step and returns the decided action."""
        messages = self.build_context(state)
        decision = await self.llm.generate_with_tools(
            messages=messages,
            tools=BROWSER_TOOL_SCHEMAS,
            system_instruction=AGENT_SYSTEM_PROMPT
        )
        return decision
