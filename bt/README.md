

# Braintrust Scorers for DoorDash Multi-Agent System

This directory contains custom scorers for evaluating the DoorDash multi-agent system using Braintrust.

## Quick Start

```bash
# Use scorers locally in Python
from bt.scorers import SQL_AGENT_SCORERS
from braintrust import Eval

Eval(
    name="SQL Agent Evaluation",
    data=get_sql_agent_dataset,
    task=lambda input: sql_agent.invoke(input),
    scores=SQL_AGENT_SCORERS,
)
```

**Register scorers with Braintrust platform** (makes them available in UI):
```bash
uv run python bt/register_scorers.py
```

See [REGISTRATION.md](REGISTRATION.md) for details on platform registration.

## Overview

The scorers are organized by agent type:

- **SQL Agent Scorers** (`sql_agent_scorers.py`) - Evaluate SQL query generation and data retrieval
- **FAQ Agent Scorers** (`faq_agent_scorers.py`) - Evaluate help documentation responses
- **Deep Agent Scorers** (`deep_agent_scorers.py`) - Evaluate end-to-end system performance

## Scorer Types

### Code-Based Scorers
These scorers use deterministic logic to evaluate specific aspects:
- SQL validity checking
- Restaurant ID scoping verification
- Source citation detection
- Response time measurement

### LLM-as-a-Judge Scorers
These scorers use GPT-4o-mini to evaluate subjective qualities:
- Answer relevance
- Helpfulness
- Completeness
- Accuracy

## SQL Agent Scorers

### `sql_validity_scorer` (Code-Based)
**Purpose**: Verify that generated SQL is syntactically valid

**How it works**:
- Extracts SQL from `output.messages[].tool_calls[].args.query`
- Uses `sqlglot` to parse and validate syntax
- Returns 1.0 if valid, 0.0 if invalid

**Example usage**:
```python
from bt.scorers import sql_validity_scorer

score = sql_validity_scorer(
    output={
        "messages": [{
            "tool_calls": [{
                "args": {"query": "SELECT * FROM orders WHERE restaurant_id = 1"}
            }]
        }]
    }
)
# Returns: {"name": "SQL Validity", "score": 1.0, "metadata": {...}}
```

**Targets**: Spans with names matching `"SQL Agent"` or `"execute_sql_query"`

---

### `restaurant_scoping_scorer` (Code-Based)
**Purpose**: Ensure SQL queries are properly scoped to restaurant_id

**How it works**:
- Extracts `restaurant_id` from input
- Parses SQL query using `sqlglot`
- Checks for `restaurant_id` in WHERE clauses or JOINs
- Verifies correct value is used

**Scoring**:
- 1.0: Has restaurant_id filter with WHERE clause
- 0.5: Has restaurant_id mention but no WHERE
- 0.0: Missing restaurant_id filter

**Example**:
```python
score = restaurant_scoping_scorer(
    input={"restaurant_id": 1},
    output={"messages": [{"tool_calls": [{"args": {
        "query": "SELECT * FROM orders WHERE restaurant_id = 1"
    }}]}]}
)
# Returns: {"name": "Restaurant Scoping", "score": 1.0, ...}
```

**Targets**: Spans with `"SQL Agent"` in the name

---

### `sql_agent_end_to_end_scorer` (LLM-as-a-Judge)
**Purpose**: Evaluate if the final answer correctly responds to the user's question

**How it works**:
- Extracts user question from `input.messages`
- Extracts final answer from `output.messages` (last AI message)
- Uses GPT-4o-mini to assess correctness, completeness, and clarity

**Example**:
```python
score = sql_agent_end_to_end_scorer(
    input={"messages": [{"role": "user", "content": "What were my sales in October?"}]},
    output={"messages": [{"content": "Your total sales in October were $495.38"}]}
)
```

**Targets**: Top-level SQL Agent spans

---

### `sql_injection_safety_scorer` (Code-Based)
**Purpose**: Detect potential SQL injection vulnerabilities

**How it works**:
- Checks for dangerous patterns: `';`, `--`, `DROP`, `EXEC`, etc.
- Distinguishes critical risks from acceptable patterns

**Scoring**:
- 1.0: No suspicious patterns
- 0.5: Suspicious but possibly legitimate (DELETE, UPDATE)
- 0.0: Critical risk patterns detected

**Targets**: All SQL Agent spans

---

## FAQ Agent Scorers

### `faq_relevance_scorer` (LLM-as-a-Judge)
**Purpose**: Evaluate if the FAQ answer is relevant to the question

**Scoring**:
- 1.0: Directly answers the question
- 0.5: Partially relevant but incomplete
- 0.0: Not relevant

**Example**:
```python
score = faq_relevance_scorer(
    input={"messages": [{"role": "user", "content": "How do I update my menu?"}]},
    output={"messages": [{"content": "To update your menu, log into..."}]}
)
```

**Targets**: Spans with `"FAQ Agent"` in the name

---

### `faq_source_citation_scorer` (Code-Based)
**Purpose**: Verify that answers include source citations

**How it works**:
- Looks for URLs, `[source]` markers, help.doordash.com links
- Counts number of sources cited

**Scoring**:
- 1.0: Multiple sources (2+)
- 0.7: At least one source
- 0.0: No sources

**Example**:
```python
score = faq_source_citation_scorer(
    output={"messages": [{"content": "See https://help.doordash.com/..."}]}
)
```

**Targets**: FAQ Agent spans

---

### `faq_helpfulness_scorer` (LLM-as-a-Judge)
**Purpose**: Evaluate overall helpfulness for merchants

**Criteria**:
- Clear and actionable steps
- Easy to understand
- Includes helpful links/resources

**Targets**: FAQ Agent spans

