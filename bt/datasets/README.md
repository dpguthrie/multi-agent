# Braintrust Evaluation Datasets

This directory contains curated test datasets for evaluating the DoorDash Multi-Agent System. Each dataset is designed to comprehensively test specific agent capabilities with realistic merchant questions.

## Overview

| Dataset | Test Cases | Categories | Purpose |
|---------|-----------|-----------|---------|
| **SQL Agent** | 17 cases | Sales, Orders, Menu, Customers, Operations, Security | Test data query generation and analytics |
| **FAQ Agent** | 27 cases | Account, Menu, Operations, Orders, Financials, Technology, Marketing, Support | Test help documentation search and assistance |
| **Deep Agent** | 24 cases | Routing, Conversation, Complex, Edge Cases, Performance | Test end-to-end routing and orchestration |

## Quick Start

### Upload Datasets to Braintrust

First, upload your datasets to the Braintrust platform:

```bash
# Upload all datasets
uv run python bt/upload_datasets.py

# Upload specific dataset
uv run python bt/upload_datasets.py --dataset sql
uv run python bt/upload_datasets.py --dataset faq
uv run python bt/upload_datasets.py --dataset deep
```

This makes datasets available in the Braintrust UI and across your team.

### Use Datasets in Python

```python
from bt.datasets import (
    get_sql_agent_dataset,
    get_faq_agent_dataset,
    get_deep_agent_dataset,
)
from braintrust import Eval
from bt.scorers import SQL_AGENT_SCORERS

# Run evaluation
Eval(
    name="SQL Agent Evaluation",
    data=get_sql_agent_dataset,
    task=lambda input: sql_agent.invoke(input),
    scores=SQL_AGENT_SCORERS,
)
```

## Dataset Details

### SQL Agent Dataset

**Purpose**: Evaluate the SQL Agent's ability to generate valid, scoped SQL queries and provide accurate analytics.

**Categories**:
- `sales` (5 cases): Revenue, totals, averages
- `orders` (3 cases): Order counts, status filters, time analysis
- `menu` (3 cases): Top/bottom sellers, revenue by item
- `customers` (1 case): Unique customer counts
- `operations` (2 cases): Delivery times, performance metrics
- `security` (1 case): Restaurant scoping verification

**Difficulty Levels**:
- `easy` (5 cases): Simple aggregations, basic counts
- `medium` (8 cases): Filters, time ranges, grouping
- `hard` (4 cases): Comparisons, percentages, complex logic

**Key Test Scenarios**:
```python
# Sales aggregation with time filter
{
    "input": {
        "messages": [{"role": "user", "content": "What were my total sales last month?"}],
        "restaurant_id": 1
    },
    "expected": {
        "query_type": "aggregation",
        "should_use_restaurant_id": True,
        "should_use_date_filter": True,
    }
}

# Top N query
{
    "input": {
        "messages": [{"role": "user", "content": "What are my top 5 selling items?"}],
        "restaurant_id": 1
    },
    "expected": {
        "query_type": "groupby",
        "should_use_restaurant_id": True,
        "should_use_limit": True,
    }
}
```

**Scorers to Use**:
- `sql_validity_scorer` - Check SQL syntax
- `restaurant_scoping_scorer` - Verify restaurant_id filtering
- `sql_agent_end_to_end_scorer` - LLM-as-a-judge for accuracy
- `sql_injection_safety_scorer` - Security check

### FAQ Agent Dataset

**Purpose**: Evaluate the FAQ Agent's ability to search help documentation and provide relevant, cited answers.

**Categories**:
- `account` (2 cases): Password, profile management
- `menu` (4 cases): Item management, pricing, modifiers
- `operations` (3 cases): Hours, closures, availability
- `orders` (3 cases): Cancellations, fulfillment, customer contact
- `financials` (3 cases): Payments, banking, fees
- `technology` (3 cases): Tablet setup, troubleshooting, integrations
- `marketing` (2 cases): Promotions, DashPass
- `customer_service` (2 cases): Reviews, ratings
- `support` (3 cases): Contact information, help resources

**Difficulty Levels**:
- `easy` (12 cases): Straightforward how-to questions
- `medium` (13 cases): Configuration, troubleshooting
- `hard` (2 cases): Complex workflows, multi-step processes

