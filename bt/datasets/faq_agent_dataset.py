"""
FAQ Agent evaluation dataset.

Contains test cases for evaluating the FAQ Agent's ability to:
- Search DoorDash help documentation effectively
- Provide relevant answers to merchant questions
- Cite sources appropriately
- Handle various types of help/support questions
"""

from typing import List, Dict, Any


FAQ_AGENT_TEST_CASES: List[Dict[str, Any]] = [
    # Account & Login Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I reset my password?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "account_management",
        },
        "metadata": {
            "category": "account",
            "difficulty": "easy",
            "description": "Basic account management question"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my restaurant's contact information?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "account_settings",
        },
        "metadata": {
            "category": "account",
            "difficulty": "easy",
            "description": "Profile update question"
        }
    },

    # Menu Management Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I add a new item to my menu?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "menu_management",
        },
        "metadata": {
            "category": "menu",
            "difficulty": "easy",
            "description": "Basic menu editing"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my menu prices?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "menu_management",
        },
        "metadata": {
            "category": "menu",
            "difficulty": "easy",
            "description": "Price update question"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I mark an item as sold out?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "menu_management",
        },
        "metadata": {
            "category": "menu",
            "difficulty": "medium",
            "description": "Inventory management"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Can I create menu modifiers and add-ons?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "menu_management",
        },
        "metadata": {
            "category": "menu",
            "difficulty": "medium",
            "description": "Advanced menu configuration"
        }
    },

    # Hours & Availability Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I change my restaurant hours?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "hours_management",
        },
        "metadata": {
            "category": "operations",
            "difficulty": "easy",
            "description": "Basic hours configuration"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I temporarily close my store?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "hours_management",
        },
        "metadata": {
            "category": "operations",
            "difficulty": "easy",
            "description": "Temporary closure"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Can I set different hours for pickup vs delivery?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "hours_management",
        },
        "metadata": {
            "category": "operations",
            "difficulty": "medium",
            "description": "Advanced hours configuration"
        }
    },

    # Orders & Fulfillment Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I cancel an order?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "order_management",
        },
        "metadata": {
            "category": "orders",
            "difficulty": "easy",
            "description": "Order cancellation"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What should I do if an item is unavailable after the customer orders?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "order_management",
        },
        "metadata": {
            "category": "orders",
            "difficulty": "medium",
            "description": "Order fulfillment issue"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I contact a customer about their order?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "customer_communication",
        },
        "metadata": {
            "category": "orders",
            "difficulty": "medium",
            "description": "Customer communication"
        }
    },

    # Payments & Financials Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "When do I get paid?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "payments",
        },
        "metadata": {
            "category": "financials",
            "difficulty": "easy",
            "description": "Payment schedule question"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my bank account information?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "payments",
        },
        "metadata": {
            "category": "financials",
            "difficulty": "medium",
            "description": "Banking setup"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What fees does DoorDash charge?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "pricing_fees",
        },
        "metadata": {
            "category": "financials",
            "difficulty": "medium",
            "description": "Fee structure question"
        }
    },

    # Tablet & Technology Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I set up the DoorDash tablet?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "tablet_setup",
        },
        "metadata": {
            "category": "technology",
            "difficulty": "medium",
            "description": "Tablet setup and configuration"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "My tablet isn't working, what should I do?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "troubleshooting",
        },
        "metadata": {
            "category": "technology",
            "difficulty": "medium",
            "description": "Technical troubleshooting"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Can I integrate DoorDash with my POS system?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "integrations",
        },
        "metadata": {
            "category": "technology",
            "difficulty": "hard",
            "description": "POS integration question"
        }
    },

    # Promotions & Marketing Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I create a promotion or discount?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "promotions",
        },
        "metadata": {
            "category": "marketing",
            "difficulty": "medium",
            "description": "Promotion creation"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "What is DashPass and how does it work for merchants?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "dashpass",
        },
        "metadata": {
            "category": "marketing",
            "difficulty": "medium",
            "description": "DashPass program explanation"
        }
    },

    # Reviews & Ratings Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I respond to customer reviews?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "reviews",
        },
        "metadata": {
            "category": "customer_service",
            "difficulty": "easy",
            "description": "Review management"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How can I improve my restaurant's rating?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "ratings",
        },
        "metadata": {
            "category": "customer_service",
            "difficulty": "medium",
            "description": "Rating improvement strategies"
        }
    },

    # Support & Contact Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I contact DoorDash support?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "support",
        },
        "metadata": {
            "category": "support",
            "difficulty": "easy",
            "description": "Support contact information"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "Where can I find help resources for merchants?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "support",
        },
        "metadata": {
            "category": "support",
            "difficulty": "easy",
            "description": "Help documentation location"
        }
    },

    # Complex/Multi-Part Questions
    {
        "input": {
            "messages": [{"role": "user", "content": "I want to add a new item, set it as a limited time offer, and promote it with a discount. How do I do all of this?"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "multi_part",
        },
        "metadata": {
            "category": "menu",
            "difficulty": "hard",
            "description": "Multi-step workflow question"
        }
    },

    # Edge Cases
    {
        "input": {
            "messages": [{"role": "user", "content": "help"}],
            "restaurant_id": 1
        },
        "expected": {
            "should_search": True,
            "should_cite_sources": True,
            "topic": "general_help",
        },
        "metadata": {
            "category": "support",
            "difficulty": "easy",
            "description": "Very vague question - should ask for clarification or provide general help"
        }
    },
]


def get_faq_agent_dataset() -> List[Dict[str, Any]]:
    """
    Get the complete FAQ Agent evaluation dataset.

    Returns:
        List of test cases with input, expected, and metadata fields.
    """
    return FAQ_AGENT_TEST_CASES


def get_faq_agent_dataset_by_category(category: str) -> List[Dict[str, Any]]:
    """
    Get FAQ Agent test cases filtered by category.

    Args:
        category: One of "account", "menu", "operations", "orders", "financials",
                 "technology", "marketing", "customer_service", "support"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in FAQ_AGENT_TEST_CASES
        if case["metadata"]["category"] == category
    ]


def get_faq_agent_dataset_by_difficulty(difficulty: str) -> List[Dict[str, Any]]:
    """
    Get FAQ Agent test cases filtered by difficulty.

    Args:
        difficulty: One of "easy", "medium", "hard"

    Returns:
        Filtered list of test cases.
    """
    return [
        case for case in FAQ_AGENT_TEST_CASES
        if case["metadata"]["difficulty"] == difficulty
    ]


if __name__ == "__main__":
    # Print dataset statistics
    dataset = get_faq_agent_dataset()
    print(f"FAQ Agent Dataset: {len(dataset)} test cases")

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
