from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)


class ToolCall(BaseModel):
    status: str = "READY"
    tool_name: str
    parameters: dict[str, Any]
    error: str | None = None


class ToolResponse(BaseModel):
    status: str
    tool_name: str
    data: dict[str, Any] | None = None
    error_category: str | None = None
    message: str | None = None
    attempts: int = 1
    fallback_used: bool = False

