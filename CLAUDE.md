# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

**Setup**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test,dev]"
python -m ipykernel install --user --name multi-mcp-agent  # register Jupyter kernel once
```

**Run tests**
```bash
pytest tests/
pytest tests/unit/test_loader.py          # single test file
pytest tests/unit/test_loader.py::test_load_config  # single test
```

**Run the agent (LangGraph dev server)**
```bash
langgraph dev
```

**Quick demo / smoke test**
```bash
python demo.py
```

## Architecture

This is a **multi-MCP orchestration agent** built on LangGraph. The agent routes user requests to the appropriate MCP servers, plans tool calls, executes them in parallel, and synthesizes a final answer.

### Execution pipeline (graph nodes, left to right)

```
select_servers → load_tools → plan_tools → execute_tools → aggregate_results
```

Each stage maps to a class in `src/multi_mcp_agent/orchestrator/`:

| Node | Class | What it does |
|---|---|---|
| `select_servers` | `ServerSelector` | LLM picks which MCP servers can answer the request |
| `load_tools` | `MCPToolLoader` | Queries each selected server via MCP for its tool list |
| `plan_tools` | `ToolPlanner` | LLM selects tools and constructs valid arguments |
| `execute_tools` | `ToolExecutor` | Runs all planned tool calls concurrently via `asyncio.gather` |
| `aggregate_results` | `ResultAggregator` | LLM synthesizes raw tool outputs into a final answer |

### State

`AgentState` in `src/multi_mcp_agent/state/state.py` is the single LangGraph state dict that flows through all nodes. Fields accumulate as the graph progresses: `messages` → `selected_servers` → `available_tools` → `execution_plan` → `tool_results` → `final_answer`.

Domain types (`MCPToolDefinition`, `MCPToolCall`, `MCPToolResult`, `ExecutionPlan`) live in `state/models.py`. Structured LLM output schemas (`ServerSelectionOutput`, `ToolPlanningOutput`) live in `llm/structured_outputs.py`.

### MCP layer

`mcp/client.py` (`MCPClient`) wraps the MCP SDK and exposes an async context manager `session()` for stdio transport. Each tool load or execution opens a fresh session — there is no persistent connection pool. Only stdio transport is implemented; SSE/HTTP transports are not yet supported.

### Configuration

- **App settings**: pydantic-settings `Settings` in `config/settings.py`, loaded from `.env`. Key fields: `GEMINI_API_KEY`, `DEFAULT_MODEL`, `MCP_CONFIG_PATH`, `LANGSMITH_API_KEY`, `LANGSMITH_TRACING`.
- **MCP servers**: JSON file at `configs/mcp_servers.json` (path overridable via `MCP_CONFIG_PATH`). Each entry needs `description`, `command`, `args`, and optionally `env`. The description drives LLM server selection.
- **LLM**: `llm/factory.py` builds a Gemini model (`ChatGoogleGenerativeAI`) using the `GEMINI_API_KEY` from settings. Default model is `gemini-2.5-flash`. The factory and registry are singletons via `@lru_cache`. `GEMINI_API_KEY` must be in `.env` — pydantic-settings reads it into the `Settings` object and the factory passes it explicitly to `ChatGoogleGenerativeAI`, so `os.environ` does not need to be set separately.

### LangGraph entrypoint

`langgraph.json` declares the graph entrypoint at `src/multi_mcp_agent/graph/graph.py:graph`. The graph wires the five orchestrator nodes with conditional routing: if no servers are selected or the planner produces no tool calls, the graph short-circuits to `respond_directly` (a plain LLM call) and skips MCP execution entirely.

## Known gaps

- `TOOL_ERROR_RECOVERY_PROMPT` in `llm/prompts.py` has no corresponding graph node yet.
- MCP transport is stdio-only; SSE/HTTP transport is not implemented.
- `configs/prompts.yaml` exists but is empty; prompts are hardcoded in `llm/prompts.py`.
