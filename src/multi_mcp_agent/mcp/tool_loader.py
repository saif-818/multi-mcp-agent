from multi_mcp_agent.mcp.client import MCPClient
from multi_mcp_agent.registry.server_metadata import MCPServerMetadata
from multi_mcp_agent.state.models import MCPToolDefinition


class MCPToolLoader:
    async def load_tools(self, server: MCPServerMetadata) -> list[MCPToolDefinition]:

        client = MCPClient(server)

        async with client.session() as session:
            response = await session.list_tools()

        tools = []

        for tool in response.tools:
            tools.append(
                MCPToolDefinition(
                    server_name=server.name,
                    tool_name=tool.name,
                    description=tool.description or "",
                    tool_schema=tool.inputSchema or {},
                )
            )

        return tools
