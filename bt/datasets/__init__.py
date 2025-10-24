"""
Braintrust evaluation datasets for DoorDash Multi-Agent System.

This package contains curated test datasets for evaluating:
- SQL Agent: Data and analytics queries
- FAQ Agent: Help and support questions
- Deep Agent: End-to-end routing and conversation handling

Usage:
    from bt.datasets import (
        get_sql_agent_dataset,
        get_faq_agent_dataset,
        get_deep_agent_dataset,
    )

    # Get complete datasets
    sql_cases = get_sql_agent_dataset()
    faq_cases = get_faq_agent_dataset()
    deep_cases = get_deep_agent_dataset()

    # Filter by category
    from bt.datasets import get_sql_agent_dataset_by_category
    sales_cases = get_sql_agent_dataset_by_category("sales")
"""

from .sql_agent_dataset import (
    SQL_AGENT_TEST_CASES,
    get_sql_agent_dataset,
    get_sql_agent_dataset_by_category,
    get_sql_agent_dataset_by_difficulty,
)

from .faq_agent_dataset import (
    FAQ_AGENT_TEST_CASES,
    get_faq_agent_dataset,
    get_faq_agent_dataset_by_category,
    get_faq_agent_dataset_by_difficulty,
)

from .deep_agent_dataset import (
    DEEP_AGENT_TEST_CASES,
    get_deep_agent_dataset,
    get_deep_agent_dataset_by_category,
    get_deep_agent_dataset_by_routing_confidence,
    get_deep_agent_dataset_by_difficulty,
)

__all__ = [
    # SQL Agent Dataset
    "SQL_AGENT_TEST_CASES",
    "get_sql_agent_dataset",
    "get_sql_agent_dataset_by_category",
    "get_sql_agent_dataset_by_difficulty",
    # FAQ Agent Dataset
    "FAQ_AGENT_TEST_CASES",
    "get_faq_agent_dataset",
    "get_faq_agent_dataset_by_category",
    "get_faq_agent_dataset_by_difficulty",
    # Deep Agent Dataset
    "DEEP_AGENT_TEST_CASES",
    "get_deep_agent_dataset",
    "get_deep_agent_dataset_by_category",
    "get_deep_agent_dataset_by_routing_confidence",
    "get_deep_agent_dataset_by_difficulty",
]
