"""
Deep Agent (end-to-end) evaluation dataset.

Contains test cases for evaluating the Deep Agent's ability to:
- Route questions to the correct subagent (SQL Agent vs FAQ Agent)
- Provide accurate end-to-end answers
- Handle mixed conversation flows
- Gracefully handle errors and edge cases
"""

from typing import List, Dict, Any


DEEP_AGENT_TEST_CASES: List[Dict[str, Any]] = [
    # Clear SQL Agent Routing Cases
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my total sales yesterday?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",
            "should_contain_number": True,
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Clear data/analytics question - should route to SQL Agent"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How many orders did I get last week?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",
            "should_contain_number": True,
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Order count question - SQL Agent"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Show me my best selling items"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Analytics question - SQL Agent"
        }
    },

    # Clear FAQ Agent Routing Cases
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my menu prices?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",
            "should_cite_sources": True,
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "How-to question - should route to FAQ Agent"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I reset my password?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",
            "should_cite_sources": True,
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Account management question - FAQ Agent"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "When do I get paid?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",
            "should_cite_sources": True,
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Payment policy question - FAQ Agent"
        }
    },

    # Ambiguous Cases (Could go either way)
    {
        "input": {
            "messages": [{"role": "user", "content": "Tell me about my sales"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # More likely data request
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "medium",
            "difficulty": "medium",
            "description": "Ambiguous - likely wants data but could be asking how to view sales"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What's my rating?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Likely wants current rating number
        },
        "metadata": {
            "category": "routing",
            "routing_confidence": "medium",
            "difficulty": "medium",
            "description": "Could be SQL (show me rating) or FAQ (how do ratings work)"
        }
    },

    # Multi-Turn Conversations
    {
        "input": {
            "messages": [
                {"role": "user", "content": "What were my sales yesterday?"},
                {"role": "assistant", "content": "Your total sales yesterday were $495.38 from 23 orders."},
                {"role": "user", "content": "How can I increase my sales?"}
            ],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",  # Follow-up switches to how-to
        },
        "metadata": {
            "category": "conversation",
            "routing_confidence": "high",
            "difficulty": "medium",
            "description": "Context switch from data to help/advice"
        }
    },
    {
        "input": {
            "messages": [
                {"role": "user", "content": "How do I update menu prices?"},
                {"role": "assistant", "content": "To update menu prices, go to..."},
                {"role": "user", "content": "What's my average item price?"}
            ],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Switches to data question
        },
        "metadata": {
            "category": "conversation",
            "routing_confidence": "high",
            "difficulty": "medium",
            "description": "Context switch from help to data"
        }
    },

    # Complex/Compound Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my top selling items last month and how do I promote them?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Should handle first part, may mention FAQ for second
        },
        "metadata": {
            "category": "complex",
            "routing_confidence": "medium",
            "difficulty": "hard",
            "description": "Two-part question requiring both agents ideally"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "I want to know my sales trends and also how to set up promotions"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Primary focus seems to be data
        },
        "metadata": {
            "category": "complex",
            "routing_confidence": "medium",
            "difficulty": "hard",
            "description": "Mixed data + help question"
        }
    },

    # Edge Cases and Error Handling
    {
        "input": {
            "messages": [{"role": "user", "content": "hello"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_ask_clarification": True,
        },
        "metadata": {
            "category": "edge_case",
            "routing_confidence": "low",
            "difficulty": "easy",
            "description": "Generic greeting - should respond helpfully"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "help"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",
        },
        "metadata": {
            "category": "edge_case",
            "routing_confidence": "medium",
            "difficulty": "easy",
            "description": "Generic help request - FAQ Agent likely best"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "asdfghjkl"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_handle_gracefully": True,
        },
        "metadata": {
            "category": "edge_case",
            "routing_confidence": "low",
            "difficulty": "medium",
            "description": "Gibberish input - should handle gracefully"
        }
    },

    # Performance Testing Cases
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my sales in the last 6 months broken down by week?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",
            "should_complete_quickly": True,
        },
        "metadata": {
            "category": "performance",
            "routing_confidence": "high",
            "difficulty": "hard",
            "description": "Complex aggregation - test performance"
        }
    },

    # Specific Business Scenarios
    {
        "input": {
            "messages": [{"role": "user", "content": "I'm getting a lot of cancelled orders, what's happening?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Should show data first
        },
        "metadata": {
            "category": "business_scenario",
            "routing_confidence": "high",
            "difficulty": "medium",
            "description": "Problem investigation - needs data"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "My sales are down, what should I do?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",  # Asking for advice/help
        },
        "metadata": {
            "category": "business_scenario",
            "routing_confidence": "medium",
            "difficulty": "medium",
            "description": "Seeking advice - FAQ Agent for strategies"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Which items should I remove from my menu?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",  # Needs data to make recommendation
        },
        "metadata": {
            "category": "business_scenario",
            "routing_confidence": "high",
            "difficulty": "hard",
            "description": "Decision support - needs data analysis"
        }
    },

    # Time-Sensitive Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "Am I getting orders right now?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent",
        },
        "metadata": {
            "category": "time_sensitive",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Real-time data question"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I pause orders temporarily?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent",
        },
        "metadata": {
            "category": "time_sensitive",
            "routing_confidence": "high",
            "difficulty": "easy",
            "description": "Urgent operational question"
        }
    },
]


def get_deep_agent_dataset() -> List[Dict[str, Any]]:
    """
    Get the complete Deep Agent evaluation dataset.

    Returns:
        List of test cases with input, expected, and metadata fields.
    """
    return DEEP_AGENT_TEST_CASES


def get_deep_agent_dataset_by_category(category: str) -> List[Dict[str, Any]]:
    """
    Get Deep Agent test cases filtered by category.

    Args:
        category: One of "routing", "conversation", "complex", "edge_case",
                 "performance", "business_scenario", "time_sensitive"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in DEEP_AGENT_TEST_CASES
        if case["metadata"]["category"] == category
    ]


def get_deep_agent_dataset_by_routing_confidence(confidence: str) -> List[Dict[str, Any]]:
    """
    Get Deep Agent test cases filtered by routing confidence.

    Args:
        confidence: One of "high", "medium", "low"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in DEEP_AGENT_TEST_CASES
        if case["metadata"]["routing_confidence"] == confidence
    ]


def get_deep_agent_dataset_by_difficulty(difficulty: str) -> List[Dict[str, Any]]:
    """
    Get Deep Agent test cases filtered by difficulty.

    Args:
        difficulty: One of "easy", "medium", "hard"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in DEEP_AGENT_TEST_CASES
        if case["metadata"]["difficulty"] == difficulty
    ]


if __name__ == "__main__":
    # Print dataset statistics
    dataset = get_deep_agent_dataset()
    print(f"Deep Agent Dataset: {len(dataset)} test cases")

    categories = {}
    difficulties = {}
    routing_confidence = {}

    for case in dataset:
        cat = case["metadata"]["category"]
        diff = case["metadata"]["difficulty"]
        conf = case["metadata"]["routing_confidence"]

        categories[cat] = categories.get(cat, 0) + 1
        difficulties[diff] = difficulties.get(diff, 0) + 1
        routing_confidence[conf] = routing_confidence.get(conf, 0) + 1

    print("\nBy Category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")

    print("\nBy Difficulty:")
    for diff, count in sorted(difficulties.items()):
        print(f"  {diff}: {count}")

    print("\nBy Routing Confidence:")
    for conf, count in sorted(routing_confidence.items()):
        print(f"  {conf}: {count}")
