import asyncio

from multi_mcp_agent.llm.factory import get_default_model
from multi_mcp_agent.mcp.tool_loader import MCPToolLoader
from multi_mcp_agent.orchestrator.planner import ToolPlanner
from multi_mcp_agent.orchestrator.result_aggregator import ResultAggregator
from multi_mcp_agent.orchestrator.server_selector import ServerSelector
from multi_mcp_agent.orchestrator.tool_executor import ToolExecutor
from multi_mcp_agent.registry.mcp_registry import get_registry
from multi_mcp_agent.state.models import ExecutionPlan, MCPToolCall
from multi_mcp_agent.state.state import AgentState


async def select_servers(state: AgentState) -> dict:
    registry = get_registry()
    selector = ServerSelector(registry)
    result = await selector.select_servers(state["messages"])
    return {"selected_servers": result.selected_servers}


async def load_tools(state: AgentState) -> dict:
    registry = get_registry()
    loader = MCPToolLoader()

    tasks = [
        loader.load_tools(registry.get_server(name))
        for name in state["selected_servers"]
    ]

    per_server = await asyncio.gather(*tasks)
    tools = [tool for server_tools in per_server for tool in server_tools]

    return {"available_tools": tools}


async def plan_tools(state: AgentState) -> dict:
    planner = ToolPlanner()
    result = await planner.create_plan(state["messages"], state["available_tools"])

    plan = ExecutionPlan(
        tool_calls=[
            MCPToolCall(
                server_name=call.server_name,
                tool_name=call.tool_name,
                arguments=call.arguments,
            )
            for call in result.tool_calls
        ]
    )

    return {"execution_plan": plan}


async def execute_tools(state: AgentState) -> dict:
    registry = get_registry()
    executor = ToolExecutor(registry)
    results = await executor.execute_plan(state["execution_plan"])
    return {"tool_results": list(results)}


async def aggregate_results(state: AgentState) -> dict:
    aggregator = ResultAggregator()
    result = await aggregator.aggregate(state["messages"], state["tool_results"])
    return {"final_answer": result.content}


async def respond_directly(state: AgentState) -> dict:
    model = get_default_model()
    response = await model.ainvoke(state["messages"])
    return {"final_answer": response.content}
