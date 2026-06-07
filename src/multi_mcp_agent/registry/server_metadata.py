from pydantic import BaseModel, Field


class MCPServerMetadata(BaseModel):
    """
    Runtime metadata describing an MCP server.
    """

    name: str

    description: str

    transport: str = Field(default="stdio")

    command: str

    args: list[str] = Field(default_factory=list)

    env: dict[str, str] = Field(default_factory=dict)

    enabled: bool = True

    @property
    def display_name(self) -> str:
        return self.name.replace("_", " ").title()
