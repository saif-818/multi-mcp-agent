from multi_mcp_agent.config.loader import load_default_mcp_config


def test_load_config():
    config = load_default_mcp_config()
    assert len(config.mcpServers) > 0


test_load_config()
