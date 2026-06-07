from pathlib import Path

import orjson
from pydantic import BaseModel, Field

from multi_mcp_agent.config.settings import get_settings


class MCPServerConfig(BaseModel):
    """
    Single MCP server definition.
    """

    description: str

    transport: str = "stdio"

    command: str

    args: list[str] = Field(default_factory=list)

    env: dict[str, str] = Field(default_factory=dict)


class MCPServersConfig(BaseModel):
    """
    Root configuration file.
    """

    mcpServers: dict[str, MCPServerConfig]


def load_mcp_config(
    config_path: str | Path,
) -> MCPServersConfig:
    """
    Load and validate MCP configuration file.
    """

    path = Path(config_path).resolve()

    if not path.exists():
        raise FileNotFoundError(f"MCP config not found: {path}")

    with path.open("rb") as f:
        raw = orjson.loads(f.read())

    return MCPServersConfig.model_validate(raw)


def load_default_mcp_config() -> MCPServersConfig:
    """
    Load MCP config from settings.
    """

    settings = get_settings()

    return load_mcp_config(settings.mcp_config_path)
