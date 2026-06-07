from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from multi_mcp_agent.registry.server_metadata import MCPServerMetadata


class MCPClient:
    """
    Thin MCP SDK wrapper.
    """

    def __init__(self, server: MCPServerMetadata) -> None:

        self._server = server

    def _build_stdio_params(
        self,
    ) -> StdioServerParameters:

        return StdioServerParameters(
            command=self._server.command,
            args=self._server.args,
            env=self._server.env,
        )

    @asynccontextmanager
    async def session(self):

        params = self._build_stdio_params()

        async with stdio_client(params) as (
            read_stream,
            write_stream,
        ):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                yield session
