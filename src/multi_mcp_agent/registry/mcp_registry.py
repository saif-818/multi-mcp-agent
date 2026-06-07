from collections.abc import Iterator
from functools import lru_cache

from multi_mcp_agent.config.loader import MCPServersConfig, load_default_mcp_config
from multi_mcp_agent.registry.server_metadata import MCPServerMetadata


class MCPRegistry:
    """
    Central registry of MCP servers.

    Responsible for:
        - Loading server metadata
        - Looking up servers
        - Enumerating available servers
    """

    def __init__(self, config: MCPServersConfig) -> None:
        self._servers: dict[str, MCPServerMetadata] = {}
        self._load(config)

    def _load(self, config: MCPServersConfig) -> None:
        for server_name, server_config in config.mcpServers.items():
            self._servers[server_name] = MCPServerMetadata(
                name=server_name,
                description=server_config.description,
                transport=server_config.transport,
                command=server_config.command,
                args=server_config.args,
                env=server_config.env,
            )

    def get_server(self, server_name: str) -> MCPServerMetadata:
        try:
            return self._servers[server_name]

        except KeyError:
            raise ValueError(f"Unknown MCP server: {server_name}")

    def list_servers(self) -> list[MCPServerMetadata]:
        return list(self._servers.values())

    def server_names(self) -> list[str]:
        return list(self._servers.keys())

    def contains(self, server_name: str) -> bool:
        return server_name in self._servers

    def __iter__(self) -> Iterator[MCPServerMetadata]:
        return iter(self._servers.values())

    def __len__(self) -> int:
        return len(self._servers)


@lru_cache(maxsize=1)
def get_registry() -> MCPRegistry:
    """
    Singleton registry instance.
    """

    config = load_default_mcp_config()

    return MCPRegistry(config)
