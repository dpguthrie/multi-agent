# DoorDash Multi-Agent Evaluation Suite

This directory contains three evaluation scripts for testing different aspects of the DoorDash multi-agent system.

## Evaluation Scripts

### 1. SQL Agent Evaluation (`eval_sql_agent.py`)

**Purpose**: Evaluate the SQL Agent's ability to generate valid SQL queries and provide accurate data answers.

**Dataset**: 16 test cases covering:
- Sales and revenue queries
- Order analytics
- Menu item analysis
- Customer analysis
- Operations queries
- Security edge cases

**Scorers Used**:
- `sql-validity`: Checks if generated SQL is syntactically valid
- `restaurant-scoping`: Verifies restaurant_id is properly used in WHERE/JOIN clauses
- `sql-agent-e2e`: LLM-as-judge for end-to-end answer accuracy
- `sql-injection-safety`: Checks for SQL injection patterns

**Run**:
```bash
uv run python eval_sql_agent.py
```

### 2. FAQ Agent Evaluation (`eval_faq_agent.py`)

**Purpose**: Evaluate the FAQ Agent's ability to search documentation and provide helpful answers.

**Dataset**: 26 test cases covering:
- Account management
- Menu operations
- Order handling
- Financial questions
- Technology/integration
- Marketing
- Customer service

**Scorers Used**:
- `faq-relevance`: LLM-as-judge for answer relevance to question
- `faq-source-citation`: Checks if answer includes source citations
- `faq-helpfulness`: LLM-as-judge for helpfulness and completeness
- `faq-answer-length`: Verifies answer is substantive (>100 chars)
- `faq-tavily-usage`: Checks if Tavily search was used

**Run**:
```bash
uv run python eval_faq_agent.py
```

### 3. Deep Agent End-to-End Evaluation (`eval_deep_agent.py`)

**Purpose**: Evaluate the Deep Agent's overall performance including routing, multi-turn conversations, and error handling.

**Dataset**: 21 test cases covering:
- Routing to correct subagent (SQL vs FAQ)
- Multi-turn conversation handling
- Context switching
- Complex mixed queries
- Edge cases and error scenarios
- Performance requirements

**Scorers Used**:
- `routing-accuracy`: Checks if routed to correct subagent
- `end-to-end-accuracy`: LLM-as-judge for overall answer quality
- `response-time`: Measures response time performance
- `deep-agent-completeness`: LLM-as-judge for answer completeness
- `error-handling`: Verifies graceful error handling
- `conversation-context-usage`: LLM-as-judge for multi-turn context usage

**Run**:
```bash
uv run python eval_deep_agent.py
```

## How Evaluations Work

Each evaluation script:

1. **Loads Test Cases**: Imports test cases from `bt/datasets/` directory
2. **Runs Deep Agent**: Invokes the Deep Agent with each test case input
3. **Applies Scorers**: References scorers registered in `scorers.py` by their slug
4. **Logs to Braintrust**: Creates an experiment with results, scores, and traces
5. **Generates Report**: Provides experiment URL for detailed analysis

## Scorer Registration

All scorers must be registered with Braintrust before running evaluations:

```bash
braintrust push scorers.py
```

This registers 15 scorers (4 SQL Agent, 5 FAQ Agent, 6 Deep Agent) that are referenced by slug in the evaluation scripts.

## Viewing Results

After running an evaluation, you'll get:
- Console output with progress and summary
- Braintrust experiment URL for detailed analysis
- Scores for each test case
- Full traces showing agent execution flow

Example output:
```
Processing test case 1/16: Basic sales aggregation with time filter
✓ Test case 1 completed
...
================================================================================
SQL Agent Evaluation Complete
================================================================================
Experiment URL: https://www.braintrust.dev/app/...
Total test cases: 16
```

## Total Test Coverage

- **SQL Agent**: 16 test cases
- **FAQ Agent**: 26 test cases
- **Deep Agent**: 21 test cases
- **Total**: 63 test cases across all agents

## Next Steps

1. **Register Scorers**: `braintrust push scorers.py`
2. **Upload Datasets** (optional): `uv run python bt/upload_datasets.py`
3. **Run Evaluations**: Execute any of the three eval scripts
4. **Analyze Results**: Review scores and traces in Braintrust UI
5. **Iterate**: Use insights to improve agent performance
