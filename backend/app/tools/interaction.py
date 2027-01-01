from typing import Dict, Any


def click(element_id: str) -> Dict[str, Any]:
    return {"action": "click", "params": {"element_id": element_id}}


def type_text(element_id: str, text: str, clear_first: bool = False) -> Dict[str, Any]:
    return {
        "action": "type_text",
        "params": {
            "element_id": element_id,
            "text": text,
            "clear_first": clear_first,
        },
    }


def scroll(direction: str = "down", amount: int = 500) -> Dict[str, Any]:
    return {"action": "scroll", "params": {"direction": direction, "amount": amount}}


def press_key(key: str) -> Dict[str, Any]:
    return {"action": "press_key", "params": {"key": key}}
