import asyncio

from multi_mcp_agent.llm.structured_outputs import ToolPlanningOutput
from multi_mcp_agent.mcp.wrappers import execute_tool
from multi_mcp_agent.registry.mcp_registry import MCPRegistry
from multi_mcp_agent.state.models import MCPToolResult


class ToolExecutor:
    """
    Executes MCP tool calls.
    """

    def __init__(
        self,
        registry: MCPRegistry,
    ) -> None:

        self._registry = registry

    async def _execute_single(
        self,
        server_name: str,
        tool_name: str,
        arguments: dict,
    ) -> MCPToolResult:

        server = self._registry.get_server(server_name)

        try:
            output = await execute_tool(
                server=server,
                tool_name=tool_name,
                arguments=arguments,
            )

            return MCPToolResult(
                server_name=server_name,
                tool_name=tool_name,
                success=True,
                output=output,
            )

        except Exception as e:
            return MCPToolResult(
                server_name=server_name,
                tool_name=tool_name,
                success=False,
                error=str(e),
            )

    async def execute_plan(
        self,
        plan: ToolPlanningOutput,
    ) -> list[MCPToolResult]:

        tasks = [
            self._execute_single(
                call.server_name,
                call.tool_name,
                call.arguments,
            )
            for call in plan.tool_calls
        ]

        return await asyncio.gather(*tasks)
