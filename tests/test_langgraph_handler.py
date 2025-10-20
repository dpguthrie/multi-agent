"""Tests for LangGraph request handler."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from approaches.langgraph.handler import handle_conversation
from shared.models import ConversationRequest, Message


class TestLangGraphHandler:
    """Tests for LangGraph conversation handler."""

    @pytest.mark.asyncio
    async def test_handle_conversation_returns_agent_response(self):
        """handle_conversation returns AgentResponse."""
        with patch("approaches.langgraph.handler.create_agent_graph") as mock_create:
            # Mock the graph
            mock_graph = MagicMock()
            mock_result = {
                "final_response": "Here's your answer",
                "current_agent": "end"
            }
            mock_graph.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_graph

            request = ConversationRequest(
                restaurant_id=1,
                message="Test query",
                conversation_history=[]
            )

            response = await handle_conversation(request)

            assert response.message == "Here's your answer"
            assert response.agent_type in ["support", "sales"]

    @pytest.mark.asyncio
    async def test_handle_conversation_includes_restaurant_id(self):
        """handle_conversation passes restaurant_id to graph."""
        with patch("approaches.langgraph.handler.create_agent_graph") as mock_create:
            mock_graph = MagicMock()
            mock_result = {"final_response": "Answer", "current_agent": "support"}
            mock_graph.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_graph

            request = ConversationRequest(
                restaurant_id=42,
                message="Test",
                conversation_history=[]
            )

            await handle_conversation(request)

            # Verify graph was invoked with restaurant_id
            call_args = mock_graph.ainvoke.call_args
            state = call_args[0][0]
            assert state["restaurant_id"] == 42
