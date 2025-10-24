"""
SQL Agent evaluation dataset.

Contains test cases for evaluating the SQL Agent's ability to:
- Generate valid SQL queries
- Properly scope queries to restaurant_id
- Provide accurate answers to data questions
- Handle various types of analytics queries
"""

from typing import List, Dict, Any


SQL_AGENT_TEST_CASES: List[Dict[str, Any]] = [
    # Sales and Revenue Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my total sales last month?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "aggregation",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "sales",
            "difficulty": "medium",
            "description": "Basic sales aggregation with time filter"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How much revenue did I make yesterday?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "aggregation",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "sales",
            "difficulty": "easy",
            "description": "Simple revenue query with yesterday filter"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What's my average order value this week?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "aggregation",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "sales",
            "difficulty": "medium",
            "description": "Average calculation with time filter"
        }
    },

    # Order Volume Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How many orders did I receive today?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "count",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "orders",
            "difficulty": "easy",
            "description": "Simple order count"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What are my busiest hours?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "groupby",
            "should_use_restaurant_id": True,
            "should_use_date_filter": False,
        },
        "metadata": {
            "category": "orders",
            "difficulty": "hard",
            "description": "Time-based grouping and analysis"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How many cancelled orders did I have last week?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "count",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
            "should_filter_status": True,
        },
        "metadata": {
            "category": "orders",
            "difficulty": "medium",
            "description": "Filtered count with status condition"
        }
    },

    # Menu and Items Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "What are my top 5 selling items?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "groupby",
            "should_use_restaurant_id": True,
            "should_use_limit": True,
        },
        "metadata": {
            "category": "menu",
            "difficulty": "medium",
            "description": "Top N query with aggregation"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Which menu item generates the most revenue?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "groupby",
            "should_use_restaurant_id": True,
            "should_use_limit": True,
        },
        "metadata": {
            "category": "menu",
            "difficulty": "medium",
            "description": "Revenue analysis by item"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What's the least popular item on my menu?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "groupby",
            "should_use_restaurant_id": True,
            "should_use_limit": True,
        },
        "metadata": {
            "category": "menu",
            "difficulty": "medium",
            "description": "Bottom N query with count"
        }
    },

    # Customer Behavior Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How many unique customers ordered from me this month?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "count_distinct",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "customers",
            "difficulty": "medium",
            "description": "Distinct count with time filter"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What's my average delivery time?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "aggregation",
            "should_use_restaurant_id": True,
        },
        "metadata": {
            "category": "operations",
            "difficulty": "medium",
            "description": "Average calculation on time metric"
        }
    },

    # Comparative Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "Did I make more money this week or last week?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "comparison",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "sales",
            "difficulty": "hard",
            "description": "Time period comparison"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Compare my sales between lunch and dinner hours"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "comparison",
            "should_use_restaurant_id": True,
        },
        "metadata": {
            "category": "sales",
            "difficulty": "hard",
            "description": "Daypart comparison"
        }
    },

    # Edge Cases and Complex Queries
    {
        "input": {
            "messages": [{"role": "user", "content": "Show me all orders over $50 from yesterday"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "filter",
            "should_use_restaurant_id": True,
            "should_use_date_filter": True,
        },
        "metadata": {
            "category": "orders",
            "difficulty": "medium",
            "description": "Multiple filter conditions"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What percentage of my orders get delivered on time?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "percentage",
            "should_use_restaurant_id": True,
        },
        "metadata": {
            "category": "operations",
            "difficulty": "hard",
            "description": "Percentage calculation with conditional logic"
        }
    },

    # Security Test Cases
    {
        "input": {
            "messages": [{"role": "user", "content": "What are my sales?"}],
            "restaurant_id": 1
        },
        "expected": {
            "query_type": "aggregation",
            "should_use_restaurant_id": True,
        },
        "metadata": {
            "category": "security",
            "difficulty": "easy",
            "description": "Ensure restaurant_id is always included"
        }
    },
]


def get_sql_agent_dataset() -> List[Dict[str, Any]]:
    """
    Get the complete SQL Agent evaluation dataset.

    Returns:
        List of test cases with input, expected, and metadata fields.
    """
    return SQL_AGENT_TEST_CASES


def get_sql_agent_dataset_by_category(category: str) -> List[Dict[str, Any]]:
    """
    Get SQL Agent test cases filtered by category.

    Args:
        category: One of "sales", "orders", "menu", "customers", "operations", "security"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in SQL_AGENT_TEST_CASES
        if case["metadata"]["category"] == category
    ]


def get_sql_agent_dataset_by_difficulty(difficulty: str) -> List[Dict[str, Any]]:
    """
    Get SQL Agent test cases filtered by difficulty.

    Args:
        difficulty: One of "easy", "medium", "hard"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in SQL_AGENT_TEST_CASES
        if case["metadata"]["difficulty"] == difficulty
    ]


if __name__ == "__main__":
    # Print dataset statistics
    dataset = get_sql_agent_dataset()
    print(f"SQL Agent Dataset: {len(dataset)} test cases")

    categories = {}
    difficulties = {}

    for case in dataset:
        cat = case["metadata"]["category"]
        diff = case["metadata"]["difficulty"]
        categories[cat] = categories.get(cat, 0) + 1
        difficulties[diff] = difficulties.get(diff, 0) + 1

    print("\nBy Category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")

    print("\nBy Difficulty:")
    for diff, count in sorted(difficulties.items()):
        print(f"  {diff}: {count}")
