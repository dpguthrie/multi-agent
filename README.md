# DoorDash Multi-Agent Evaluation Demo

A production-quality demonstration of multi-agent architecture patterns with comprehensive Braintrust evaluation workflow.

## Architecture

This demo showcases two architectural approaches for multi-agent systems:

### Approach 1: LangGraph Unified Orchestration
Single centralized system using LangGraph for state management and agent routing. The state machine handles routing between support and sales agents internally.

**Advantages:**
- Centralized state management
- Easier debugging and tracing
- Simpler deployment model

**Implementation:** `approaches/langgraph/`

### Approach 2: Distributed Microservices
Independent agent services with distributed tracing across HTTP boundaries. Each agent is a separate service that communicates via HTTP.

**Advantages:**
- Independent scaling
- Service isolation
- Distributed tracing demonstration

**Implementation:** `approaches/distributed/`

## Use Case

Restaurant merchants interact with a support agent to analyze their sales data:
- **Support Agent**: Customer-facing entry point that routes queries to specialists
- **Sales Agent**: Analytics specialist with database access and query tools

## Project Structure

```
doordash/
├── agents/               # Agent implementations
│   ├── support_agent.py  # Support agent with routing logic
│   ├── sales_agent.py    # Sales agent with ReAct pattern
│   └── tools.py          # Database query tools
├── approaches/
│   ├── langgraph/        # LangGraph unified approach
│   │   ├── graph.py      # State machine definition
│   │   └── handler.py    # Request handler
│   └── distributed/      # Distributed microservices approach
│       └── services.py   # Agent services with HTTP boundaries
├── data/
│   ├── seed_data.py      # Database seeding script
│   └── restaurant_sales.db
├── evaluations/
│   ├── data/             # Test datasets (JSON)
│   ├── datasets.py       # Dataset loaders
│   ├── scorers.py        # LLM-as-Judge scorers
│   ├── eval_routing.py   # Routing accuracy evaluation
│   ├── eval_sales.py     # Sales quality evaluation
│   └── eval_multi_turn.py # Multi-turn conversation evaluation
├── shared/
│   ├── models.py         # Pydantic data models
│   ├── database.py       # SQLite database layer
│   └── braintrust_config.py # Braintrust configuration
├── tests/                # 85 passing tests
└── app.py                # FastAPI application

```

## Setup

### Prerequisites
- Python 3.11+
- OpenAI API key
- Braintrust API key (optional for evaluations)

### Installation

```bash
# Install dependencies
uv sync

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys:
#   OPENAI_API_KEY=your_key_here
#   BRAINTRUST_API_KEY=your_key_here

# Seed database with sample data
uv run python data/seed_data.py
```

### Verify Installation

```bash
# Run tests (85 tests, all passing)
uv run pytest tests/ -v

# Check code formatting
uv run ruff check .
```

## Running the Application

### Start the FastAPI Server

```bash
uv run uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Health Check
```bash
GET /api/v1/health
```

#### LangGraph Approach
```bash
POST /api/v1/langgraph/chat

# Example
curl -X POST http://localhost:8000/api/v1/langgraph/chat \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "message": "Show me my sales from October",
    "conversation_history": []
  }'
```

#### Distributed Approach

**Support Agent (Entry Point):**
```bash
POST /api/v1/distributed/support

# Example
curl -X POST http://localhost:8000/api/v1/distributed/support \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "message": "What are my business hours?",
    "conversation_history": []
  }'
```

**Sales Agent (with distributed tracing):**
```bash
POST /api/v1/distributed/sales
Header: X-Trace-ID (optional)

# Example
curl -X POST http://localhost:8000/api/v1/distributed/sales \
  -H "Content-Type: application/json" \
  -H "X-Trace-ID: trace-abc-123" \
  -d '{
    "restaurant_id": 1,
    "message": "Show monthly sales",
    "conversation_history": []
  }'
