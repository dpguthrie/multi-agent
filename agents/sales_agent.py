"""Sales agent implementation."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from agents.tools import SALES_TOOLS
from shared.braintrust_config import traced
from shared.models import Message

SALES_SYSTEM_PROMPT = """You are a sales analytics specialist for DoorDash merchants.

You have access to tools to query sales data including:
- Monthly sales summaries
- Revenue trends over time
- Top performing days
- Average order values

When a merchant asks about their sales performance:
1. Use the appropriate tool(s) to get the data
2. Interpret the data in a clear, merchant-friendly way
3. Highlight key insights and trends
4. Be specific with numbers and dates

Always use the restaurant_id provided in context. When dates are ambiguous
(e.g., "last month"), use reasonable defaults based on the current date.

Be concise but informative. Focus on actionable insights."""


@traced(name="sales_agent")
async def run_sales_agent(
    message: str,
    conversation_history: list[Message],
    restaurant_id: int
) -> dict:
    """
    Run sales agent to analyze sales data and answer queries.

    Returns:
        dict with:
            - message: Agent response with sales insights
            - sales_data: Raw data used (optional)
    """
    # Create ReAct agent with tools
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    agent = create_react_agent(llm, SALES_TOOLS, state_modifier=SALES_SYSTEM_PROMPT)

    # Build conversation context
    context_messages = []
    for msg in conversation_history:
        if msg.role == "user":
            context_messages.append(HumanMessage(content=msg.content))
        else:
            context_messages.append(SystemMessage(content=f"[{msg.role}]: {msg.content}"))

    # Add current message with restaurant context
    current_message = f"[Restaurant ID: {restaurant_id}]\n\n{message}"
    context_messages.append(HumanMessage(content=current_message))

    # Run agent
    result = await agent.ainvoke({"messages": context_messages})

    # Extract final message
    final_message = result["messages"][-1].content

    return {
        "message": final_message,
        "sales_data": None  # Could extract from tool calls if needed
    }
