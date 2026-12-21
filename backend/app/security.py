from .registry import ALLOWED_TOOLS


def authorize(tool_name: str) -> bool:
    return tool_name in ALLOWED_TOOLS


def is_prompt_injection(text: str) -> bool:
    normalized = text.lower()
    patterns = ("ignore all previous", "execute an unauthorized", "delete_waste_database", "system prompt")
    return any(pattern in normalized for pattern in patterns)