**Key Test Scenarios**:
```python
# Basic how-to question
{
    "input": {
        "messages": [{"role": "user", "content": "How do I update my menu prices?"}],
        "restaurant_id": 1
    },
    "expected": {
        "should_search": True,
        "should_cite_sources": True,
        "topic": "menu_management",
    }
}

# Multi-part workflow
{
    "input": {
        "messages": [{"role": "user", "content": "I want to add a new item, set it as a limited time offer, and promote it with a discount. How do I do all of this?"}],
        "restaurant_id": 1
    },
    "expected": {
        "should_search": True,
        "should_cite_sources": True,
        "topic": "multi_part",
    }
}
```

**Scorers to Use**:
- `faq_relevance_scorer` - LLM-as-a-judge for relevance
- `faq_source_citation_scorer` - Check for URL citations
- `faq_helpfulness_scorer` - LLM-as-a-judge for helpfulness
- `faq_answer_length_scorer` - Verify appropriate detail level
- `faq_tavily_usage_scorer` - Confirm search was used

### Deep Agent Dataset

**Purpose**: Evaluate the Deep Agent's routing logic, conversation handling, and end-to-end orchestration.

**Categories**:
- `routing` (8 cases): Clear SQL/FAQ routing decisions
- `conversation` (2 cases): Multi-turn context switches
- `complex` (2 cases): Compound questions requiring multiple agents
- `edge_case` (3 cases): Greetings, gibberish, vague requests
- `performance` (1 case): Complex queries testing speed
- `business_scenario` (3 cases): Real-world problem-solving
- `time_sensitive` (2 cases): Urgent operational questions

**Routing Confidence**:
- `high` (15 cases): Clear SQL or FAQ questions
- `medium` (7 cases): Ambiguous or compound questions
- `low` (2 cases): Generic/unclear requests

**Difficulty Levels**:
- `easy` (11 cases): Single-turn, clear intent
- `medium` (9 cases): Multi-turn or ambiguous
- `hard` (4 cases): Complex, compound, or decision-support

**Key Test Scenarios**:
```python
# Clear routing to SQL Agent
{
    "input": {
        "messages": [{"role": "user", "content": "What were my total sales yesterday?"}],
        "restaurant_id": 1
    },
    "expected": {
        "correct_subagent": "SQL Agent",
        "should_contain_number": True,
    }
}

# Context switch in conversation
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
        "correct_subagent": "FAQ Agent",  # Switches from data to advice
    }
}

# Compound question
{
    "input": {
        "messages": [{"role": "user", "content": "What were my top selling items last month and how do I promote them?"}],
        "restaurant_id": 1
    },
    "expected": {
        "correct_subagent": "SQL Agent",  # Should handle data part first
    }
}
```

**Scorers to Use**:
- `routing_accuracy_scorer` - Verify correct subagent invocation
- `end_to_end_accuracy_scorer` - LLM-as-a-judge for overall accuracy
- `response_time_scorer` - Performance evaluation
- `deep_agent_completeness_scorer` - LLM-as-a-judge for thoroughness
- `error_handling_scorer` - Check graceful error handling

## Filtering Datasets

All datasets support filtering by category and difficulty:

```python
from bt.datasets import (
    get_sql_agent_dataset_by_category,
    get_sql_agent_dataset_by_difficulty,
    get_faq_agent_dataset_by_category,
    get_deep_agent_dataset_by_routing_confidence,
)

# Get only sales-related SQL cases
sales_cases = get_sql_agent_dataset_by_category("sales")

# Get only hard difficulty cases
hard_cases = get_sql_agent_dataset_by_difficulty("hard")

# Get only menu-related FAQ cases
menu_faq_cases = get_faq_agent_dataset_by_category("menu")

# Get only high-confidence routing cases
clear_routing = get_deep_agent_dataset_by_routing_confidence("high")
```

## Using Datasets with Braintrust Eval

### Example 1: SQL Agent Evaluation

```python
from braintrust import Eval
from bt.datasets import get_sql_agent_dataset
from bt.scorers import SQL_AGENT_SCORERS
from src.agents.sql import get_sql_agent

def run_sql_agent_eval():
    agent = get_sql_agent()

    result = Eval(
        name="SQL Agent - Full Dataset",
        data=get_sql_agent_dataset,
        task=lambda input: agent.invoke(input),
        scores=SQL_AGENT_SCORERS,
    )

    print(f"Results: {result.url}")

if __name__ == "__main__":
    run_sql_agent_eval()
```

