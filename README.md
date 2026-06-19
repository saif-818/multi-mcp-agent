# Multi-MCP Agent

A conversational AI agent that orchestrates multiple [Model Context Protocol (MCP)](https://modelcontextprotocol.io) servers using [LangGraph](https://github.com/langchain-ai/langgraph). Given a user request, the agent automatically selects the right MCP servers, discovers their tools, plans and executes tool calls in parallel, and synthesises a final answer.

```
User query
    │
    ▼
Select servers  ──(none needed)──▶  Respond directly
    │
    ▼
Load tools
    │
    ▼
Plan tool calls ──(no calls)────▶  Respond directly
    │
    ▼
Execute tools (parallel)
    │
    ▼
Aggregate results
    │
    ▼
Final answer
```

---

## Prerequisites

- Python 3.10+
- Node.js + `npx` (required to run stdio-based MCP servers)
- A [Gemini API key](https://aistudio.google.com/app/apikey) — free tier works

---

## Quick start

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd multi-mcp-agent

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[test,dev]"
```

### 2. Set your API keys

Copy the example env file and fill in your own keys:

```bash
cp .env.example .env
```

Open `.env` and set the values:

```env
# Required — get a free key at https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Optional — enables LangSmith tracing (https://smith.langchain.com)
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_TRACING=false

# Model to use (default is gemini-2.5-flash — change to any Gemini model)
DEFAULT_MODEL=gemini-2.5-flash
```

> All keys stay in `.env` which is git-ignored. You never need to touch the source code to change them.

### 3. Configure your MCP servers

Edit `configs/mcp_servers.json` to add or swap out MCP servers:

```json
{
  "mcpServers": {
    "github": {
      "description": "GitHub repositories, pull requests and issues",
      "transport": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "your_github_token_here"
      }
    }
  }
}
```

The `description` field is what the LLM reads to decide which server to use — write it clearly.

### 4. Run the agent

**LangGraph dev server** (recommended — gives you a playground UI):

```bash
langgraph dev
```

Open the URL printed in the terminal and start chatting.

**Jupyter notebook** (step-by-step testing):

```bash
python -m ipykernel install --user --name multi-mcp-agent   # once
jupyter notebook notebooks/test_agent.ipynb
```

Select the `multi-mcp-agent` kernel and run cells top-to-bottom.

---

## API keys — full reference

| Key | Where to get it | Required |
|---|---|---|
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/app/apikey) | Yes |
| `LANGSMITH_API_KEY` | [LangSmith](https://smith.langchain.com) | No |
| `GITHUB_PERSONAL_ACCESS_TOKEN` | [GitHub Settings → Tokens](https://github.com/settings/tokens) | Only if using the GitHub MCP server |

MCP server credentials (like `GITHUB_PERSONAL_ACCESS_TOKEN`) go inside the server's `env` block in `configs/mcp_servers.json`, not in `.env`. Each server only receives the env vars you explicitly list for it.

---

## Adding a new MCP server

1. Find or build an MCP server (browse the [MCP registry](https://github.com/modelcontextprotocol/servers)).
2. Add an entry to `configs/mcp_servers.json`:

```json
"my_server": {
  "description": "What this server does — the LLM reads this to decide when to use it",
  "transport": "stdio",
  "command": "npx",
  "args": ["-y", "some-mcp-package"],
  "env": {
    "API_KEY": "your_key_here"
  }
}
```

3. Restart the agent. No code changes needed.

---

## Choosing a different Gemini model

Change `DEFAULT_MODEL` in `.env` to any [supported Gemini model](https://ai.google.dev/gemini-api/docs/models):

```env
DEFAULT_MODEL=gemini-2.0-flash        # faster, cheaper
DEFAULT_MODEL=gemini-2.5-pro          # more capable
DEFAULT_MODEL=gemini-2.5-flash        # default — good balance
```

---

## Project structure

```
configs/
  mcp_servers.json      # MCP server definitions
src/multi_mcp_agent/
  config/               # Settings (pydantic-settings) and MCP config loader
  registry/             # MCPRegistry — central server catalogue
  mcp/                  # MCP stdio client, tool loader, execution wrapper
  orchestrator/         # ServerSelector, ToolPlanner, ToolExecutor, ResultAggregator
  llm/                  # LLM factory (Gemini), system prompts, structured output schemas
  state/                # AgentState (LangGraph TypedDict) and domain models
  graph/                # LangGraph graph — nodes.py wires orchestrator, graph.py compiles it
notebooks/
  test_agent.ipynb      # Interactive walkthrough of every pipeline stage
```

---

## Environment variables reference

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | — | Gemini API key |
| `DEFAULT_MODEL` | `gemini-2.5-flash` | Gemini model name |
| `MCP_CONFIG_PATH` | `configs/mcp_servers.json` | Path to MCP server config |
| `LANGSMITH_API_KEY` | — | LangSmith API key for tracing |
| `LANGSMITH_TRACING` | `false` | Enable LangSmith tracing |
| `LOG_LEVEL` | `INFO` | Logging level |
| `MAX_PARALLEL_MCP_CALLS` | `10` | Max concurrent MCP tool executions |
