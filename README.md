# DoorDash Multi-Agent Evaluation Demo

A production-quality demonstration of multi-agent architecture patterns with comprehensive Braintrust evaluation workflow.

## Architecture

This demo showcases two architectural approaches for multi-agent systems:

### Approach 1: LangGraph Unified Orchestration
Single centralized system using LangGraph for state management and agent routing.

### Approach 2: Distributed Microservices
Independent agent services with distributed tracing across HTTP boundaries.

## Use Case

Restaurant merchants interact with a support agent to analyze their sales data:
- **Support Agent**: Customer-facing, routes queries to specialists
- **Sales Agent**: Analytics specialist with database access

## Setup

```bash
# Install dependencies
uv sync

# Seed database
uv run python data/seed_data.py

# Run application
uv run uvicorn app:app --reload
```

## Evaluation Workflow

1. **Tracing**: All interactions auto-traced to Braintrust
2. **Issue Identification**: Analyze traces for failure patterns
3. **Offline Evals**: Run evaluation suite with LLM-as-Judge scorers
4. **Online Monitoring**: Production monitoring via instrumented code

## Endpoints

### LangGraph Approach
- `POST /api/v1/langgraph/chat` - Multi-turn conversation

### Distributed Approach
- `POST /api/v1/distributed/support` - Support agent (entry point)
- `POST /api/v1/distributed/sales` - Sales agent (with trace propagation)

### Utilities
- `GET /api/v1/health` - Health check
- `POST /api/v1/seed-data` - Populate database
- `GET /api/v1/restaurants` - List restaurants
