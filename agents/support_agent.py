"""Support agent implementation."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from shared.braintrust_config import traced
from shared.models import Message

SUPPORT_SYSTEM_PROMPT = """You are a helpful support agent for DoorDash merchants.

Your role is to:
1. Understand the merchant's question or need
2. Determine if it requires sales/analytics data analysis
3. Route to the sales agent if needed, or answer directly if it's a general question

When you detect a sales-related query (keywords: sales, revenue, orders, performance, analytics,
trends, last month, this quarter, etc.), you should indicate that this needs to be routed to
the sales specialist.

For general questions about hours, policies, or account info, answer directly in a friendly manner.

Be concise and professional."""


@traced(name="support_agent")
async def run_support_agent(
    message: str,
    conversation_history: list[Message],
    restaurant_id: int
) -> dict:
    """
    Run support agent to classify intent and determine routing.

    Returns:
        dict with:
            - message: Agent response
            - requires_sales_agent: bool indicating if sales agent needed
            - reasoning: Why this decision was made
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Build message history
    messages = [SystemMessage(content=SUPPORT_SYSTEM_PROMPT)]

    # Add conversation history
    for msg in conversation_history:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        else:
            messages.append(SystemMessage(content=f"[{msg.role}]: {msg.content}"))

    # Add current message
    messages.append(HumanMessage(content=message))

    # Get classification
    response = await llm.ainvoke(messages)
    response_text = response.content

    # Simple heuristic to detect sales queries
    sales_keywords = [
        "sales", "revenue", "orders", "performance", "analytics",
        "trend", "month", "quarter", "data", "statistics", "metrics"
    ]

    message_lower = message.lower()
    requires_sales = any(keyword in message_lower for keyword in sales_keywords)

    if requires_sales:
        return {
            "message": "I'll connect you with our sales analytics specialist to answer that question.",
            "requires_sales_agent": True,
            "reasoning": "Detected sales-related query based on keywords and intent"
        }
    else:
        return {
            "message": response_text,
            "requires_sales_agent": False,
            "reasoning": "General support query, no sales data needed"
        }