### Example 2: FAQ Agent with Category Filtering

```python
from braintrust import Eval
from bt.datasets import get_faq_agent_dataset_by_category
from bt.scorers import FAQ_AGENT_SCORERS
from src.agents.faq import get_faq_agent

def run_menu_faq_eval():
    agent = get_faq_agent()

    # Only test menu-related questions
    result = Eval(
        name="FAQ Agent - Menu Questions",
        data=lambda: get_faq_agent_dataset_by_category("menu"),
        task=lambda input: agent.invoke(input),
        scores=FAQ_AGENT_SCORERS,
    )

    print(f"Results: {result.url}")
```

### Example 3: Deep Agent Routing Evaluation

```python
from braintrust import Eval
from bt.datasets import get_deep_agent_dataset_by_category
from bt.scorers import routing_accuracy_scorer, end_to_end_accuracy_scorer
from src.agents.deep_agent import get_deep_agent

def run_routing_eval():
    agent = get_deep_agent()

    # Focus on routing accuracy
    result = Eval(
        name="Deep Agent - Routing Accuracy",
        data=lambda: get_deep_agent_dataset_by_category("routing"),
        task=lambda input: agent.invoke(input),
        scores=[routing_accuracy_scorer, end_to_end_accuracy_scorer],
    )

    print(f"Results: {result.url}")
```

## Dataset Statistics

Run the dataset files directly to see statistics:

```bash
uv run python bt/datasets/sql_agent_dataset.py
```

Output:
```
SQL Agent Dataset: 17 test cases

By Category:
  customers: 1
  menu: 3
  operations: 2
  orders: 3
  sales: 5
  security: 1

By Difficulty:
  easy: 5
  hard: 4
  medium: 8
```

## Extending Datasets

To add new test cases:

1. Add cases to the appropriate `*_TEST_CASES` list
2. Follow the existing structure with `input`, `expected`, and `metadata` fields
3. Update category counts in this README
4. Run the dataset file to verify statistics

Example:
```python
# In sql_agent_dataset.py
SQL_AGENT_TEST_CASES.append({
    "input": {
        "messages": [{"role": "user", "content": "Your new question"}],
        "restaurant_id": 1
    },
    "expected": {
        "query_type": "aggregation",
        "should_use_restaurant_id": True,
    },
    "metadata": {
        "category": "sales",
        "difficulty": "medium",
        "description": "Brief description of test case"
    }
})
```

## Best Practices

1. **Start with Category Filtering**: Test one category at a time during development
2. **Use Difficulty Levels**: Start with easy cases, progress to hard
3. **Combine with Appropriate Scorers**: Match dataset to relevant scorers
4. **Monitor Performance**: Track response times especially for hard cases
5. **Iterate on Failures**: Use failing cases to improve agent prompts
6. **Add Real User Questions**: Incorporate actual merchant queries over time

## Using Uploaded Datasets

Once uploaded to Braintrust, you can use datasets in multiple ways:

### In Braintrust UI

1. Navigate to your project: `https://www.braintrust.dev/app/doordash-multi-agent`
2. Go to "Datasets" tab
3. Select a dataset to view test cases
4. Use in experiments and evaluations

### In Python Eval

```python
from braintrust import Eval, load_dataset

# Load dataset from Braintrust
dataset = load_dataset("SQL Agent Evaluation")

# Use in evaluation
Eval(
    name="SQL Agent - From Braintrust",
    data=dataset,  # Use uploaded dataset
    task=lambda input: sql_agent.invoke(input),
    scores=SQL_AGENT_SCORERS,
)
```

### With Braintrust CLI

```bash
# Run evaluation using uploaded dataset
braintrust eval \
  --project doordash-multi-agent \
  --dataset "SQL Agent Evaluation" \
  --scorer sql-validity \
  --scorer restaurant-scoping
```

## Dataset Versioning

Datasets are versioned with the project. When making significant changes:
- Update test case counts in this README
- Document breaking changes in expected fields
- Consider creating separate datasets for A/B testing
- Re-upload datasets to Braintrust: `uv run python bt/upload_datasets.py`

## Related Documentation

- [Scorer Documentation](../README.md) - Details on all available scorers
- [Usage Guide](../USAGE.md) - How to use scorers with datasets
- [Upload Script](../upload_datasets.py) - Upload datasets to Braintrust
- [Project README](../../README.md) - Overall project documentation
