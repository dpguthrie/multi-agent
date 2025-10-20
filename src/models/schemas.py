"""Pydantic models for API requests and responses."""

from datetime import date

from pydantic import BaseModel, Field


class Message(BaseModel):
    """A single message in a conversation."""

    role: str = Field(..., description="Role: user, assistant, system")
    content: str = Field(..., description="Message content")
    metadata: dict[str, str] | None = Field(
        None, description="Optional metadata like agent type"
    )


class ConversationRequest(BaseModel):
    """Request for a conversation turn."""

    restaurant_id: int = Field(..., description="Restaurant ID for context")
    message: str = Field(..., description="User's message")
    conversation_history: list[Message] = Field(
        default_factory=list, description="Previous conversation messages"
    )


class SalesQuery(BaseModel):
    """A sales data query."""

    query_type: str = Field(
        ..., description="Type: monthly_sales, revenue_trend, top_days, avg_order_value"
    )
    restaurant_id: int = Field(..., description="Restaurant ID")
    month: int | None = Field(None, description="Month (1-12)")
    year: int | None = Field(None, description="Year")
    start_date: date | None = Field(None, description="Start date for trends")
    end_date: date | None = Field(None, description="End date for trends")
    limit: int | None = Field(None, description="Limit for top days")


class SalesData(BaseModel):
    """Sales data response."""

    total_orders: int | None = None
    total_revenue: float | None = None
    avg_order_value: float | None = None
    days_active: int | None = None
    trend_data: list[dict] | None = None


class AgentResponse(BaseModel):
    """Response from an agent."""

    message: str = Field(..., description="Agent's response message")
    agent_type: str = Field(..., description="Type of agent: support, sales")
    conversation_history: list[Message] = Field(
        default_factory=list, description="Updated conversation history"
    )
    sales_data: SalesData | None = Field(
        None, description="Optional structured sales data"
    )
    requires_handoff: bool = Field(
        False, description="Whether handoff to another agent is needed"
    )


class Restaurant(BaseModel):
    """Restaurant model."""

    id: int
    name: str
    location: str | None = None
    created_at: str | None = None