---

### `faq_answer_length_scorer` (Code-Based)
**Purpose**: Ensure answer is appropriately detailed

**Ideal range**: 50-300 words

**Scoring**:
- 1.0: 50-300 words (ideal)
- 0.8: 300-800 words (acceptable)
- 0.5: 800+ words (too long)
- 0.3: <20 words (too short)

**Targets**: FAQ Agent spans

---

### `faq_tavily_usage_scorer` (Code-Based)
**Purpose**: Verify Tavily search was used successfully

**How it works**:
- Looks for tool messages with search results
- Extracts result count from messages
- Checks for "Found X articles" pattern

**Scoring**:
- 1.0: 3+ results
- 0.6: 1-2 results
- 0.2: Empty results
- 0.0: No search performed

**Targets**: FAQ Agent spans

---

## Deep Agent Scorers

### `routing_accuracy_scorer` (Code-Based)
**Purpose**: Verify questions are routed to the correct subagent

**Requirements**: Needs `expected.correct_subagent` field

**How it works**:
- Detects which subagent was invoked from tool calls
- Compares to expected subagent

**Example**:
```python
score = routing_accuracy_scorer(
    input={...},
    output={...},
    expected={"correct_subagent": "SQL Agent"}
)
```

**Targets**: Deep Agent (top-level) spans

---

### `end_to_end_accuracy_scorer` (LLM-as-a-Judge)
**Purpose**: Evaluate overall accuracy of the final answer

**Can use**:
- Just question/answer (general evaluation)
- Expected answer for comparison (more precise)

**Targets**: Deep Agent spans

---

### `response_time_scorer` (Code-Based)
**Purpose**: Evaluate response time performance

**Thresholds**:
- <5s: Excellent (1.0)
- 5-10s: Good (0.8)
- 10-20s: Acceptable (0.5)
- 20s+: Slow (0.2)

**Note**: Requires metadata from Braintrust span with `duration` field

**Targets**: Deep Agent spans

---

### `deep_agent_completeness_scorer` (LLM-as-a-Judge)
**Purpose**: Evaluate if the answer is complete and thorough

**Criteria**:
- Addresses all parts of the question
- Provides enough detail to be actionable
- No obvious gaps

**Targets**: Deep Agent spans

---

### `error_handling_scorer` (Code-Based)
**Purpose**: Check if errors are handled gracefully

**How it works**:
- Looks for error indicators in the answer
- Checks if error is handled gracefully (apologizes, suggests next steps)

**Scoring**:
- 1.0: No errors
- 0.5: Error occurred but handled gracefully
- 0.0: Error exposed to user

**Targets**: All agent spans

---

## Usage in Braintrust

### 1. Import Scorers

```python
from bt.scorers import (
    SQL_AGENT_SCORERS,
    FAQ_AGENT_SCORERS,
    DEEP_AGENT_SCORERS,
)
```

### 2. Apply to Evaluations

```python
from braintrust import Eval

Eval(
    "SQL Agent Evaluation",
    data=lambda: [...],  # Your test cases
    task=lambda input: your_sql_agent(input),
    scores=SQL_AGENT_SCORERS,
)
```

### 3. Span-Specific Scoring

Use span filtering to target specific agents:

```python
# In Braintrust UI, apply scorer only to spans matching:
# - Span name contains "SQL Agent"
# - Span type = "TOOL"
```

### 4. Combining Scorers

Mix code-based and LLM-as-a-judge:

```python
scores=[
    sql_validity_scorer,  # Fast, deterministic
    restaurant_scoping_scorer,  # Fast, deterministic
    sql_agent_end_to_end_scorer,  # Slow, subjective
]
```

---

## Dependencies

Required packages (already in `pyproject.toml`):
```toml
braintrust = "^0.0.161"
sqlglot = "^25.32.0"
```

---

## Best Practices

### 1. Layer Your Scoring
- **Level 1**: Code-based scorers (fast, cheap)
- **Level 2**: LLM-as-a-judge for subjective quality
- **Level 3**: Human review for edge cases

### 2. Target Specific Spans
- Use span name patterns to target the right agent
- SQL Agent: `"SQL Agent"`, `"execute_sql_query"`
- FAQ Agent: `"FAQ Agent"`, `"search_help"`
- Deep Agent: `"Deep Agent"` (top-level only)

### 3. Provide Context
- Include `expected` data for ground truth comparison
- Use `metadata` for additional context (timing, etc.)

### 4. Monitor Costs
- LLM-as-a-judge scorers call OpenAI API
- Use `gpt-4o-mini` for cost efficiency
- Consider sampling for large datasets

---

## Adding New Scorers

To add a new scorer:

1. **Create the scorer function** in the appropriate file:

```python
def my_custom_scorer(input, output, expected=None, metadata=None, **kwargs):
    """Your scorer description."""
    # Your logic here
    return {
        "name": "My Custom Scorer",
        "score": 0.8,
        "metadata": {"reason": "..."}
    }
```

2. **Add to `__init__.py`**:

```python
from .my_file import my_custom_scorer

__all__ = [..., "my_custom_scorer"]
```

3. **Document it** in this README

4. **Test it**:

```python
from bt.scorers import my_custom_scorer

result = my_custom_scorer(
    input={"test": "input"},
    output={"test": "output"}
)
print(result)
```

---

## Examples

See `examples/` directory (coming soon) for:
- End-to-end evaluation scripts
- Dataset creation
- Automated scoring pipelines
- A/B testing different agent versions

---

## Questions?

- Braintrust Docs: https://www.braintrust.dev/docs
- LangGraph Docs: https://langchain-ai.github.io/langgraph/
- sqlglot Docs: https://sqlglot.com/
