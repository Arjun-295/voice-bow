from typing import Dict, Any


def open_url(url: str) -> Dict[str, Any]:
    return {"action": "open_url", "params": {"url": url}}


def go_back() -> Dict[str, Any]:
    return {"action": "go_back", "params": {}}


def go_forward() -> Dict[str, Any]:
    return {"action": "go_forward", "params": {}}


def refresh() -> Dict[str, Any]:
    return {"action": "refresh", "params": {}}
