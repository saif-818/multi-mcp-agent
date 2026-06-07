from typing import Any

from pydantic import BaseModel, Field


class ServerSelectionOutput(BaseModel):
    """
    MCP servers selected by the routing LLM.
    """

    selected_servers: list[str] = Field(
        default_factory=list,
        description=("List of MCP servers required to answer the request."),
    )

    reasoning: str = Field(description=("Why these servers were selected."))


class PlannedToolCall(BaseModel):
    """
    Single tool invocation selected by planner.
    """

    server_name: str

    tool_name: str

    arguments: dict[str, Any] = Field(default_factory=dict)

    reasoning: str


class ToolPlanningOutput(BaseModel):
    """
    Collection of planned tool calls.
    """

    tool_calls: list[PlannedToolCall] = Field(default_factory=list)
