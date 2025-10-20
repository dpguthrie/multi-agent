"""LangGraph state machine for unified agent orchestration."""

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from agents.sales_agent import run_sales_agent
from agents.support_agent import run_support_agent
from shared.braintrust_config import traced


class AgentState(TypedDict):
    """State for the multi-agent graph."""

    messages: Annotated[list[BaseMessage], add_messages]
    restaurant_id: int
    current_agent: Literal["support", "sales", "end"]
    requires_sales_agent: bool
    final_response: str


async def support_node(state: AgentState) -> AgentState:
    """Support agent node - classifies intent and routes."""
    from langchain_core.messages import HumanMessage

    # Get latest user message
    latest_message = state["messages"][-1].content

    # Convert messages to our format
    from shared.models import Message
    conversation_history = [
        Message(role="user" if isinstance(msg, HumanMessage) else "assistant", content=msg.content)
        for msg in state["messages"][:-1]
    ]

    result = await run_support_agent(
        message=latest_message,
        conversation_history=conversation_history,
        restaurant_id=state["restaurant_id"]
    )

    return {
        **state,
        "requires_sales_agent": result["requires_sales_agent"],
        "current_agent": "sales" if result["requires_sales_agent"] else "end",
        "final_response": result["message"] if not result["requires_sales_agent"] else "",
    }


async def sales_node(state: AgentState) -> AgentState:
    """Sales agent node - queries data and provides insights."""
    from langchain_core.messages import HumanMessage

    # Get latest user message
    latest_message = state["messages"][-1].content

    # Convert messages to our format
    from shared.models import Message
    conversation_history = [
        Message(role="user" if isinstance(msg, HumanMessage) else "assistant", content=msg.content)
        for msg in state["messages"][:-1]
    ]

    result = await run_sales_agent(
        message=latest_message,
        conversation_history=conversation_history,
        restaurant_id=state["restaurant_id"]
    )

    return {
        **state,
        "current_agent": "end",
        "final_response": result["message"],
    }


def route_after_support(state: AgentState) -> Literal["sales", "end"]:
    """Route based on support agent decision."""
    return "sales" if state["requires_sales_agent"] else "end"


@traced(name="langgraph_conversation")
def create_agent_graph() -> StateGraph:
    """Create the LangGraph agent workflow."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("support", support_node)
    workflow.add_node("sales", sales_node)

    # Add edges
    workflow.add_edge(START, "support")
    workflow.add_conditional_edges(
        "support",
        route_after_support,
        {"sales": "sales", "end": END}
    )
    workflow.add_edge("sales", END)

    return workflow.compile()
