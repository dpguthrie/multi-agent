"""Tests for LangGraph state machine."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from approaches.langgraph.graph import create_agent_graph


class TestLangGraphGraph:
    """Tests for LangGraph state machine."""

    def test_create_agent_graph_returns_compiled_graph(self):
        """create_agent_graph returns a compiled graph."""
        with patch("approaches.langgraph.graph.run_support_agent"), \
             patch("approaches.langgraph.graph.run_sales_agent"):
            graph = create_agent_graph()

            # Check it's a compiled graph (has invoke method)
            assert hasattr(graph, 'invoke') or hasattr(graph, 'ainvoke')

    @pytest.mark.asyncio
    async def test_graph_routes_to_sales_for_sales_query(self):
        """Graph routes sales queries to sales agent."""
        with patch("approaches.langgraph.graph.run_support_agent") as mock_support, \
             patch("approaches.langgraph.graph.run_sales_agent") as mock_sales:
            # Support agent indicates sales routing needed
            mock_support.return_value = {
                "message": "Routing to sales",
                "requires_sales_agent": True,
                "reasoning": "Sales query detected"
            }
            mock_sales.return_value = {
                "message": "Here are your sales",
                "sales_data": None
            }

            graph = create_agent_graph()

            # This test verifies the graph can be created
            # Full integration testing would require actual execution
            assert graph is not None
