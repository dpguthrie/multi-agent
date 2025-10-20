"""Tests for FastAPI application."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_returns_200(self):
        """Health endpoint returns 200 OK."""
        from src.api.app import app

        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestChatEndpoint:
    """Tests for chat endpoint."""

    def test_chat_accepts_post(self):
        """Chat endpoint accepts POST requests."""
        from src.api.app import app

        client = TestClient(app)

        # Mock the support agent
        with patch("src.api.app.support_agent") as mock_agent:
            mock_agent.ainvoke = AsyncMock(
                return_value={
                    "messages": [
                        {"role": "user", "content": "Test message"},
                        {
                            "role": "assistant",
                            "content": "I can help you with that.",
                        },
                    ]
                }
            )

            response = client.post(
                "/api/v1/chat",
                json={
                    "restaurant_id": 1,
                    "message": "What were my sales?",
                    "conversation_history": [],
                },
            )

            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert "agent_type" in data

    def test_chat_includes_restaurant_context(self):
        """Chat endpoint includes restaurant ID in message context."""
        from src.api.app import app

        client = TestClient(app)

        with patch("src.api.app.support_agent") as mock_agent:
            mock_agent.ainvoke = AsyncMock(
                return_value={
                    "messages": [
                        {
                            "role": "assistant",
                            "content": "Response for restaurant 1",
                        }
                    ]
                }
            )

            client.post(
                "/api/v1/chat",
                json={
                    "restaurant_id": 1,
                    "message": "Test",
                    "conversation_history": [],
                },
            )

            # Verify restaurant ID was included in the call
            call_args = mock_agent.ainvoke.call_args[0][0]
            assert "messages" in call_args
            # Last message should contain restaurant context
            last_message = call_args["messages"][-1]
            assert "Restaurant ID: 1" in last_message["content"]
