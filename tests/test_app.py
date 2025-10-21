"""Tests for FastAPI application."""

from unittest.mock import patch

from fastapi.testclient import TestClient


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


class TestFAQEndpoint:
    """Tests for FAQ agent endpoint."""

    @patch('app.faq_agent')
    def test_faq_endpoint_accepts_post(self, mock_agent):
        """Test that FAQ endpoint accepts POST requests."""
        from langchain_core.messages import AIMessage, HumanMessage

        from app import app

        client = TestClient(app)

        # Mock agent response
        mock_agent.invoke.return_value = {
            "messages": [
                HumanMessage(content="How do I change my hours?"),
                AIMessage(content="You can change your hours in the merchant portal. [Source](url)")
            ]
        }

        response = client.post(
            "/api/v1/faq",
            json={
                "restaurant_id": 1,
                "message": "How do I change my hours?"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "You can change your hours" in data["response"]
