# Using the Braintrust Scorers

This guide shows you how to use the Braintrust scorers for evaluating the DoorDash multi-agent system.

## Quick Start

```python
from bt.scorers import (
    # Collections
    SQL_AGENT_SCORERS,
    FAQ_AGENT_SCORERS,
    DEEP_AGENT_SCORERS,
    ALL_SCORERS,

    # Individual scorers
    sql_validity_scorer,
    restaurant_scoping_scorer,
    faq_relevance_scorer,
    routing_accuracy_scorer,
)
```

## Running Evaluations with Braintrust

### Example 1: Evaluating SQL Agent

```python
from braintrust import Eval
from bt.scorers import SQL_AGENT_SCORERS
from src.agents.sql import get_sql_agent

# Create your test dataset
test_cases = [
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my total sales last month?"}],
            "restaurant_id": 1
        },
        "expected": {
            "contains_restaurant_id": True
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How many orders did I get yesterday?"}],
            "restaurant_id": 1
        },
        "expected": {
            "contains_restaurant_id": True
        }
    }
]

# Run the evaluation
eval_result = Eval(
    name="SQL Agent Evaluation",
    data=lambda: test_cases,
    task=lambda input: get_sql_agent().invoke(input),
    scores=SQL_AGENT_SCORERS,  # Use all SQL Agent scorers
)
```

### Example 2: Evaluating Deep Agent with Routing

```python
from braintrust import Eval
from bt.scorers import routing_accuracy_scorer, end_to_end_accuracy_scorer
from src.agents.deep_agent import get_deep_agent

test_cases = [
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my sales in October?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent"  # routing_accuracy_scorer uses this
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my menu?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent"  # routing_accuracy_scorer uses this
        }
    }
]

eval_result = Eval(
    name="Deep Agent Routing",
    data=lambda: test_cases,
    task=lambda input: get_deep_agent().invoke(input),
    scores=[routing_accuracy_scorer, end_to_end_accuracy_scorer],
)
```

### Example 3: Using Individual Scorers

```python
from bt.scorers import sql_validity_scorer, restaurant_scoping_scorer

# Test output from your agent
output = {
    "messages": [{
        "tool_calls": [{
            "args": {
                "query": "SELECT SUM(total) FROM orders WHERE restaurant_id = 1"
            }
        }]
    }]
}

input_data = {"restaurant_id": 1}

# Score it
validity_result = sql_validity_scorer(output=output)
print(f"SQL Validity: {validity_result['score']}")  # 1.0 if valid

scoping_result = restaurant_scoping_scorer(input=input_data, output=output)
print(f"Restaurant Scoping: {scoping_result['score']}")  # 1.0 if properly scoped
```

## Understanding Scorer Types

### Code-Based Scorers (Fast, Deterministic)

These scorers use Python code to evaluate specific criteria:

- **sql_validity_scorer**: Parses SQL with sqlglot to check validity
- **restaurant_scoping_scorer**: Checks if restaurant_id is in WHERE clause
- **sql_injection_safety_scorer**: Pattern matching for dangerous SQL
- **faq_source_citation_scorer**: Counts URLs and source citations
- **faq_answer_length_scorer**: Checks word count (ideal: 50-300 words)
- **faq_tavily_usage_scorer**: Verifies Tavily search was used
- **routing_accuracy_scorer**: Detects which subagent was invoked
- **response_time_scorer**: Evaluates performance thresholds
- **error_handling_scorer**: Checks for graceful error messages

### LLM-as-a-Judge Scorers (Slower, Subjective)

These scorers use `autoevals.llm.LLMClassifier` with gpt-4o-mini:

- **sql_agent_end_to_end_scorer**: Evaluates answer correctness
- **faq_relevance_scorer**: Checks if answer addresses question
- **faq_helpfulness_scorer**: Evaluates overall helpfulness
- **end_to_end_accuracy_scorer**: Checks factual correctness
- **deep_agent_completeness_scorer**: Evaluates answer thoroughness

## Scorer Collections

For convenience, scorers are grouped by agent type:

```python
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
    faq_answer_length_scorer,
    faq_tavily_usage_scorer,
]

DEEP_AGENT_SCORERS = [
    routing_accuracy_scorer,
    end_to_end_accuracy_scorer,
    response_time_scorer,
    deep_agent_completeness_scorer,
    error_handling_scorer,
]

ALL_SCORERS = SQL_AGENT_SCORERS + FAQ_AGENT_SCORERS + DEEP_AGENT_SCORERS
```

## Best Practices

### 1. Layer Your Scoring Strategy

```python
# Phase 1: Fast code-based scorers (run on all data)
fast_scorers = [
    sql_validity_scorer,
    restaurant_scoping_scorer,
    sql_injection_safety_scorer,
]

# Phase 2: LLM-as-a-judge (run on subset or failures)
llm_scorers = [
    sql_agent_end_to_end_scorer,
]

# Use fast scorers first to filter, then LLM scorers for quality
```

### 2. Target Specific Spans

When using Braintrust UI, you can apply scorers to specific span types:

- SQL Agent scorers → Spans with `"SQL Agent"` in name
- FAQ Agent scorers → Spans with `"FAQ Agent"` in name
- Deep Agent scorers → Top-level spans only

### 3. Provide Context for Better Scoring

```python
test_case = {
    "input": {
        "messages": [{"role": "user", "content": "What were my sales?"}],
        "restaurant_id": 1
    },
    "expected": {
        "correct_subagent": "SQL Agent",  # For routing_accuracy_scorer
        "answer": "Your sales were $495.38"  # For end_to_end_accuracy_scorer
    }
}
```

### 4. Monitor LLM-as-a-Judge Costs

LLM-based scorers call OpenAI API (gpt-4o-mini):
- Cost: ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens
- Use sampling for large datasets
- Cache results when possible

## Testing Your Scorers

Run the test suite to verify everything works:

```bash
uv run python test_scorers.py
```

This tests all code-based scorers without making API calls.

## Example: Complete Evaluation Script

```python
#!/usr/bin/env python3
"""
Complete evaluation script for DoorDash multi-agent system.
"""

from braintrust import Eval, init
from bt.scorers import ALL_SCORERS
from src.agents.deep_agent import get_deep_agent

# Initialize Braintrust
init(project="doordash-multi-agent")

# Create dataset
test_cases = [
    {
        "input": {
            "messages": [{"role": "user", "content": "What were my total sales last month?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "SQL Agent"
        }
    },
    {
        "input": {
            "messages": [{"role": "user", "content": "How do I update my menu prices?"}],
            "restaurant_id": 1
        },
        "expected": {
            "correct_subagent": "FAQ Agent"
        }
    },
]

# Run evaluation
result = Eval(
    name="Deep Agent - Full Evaluation",
    data=lambda: test_cases,
    task=lambda input: get_deep_agent().invoke(input),
    scores=ALL_SCORERS,  # Run all scorers
    metadata={
        "version": "1.0",
        "date": "2024-10-23"
    }
)

print(f"Evaluation complete!")
print(f"View results: {result.url}")
```

## Next Steps

1. **Create your dataset**: Gather test cases with expected outputs
2. **Run evaluations**: Use `Eval()` to score your agent
3. **Analyze results**: View detailed scoring in Braintrust UI
4. **Iterate**: Improve your agent based on scorer feedback
5. **A/B test**: Compare different agent versions

## Questions?

- See [bt/README.md](README.md) for detailed scorer documentation
- Braintrust Docs: https://www.braintrust.dev/docs
- AutoEvals Docs: https://www.braintrust.dev/docs/reference/autoevals
