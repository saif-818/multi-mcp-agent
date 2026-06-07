from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from multi_mcp_agent.state.models import (
    ExecutionPlan,
    MCPToolDefinition,
    MCPToolResult,
)


class AgentState(TypedDict):
    """
    Primary LangGraph state.

    Every node in the graph reads/writes
    from this state.
    """

    # Conversation
    messages: Annotated[list[AnyMessage], add_messages]

    # Routing
    selected_servers: list[str]

    # Tool Discovery
    available_tools: list[MCPToolDefinition]

    # Planning
    execution_plan: ExecutionPlan | None

    # Execution
    tool_results: list[MCPToolResult]

    # Final Answer
    final_answer: str | None


class InputState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
