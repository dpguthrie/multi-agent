"""Tests for FastAPI application."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_returns_200(self):
        """GET /api/v1/health returns 200."""
        from app import app
        client = TestClient(app)

        response = client.get("/api/v1/health")

        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestLangGraphEndpoint:
    """Tests for LangGraph chat endpoint."""

    def test_langgraph_chat_accepts_post(self):
        """POST /api/v1/langgraph/chat accepts requests."""
        from app import app
        from shared.models import AgentResponse

        with patch("app.handle_conversation") as mock_handler:
            mock_response = AgentResponse(
                message="Response",
                agent_type="support",
                requires_handoff=False,
                sales_data=None
            )
            mock_handler.return_value = mock_response

            client = TestClient(app)
            response = client.post(
                "/api/v1/langgraph/chat",
                json={
                    "restaurant_id": 1,
                    "message": "Test",
                    "conversation_history": []
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert "message" in data


class TestDistributedEndpoints:
    """Tests for distributed approach endpoints."""

    def test_distributed_support_accepts_post(self):
        """POST /api/v1/distributed/support accepts requests."""
        from app import app
        from shared.models import AgentResponse

        with patch("app.handle_support_request") as mock_handler:
            mock_response = AgentResponse(
                message="Support response",
                agent_type="support",
                requires_handoff=False,
                sales_data=None
            )
            mock_handler.return_value = mock_response

            client = TestClient(app)
            response = client.post(
                "/api/v1/distributed/support",
                json={
                    "restaurant_id": 1,
                    "message": "Test",
                    "conversation_history": []
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert "message" in data

    def test_distributed_sales_accepts_post(self):
        """POST /api/v1/distributed/sales accepts requests."""
        from app import app
        from shared.models import AgentResponse

        with patch("app.handle_sales_request") as mock_handler:
            mock_response = AgentResponse(
                message="Sales data",
                agent_type="sales",
                requires_handoff=False,
                sales_data=None
            )
            mock_handler.return_value = mock_response

            client = TestClient(app)
            response = client.post(
                "/api/v1/distributed/sales",
                json={
                    "restaurant_id": 1,
                    "message": "Show sales",
                    "conversation_history": []
                }
            )

            assert response.status_code == 200