```

#### Utility Endpoints

**Seed Database:**
```bash
POST /api/v1/seed-data
```

**List Restaurants:**
```bash
GET /api/v1/restaurants
```

## Running Evaluations

The project includes a comprehensive Braintrust evaluation workflow with LLM-as-Judge scorers.

### 1. Routing Accuracy Evaluation

Tests whether queries are routed to the correct agent (support vs sales).

```bash
uv run python evaluations/eval_routing.py
```

**Dataset:** 10 test cases covering support and sales queries
**Scorer:** Exact match (support/sales)

### 2. Sales Data Quality Evaluation

Evaluates whether the sales agent provides accurate, relevant data using LLM-as-Judge.

```bash
uv run python evaluations/eval_sales.py
```

**Dataset:** 5 sales queries with different data types
**Scorer:** GPT-4o-mini evaluates data quality (0-10 scale)

### 3. Multi-Turn Conversation Evaluation

Tests conversation coherence across multiple turns using LangGraph approach.

```bash
uv run python evaluations/eval_multi_turn.py
```

**Dataset:** 3 multi-turn conversations
**Scorer:** GPT-4o-mini evaluates coherence and context retention

### Viewing Results

Results are automatically logged to Braintrust. View them at:
```
https://www.braintrust.dev
```

## Database Schema

### Restaurants Table
```sql
CREATE TABLE restaurants (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Sales Table
```sql
CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER NOT NULL,
    order_date DATE NOT NULL,
    order_count INTEGER NOT NULL,
    revenue DECIMAL(10,2) NOT NULL,
    avg_order_value DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);
```

## Sample Data

The seeding script creates:
- 5 restaurants in different locations
- ~900 sales records (6 months of data per restaurant)
- Realistic patterns:
  - Weekend boost (1.4x multiplier)
  - Seasonal growth (15% increase over 6 months)
  - Daily variance (0.8-1.2x)

## Development

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=. --cov-report=html

# Run specific test file
uv run pytest tests/test_agents.py -v
```

### Code Quality

```bash
# Check formatting
uv run ruff check .

# Auto-fix issues
uv run ruff check --fix .

# Format code
uv run ruff format .
```

### Adding New Agents

1. Create agent implementation in `agents/`
2. Add tools in `agents/tools.py`
3. Update state machine in `approaches/langgraph/graph.py`
4. Add service endpoint in `approaches/distributed/services.py`
5. Write tests following TDD

### Adding New Evaluations

1. Create dataset in `evaluations/data/` (JSON format)
2. Add loader function in `evaluations/datasets.py`
3. Create scorer in `evaluations/scorers.py`
4. Create evaluation script in `evaluations/`
5. Write tests for dataset loader and scorer

## Testing Approach

This project uses **strict Test-Driven Development (TDD)**:
- All code has tests written first (RED-GREEN-REFACTOR)
- 85 passing tests covering:
  - Unit tests for all functions
  - Integration tests for agents
  - API endpoint tests
  - Dataset and scorer tests
- Mocked LLM calls in tests to avoid API costs

## Architecture Decisions

### Why Two Approaches?

This demo shows both patterns to illustrate tradeoffs:

**LangGraph (Unified):**
- Better for: Simple deployments, centralized logging, easier debugging
- Use when: Single service deployment is acceptable

**Distributed (Microservices):**
- Better for: Independent scaling, service isolation, team autonomy
- Use when: Need to scale agents independently or have multiple teams

### Why SQLite?

- Production simplicity for demo
- Easy to seed and version control
- Can be swapped for PostgreSQL/MySQL with minimal changes

### Why Braintrust?

- Purpose-built for LLM evaluations
- LLM-as-Judge pattern support
- Distributed tracing across service boundaries
- Version tracking for prompts and datasets

## Production Considerations

Before deploying to production:

1. **Replace SQLite** with PostgreSQL/MySQL
2. **Add authentication** to API endpoints
3. **Implement rate limiting** on agent calls
4. **Add caching** for frequent queries
5. **Set up monitoring** with Braintrust production tracing
6. **Configure CORS** restrictively
7. **Add input validation** beyond Pydantic
8. **Implement retry logic** for LLM calls
9. **Set up CI/CD** with test suite
10. **Add logging** with structured logs

## Contributing

This is a demo project, but feel free to:
- Report issues
- Suggest improvements
- Fork and experiment

## License

MIT License

## Support

For questions about this demo, please open an issue on GitHub.

For Braintrust support, visit: https://docs.braintrust.dev
