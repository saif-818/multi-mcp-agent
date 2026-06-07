from multi_mcp_agent.registry.mcp_registry import get_registry
from src.multi_mcp_agent.config.loader import load_default_mcp_config

config = load_default_mcp_config()

print(config.mcpServers.keys())


registry = get_registry()

print(registry.server_names())
