"""Tests for support agent."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from agents.support_agent import run_support_agent, SUPPORT_SYSTEM_PROMPT
from shared.models import Message


class TestSupportAgent:
    """Tests for support agent functions."""

    def test_support_system_prompt_exists(self):
        """SUPPORT_SYSTEM_PROMPT constant is defined."""
        assert isinstance(SUPPORT_SYSTEM_PROMPT, str)
        assert len(SUPPORT_SYSTEM_PROMPT) > 0
        assert "support agent" in SUPPORT_SYSTEM_PROMPT.lower()

    @pytest.mark.asyncio
    async def test_run_support_agent_returns_dict_with_required_keys(self):
        """run_support_agent returns dict with message and requires_sales_agent."""
        with patch("agents.support_agent.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "We're open 9-5 Monday through Friday."
            mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

            result = await run_support_agent(
                message="What are your hours?",
                conversation_history=[],
                restaurant_id=1
            )

            assert isinstance(result, dict)
            assert "message" in result
            assert "requires_sales_agent" in result
            assert "reasoning" in result

    @pytest.mark.asyncio
    async def test_identifies_general_support_query(self):
        """run_support_agent identifies general support queries."""
        with patch("agents.support_agent.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "We're open 9-5 Monday through Friday."
            mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

            result = await run_support_agent(
                message="What are your business hours?",
                conversation_history=[],
                restaurant_id=1
            )

            assert result["requires_sales_agent"] is False

    @pytest.mark.asyncio
    async def test_identifies_sales_query(self):
        """run_support_agent identifies sales-related queries."""
        with patch("agents.support_agent.ChatOpenAI") as mock_llm:
            # Mock doesn't matter much here since we use keyword detection
            mock_response = MagicMock()
            mock_response.content = "I can help with that."
            mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

            result = await run_support_agent(
                message="How did my sales perform last month?",
                conversation_history=[],
                restaurant_id=1
            )

            assert result["requires_sales_agent"] is True

    @pytest.mark.asyncio
    async def test_accepts_conversation_history(self):
        """run_support_agent accepts conversation history."""
        with patch("agents.support_agent.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "Looking at your sales data..."
            mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

            history = [
                Message(role="user", content="Hello"),
                Message(role="assistant", content="Hi there!")
            ]

            result = await run_support_agent(
                message="How are sales?",
                conversation_history=history,
                restaurant_id=1
            )

            # Should still work with history
            assert "message" in result
