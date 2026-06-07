from langchain_core.messages import BaseMessage

from multi_mcp_agent.llm.factory import get_default_model
from multi_mcp_agent.llm.prompts import SERVER_SELECTION_SYSTEM_PROMPT
from multi_mcp_agent.llm.structured_outputs import ServerSelectionOutput
from multi_mcp_agent.registry.mcp_registry import MCPRegistry


class ServerSelector:
    """
    MCP server selection service.
    """

    def __init__(self, registry: MCPRegistry) -> None:
        self._registry = registry
        self._model = get_default_model().with_structured_output(ServerSelectionOutput)

    def _build_server_context(self) -> str:

        lines = []

        for server in self._registry:
            lines.append(f"{server.name}: {server.description}")

        return "\n".join(lines)

    async def select_servers(
        self, messages: list[BaseMessage]
    ) -> ServerSelectionOutput:

        server_context = self._build_server_context()

        result = await self._model.ainvoke(
            [
                (
                    "system",
                    SERVER_SELECTION_SYSTEM_PROMPT,
                ),
                (
                    "human",
                    f""" Available MCP Servers: {server_context} Conversation: {messages} """,
                ),
            ]
        )

        valid_servers = [
            server
            for server in result.selected_servers
            if self._registry.contains(server)
        ]

        result.selected_servers = valid_servers

        return result
