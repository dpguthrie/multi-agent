"""Distributed agent services with HTTP boundaries."""

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from agents.sales_agent import SALES_SYSTEM_PROMPT
from agents.support_agent import run_support_agent
from agents.tools import SALES_TOOLS
from shared.braintrust_config import start_span_with_parent, traced
from shared.models import AgentResponse, ConversationRequest, Message


@traced(name="distributed_support_service")
async def handle_support_request(request: ConversationRequest) -> AgentResponse:
    """
    Handle support request in distributed architecture.

    This is the entry point - support agent classifies and routes.
    """
    result = await run_support_agent(
        message=request.message,
        conversation_history=request.conversation_history,
        restaurant_id=request.restaurant_id
    )

    return AgentResponse(
        message=result["message"],
        agent_type="support",
        requires_handoff=result["requires_sales_agent"],
        sales_data=None
    )


@traced(name="distributed_sales_service")
async def handle_sales_request(
    request: ConversationRequest,
    parent_trace_id: str | None = None
) -> AgentResponse:
    """
    Handle sales request in distributed architecture.

    Accepts parent_trace_id for distributed tracing across HTTP boundaries.
    """
    # Set up distributed tracing if parent trace provided
    if parent_trace_id:
        with start_span_with_parent(
            name="sales_service_span",
            parent=parent_trace_id
        ):
            return await _execute_sales_agent(request)
    else:
        return await _execute_sales_agent(request)


async def _execute_sales_agent(request: ConversationRequest) -> AgentResponse:
    """Execute sales agent logic."""
    # Create ReAct agent
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    agent = create_react_agent(llm, SALES_TOOLS, state_modifier=SALES_SYSTEM_PROMPT)

    # Build messages
    context_messages = []
    for msg in request.conversation_history:
        if msg.role == "user":
            context_messages.append(HumanMessage(content=msg.content))

    # Add current message with restaurant context
    current_message = f"[Restaurant ID: {request.restaurant_id}]\n\n{request.message}"
    context_messages.append(HumanMessage(content=current_message))

    # Run agent
    result = await agent.ainvoke({"messages": context_messages})
    final_message = result["messages"][-1].content

    return AgentResponse(
        message=final_message,
        agent_type="sales",
        requires_handoff=False,
        sales_data=None
    )
