"""Shared state schema for all agents."""

from langgraph.graph import MessagesState


class AgentState(MessagesState):
    """Shared state for all agents that includes restaurant_id for scoping queries."""

    restaurant_id: int
