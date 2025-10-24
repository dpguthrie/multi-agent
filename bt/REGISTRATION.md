# Registering Scorers with Braintrust

This guide explains how to register your scorers with the Braintrust platform, making them available in the UI and across your organization.

## Why Register Scorers?

Registering scorers with Braintrust provides several benefits:

1. **UI Access**: Use scorers directly in the Braintrust web interface
2. **Version Control**: Track scorer versions on the platform
3. **Sharing**: Make scorers available to your entire team
4. **Centralized Management**: Update scorer logic in one place
5. **CLI Support**: Use scorers with `braintrust` CLI commands

## Quick Start

```bash
# Register all scorers with your Braintrust project
uv run python bt/register_scorers.py

# Register to a specific project
uv run python bt/register_scorers.py my-project-name
```

## What Gets Registered

The registration script creates **14 scorers** on the Braintrust platform:

### SQL Agent Scorers (4)

| Slug | Type | Description |
|------|------|-------------|
| `sql-validity` | Code | Validates SQL syntax using sqlglot |
| `restaurant-scoping` | Code | Checks restaurant_id in WHERE clauses |
| `sql-agent-e2e` | LLM | Evaluates answer quality (gpt-4o-mini) |
| `sql-injection-safety` | Code | Detects SQL injection patterns |

### FAQ Agent Scorers (5)

| Slug | Type | Description |
|------|------|-------------|
| `faq-relevance` | LLM | Evaluates answer relevance (gpt-4o-mini) |
| `faq-source-citation` | Code | Checks for URL citations |
| `faq-helpfulness` | LLM | Evaluates helpfulness (gpt-4o-mini) |
| `faq-answer-length` | Code | Validates ideal length (50-300 words) |
| `faq-tavily-usage` | Code | Verifies Tavily search usage |

### Deep Agent Scorers (5)

| Slug | Type | Description |
|------|------|-------------|
| `routing-accuracy` | Code | Verifies correct subagent routing |
| `e2e-accuracy` | LLM | Evaluates overall accuracy (gpt-4o-mini) |
| `response-time` | Code | Checks performance thresholds |
| `answer-completeness` | LLM | Evaluates thoroughness (gpt-4o-mini) |
| `error-handling` | Code | Checks graceful error handling |

## How It Works

### Code-Based Scorers

Code-based scorers use Pydantic models and handler functions:

```python
from pydantic import BaseModel, Field

class SQLValidityInput(BaseModel):
    output: Dict[str, Any] = Field(description="Agent output with SQL query")

def sql_validity_handler(output: Dict[str, Any]) -> float:
    sql = extract_sql_query(output)
    if not sql:
        return 0.0
    try:
        parsed = sqlglot.parse_one(sql, dialect="sqlite")
        return 1.0 if parsed else 0.0
    except Exception:
        return 0.0

project.scorers.create(
    name="SQL Validity",
    slug="sql-validity",
    description="Checks if generated SQL is syntactically valid",
    parameters=SQLValidityInput,
    handler=sql_validity_handler,
)
```

### LLM-Based Scorers

LLM-based scorers define prompts and choice mappings:

```python
project.scorers.create(
    name="SQL Agent E2E Quality",
    slug="sql-agent-e2e",
    description="Evaluates if SQL Agent's answer is correct",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating...

Input: {{input}}
Output: {{output}}

Respond with:
- CORRECT if...
- PARTIALLY_CORRECT if...
- INCORRECT if..."""
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
)
```

## Using Registered Scorers

### In Python Code

You can still use scorers locally:

```python
from bt.scorers import SQL_AGENT_SCORERS
from braintrust import Eval

Eval(
    name="SQL Agent Evaluation",
    data=get_sql_agent_dataset,
    task=lambda input: sql_agent.invoke(input),
    scores=SQL_AGENT_SCORERS,
)
```

### In Braintrust UI

1. Navigate to your project: `https://www.braintrust.dev/app/doordash-multi-agent`
2. Go to "Scorers" tab
3. View all registered scorers
4. Use them in experiments and evaluations

### With Braintrust CLI

```bash
# Run evaluation using registered scorers
braintrust eval \
  --project doordash-multi-agent \
  --scorer sql-validity \
  --scorer restaurant-scoping \
  --data dataset.json
```

## Updating Scorers

To update scorer logic:

1. Modify the handler function or prompt in [register_scorers.py](register_scorers.py)
2. Run the registration script again:
   ```bash
   uv run python bt/register_scorers.py
   ```
3. Braintrust will create a new version of the scorer

## Scorer Versioning

Braintrust automatically versions scorers:
- Each update creates a new version
- Previous versions remain available
- You can pin evaluations to specific scorer versions

## Troubleshooting

### Authentication Error

If you see authentication errors:

```bash
# Set your Braintrust API key
export BRAINTRUST_API_KEY="your-api-key"

# Or use braintrust login
braintrust login
```

### Project Not Found

Make sure the project exists:

```python
from braintrust import init

# This creates the project if it doesn't exist
client = init(project="doordash-multi-agent")
```

### Import Errors

Ensure all dependencies are installed:

```bash
uv sync
```

### Scorer Already Exists

If a scorer with the same slug exists, Braintrust will create a new version. To completely replace:

1. Delete the old scorer in the Braintrust UI
2. Run registration script again

## Best Practices

1. **Consistent Slugs**: Don't change scorer slugs unless necessary
2. **Descriptive Names**: Use clear, descriptive names for scorers
3. **Version Documentation**: Document significant changes in scorer logic
4. **Test Locally First**: Test scorers locally before registering
5. **Regular Updates**: Keep registered scorers in sync with local code

## Dependencies

The registration script requires:
- `braintrust` - Platform client
- `pydantic` - Input validation
- `sqlglot` - SQL parsing (for SQL scorers)

All dependencies are in [pyproject.toml](../pyproject.toml).

## Example Output

When you run the registration script:

```
INFO:__main__:Initializing Braintrust project: doordash-multi-agent
INFO:__main__:Registering SQL Agent scorers...
INFO:__main__:✓ Registered sql-validity
INFO:__main__:✓ Registered restaurant-scoping
INFO:__main__:✓ Registered sql-agent-e2e
INFO:__main__:✓ Registered sql-injection-safety
INFO:__main__:Registering FAQ Agent scorers...
INFO:__main__:✓ Registered faq-relevance
INFO:__main__:✓ Registered faq-source-citation
INFO:__main__:✓ Registered faq-helpfulness
INFO:__main__:✓ Registered faq-answer-length
INFO:__main__:✓ Registered faq-tavily-usage
INFO:__main__:Registering Deep Agent scorers...
INFO:__main__:✓ Registered routing-accuracy
INFO:__main__:✓ Registered e2e-accuracy
INFO:__main__:✓ Registered response-time
INFO:__main__:✓ Registered answer-completeness
INFO:__main__:✓ Registered error-handling
============================================================
✓ Successfully registered 14 scorers!
============================================================

Scorers are now available in your Braintrust project:
  https://www.braintrust.dev/app/doordash-multi-agent/scorers

You can use them in:
  - The Braintrust UI for evaluations
  - Python code: from bt.scorers import ...
  - Braintrust CLI: braintrust eval ...
```

## Related Documentation

- [Scorer Documentation](README.md) - Details on all scorers
- [Dataset Documentation](datasets/README.md) - Test datasets
- [Usage Guide](USAGE.md) - How to use scorers
- [Braintrust Scorer Docs](https://www.braintrust.dev/docs/platform/functions/scorers)
