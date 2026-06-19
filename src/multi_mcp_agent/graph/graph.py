from langgraph.graph import END, StateGraph

from multi_mcp_agent.graph.nodes import (
    aggregate_results,
    execute_tools,
    load_tools,
    plan_tools,
    respond_directly,
    select_servers,
)
from multi_mcp_agent.state.state import AgentState, InputState


def _route_after_selection(state: AgentState) -> str:
    if not state.get("selected_servers"):
        return "respond_directly"
    return "load_tools"


def _route_after_planning(state: AgentState) -> str:
    plan = state.get("execution_plan")
    if plan is None or not plan.tool_calls:
        return "respond_directly"
    return "execute_tools"


def _build_graph() -> StateGraph:
    builder = StateGraph(AgentState, input=InputState)

    builder.add_node("select_servers", select_servers)
    builder.add_node("load_tools", load_tools)
    builder.add_node("plan_tools", plan_tools)
    builder.add_node("execute_tools", execute_tools)
    builder.add_node("aggregate_results", aggregate_results)
    builder.add_node("respond_directly", respond_directly)

    builder.set_entry_point("select_servers")

    builder.add_conditional_edges(
        "select_servers",
        _route_after_selection,
        {
            "load_tools": "load_tools",
            "respond_directly": "respond_directly",
        },
    )

    builder.add_edge("load_tools", "plan_tools")

    builder.add_conditional_edges(
        "plan_tools",
        _route_after_planning,
        {
            "execute_tools": "execute_tools",
            "respond_directly": "respond_directly",
        },
    )

    builder.add_edge("execute_tools", "aggregate_results")
    builder.add_edge("aggregate_results", END)
    builder.add_edge("respond_directly", END)

    return builder.compile()


graph = _build_graph()
