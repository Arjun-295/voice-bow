import os
import json
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, messages: List[Dict[str, str]]) -> str:
        """Generate a response from the LLM given message history."""
        pass

    @abstractmethod
    async def generate_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_instruction: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate structured tool calls given messages and tool definitions."""
        pass


class MockLLMProvider(LLMProvider):
    """Fallback LLM provider for unit tests and local development without API keys."""

    async def generate(self, messages: List[Dict[str, str]]) -> str:
        return "VoicePilot mock LLM response."

    async def generate_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_instruction: Optional[str] = None
    ) -> Dict[str, Any]:
        last_message = messages[-1].get("content", "")
        # Basic heuristic for demonstration/testing
        if "google" in str(last_message).lower() and "http" not in str(last_message).lower():
            return {
                "thought": "Navigating to Google as requested.",
                "tool": "open_url",
                "params": {"url": "https://www.google.com"}
            }
        return {
            "thought": "Task appears complete or requires inspection.",
            "tool": "task_complete",
            "params": {"summary": "Execution completed in mock mode."}
        }


class GeminiLLMProvider(LLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self.client = None
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize Google GenAI client: {e}")

    async def generate(self, messages: List[Dict[str, str]]) -> str:
        if not self.client:
            return "Gemini API key is not configured."
        # Call client
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        return response.text or ""

    async def generate_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        system_instruction: Optional[str] = None
    ) -> Dict[str, Any]:
        if not self.client:
            mock = MockLLMProvider()
            return await mock.generate_with_tools(messages, tools, system_instruction)

        # Build prompt instructing json output fitting tool schemas
        tool_descriptions = json.dumps(tools, indent=2)
        history_text = json.dumps(messages, indent=2)
        system = system_instruction or "You are VoicePilot, a browser automation agent."
        
        prompt = f"""{system}

Available tools:
{tool_descriptions}

Recent context and observations:
{history_text}

Respond strictly in valid JSON format with your thought and chosen tool call:
{{
  "thought": "<reasoning about what to do next based on the current page state>",
  "tool": "<tool_name>",
  "params": {{ <tool parameters matching schema> }}
}}
"""
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )
        try:
            return json.loads(response.text)
        except Exception:
            return {
                "thought": "Failed to parse tool call JSON.",
                "tool": "task_complete",
                "params": {"summary": response.text}
            }


def get_llm_provider() -> LLMProvider:
    provider_name = os.getenv("LLM_PROVIDER", "gemini").lower()
    if provider_name == "gemini" and os.getenv("GEMINI_API_KEY"):
        return GeminiLLMProvider()
    return MockLLMProvider()
