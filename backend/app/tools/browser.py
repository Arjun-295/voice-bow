"""
Tool definitions and schemas for browser interactions.
LLMs receive these schemas to decide the next action.
"""

BROWSER_TOOL_SCHEMAS = [
    {
        "name": "open_url",
        "description": "Navigate the browser to a specific URL",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full destination URL including protocol (https://)"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "click",
        "description": "Click on an interactive element by its ground ID (e.g. e1, e2)",
        "parameters": {
            "type": "object",
            "properties": {
                "element_id": {
                    "type": "string",
                    "description": "The unique temporary ID assigned to the element (e.g. 'e1')"
                }
            },
            "required": ["element_id"]
        }
    },
    {
        "name": "type_text",
        "description": "Type text into an input box or textarea identified by element_id",
        "parameters": {
            "type": "object",
            "properties": {
                "element_id": {
                    "type": "string",
                    "description": "The unique temporary ID assigned to the input element"
                },
                "text": {
                    "type": "string",
                    "description": "The string to type into the field"
                },
                "clear_first": {
                    "type": "boolean",
                    "description": "Whether to clear existing text before typing",
                    "default": False
                }
            },
            "required": ["element_id", "text"]
        }
    },
    {
        "name": "press_key",
        "description": "Press a keyboard key such as 'Enter', 'Tab', 'Escape'",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {
                    "type": "string",
                    "description": "Key name (e.g. 'Enter', 'Escape', 'ArrowDown')"
                }
            },
            "required": ["key"]
        }
    },
    {
        "name": "scroll",
        "description": "Scroll the page up or down",
        "parameters": {
            "type": "object",
            "properties": {
                "direction": {
                    "type": "string",
                    "enum": ["up", "down"],
                    "description": "Direction to scroll"
                },
                "amount": {
                    "type": "integer",
                    "description": "Pixel amount to scroll, default 500",
                    "default": 500
                }
            },
            "required": ["direction"]
        }
    },
    {
        "name": "task_complete",
        "description": "Call this tool when the user instruction has been successfully satisfied",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "Brief explanation of how the task was completed and the outcome"
                }
            },
            "required": ["summary"]
        }
    }
]
