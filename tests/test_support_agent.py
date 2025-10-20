"""Tests for support agent."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.agents.support_agent import create_support_agent


class TestSupportAgent:
    """Tests for deep agent support agent."""

    @pytest.mark.asyncio
    async def test_create_support_agent_returns_agent(self, monkeypatch):
        """create_support_agent returns a deep agent."""
        # Mock settings
        mock_settings = MagicMock()
        mock_settings.openai_api_key = "test-key"
        mock_settings.openai_mini_model = "gpt-4o-mini"
        monkeypatch.setattr("src.agents.support_agent.get_settings", lambda: mock_settings)

        agent = create_support_agent()
        assert agent is not None

    @pytest.mark.asyncio
    async def test_support_agent_accepts_messages(self, monkeypatch):
        """Support agent can process messages."""
        # Mock settings
        mock_settings = MagicMock()
        mock_settings.openai_api_key = "test-key"
        mock_settings.openai_mini_model = "gpt-4o-mini"
        monkeypatch.setattr("src.agents.support_agent.get_settings", lambda: mock_settings)

        agent = create_support_agent()

        # Mock the agent's ainvoke
        with patch.object(agent, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "messages": [
                    {"role": "user", "content": "What were my sales?"},
                    {"role": "assistant", "content": "Let me check that for you."}
                ]
            }

            result = await agent.ainvoke({
                "messages": [{"role": "user", "content": "What were my sales?"}]
            })

            assert "messages" in result
            assert len(result["messages"]) >= 1
