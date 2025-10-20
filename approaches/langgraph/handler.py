"""Request handler for LangGraph approach."""

from langchain_core.messages import HumanMessage

from approaches.langgraph.graph import create_agent_graph
from shared.braintrust_config import traced
from shared.models import AgentResponse, ConversationRequest


@traced(name="langgraph_handle_conversation")
async def handle_conversation(request: ConversationRequest) -> AgentResponse:
    """
    Handle a conversation turn using LangGraph unified orchestration.

    Args:
        request: ConversationRequest with message and history

    Returns:
        AgentResponse with final message
    """
    graph = create_agent_graph()

    # Build initial state
    messages = [HumanMessage(content=request.message)]

    initial_state = {
        "messages": messages,
        "restaurant_id": request.restaurant_id,
        "current_agent": "support",
        "requires_sales_agent": False,
        "final_response": "",
    }

    # Run graph
    result = await graph.ainvoke(initial_state)

    # Determine which agent provided final response
    agent_type = "sales" if result.get("requires_sales_agent") else "support"

    return AgentResponse(
        message=result["final_response"],
        agent_type=agent_type,
        requires_handoff=False,
        sales_data=None
    )
