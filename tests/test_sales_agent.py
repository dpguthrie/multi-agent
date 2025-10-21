"""Tests for sales agent."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agents.sales_agent import SALES_SYSTEM_PROMPT, run_sales_agent
from shared.models import Message


class TestSalesAgent:
    """Tests for sales agent functions."""

    def test_sales_system_prompt_exists(self):
        """SALES_SYSTEM_PROMPT constant is defined."""
        assert isinstance(SALES_SYSTEM_PROMPT, str)
        assert len(SALES_SYSTEM_PROMPT) > 0
        assert "sales" in SALES_SYSTEM_PROMPT.lower()

    @pytest.mark.asyncio
    async def test_run_sales_agent_returns_dict(self):
        """run_sales_agent returns dict with message."""
        with patch("agents.sales_agent.ChatOpenAI"), \
             patch("agents.sales_agent.create_react_agent") as mock_create:
            # Mock the agent
            mock_agent = AsyncMock()
            mock_result = {
                "messages": [
                    MagicMock(content="Here are your sales results...")
                ]
            }
            mock_agent.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_agent

            result = await run_sales_agent(
                message="Show me monthly sales",
                conversation_history=[],
                restaurant_id=1
            )

            assert isinstance(result, dict)
            assert "message" in result
            assert "sales_data" in result

    @pytest.mark.asyncio
    async def test_includes_restaurant_id_in_context(self):
        """run_sales_agent includes restaurant ID in message context."""
        with patch("agents.sales_agent.ChatOpenAI"), \
             patch("agents.sales_agent.create_react_agent") as mock_create:
            mock_agent = AsyncMock()
            mock_result = {
                "messages": [MagicMock(content="Sales data")]
            }
            mock_agent.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_agent

            await run_sales_agent(
                message="Show me sales",
                conversation_history=[],
                restaurant_id=42
            )

            # Check that ainvoke was called
            assert mock_agent.ainvoke.called
            # Get the call arguments
            call_args = mock_agent.ainvoke.call_args
            messages = call_args[0][0]["messages"]
            # Last message should include restaurant ID
            last_message_content = messages[-1].content
            assert "42" in last_message_content

    @pytest.mark.asyncio
    async def test_accepts_conversation_history(self):
        """run_sales_agent accepts conversation history."""
        with patch("agents.sales_agent.ChatOpenAI"), \
             patch("agents.sales_agent.create_react_agent") as mock_create:
            mock_agent = AsyncMock()
            mock_result = {
                "messages": [MagicMock(content="Updated sales analysis")]
            }
            mock_agent.ainvoke = AsyncMock(return_value=mock_result)
            mock_create.return_value = mock_agent

            history = [
                Message(role="user", content="Hello"),
                Message(role="assistant", content="Hi!")
            ]

            result = await run_sales_agent(
                message="Show trends",
                conversation_history=history,
                restaurant_id=1
            )

            assert "message" in result
