from langchain_core.messages import BaseMessage

from multi_mcp_agent.llm.factory import get_default_model
from multi_mcp_agent.llm.prompts import TOOL_PLANNER_SYSTEM_PROMPT
from multi_mcp_agent.llm.structured_outputs import ToolPlanningOutput
from multi_mcp_agent.state.models import MCPToolDefinition


class ToolPlanner:
    def __init__(self) -> None:

        self._model = get_default_model().with_structured_output(ToolPlanningOutput)

    def _build_tool_context(self, tools: list[MCPToolDefinition]) -> str:

        lines = []

        for tool in tools:
            lines.append(
                f""" Server: {tool.server_name} Tool: {tool.tool_name} Description: {tool.description} """
            )

        return "\n".join(lines)

    async def create_plan(
        self,
        messages: list[BaseMessage],
        available_tools: list[MCPToolDefinition],
    ) -> ToolPlanningOutput:

        tool_context = self._build_tool_context(available_tools)

        result = await self._model.ainvoke(
            [
                ("system", TOOL_PLANNER_SYSTEM_PROMPT),
                (
                    "human",
                    f""" Available Tools: {tool_context} Conversation: {messages} """,
                ),
            ]
        )

        available_tool_names = {
            (tool.server_name, tool.tool_name) for tool in available_tools
        }

        result.tool_calls = [
            call
            for call in result.tool_calls
            if (call.server_name, call.tool_name) in available_tool_names
        ]

        return result
