"""
Braintrust scorers for DoorDash Multi-Agent System.

This package contains scorers for evaluating:
- SQL Agent: Query validity, restaurant scoping, end-to-end accuracy
- FAQ Agent: Relevance, source citation, helpfulness
- Deep Agent: Routing accuracy, completeness, error handling

To register these scorers with Braintrust platform:
    uv run python bt/register_scorers.py

This makes them available in the Braintrust UI and across your organization.
"""

# SQL Agent Scorers
# Deep Agent Scorers
from .deep_agent_scorers import (
    conversation_context_usage_scorer,
    deep_agent_completeness_scorer,
    end_to_end_accuracy_scorer,
    error_handling_scorer,
    response_time_scorer,
    routing_accuracy_scorer,
)

# FAQ Agent Scorers
from .faq_agent_scorers import (
    faq_helpfulness_scorer,
    faq_relevance_scorer,
    faq_source_citation_scorer,
    faq_tavily_usage_scorer,
)
from .sql_agent_scorers import (
    restaurant_scoping_scorer,
    sql_agent_end_to_end_scorer,
    sql_injection_safety_scorer,
    sql_validity_scorer,
)

# Organized by agent type
SQL_AGENT_SCORERS = [
    sql_validity_scorer,
    restaurant_scoping_scorer,
    sql_agent_end_to_end_scorer,
    sql_injection_safety_scorer,
]

FAQ_AGENT_SCORERS = [
    faq_relevance_scorer,
    faq_source_citation_scorer,
    faq_helpfulness_scorer,
    faq_tavily_usage_scorer,
]

DEEP_AGENT_SCORERS = [
    routing_accuracy_scorer,
    end_to_end_accuracy_scorer,
    response_time_scorer,
    deep_agent_completeness_scorer,
    error_handling_scorer,
    conversation_context_usage_scorer,
]

# All scorers
ALL_SCORERS = SQL_AGENT_SCORERS + FAQ_AGENT_SCORERS + DEEP_AGENT_SCORERS

__all__ = [
    # SQL Agent
    "sql_validity_scorer",
    "restaurant_scoping_scorer",
    "sql_agent_end_to_end_scorer",
    "sql_injection_safety_scorer",
    # FAQ Agent
    "faq_relevance_scorer",
    "faq_source_citation_scorer",
    "faq_helpfulness_scorer",
    "faq_tavily_usage_scorer",
    # Deep Agent
    "routing_accuracy_scorer",
    "end_to_end_accuracy_scorer",
    "response_time_scorer",
    "deep_agent_completeness_scorer",
    "error_handling_scorer",
    "conversation_context_usage_scorer",
    # Collections
    "SQL_AGENT_SCORERS",
    "FAQ_AGENT_SCORERS",
    "DEEP_AGENT_SCORERS",
    "ALL_SCORERS",
]
