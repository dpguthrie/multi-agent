"""Pydantic models for multi-agent demo."""

from datetime import date
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel


class Message(BaseModel):
    """Message in a conversation."""

    role: Literal["user", "assistant", "support_agent", "sales_agent"]
    content: str
    metadata: Optional[Dict[str, Any]] = None


class ConversationRequest(BaseModel):
    """Request for a conversation turn."""

    restaurant_id: int
    message: str
    conversation_history: List[Message] = []


class SalesQuery(BaseModel):
    """Structured query for sales data."""

    restaurant_id: int
    query_type: Literal["monthly_sales", "revenue_trend", "top_days", "average_order"]
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class SalesData(BaseModel):
    """Sales data results."""

    query_type: str
    results: Dict[str, Any]
    summary: str


class AgentResponse(BaseModel):
    """Response from an agent."""

    message: str
    agent_type: Literal["support", "sales"]
    requires_handoff: bool = False
    sales_data: Optional[SalesData] = None
    trace_id: Optional[str] = None


class Restaurant(BaseModel):
    """Restaurant/merchant information."""

    id: int
    name: str
    location: str
    created_at: str
