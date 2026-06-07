from langchain_core.messages import BaseMessage

from multi_mcp_agent.llm.factory import get_default_model
from multi_mcp_agent.llm.prompts import RESULT_AGGREGATION_SYSTEM_PROMPT
from multi_mcp_agent.state.models import AggregatedResult, MCPToolResult


class ResultAggregator:
    """
    Aggregates tool outputs into
    a final answer.
    """

    def __init__(self) -> None:

        self._model = get_default_model()

    def _format_results(
        self,
        results: list[MCPToolResult],
    ) -> str:

        sections = []

        for result in results:
            sections.append(
                f""" Server: {result.server_name} Tool: {result.tool_name} Success: {result.success}

Output:
{result.output}

Error:
{result.error}
"""
            )

        return "\n".join(sections)

    def _collect_sources(
        self,
        results: list[MCPToolResult],
    ) -> list[str]:

        return [f"{r.server_name}:{r.tool_name}" for r in results]

    async def aggregate(
        self,
        messages: list[BaseMessage],
        tool_results: list[MCPToolResult],
    ) -> AggregatedResult:

        formatted_results = self._format_results(tool_results)

        response = await self._model.ainvoke(
            [
                ("system", RESULT_AGGREGATION_SYSTEM_PROMPT),
                (
                    "human",
                    f""" Conversation: {messages} Tool Results: {formatted_results} """,
                ),
            ]
        )

        return AggregatedResult(
            content=response.content, sources=self._collect_sources(tool_results)
        )
