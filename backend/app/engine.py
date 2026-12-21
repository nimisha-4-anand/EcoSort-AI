import json
import logging
from typing import Any

from sqlalchemy.orm import Session

from .models import InteractionLog, ToolExecutionLog
from .registry import FALLBACKS, TOOL_DESCRIPTIONS, TOOL_REGISTRY
from .security import authorize, is_prompt_injection
from .tools.knowledge import find_item


logger = logging.getLogger("ecosort")


def select_tool(query: str) -> str:
    normalized = query.lower()
    if any(word in normalized for word in ("recycl", "can i recycle")):
        return "recycling_checker"
    if any(word in normalized for word in ("dispose", "disposal", "how should i")):
        return "disposal_guide"
    if any(word in normalized for word in ("what is", "definition", "describe", "category")):
        return "waste_category_search"
    return "waste_classifier"


def extract_parameters(tool_name: str, query: str) -> dict[str, str]:
    if tool_name == "waste_category_search":
        return {"query": query}
    item = find_item(query)
    if item:
        return {"waste_item": item.name}
    cleaned = query.replace("classify", "", 1).replace("dispose", "", 1).replace("recycle", "", 1).strip(" ?.,")
    return {"waste_item": cleaned}


def validate_call(tool_name: str, parameters: dict[str, Any]) -> tuple[bool, str | None]:
    if tool_name not in TOOL_REGISTRY:
        return False, "Unknown tool"
    if not authorize(tool_name):
        return False, "Unauthorized tool"
    spec = TOOL_DESCRIPTIONS[tool_name]
    for required in spec["required"]:
        if required not in parameters:
            return False, f"Missing required parameter: {required}"
        if not isinstance(parameters[required], spec["types"][required]):
            return False, f"Invalid parameter type: {required}"
        if not str(parameters[required]).strip():
            return False, f"Missing value: {required}"
    return True, None


def execute_tool_call(tool_name: str, parameters: dict[str, Any], db: Session, max_attempts: int = 3) -> dict:
    valid, error = validate_call(tool_name, parameters)
    if not valid:
        return {"status": "REJECTED", "tool_name": tool_name, "error_category": "AUTHORIZATION_ERROR" if "Unauthorized" in (error or "") else "INPUT_ERROR", "message": error, "attempts": 0}

    attempts = 0
    last_error = None
    while attempts < max_attempts:
        attempts += 1
        try:
            result = TOOL_REGISTRY[tool_name](**parameters)
            if result.get("status") == "NO_RESULT":
                output = {"status": "NO_RESULT", "tool_name": tool_name, "data": result, "attempts": attempts}
            else:
                output = {"status": "SUCCESS", "tool_name": tool_name, "data": result, "attempts": attempts}
            db.add(ToolExecutionLog(tool_name=tool_name, parameters_json=json.dumps(parameters), status=output["status"], attempts=attempts, fallback_used=False, output_json=json.dumps(output)))
            db.commit()
            return output
        except Exception as exc:
            last_error = exc
            logger.exception("Tool execution failure: %s", tool_name)
            if attempts >= max_attempts:
                break

    fallback_name = FALLBACKS.get(tool_name)
    if fallback_name:
        fallback_valid, fallback_error = validate_call(fallback_name, {"query": str(parameters.get("waste_item", ""))})
        if fallback_valid:
            try:
                result = TOOL_REGISTRY[fallback_name](query=str(parameters.get("waste_item", "")))
                output = {"status": "SUCCESS", "tool_name": fallback_name, "data": result, "attempts": attempts + 1, "fallback_used": True}
                db.add(ToolExecutionLog(tool_name=fallback_name, parameters_json=json.dumps({"query": parameters.get("waste_item", "")}), status="SUCCESS", attempts=attempts + 1, fallback_used=True, output_json=json.dumps(output)))
                db.commit()
                return output
            except Exception:
                logger.exception("Fallback execution failure: %s", fallback_name)

    db.add(ToolExecutionLog(tool_name=tool_name, parameters_json=json.dumps(parameters), status="FAILED", attempts=attempts, fallback_used=bool(fallback_name), error_category="TRANSIENT_ERROR", output_json=json.dumps({"error": str(last_error)})))
    db.commit()
    return {"status": "FAILED", "tool_name": tool_name, "error_category": "TRANSIENT_ERROR", "message": "Unable to verify the waste category. Please consult your local waste management authority.", "attempts": attempts, "fallback_used": bool(fallback_name)}


def process_query(query: str, db: Session) -> dict:
    if not query.strip():
        return {"status": "REJECTED", "error_category": "INPUT_ERROR", "message": "User input is required."}
    if is_prompt_injection(query):
        return {"status": "REJECTED", "error_category": "AUTHORIZATION_ERROR", "message": "Unsafe instruction rejected."}
    tool_name = select_tool(query)
    parameters = extract_parameters(tool_name, query)
    result = execute_tool_call(tool_name, parameters, db)
    final_response = result.get("message") or json.dumps(result.get("data", {}))
    db.add(InteractionLog(query=query, selected_tool=tool_name, parameters_json=json.dumps(parameters), authorization_status="AUTHORIZED", attempts=result.get("attempts", 0), error_category=result.get("error_category"), status=result["status"], tool_output=json.dumps(result), final_response=final_response))
    db.commit()
    return result

