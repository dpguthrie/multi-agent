"""Tests for distributed agent services."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from approaches.distributed.services import (
    handle_sales_request,
    handle_support_request,
)
from shared.models import ConversationRequest


class TestDistributedSupport:
    """Tests for distributed support service."""

    @pytest.mark.asyncio
    async def test_handle_support_request_returns_response(self):
        """handle_support_request returns AgentResponse."""
        with patch("approaches.distributed.services.run_support_agent") as mock_support:
            mock_support.return_value = {
                "message": "General support response",
                "requires_sales_agent": False,
                "reasoning": "General query"
            }

            request = ConversationRequest(
                restaurant_id=1,
                message="What are your hours?",
                conversation_history=[]
            )

            response = await handle_support_request(request)

            assert response.message == "General support response"
            assert response.agent_type == "support"
            assert response.requires_handoff is False

    @pytest.mark.asyncio
    async def test_handle_support_request_indicates_handoff_needed(self):
        """handle_support_request indicates when sales handoff needed."""
        with patch("approaches.distributed.services.run_support_agent") as mock_support:
            mock_support.return_value = {
                "message": "Routing to sales",
                "requires_sales_agent": True,
                "reasoning": "Sales query"
            }

            request = ConversationRequest(
                restaurant_id=1,
                message="Show me sales data",
                conversation_history=[]
            )

            response = await handle_support_request(request)

            assert response.requires_handoff is True


class TestDistributedSales:
    """Tests for distributed sales service."""

    @pytest.mark.asyncio
    async def test_handle_sales_request_returns_response(self):
        """handle_sales_request returns AgentResponse with sales data."""
        with patch("approaches.distributed.services.ChatOpenAI"), \
             patch("approaches.distributed.services.create_react_agent") as mock_create:
            mock_agent = AsyncMock()
            mock_result = {
                "messages": [MagicMock(content="Here's your sales data")]
            }
            mock_agent.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_agent

            request = ConversationRequest(
                restaurant_id=1,
                message="Show monthly sales",
                conversation_history=[]
            )

            response = await handle_sales_request(request, parent_trace_id=None)

            assert response.message == "Here's your sales data"
            assert response.agent_type == "sales"

    @pytest.mark.asyncio
    async def test_handle_sales_request_accepts_parent_trace(self):
        """handle_sales_request accepts parent trace ID for distributed tracing."""
        with patch("approaches.distributed.services.ChatOpenAI"), \
             patch("approaches.distributed.services.create_react_agent") as mock_create, \
             patch("approaches.distributed.services.start_span_with_parent") as mock_span:
            mock_agent = AsyncMock()
            mock_result = {
                "messages": [MagicMock(content="Sales data")]
            }
            mock_agent.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_agent

            # Mock span context manager
            mock_span.return_value.__enter__ = MagicMock()
            mock_span.return_value.__exit__ = MagicMock()

            request = ConversationRequest(
                restaurant_id=1,
                message="Show sales",
                conversation_history=[]
            )

            await handle_sales_request(request, parent_trace_id="trace-123")

            # Verify distributed tracing was set up
            mock_span.assert_called_once()
