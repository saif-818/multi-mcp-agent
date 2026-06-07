from typing import Any

from multi_mcp_agent.mcp.client import MCPClient
from multi_mcp_agent.registry.server_metadata import MCPServerMetadata


async def execute_tool(
    server: MCPServerMetadata,
    tool_name: str,
    arguments: dict[str, Any],
) -> Any:

    client = MCPClient(server)

    async with client.session() as session:
        result = await session.call_tool(
            tool_name,
            arguments,
        )

    return result
