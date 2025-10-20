"""Tests for Pydantic models."""

import pytest
from datetime import date

from shared.models import (
    Message,
    ConversationRequest,
    SalesQuery,
    SalesData,
    AgentResponse,
    Restaurant,
)


class TestMessage:
    """Tests for Message model."""

    def test_creates_message_with_required_fields(self):
        """Message can be created with role and content."""
        msg = Message(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.metadata is None

    def test_creates_message_with_metadata(self):
        """Message can include optional metadata."""
        msg = Message(
            role="assistant",
            content="Response",
            metadata={"confidence": 0.95}
        )
        assert msg.metadata == {"confidence": 0.95}

    def test_validates_role_literal(self):
        """Message role must be one of the allowed values."""
        with pytest.raises(ValueError):
            Message(role="invalid_role", content="Test")


class TestConversationRequest:
    """Tests for ConversationRequest model."""

    def test_creates_request_with_minimal_fields(self):
        """ConversationRequest can be created with restaurant_id and message."""
        req = ConversationRequest(restaurant_id=1, message="Test query")
        assert req.restaurant_id == 1
        assert req.message == "Test query"
        assert req.conversation_history == []

    def test_creates_request_with_history(self):
        """ConversationRequest can include conversation history."""
        history = [
            Message(role="user", content="Previous question"),
            Message(role="assistant", content="Previous answer"),
        ]
        req = ConversationRequest(
            restaurant_id=1,
            message="Follow-up",
            conversation_history=history
        )
        assert len(req.conversation_history) == 2
        assert req.conversation_history[0].content == "Previous question"


class TestSalesQuery:
    """Tests for SalesQuery model."""

    def test_creates_monthly_sales_query(self):
        """SalesQuery can be created for monthly sales."""
        query = SalesQuery(
            restaurant_id=1,
            query_type="monthly_sales"
        )
        assert query.restaurant_id == 1
        assert query.query_type == "monthly_sales"
        assert query.start_date is None

    def test_creates_revenue_trend_query_with_dates(self):
        """SalesQuery can include date range for trends."""
        query = SalesQuery(
            restaurant_id=2,
            query_type="revenue_trend",
            start_date=date(2024, 1, 1),
            end_date=date(2024, 1, 31)
        )
        assert query.start_date == date(2024, 1, 1)
        assert query.end_date == date(2024, 1, 31)

    def test_validates_query_type_literal(self):
        """SalesQuery query_type must be one of the allowed values."""
        with pytest.raises(ValueError):
            SalesQuery(restaurant_id=1, query_type="invalid_type")


class TestSalesData:
    """Tests for SalesData model."""

    def test_creates_sales_data(self):
        """SalesData can be created with query results."""
        data = SalesData(
            query_type="monthly_sales",
            results={"total_revenue": 15000.50, "order_count": 300},
            summary="Strong month with 300 orders"
        )
        assert data.query_type == "monthly_sales"
        assert data.results["total_revenue"] == 15000.50
        assert "300 orders" in data.summary


class TestAgentResponse:
    """Tests for AgentResponse model."""

    def test_creates_support_response(self):
        """AgentResponse can be created for support agent."""
        response = AgentResponse(
            message="How can I help?",
            agent_type="support"
        )
        assert response.message == "How can I help?"
        assert response.agent_type == "support"
        assert response.requires_handoff is False
        assert response.sales_data is None

    def test_creates_sales_response_with_data(self):
        """AgentResponse can include sales data."""
        sales_data = SalesData(
            query_type="monthly_sales",
            results={"revenue": 10000},
            summary="Good performance"
        )
        response = AgentResponse(
            message="Here are your sales",
            agent_type="sales",
            sales_data=sales_data
        )
        assert response.agent_type == "sales"
        assert response.sales_data.results["revenue"] == 10000

    def test_creates_response_with_handoff(self):
        """AgentResponse can indicate handoff is required."""
        response = AgentResponse(
            message="Routing to specialist",
            agent_type="support",
            requires_handoff=True
        )
        assert response.requires_handoff is True


class TestRestaurant:
    """Tests for Restaurant model."""

    def test_creates_restaurant(self):
        """Restaurant can be created with all fields."""
        restaurant = Restaurant(
            id=1,
            name="Test Restaurant",
            location="San Francisco, CA",
            created_at="2024-01-01T00:00:00"
        )
        assert restaurant.id == 1
        assert restaurant.name == "Test Restaurant"
        assert restaurant.location == "San Francisco, CA"
