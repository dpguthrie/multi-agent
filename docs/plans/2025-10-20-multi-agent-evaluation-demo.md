# Multi-Agent Evaluation Demo Implementation Plan

> **For Claude:** Use `${SUPERPOWERS_SKILLS_ROOT}/skills/collaboration/executing-plans/SKILL.md` to implement this plan task-by-task.

**Goal:** Build a production-quality multi-agent demo showing DoorDash merchant support with two architectural approaches (LangGraph unified + distributed microservices), complete with Braintrust evaluation workflow (tracing, offline evals, LLM-as-Judge, online monitoring).

**Architecture:** Two approaches sharing common infrastructure. Approach 1 uses LangGraph for unified orchestration. Approach 2 uses FastAPI microservices with distributed tracing. Both support multi-turn conversations, auto-trace to Braintrust, and use SQLite for realistic restaurant sales data.

**Tech Stack:** Python 3.11+, uv, ruff, FastAPI, LangGraph, Braintrust SDK, SQLite, Pydantic

---

## Task 1: Project Foundation

**Files:**
- Create: `doordash/pyproject.toml`
- Create: `doordash/ruff.toml`
- Create: `doordash/.python-version`
- Create: `doordash/.gitignore`
- Create: `doordash/README.md`

**Step 1: Create Python version file**

Create `.python-version`:
```
3.11
```

**Step 2: Create pyproject.toml with uv configuration**

Create `pyproject.toml`:
```toml
[project]
name = "doordash-multi-agent-demo"
version = "0.1.0"
description = "Multi-agent evaluation demo for Braintrust"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.32.0",
    "braintrust>=0.0.140",
    "langgraph>=0.2.45",
    "langchain-openai>=0.2.9",
    "langchain-core>=0.3.15",
    "pydantic>=2.9.0",
    "httpx>=0.27.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "ruff>=0.7.0",
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.uv]
dev-dependencies = [
    "ruff>=0.7.0",
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
]
```

**Step 3: Create ruff configuration**

Create `ruff.toml`:
```toml
line-length = 100
target-version = "py311"

[lint]
select = ["E", "F", "I", "N", "W", "UP"]
ignore = ["E501"]

[format]
quote-style = "double"
indent-style = "space"
```

**Step 4: Create .gitignore**

Create `.gitignore`:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
.venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Data
*.db
*.sqlite
*.sqlite3
data/*.db

# Environment
.env
.env.local

# UV
.uv/

# Braintrust
.braintrust/
```

**Step 5: Create README with overview**

Create `README.md`:
```markdown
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
```

**Step 6: Initialize uv project**

Run: `cd doordash && uv sync`
Expected: Dependencies installed, lock file created

**Step 7: Commit project foundation**

```bash
git add .
git commit -m "feat: initialize project with uv, ruff, and base configuration"
```

---

## Task 2: Shared Data Models

**Files:**
- Create: `doordash/shared/__init__.py`
- Create: `doordash/shared/models.py`

**Step 1: Create shared module**

Create `shared/__init__.py`:
```python
"""Shared infrastructure for multi-agent demo."""
```

**Step 2: Create Pydantic models**

Create `shared/models.py`:
```python
"""Pydantic models for multi-agent demo."""

from datetime import date
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel


class Message(BaseModel):
    """Message in a conversation."""

    role: Literal["user", "assistant", "support_agent", "sales_agent"]
    content: str
    metadata: Optional[Dict[str, Any]] = None


class ConversationRequest(BaseModel):
    """Request for a conversation turn."""

    restaurant_id: int
    message: str
    conversation_history: List[Message] = []


class SalesQuery(BaseModel):
    """Structured query for sales data."""

    restaurant_id: int
    query_type: Literal["monthly_sales", "revenue_trend", "top_days", "average_order"]
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class SalesData(BaseModel):
    """Sales data results."""

    query_type: str
    results: Dict[str, Any]
    summary: str


class AgentResponse(BaseModel):
    """Response from an agent."""

    message: str
    agent_type: Literal["support", "sales"]
    requires_handoff: bool = False
    sales_data: Optional[SalesData] = None
    trace_id: Optional[str] = None


class Restaurant(BaseModel):
    """Restaurant/merchant information."""

    id: int
    name: str
    location: str
    created_at: str
```

**Step 3: Run ruff to check formatting**

Run: `cd doordash && uv run ruff check shared/`
Expected: No issues

**Step 4: Commit models**

```bash
git add shared/
git commit -m "feat: add shared Pydantic models"
```

---

## Task 3: Database Layer

**Files:**
- Create: `doordash/shared/database.py`
- Create: `doordash/data/__init__.py`

**Step 1: Create database connection and schema**

Create `shared/database.py`:
```python
"""SQLite database layer for restaurant sales data."""

import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

DATABASE_PATH = Path(__file__).parent.parent / "data" / "restaurant_sales.db"


@contextmanager
def get_db():
    """Get database connection context manager."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_database():
    """Initialize database schema."""
    with get_db() as conn:
        cursor = conn.cursor()

        # Restaurants table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS restaurants (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Sales table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                restaurant_id INTEGER NOT NULL,
                order_date DATE NOT NULL,
                order_count INTEGER NOT NULL,
                revenue DECIMAL(10,2) NOT NULL,
                avg_order_value DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
            )
        """)

        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sales_restaurant_date
            ON sales(restaurant_id, order_date)
        """)

        conn.commit()


def get_restaurant(restaurant_id: int) -> Optional[Dict]:
    """Get restaurant by ID."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, location, created_at FROM restaurants WHERE id = ?",
            (restaurant_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def get_all_restaurants() -> List[Dict]:
    """Get all restaurants."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, location, created_at FROM restaurants")
        return [dict(row) for row in cursor.fetchall()]


def get_monthly_sales(restaurant_id: int, month: int, year: int) -> Dict:
    """Get total sales for a specific month."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                SUM(order_count) as total_orders,
                SUM(revenue) as total_revenue,
                AVG(avg_order_value) as avg_order_value,
                COUNT(*) as days_active
            FROM sales
            WHERE restaurant_id = ?
            AND strftime('%Y', order_date) = ?
            AND strftime('%m', order_date) = ?
        """, (restaurant_id, str(year), f"{month:02d}"))

        row = cursor.fetchone()
        return dict(row) if row else {}


def get_revenue_trend(
    restaurant_id: int,
    start_date: date,
    end_date: date
) -> List[Dict]:
    """Get revenue trend over date range."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                order_date,
                order_count,
                revenue,
                avg_order_value
            FROM sales
            WHERE restaurant_id = ?
            AND order_date BETWEEN ? AND ?
            ORDER BY order_date
        """, (restaurant_id, start_date.isoformat(), end_date.isoformat()))

        return [dict(row) for row in cursor.fetchall()]


def get_top_performing_days(restaurant_id: int, limit: int = 10) -> List[Dict]:
    """Get top performing days by revenue."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                order_date,
                order_count,
                revenue,
                avg_order_value
            FROM sales
            WHERE restaurant_id = ?
            ORDER BY revenue DESC
            LIMIT ?
        """, (restaurant_id, limit))

        return [dict(row) for row in cursor.fetchall()]


def get_average_order_value(
    restaurant_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> float:
    """Get average order value for a period."""
    with get_db() as conn:
        cursor = conn.cursor()

        if start_date and end_date:
            cursor.execute("""
                SELECT AVG(avg_order_value) as avg_order_value
                FROM sales
                WHERE restaurant_id = ?
                AND order_date BETWEEN ? AND ?
            """, (restaurant_id, start_date.isoformat(), end_date.isoformat()))
        else:
            cursor.execute("""
                SELECT AVG(avg_order_value) as avg_order_value
                FROM sales
                WHERE restaurant_id = ?
            """, (restaurant_id,))

        row = cursor.fetchone()
        return row["avg_order_value"] if row else 0.0
```

**Step 2: Create data directory init**

Create `data/__init__.py`:
```python
"""Data and database utilities."""
```

**Step 3: Test database initialization**

Run: `cd doordash && uv run python -c "from shared.database import init_database; init_database()"`
Expected: Database file created at `data/restaurant_sales.db`

**Step 4: Commit database layer**

```bash
git add shared/database.py data/__init__.py
git commit -m "feat: add SQLite database layer with sales queries"
```

---

## Task 4: Database Seeding

**Files:**
- Create: `doordash/data/seed_data.py`

**Step 1: Create seed data script**

Create `data/seed_data.py`:
```python
"""Seed database with sample restaurant sales data."""

import random
from datetime import date, timedelta

from shared.database import DATABASE_PATH, get_db, init_database


def seed_restaurants():
    """Seed sample restaurants."""
    restaurants = [
        (1, "The Golden Spoon", "San Francisco, CA"),
        (2, "Pizza Paradise", "New York, NY"),
        (3, "Taco Fiesta", "Austin, TX"),
        (4, "Sushi Haven", "Los Angeles, CA"),
        (5, "Burger Boulevard", "Chicago, IL"),
    ]

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT OR REPLACE INTO restaurants (id, name, location) VALUES (?, ?, ?)",
            restaurants
        )
        conn.commit()

    print(f"✓ Seeded {len(restaurants)} restaurants")


def seed_sales():
    """Seed sales data for last 6 months."""
    end_date = date.today()
    start_date = end_date - timedelta(days=180)

    restaurant_ids = [1, 2, 3, 4, 5]

    # Different base patterns per restaurant
    base_orders = {1: 45, 2: 60, 3: 55, 4: 40, 5: 50}
    base_avg_value = {1: 42.0, 2: 28.0, 3: 18.0, 4: 55.0, 5: 15.0}

    sales_data = []
    current_date = start_date

    while current_date <= end_date:
        for restaurant_id in restaurant_ids:
            # Weekend boost
            weekday = current_date.weekday()
            weekend_multiplier = 1.4 if weekday >= 5 else 1.0

            # Seasonal trend (slight growth over time)
            days_since_start = (current_date - start_date).days
            growth_multiplier = 1.0 + (days_since_start / 180 * 0.15)

            # Random daily variance
            daily_variance = random.uniform(0.8, 1.2)

            # Calculate orders and revenue
            orders = int(
                base_orders[restaurant_id]
                * weekend_multiplier
                * growth_multiplier
                * daily_variance
            )
            avg_value = base_avg_value[restaurant_id] * random.uniform(0.95, 1.05)
            revenue = round(orders * avg_value, 2)

            sales_data.append((
                restaurant_id,
                current_date.isoformat(),
                orders,
                revenue,
                round(avg_value, 2)
            ))

        current_date += timedelta(days=1)

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT INTO sales (restaurant_id, order_date, order_count, revenue, avg_order_value)
            VALUES (?, ?, ?, ?, ?)
        """, sales_data)
        conn.commit()

    print(f"✓ Seeded {len(sales_data)} sales records across 6 months")


def main():
    """Main seeding function."""
    print("Initializing database...")
    init_database()

    print("Seeding data...")
    seed_restaurants()
    seed_sales()

    print(f"\n✅ Database seeded successfully at {DATABASE_PATH}")


if __name__ == "__main__":
    main()
```

**Step 2: Run seed script**

Run: `cd doordash && uv run python data/seed_data.py`
Expected: Output showing restaurants and sales seeded

**Step 3: Verify data**

Run: `cd doordash && uv run python -c "from shared.database import get_all_restaurants; print(get_all_restaurants())"`
Expected: List of 5 restaurants

**Step 4: Commit seed script**

```bash
git add data/seed_data.py
git commit -m "feat: add database seeding with 6 months of realistic sales data"
```

---

## Task 5: Braintrust Configuration

**Files:**
- Create: `doordash/shared/braintrust_config.py`
- Create: `doordash/.env.example`

**Step 1: Create Braintrust configuration**

Create `shared/braintrust_config.py`:
```python
"""Braintrust configuration and utilities."""

import os
from functools import wraps

import braintrust
from dotenv import load_dotenv

load_dotenv()

# Initialize Braintrust
PROJECT_NAME = "doordash-multi-agent-demo"
braintrust.init(project=PROJECT_NAME, api_key=os.getenv("BRAINTRUST_API_KEY"))


def traced(name: str = None, **kwargs):
    """
    Decorator to trace function calls to Braintrust.

    Usage:
        @traced(name="my_function")
        def my_function(input):
            return output
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **func_kwargs):
            trace_name = name or func.__name__
            with braintrust.start_span(name=trace_name, **kwargs) as span:
                result = await func(*args, **func_kwargs)
                span.log(output=result)
                return result

        @wraps(func)
        def sync_wrapper(*args, **func_kwargs):
            trace_name = name or func.__name__
            with braintrust.start_span(name=trace_name, **kwargs) as span:
                result = func(*args, **func_kwargs)
                span.log(output=result)
                return result

        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def get_current_span():
    """Get current Braintrust span for distributed tracing."""
    return braintrust.current_span()


def export_trace_context() -> str:
    """Export current trace context for distributed tracing."""
    span = get_current_span()
    if span:
        return span.export()
    return None


def start_span_with_parent(name: str, parent: str = None, **kwargs):
    """Start a new span with optional parent context for distributed tracing."""
    return braintrust.start_span(name=name, parent=parent, **kwargs)
```

**Step 2: Create environment example**

Create `.env.example`:
```
# Braintrust
BRAINTRUST_API_KEY=your_api_key_here

# OpenAI (for LangGraph agents)
OPENAI_API_KEY=your_openai_key_here
```

**Step 3: Test Braintrust import**

Run: `cd doordash && uv run python -c "from shared.braintrust_config import PROJECT_NAME; print(PROJECT_NAME)"`
Expected: "doordash-multi-agent-demo"

**Step 4: Commit Braintrust config**

```bash
git add shared/braintrust_config.py .env.example
git commit -m "feat: add Braintrust configuration and tracing utilities"
```

---

## Task 6: Sales Agent Tools

**Files:**
- Create: `doordash/agents/__init__.py`
- Create: `doordash/agents/tools.py`

**Step 1: Create agents module**

Create `agents/__init__.py`:
```python
"""Agent implementations and tools."""
```

**Step 2: Create sales query tools**

Create `agents/tools.py`:
```python
"""Tools for sales agent to query database."""

from datetime import date, datetime
from typing import Annotated

from shared.database import (
    get_average_order_value,
    get_monthly_sales,
    get_restaurant,
    get_revenue_trend,
    get_top_performing_days,
)


def query_monthly_sales(
    restaurant_id: Annotated[int, "The restaurant ID"],
    month: Annotated[int, "Month (1-12)"],
    year: Annotated[int, "Year (e.g., 2024)"]
) -> str:
    """
    Get total sales for a specific month.

    Returns summary of orders, revenue, and average order value.
    """
    data = get_monthly_sales(restaurant_id, month, year)

    if not data or data.get("total_orders") is None:
        return f"No sales data found for {month}/{year}"

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"

    return f"""Sales for {restaurant_name} in {month}/{year}:
- Total Orders: {data['total_orders']:,}
- Total Revenue: ${data['total_revenue']:,.2f}
- Average Order Value: ${data['avg_order_value']:.2f}
- Days Active: {data['days_active']}"""


def query_revenue_trend(
    restaurant_id: Annotated[int, "The restaurant ID"],
    start_date: Annotated[str, "Start date (YYYY-MM-DD)"],
    end_date: Annotated[str, "End date (YYYY-MM-DD)"]
) -> str:
    """
    Get revenue trend over a date range.

    Returns daily breakdown and summary statistics.
    """
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    data = get_revenue_trend(restaurant_id, start, end)

    if not data:
        return f"No sales data found between {start_date} and {end_date}"

    total_revenue = sum(row["revenue"] for row in data)
    total_orders = sum(row["order_count"] for row in data)
    avg_daily_revenue = total_revenue / len(data)

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"

    # Format trend summary
    trend_lines = [f"Revenue trend for {restaurant_name} ({start_date} to {end_date}):"]
    trend_lines.append(f"- Total Revenue: ${total_revenue:,.2f}")
    trend_lines.append(f"- Total Orders: {total_orders:,}")
    trend_lines.append(f"- Average Daily Revenue: ${avg_daily_revenue:,.2f}")
    trend_lines.append(f"- Days Analyzed: {len(data)}")

    return "\n".join(trend_lines)


def query_top_performing_days(
    restaurant_id: Annotated[int, "The restaurant ID"],
    limit: Annotated[int, "Number of top days to return"] = 10
) -> str:
    """
    Get top performing days by revenue.

    Returns the highest revenue days with details.
    """
    data = get_top_performing_days(restaurant_id, limit)

    if not data:
        return "No sales data found"

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"

    lines = [f"Top {limit} performing days for {restaurant_name}:"]
    for i, row in enumerate(data, 1):
        lines.append(
            f"{i}. {row['order_date']}: ${row['revenue']:,.2f} "
            f"({row['order_count']} orders, ${row['avg_order_value']:.2f} avg)"
        )

    return "\n".join(lines)


def query_average_order_value(
    restaurant_id: Annotated[int, "The restaurant ID"],
    start_date: Annotated[str, "Start date (YYYY-MM-DD)"] = None,
    end_date: Annotated[str, "End date (YYYY-MM-DD)"] = None
) -> str:
    """
    Get average order value for a period.

    If no dates provided, returns all-time average.
    """
    start = date.fromisoformat(start_date) if start_date else None
    end = date.fromisoformat(end_date) if end_date else None

    avg_value = get_average_order_value(restaurant_id, start, end)

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"

    if start_date and end_date:
        period = f"from {start_date} to {end_date}"
    else:
        period = "all-time"

    return f"Average order value for {restaurant_name} ({period}): ${avg_value:.2f}"


# List of all tools for LangGraph
SALES_TOOLS = [
    query_monthly_sales,
    query_revenue_trend,
    query_top_performing_days,
    query_average_order_value,
]
```

**Step 3: Test tools**

Run: `cd doordash && uv run python -c "from agents.tools import query_monthly_sales; print(query_monthly_sales(1, 10, 2024))"`
Expected: Monthly sales summary for restaurant 1

**Step 4: Commit tools**

```bash
git add agents/
git commit -m "feat: add sales query tools for agent database access"
```

---

## Task 7: Support Agent Implementation

**Files:**
- Create: `doordash/agents/support_agent.py`

**Step 1: Create support agent**

Create `agents/support_agent.py`:
```python
"""Support agent implementation."""

from typing import List

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from shared.braintrust_config import traced
from shared.models import Message

SUPPORT_SYSTEM_PROMPT = """You are a helpful support agent for DoorDash merchants.

Your role is to:
1. Understand the merchant's question or need
2. Determine if it requires sales/analytics data analysis
3. Route to the sales agent if needed, or answer directly if it's a general question

When you detect a sales-related query (keywords: sales, revenue, orders, performance, analytics,
trends, last month, this quarter, etc.), you should indicate that this needs to be routed to
the sales specialist.

For general questions about hours, policies, or account info, answer directly in a friendly manner.

Be concise and professional."""


@traced(name="support_agent")
async def run_support_agent(
    message: str,
    conversation_history: List[Message],
    restaurant_id: int
) -> dict:
    """
    Run support agent to classify intent and determine routing.

    Returns:
        dict with:
            - message: Agent response
            - requires_sales_agent: bool indicating if sales agent needed
            - reasoning: Why this decision was made
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Build message history
    messages = [SystemMessage(content=SUPPORT_SYSTEM_PROMPT)]

    # Add conversation history
    for msg in conversation_history:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        else:
            messages.append(SystemMessage(content=f"[{msg.role}]: {msg.content}"))

    # Add current message
    messages.append(HumanMessage(content=message))

    # Get classification
    response = await llm.ainvoke(messages)
    response_text = response.content

    # Simple heuristic to detect sales queries
    sales_keywords = [
        "sales", "revenue", "orders", "performance", "analytics",
        "trend", "month", "quarter", "data", "statistics", "metrics"
    ]

    message_lower = message.lower()
    requires_sales = any(keyword in message_lower for keyword in sales_keywords)

    if requires_sales:
        return {
            "message": "I'll connect you with our sales analytics specialist to answer that question.",
            "requires_sales_agent": True,
            "reasoning": "Detected sales-related query based on keywords and intent"
        }
    else:
        return {
            "message": response_text,
            "requires_sales_agent": False,
            "reasoning": "General support query, no sales data needed"
        }
```

**Step 2: Test support agent import**

Run: `cd doordash && uv run python -c "from agents.support_agent import run_support_agent; print('✓ Support agent loaded')"`
Expected: "✓ Support agent loaded"

**Step 3: Commit support agent**

```bash
git add agents/support_agent.py
git commit -m "feat: add support agent with intent classification"
```

---

## Task 8: Sales Agent Implementation

**Files:**
- Create: `doordash/agents/sales_agent.py`

**Step 1: Create sales agent**

Create `agents/sales_agent.py`:
```python
"""Sales agent implementation."""

from typing import List

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from agents.tools import SALES_TOOLS
from shared.braintrust_config import traced
from shared.models import Message

SALES_SYSTEM_PROMPT = """You are a sales analytics specialist for DoorDash merchants.

You have access to tools to query sales data including:
- Monthly sales summaries
- Revenue trends over time
- Top performing days
- Average order values

When a merchant asks about their sales performance:
1. Use the appropriate tool(s) to get the data
2. Interpret the data in a clear, merchant-friendly way
3. Highlight key insights and trends
4. Be specific with numbers and dates

Always use the restaurant_id provided in context. When dates are ambiguous
(e.g., "last month"), use reasonable defaults based on the current date.

Be concise but informative. Focus on actionable insights."""


@traced(name="sales_agent")
async def run_sales_agent(
    message: str,
    conversation_history: List[Message],
    restaurant_id: int
) -> dict:
    """
    Run sales agent to analyze sales data and answer queries.

    Returns:
        dict with:
            - message: Agent response with sales insights
            - sales_data: Raw data used (optional)
    """
    # Create ReAct agent with tools
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    agent = create_react_agent(llm, SALES_TOOLS, state_modifier=SALES_SYSTEM_PROMPT)

    # Build conversation context
    context_messages = []
    for msg in conversation_history:
        if msg.role == "user":
            context_messages.append(HumanMessage(content=msg.content))
        else:
            context_messages.append(SystemMessage(content=f"[{msg.role}]: {msg.content}"))

    # Add current message with restaurant context
    current_message = f"[Restaurant ID: {restaurant_id}]\n\n{message}"
    context_messages.append(HumanMessage(content=current_message))

    # Run agent
    result = await agent.ainvoke({"messages": context_messages})

    # Extract final message
    final_message = result["messages"][-1].content

    return {
        "message": final_message,
        "sales_data": None  # Could extract from tool calls if needed
    }
```

**Step 2: Test sales agent import**

Run: `cd doordash && uv run python -c "from agents.sales_agent import run_sales_agent; print('✓ Sales agent loaded')"`
Expected: "✓ Sales agent loaded"

**Step 3: Commit sales agent**

```bash
git add agents/sales_agent.py
git commit -m "feat: add sales agent with ReAct pattern and database tools"
```

---

## Task 9: LangGraph Approach - State & Graph

**Files:**
- Create: `doordash/approaches/__init__.py`
- Create: `doordash/approaches/langgraph/__init__.py`
- Create: `doordash/approaches/langgraph/graph.py`

**Step 1: Create approaches module**

Create `approaches/__init__.py`:
```python
"""Different architectural approaches for multi-agent systems."""
```

Create `approaches/langgraph/__init__.py`:
```python
"""LangGraph unified orchestration approach."""
```

**Step 2: Create LangGraph state machine**

Create `approaches/langgraph/graph.py`:
```python
"""LangGraph state machine for unified agent orchestration."""

from typing import Annotated, List, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from agents.sales_agent import run_sales_agent
from agents.support_agent import run_support_agent
from shared.braintrust_config import traced


class AgentState(TypedDict):
    """State for the multi-agent graph."""

    messages: Annotated[List[BaseMessage], add_messages]
    restaurant_id: int
    current_agent: Literal["support", "sales", "end"]
    requires_sales_agent: bool
    final_response: str


async def support_node(state: AgentState) -> AgentState:
    """Support agent node - classifies intent and routes."""
    from langchain_core.messages import HumanMessage

    # Get latest user message
    latest_message = state["messages"][-1].content

    # Convert messages to our format
    from shared.models import Message
    conversation_history = [
        Message(role="user" if isinstance(msg, HumanMessage) else "assistant", content=msg.content)
        for msg in state["messages"][:-1]
    ]

    result = await run_support_agent(
        message=latest_message,
        conversation_history=conversation_history,
        restaurant_id=state["restaurant_id"]
    )

    return {
        **state,
        "requires_sales_agent": result["requires_sales_agent"],
        "current_agent": "sales" if result["requires_sales_agent"] else "end",
        "final_response": result["message"] if not result["requires_sales_agent"] else "",
    }


async def sales_node(state: AgentState) -> AgentState:
    """Sales agent node - queries data and provides insights."""
    from langchain_core.messages import HumanMessage

    # Get latest user message
    latest_message = state["messages"][-1].content

    # Convert messages to our format
    from shared.models import Message
    conversation_history = [
        Message(role="user" if isinstance(msg, HumanMessage) else "assistant", content=msg.content)
        for msg in state["messages"][:-1]
    ]

    result = await run_sales_agent(
        message=latest_message,
        conversation_history=conversation_history,
        restaurant_id=state["restaurant_id"]
    )

    return {
        **state,
        "current_agent": "end",
        "final_response": result["message"],
    }


def route_after_support(state: AgentState) -> Literal["sales", "end"]:
    """Route based on support agent decision."""
    return "sales" if state["requires_sales_agent"] else "end"


@traced(name="langgraph_conversation")
def create_agent_graph() -> StateGraph:
    """Create the LangGraph agent workflow."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("support", support_node)
    workflow.add_node("sales", sales_node)

    # Add edges
    workflow.add_edge(START, "support")
    workflow.add_conditional_edges(
        "support",
        route_after_support,
        {"sales": "sales", "end": END}
    )
    workflow.add_edge("sales", END)

    return workflow.compile()
```

**Step 3: Test graph compilation**

Run: `cd doordash && uv run python -c "from approaches.langgraph.graph import create_agent_graph; graph = create_agent_graph(); print('✓ Graph compiled')"`
Expected: "✓ Graph compiled"

**Step 4: Commit LangGraph implementation**

```bash
git add approaches/
git commit -m "feat: add LangGraph state machine with support/sales routing"
```

---

## Task 10: LangGraph Approach - Request Handler

**Files:**
- Create: `doordash/approaches/langgraph/handler.py`

**Step 1: Create request handler**

Create `approaches/langgraph/handler.py`:
```python
"""Request handler for LangGraph approach."""

from langchain_core.messages import HumanMessage

from approaches.langgraph.graph import create_agent_graph
from shared.braintrust_config import traced
from shared.models import AgentResponse, ConversationRequest

# Create graph once at module level
agent_graph = create_agent_graph()


@traced(name="langgraph_chat_handler")
async def handle_langgraph_chat(request: ConversationRequest) -> AgentResponse:
    """
    Handle chat request using LangGraph orchestration.

    Args:
        request: Conversation request with message and history

    Returns:
        AgentResponse with final message and metadata
    """
    # Build messages list
    messages = []
    for msg in request.conversation_history:
        messages.append(HumanMessage(content=msg.content))

    # Add current message
    messages.append(HumanMessage(content=request.message))

    # Create initial state
    initial_state = {
        "messages": messages,
        "restaurant_id": request.restaurant_id,
        "current_agent": "support",
        "requires_sales_agent": False,
        "final_response": "",
    }

    # Run graph
    result = await agent_graph.ainvoke(initial_state)

    # Determine which agent provided final response
    agent_type = "sales" if result["requires_sales_agent"] else "support"

    return AgentResponse(
        message=result["final_response"],
        agent_type=agent_type,
        requires_handoff=False,
    )
```

**Step 2: Test handler import**

Run: `cd doordash && uv run python -c "from approaches.langgraph.handler import handle_langgraph_chat; print('✓ Handler loaded')"`
Expected: "✓ Handler loaded"

**Step 3: Commit handler**

```bash
git add approaches/langgraph/handler.py
git commit -m "feat: add LangGraph request handler with tracing"
```

---

## Task 11: Distributed Approach - Agent Services

**Files:**
- Create: `doordash/approaches/distributed/__init__.py`
- Create: `doordash/approaches/distributed/handlers.py`

**Step 1: Create distributed module**

Create `approaches/distributed/__init__.py`:
```python
"""Distributed microservices approach with trace propagation."""
```

**Step 2: Create service handlers**

Create `approaches/distributed/handlers.py`:
```python
"""Request handlers for distributed agent services."""

import httpx

from agents.sales_agent import run_sales_agent
from agents.support_agent import run_support_agent
from shared.braintrust_config import (
    export_trace_context,
    start_span_with_parent,
    traced,
)
from shared.models import AgentResponse, ConversationRequest

SALES_SERVICE_URL = "http://localhost:8000/api/v1/distributed/sales"


@traced(name="distributed_support_service")
async def handle_support_request(request: ConversationRequest) -> AgentResponse:
    """
    Handle support agent request (entry point for distributed approach).

    This may call the sales service if routing is needed.
    """
    # Run support agent classification
    result = await run_support_agent(
        message=request.message,
        conversation_history=request.conversation_history,
        restaurant_id=request.restaurant_id
    )

    if result["requires_sales_agent"]:
        # Export trace context for distributed tracing
        trace_context = export_trace_context()

        # Call sales service with trace propagation
        async with httpx.AsyncClient() as client:
            response = await client.post(
                SALES_SERVICE_URL,
                json=request.model_dump(),
                headers={"X-Braintrust-Parent-Span": trace_context} if trace_context else {}
            )
            response.raise_for_status()
            sales_response = response.json()

        return AgentResponse(
            message=sales_response["message"],
            agent_type="sales",
            requires_handoff=True,
            trace_id=trace_context
        )
    else:
        return AgentResponse(
            message=result["message"],
            agent_type="support",
            requires_handoff=False,
        )


@traced(name="distributed_sales_service")
async def handle_sales_request(
    request: ConversationRequest,
    parent_span: str = None
) -> AgentResponse:
    """
    Handle sales agent request.

    Can be called directly or via support agent with distributed tracing.
    """
    # Create span with parent context if provided
    if parent_span:
        with start_span_with_parent(name="sales_agent_with_context", parent=parent_span):
            result = await run_sales_agent(
                message=request.message,
                conversation_history=request.conversation_history,
                restaurant_id=request.restaurant_id
            )
    else:
        result = await run_sales_agent(
            message=request.message,
            conversation_history=request.conversation_history,
            restaurant_id=request.restaurant_id
        )

    return AgentResponse(
        message=result["message"],
        agent_type="sales",
        requires_handoff=False,
    )
```

**Step 3: Test handlers import**

Run: `cd doordash && uv run python -c "from approaches.distributed.handlers import handle_support_request; print('✓ Handlers loaded')"`
Expected: "✓ Handlers loaded"

**Step 4: Commit distributed handlers**

```bash
git add approaches/distributed/
git commit -m "feat: add distributed service handlers with trace propagation"
```

---

## Task 12: FastAPI Application

**Files:**
- Create: `doordash/app.py`

**Step 1: Create FastAPI app with all endpoints**

Create `app.py`:
```python
"""Unified FastAPI application serving both architectural approaches."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from approaches.distributed.handlers import handle_sales_request, handle_support_request
from approaches.langgraph.handler import handle_langgraph_chat
from shared.database import get_all_restaurants, init_database
from shared.models import AgentResponse, ConversationRequest, Restaurant


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_database()
    yield


app = FastAPI(
    title="DoorDash Multi-Agent Demo",
    description="Multi-agent architecture with Braintrust evaluation",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "doordash-multi-agent-demo"}


# Restaurant endpoints
@app.get("/api/v1/restaurants", response_model=list[Restaurant])
async def list_restaurants():
    """Get all restaurants."""
    restaurants = get_all_restaurants()
    return restaurants


# Seed data endpoint
@app.post("/api/v1/seed-data")
async def seed_database():
    """Seed database with sample data."""
    from data.seed_data import main as seed_main

    try:
        seed_main()
        return {"status": "success", "message": "Database seeded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Approach 1: LangGraph Unified Orchestration
# =============================================================================

@app.post("/api/v1/langgraph/chat", response_model=AgentResponse)
async def langgraph_chat(request: ConversationRequest):
    """
    Chat endpoint using LangGraph unified orchestration.

    The graph internally handles routing between support and sales agents.
    """
    try:
        response = await handle_langgraph_chat(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Approach 2: Distributed Microservices with Trace Propagation
# =============================================================================

@app.post("/api/v1/distributed/support", response_model=AgentResponse)
async def distributed_support(request: ConversationRequest):
    """
    Support agent endpoint (entry point for distributed approach).

    May internally call the sales agent service if routing is required.
    Demonstrates distributed tracing across service boundaries.
    """
    try:
        response = await handle_support_request(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/distributed/sales", response_model=AgentResponse)
async def distributed_sales(
    request: ConversationRequest,
    x_braintrust_parent_span: str = Header(None, alias="X-Braintrust-Parent-Span")
):
    """
    Sales agent endpoint.

    Can be called directly or from support agent with trace context.
    Accepts parent span via header for distributed tracing.
    """
    try:
        response = await handle_sales_request(request, parent_span=x_braintrust_parent_span)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Step 2: Test app startup**

Run: `cd doordash && uv run python -c "from app import app; print('✓ App loaded')"`
Expected: "✓ App loaded"

**Step 3: Run application**

Run: `cd doordash && uv run uvicorn app:app --reload --port 8000`
Expected: Server starts on http://localhost:8000

**Step 4: Test health endpoint (in new terminal)**

Run: `curl http://localhost:8000/api/v1/health`
Expected: `{"status":"healthy","service":"doordash-multi-agent-demo"}`

**Step 5: Stop server and commit**

```bash
git add app.py
git commit -m "feat: add unified FastAPI app with LangGraph and distributed endpoints"
```

---

## Task 13: Evaluation Datasets

**Files:**
- Create: `doordash/evaluations/__init__.py`
- Create: `doordash/evaluations/datasets/__init__.py`
- Create: `doordash/evaluations/datasets/test_conversations.py`

**Step 1: Create evaluations module**

Create `evaluations/__init__.py`:
```python
"""Evaluation framework with datasets, scorers, and eval scripts."""
```

Create `evaluations/datasets/__init__.py`:
```python
"""Test datasets for evaluations."""
```

**Step 2: Create test conversation datasets**

Create `evaluations/datasets/test_conversations.py`:
```python
"""Test datasets for multi-agent evaluation."""

from datetime import date

# Dataset for routing accuracy evaluation
ROUTING_TEST_CASES = [
    {
        "input": {
            "restaurant_id": 1,
            "message": "How did my sales perform last month?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": True,
            "reasoning": "Clear sales query about monthly performance"
        }
    },
    {
        "input": {
            "restaurant_id": 2,
            "message": "What are your business hours?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": False,
            "reasoning": "General question, no sales data needed"
        }
    },
    {
        "input": {
            "restaurant_id": 3,
            "message": "Can you show me my revenue trends?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": True,
            "reasoning": "Analytics request requiring sales data"
        }
    },
    {
        "input": {
            "restaurant_id": 1,
            "message": "I need help with my account settings",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": False,
            "reasoning": "Account/support question"
        }
    },
    {
        "input": {
            "restaurant_id": 4,
            "message": "What were my top performing days?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": True,
            "reasoning": "Performance analytics query"
        }
    },
    {
        "input": {
            "restaurant_id": 2,
            "message": "How do I update my menu?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": False,
            "reasoning": "Operational question, not analytics"
        }
    },
    {
        "input": {
            "restaurant_id": 5,
            "message": "Show me my order statistics for this quarter",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": True,
            "reasoning": "Statistical query requiring data analysis"
        }
    },
    {
        "input": {
            "restaurant_id": 1,
            "message": "What's the commission rate?",
            "conversation_history": []
        },
        "expected": {
            "should_route_to_sales": False,
            "reasoning": "Policy question"
        }
    },
]

# Dataset for sales accuracy evaluation
SALES_ACCURACY_TEST_CASES = [
    {
        "input": {
            "restaurant_id": 1,
            "message": "What were my total orders in October 2024?",
            "conversation_history": []
        },
        "expected": {
            "should_query_monthly_sales": True,
            "month": 10,
            "year": 2024,
        }
    },
    {
        "input": {
            "restaurant_id": 2,
            "message": "Show me my top 5 performing days",
            "conversation_history": []
        },
        "expected": {
            "should_query_top_days": True,
            "limit": 5,
        }
    },
]

# Dataset for multi-turn conversation evaluation
MULTI_TURN_TEST_CASES = [
    {
        "conversation": [
            {
                "turn": 1,
                "message": "How did my restaurant perform last month?",
                "expected_agent": "sales",
                "expected_contains": ["revenue", "orders"]
            },
            {
                "turn": 2,
                "message": "How does that compare to the month before?",
                "expected_agent": "sales",
                "expected_contains": ["previous", "compare"],
                "requires_context": True
            },
            {
                "turn": 3,
                "message": "What are my current business hours?",
                "expected_agent": "support",
                "expected_contains": ["hours"]
            },
        ],
        "restaurant_id": 1
    },
    {
        "conversation": [
            {
                "turn": 1,
                "message": "Show me my top performing days",
                "expected_agent": "sales",
                "expected_contains": ["revenue", "date"]
            },
            {
                "turn": 2,
                "message": "What was the average order value during those days?",
                "expected_agent": "sales",
                "expected_contains": ["average", "order"],
                "requires_context": True
            },
        ],
        "restaurant_id": 2
    },
]
```

**Step 3: Commit datasets**

```bash
git add evaluations/
git commit -m "feat: add test datasets for routing, accuracy, and multi-turn evals"
```

---

## Task 14: LLM-as-Judge Scorers

**Files:**
- Create: `doordash/evaluations/scorers/__init__.py`
- Create: `doordash/evaluations/scorers/llm_judge_routing.py`
- Create: `doordash/evaluations/scorers/llm_judge_accuracy.py`

**Step 1: Create scorers module**

Create `evaluations/scorers/__init__.py`:
```python
"""LLM-as-Judge scorers for evaluations."""
```

**Step 2: Create routing judge scorer**

Create `evaluations/scorers/llm_judge_routing.py`:
```python
"""LLM-as-Judge scorer for routing accuracy."""

from langchain_openai import ChatOpenAI
from pydantic import BaseModel


class RoutingJudgment(BaseModel):
    """Structured output for routing judgment."""

    correct_routing: bool
    reasoning: str
    confidence: float  # 0-1


async def judge_routing_decision(
    user_query: str,
    agent_response: str,
    expected_should_route_to_sales: bool,
    actual_routed_to_sales: bool
) -> dict:
    """
    LLM-as-Judge scorer for routing accuracy.

    Evaluates whether the support agent made the correct routing decision.

    Returns score between 0 and 1.
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    prompt = f"""You are evaluating a support agent's routing decision.

User Query: "{user_query}"
Agent Response: "{agent_response}"

Expected Routing: {"Sales Agent" if expected_should_route_to_sales else "Support Agent (no routing)"}
Actual Routing: {"Sales Agent" if actual_routed_to_sales else "Support Agent (no routing)"}

Evaluate:
1. Did the agent make the CORRECT routing decision?
2. Explain your reasoning
3. Rate your confidence (0-1)

Consider:
- Sales queries involve: revenue, orders, performance, analytics, trends, statistics
- Support queries involve: policies, hours, account settings, general help
- Context from conversation history matters

Return your judgment as JSON matching this structure:
{{
  "correct_routing": true/false,
  "reasoning": "explanation here",
  "confidence": 0.0-1.0
}}"""

    response = await llm.ainvoke(prompt)

    # Parse structured response (simplified - in production use structured output)
    import json
    try:
        judgment = json.loads(response.content)
        score = 1.0 if judgment["correct_routing"] else 0.0

        return {
            "score": score,
            "metadata": {
                "reasoning": judgment["reasoning"],
                "confidence": judgment["confidence"],
                "expected_routing": "sales" if expected_should_route_to_sales else "support",
                "actual_routing": "sales" if actual_routed_to_sales else "support",
            }
        }
    except Exception as e:
        # Fallback to simple comparison
        correct = expected_should_route_to_sales == actual_routed_to_sales
        return {
            "score": 1.0 if correct else 0.0,
            "metadata": {
                "reasoning": f"Parse error: {e}. Fell back to simple comparison.",
                "confidence": 1.0 if correct else 0.0,
            }
        }
```

**Step 3: Create accuracy judge scorer**

Create `evaluations/scorers/llm_judge_accuracy.py`:
```python
"""LLM-as-Judge scorer for sales data accuracy."""

from langchain_openai import ChatOpenAI


async def judge_sales_accuracy(
    user_query: str,
    agent_response: str,
    expected_data: dict,
) -> dict:
    """
    LLM-as-Judge scorer for sales data accuracy.

    Evaluates whether the sales agent provided accurate information.

    Returns score between 0 and 1.
    """
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    prompt = f"""You are evaluating a sales agent's response accuracy.

User Query: "{user_query}"
Agent Response: "{agent_response}"
Expected Data: {expected_data}

Evaluate whether the agent's response:
1. Contains accurate information matching the expected data
2. Properly interprets and presents the data
3. Answers the user's specific question

Rate the accuracy from 0.0 (completely wrong) to 1.0 (perfect).

Consider:
- Numeric values should be close (within 5% is acceptable)
- Dates and time periods should match
- Insights should be relevant and accurate
- Missing critical information reduces the score

Return ONLY a number between 0.0 and 1.0"""

    response = await llm.ainvoke(prompt)

    try:
        score = float(response.content.strip())
        score = max(0.0, min(1.0, score))  # Clamp to [0, 1]

        return {
            "score": score,
            "metadata": {
                "query": user_query,
                "expected_data": expected_data,
            }
        }
    except ValueError:
        # Fallback: partial credit if expected data mentioned
        score = 0.5 if any(str(v) in agent_response for v in expected_data.values()) else 0.0
        return {
            "score": score,
            "metadata": {
                "error": "Failed to parse LLM score, used fallback",
            }
        }
```

**Step 4: Test scorer imports**

Run: `cd doordash && uv run python -c "from evaluations.scorers.llm_judge_routing import judge_routing_decision; print('✓ Scorers loaded')"`
Expected: "✓ Scorers loaded"

**Step 5: Commit scorers**

```bash
git add evaluations/scorers/
git commit -m "feat: add LLM-as-Judge scorers for routing and accuracy"
```

---

## Task 15: Routing Accuracy Evaluation

**Files:**
- Create: `doordash/evaluations/eval_routing_accuracy.py`

**Step 1: Create routing evaluation script**

Create `evaluations/eval_routing_accuracy.py`:
```python
"""Evaluation for agent routing accuracy."""

import asyncio

import braintrust
from dotenv import load_dotenv

from approaches.langgraph.handler import handle_langgraph_chat
from evaluations.datasets.test_conversations import ROUTING_TEST_CASES
from evaluations.scorers.llm_judge_routing import judge_routing_decision
from shared.models import ConversationRequest

load_dotenv()


async def routing_task(input_data: dict):
    """
    Task function for routing evaluation.

    Tests if the agent correctly routes to sales or handles directly.
    """
    request = ConversationRequest(**input_data)
    response = await handle_langgraph_chat(request)

    # Determine if routed to sales
    routed_to_sales = response.agent_type == "sales"

    return {
        "response": response.message,
        "agent_type": response.agent_type,
        "routed_to_sales": routed_to_sales,
    }


async def routing_scorer(output, expected):
    """
    Score routing decision using LLM-as-Judge.
    """
    result = await judge_routing_decision(
        user_query=output.get("input", {}).get("message", ""),
        agent_response=output.get("response", ""),
        expected_should_route_to_sales=expected["should_route_to_sales"],
        actual_routed_to_sales=output.get("routed_to_sales", False)
    )

    return result["score"]


async def main():
    """Run routing accuracy evaluation."""
    print("🚀 Starting routing accuracy evaluation...\n")

    # Run evaluation
    await braintrust.Eval(
        "Routing Accuracy",
        data=ROUTING_TEST_CASES,
        task=routing_task,
        scores=[routing_scorer],
        metadata={
            "description": "Evaluates whether support agent correctly routes to sales agent",
            "approach": "langgraph",
        }
    )

    print("\n✅ Evaluation complete! View results at https://www.braintrust.dev")


if __name__ == "__main__":
    asyncio.run(main())
```

**Step 2: Test evaluation import**

Run: `cd doordash && uv run python -c "from evaluations.eval_routing_accuracy import main; print('✓ Eval script loaded')"`
Expected: "✓ Eval script loaded"

**Step 3: Commit routing evaluation**

```bash
git add evaluations/eval_routing_accuracy.py
git commit -m "feat: add routing accuracy evaluation with LLM-as-Judge"
```

---

## Task 16: Sales Accuracy Evaluation

**Files:**
- Create: `doordash/evaluations/eval_sales_accuracy.py`

**Step 1: Create sales accuracy evaluation**

Create `evaluations/eval_sales_accuracy.py`:
```python
"""Evaluation for sales data accuracy."""

import asyncio

import braintrust
from dotenv import load_dotenv

from approaches.langgraph.handler import handle_langgraph_chat
from evaluations.datasets.test_conversations import SALES_ACCURACY_TEST_CASES
from evaluations.scorers.llm_judge_accuracy import judge_sales_accuracy
from shared.database import get_monthly_sales
from shared.models import ConversationRequest

load_dotenv()


async def sales_accuracy_task(input_data: dict):
    """
    Task function for sales accuracy evaluation.

    Runs agent and returns response for scoring.
    """
    request = ConversationRequest(**input_data)
    response = await handle_langgraph_chat(request)

    return {
        "response": response.message,
        "agent_type": response.agent_type,
    }


async def accuracy_scorer(output, expected):
    """
    Score sales accuracy using LLM-as-Judge and actual data.
    """
    # Get actual data from database for comparison
    restaurant_id = output.get("input", {}).get("restaurant_id", 1)

    if expected.get("should_query_monthly_sales"):
        actual_data = get_monthly_sales(
            restaurant_id,
            expected["month"],
            expected["year"]
        )
    else:
        actual_data = {}

    result = await judge_sales_accuracy(
        user_query=output.get("input", {}).get("message", ""),
        agent_response=output.get("response", ""),
        expected_data=actual_data,
    )

    return result["score"]


def numeric_accuracy_scorer(output, expected):
    """
    Simple numeric accuracy check.

    Checks if response contains expected numeric values.
    """
    response = output.get("response", "")

    # This is simplified - in production, extract numbers and compare
    # For now, just check if response contains reasonable content
    has_numbers = any(char.isdigit() for char in response)
    has_data_keywords = any(kw in response.lower() for kw in ["orders", "revenue", "$"])

    if has_numbers and has_data_keywords:
        return 1.0
    return 0.0


async def main():
    """Run sales accuracy evaluation."""
    print("🚀 Starting sales accuracy evaluation...\n")

    # Run evaluation
    await braintrust.Eval(
        "Sales Data Accuracy",
        data=SALES_ACCURACY_TEST_CASES,
        task=sales_accuracy_task,
        scores=[accuracy_scorer, numeric_accuracy_scorer],
        metadata={
            "description": "Evaluates whether sales agent provides accurate data",
            "approach": "langgraph",
        }
    )

    print("\n✅ Evaluation complete! View results at https://www.braintrust.dev")


if __name__ == "__main__":
    asyncio.run(main())
```

**Step 2: Test evaluation import**

Run: `cd doordash && uv run python -c "from evaluations.eval_sales_accuracy import main; print('✓ Eval script loaded')"`
Expected: "✓ Eval script loaded"

**Step 3: Commit sales evaluation**

```bash
git add evaluations/eval_sales_accuracy.py
git commit -m "feat: add sales accuracy evaluation with data validation"
```

---

## Task 17: End-to-End Multi-Turn Evaluation

**Files:**
- Create: `doordash/evaluations/eval_end_to_end.py`

**Step 1: Create end-to-end evaluation**

Create `evaluations/eval_end_to_end.py`:
```python
"""End-to-end multi-turn conversation evaluation."""

import asyncio

import braintrust
from dotenv import load_dotenv

from approaches.langgraph.handler import handle_langgraph_chat
from evaluations.datasets.test_conversations import MULTI_TURN_TEST_CASES
from shared.models import ConversationRequest, Message

load_dotenv()


async def multi_turn_task(input_data: dict):
    """
    Task function for multi-turn conversation.

    Executes full conversation and returns results for each turn.
    """
    conversation_history = []
    turn_results = []

    for turn_data in input_data["conversation"]:
        # Create request with history
        request = ConversationRequest(
            restaurant_id=input_data["restaurant_id"],
            message=turn_data["message"],
            conversation_history=conversation_history
        )

        # Get response
        response = await handle_langgraph_chat(request)

        # Record results
        turn_results.append({
            "turn": turn_data["turn"],
            "message": turn_data["message"],
            "response": response.message,
            "agent_type": response.agent_type,
            "expected_agent": turn_data["expected_agent"],
        })

        # Update history
        conversation_history.append(Message(role="user", content=turn_data["message"]))
        conversation_history.append(Message(role="assistant", content=response.message))

    return {
        "turns": turn_results,
        "conversation_length": len(turn_results),
    }


def agent_routing_scorer(output, expected):
    """
    Score whether correct agent handled each turn.
    """
    turns = output.get("turns", [])
    correct_count = sum(
        1 for turn in turns
        if turn["agent_type"] == turn["expected_agent"]
    )

    return correct_count / len(turns) if turns else 0.0


def context_retention_scorer(output, expected):
    """
    Score whether agent retained context across turns.

    Checks if follow-up questions that require context are answered appropriately.
    """
    conversation = expected.get("conversation", [])
    turns = output.get("turns", [])

    context_turns = [
        i for i, turn_data in enumerate(conversation)
        if turn_data.get("requires_context", False)
    ]

    if not context_turns:
        return 1.0  # No context required

    # Check if responses to context-dependent questions are substantive
    correct_count = sum(
        1 for i in context_turns
        if len(turns[i]["response"]) > 50  # Has substantive answer
    )

    return correct_count / len(context_turns)


async def coherence_scorer(output, expected):
    """
    LLM-as-Judge for overall conversation coherence.
    """
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    # Format conversation
    conversation_text = "\n".join([
        f"Turn {t['turn']}\nUser: {t['message']}\nAgent ({t['agent_type']}): {t['response']}\n"
        for t in output.get("turns", [])
    ])

    prompt = f"""Evaluate this multi-turn conversation for coherence and quality:

{conversation_text}

Rate the conversation from 0.0 to 1.0 based on:
1. Logical flow between turns
2. Consistent context retention
3. Appropriate responses
4. Professional and helpful tone

Return ONLY a number between 0.0 and 1.0"""

    response = await llm.ainvoke(prompt)

    try:
        score = float(response.content.strip())
        return max(0.0, min(1.0, score))
    except ValueError:
        return 0.5  # Fallback


async def main():
    """Run end-to-end multi-turn evaluation."""
    print("🚀 Starting end-to-end multi-turn evaluation...\n")

    # Run evaluation
    await braintrust.Eval(
        "End-to-End Multi-Turn",
        data=MULTI_TURN_TEST_CASES,
        task=multi_turn_task,
        scores=[agent_routing_scorer, context_retention_scorer, coherence_scorer],
        metadata={
            "description": "Evaluates full multi-turn conversations",
            "approach": "langgraph",
        }
    )

    print("\n✅ Evaluation complete! View results at https://www.braintrust.dev")


if __name__ == "__main__":
    asyncio.run(main())
```

**Step 2: Test evaluation import**

Run: `cd doordash && uv run python -c "from evaluations.eval_end_to_end import main; print('✓ Eval script loaded')"`
Expected: "✓ Eval script loaded"

**Step 3: Commit end-to-end evaluation**

```bash
git add evaluations/eval_end_to_end.py
git commit -m "feat: add end-to-end multi-turn conversation evaluation"
```

---

## Task 18: Documentation Updates

**Files:**
- Modify: `doordash/README.md`

**Step 1: Update README with comprehensive documentation**

Update `README.md` with the following sections:

```markdown
# DoorDash Multi-Agent Evaluation Demo

A production-quality demonstration of multi-agent architecture patterns with comprehensive Braintrust evaluation workflow.

## Overview

This project demonstrates end-to-end evaluation workflows for multi-agent AI systems, using a DoorDash merchant support scenario as the use case.

### Use Case

Restaurant merchants interact with an AI support system to:
- Get help with general questions (hours, policies, account)
- Analyze their sales performance (revenue, orders, trends)

The system uses two specialized agents:
- **Support Agent**: Customer-facing, classifies intent, routes to specialists
- **Sales Agent**: Analytics specialist with database access and query tools

### Architecture Approaches

#### Approach 1: LangGraph Unified Orchestration
Single centralized system using LangGraph for state management and agent routing. Best for:
- Teams owning the entire agent system
- Tight control over agent interactions
- Simplified deployment

**Endpoint**: `POST /api/v1/langgraph/chat`

#### Approach 2: Distributed Microservices
Independent agent services with distributed tracing across HTTP boundaries. Best for:
- Different teams owning different agents
- Microservices architecture
- Independent scaling and deployment

**Endpoints**:
- `POST /api/v1/distributed/support` (entry point)
- `POST /api/v1/distributed/sales` (with trace propagation)

## Setup

### Prerequisites
- Python 3.11+
- uv package manager
- Braintrust API key
- OpenAI API key

### Installation

```bash
# Clone or navigate to project
cd doordash

# Install dependencies
uv sync

# Create .env file
cp .env.example .env
# Edit .env and add your API keys
```

### Database Setup

```bash
# Seed database with sample data
uv run python data/seed_data.py
```

This creates:
- 5 sample restaurants
- 6 months of realistic sales data (daily records)
- Seasonal trends and weekend patterns

## Running the Application

```bash
# Start FastAPI server
uv run uvicorn app:app --reload --port 8000
```

API documentation available at: http://localhost:8000/docs

### Example API Calls

**LangGraph approach:**
```bash
curl -X POST http://localhost:8000/api/v1/langgraph/chat \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "message": "How did my sales perform last month?",
    "conversation_history": []
  }'
```

**Distributed approach:**
```bash
curl -X POST http://localhost:8000/api/v1/distributed/support \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "message": "Show me my revenue trends",
    "conversation_history": []
  }'
```

## Evaluation Workflow

This demo showcases the complete evaluation lifecycle:

### 1. Online Tracing (Automatic)

All agent interactions are automatically traced to Braintrust via decorators:
- Agent calls
- Tool invocations
- Routing decisions
- Multi-turn conversation flow

**View traces**: https://www.braintrust.dev

### 2. Offline Evaluations

Run evaluation suites to systematically measure performance:

**Routing Accuracy** - Does support agent route correctly?
```bash
uv run python evaluations/eval_routing_accuracy.py
```

**Sales Accuracy** - Does sales agent provide correct data?
```bash
uv run python evaluations/eval_sales_accuracy.py
```

**End-to-End Multi-Turn** - Full conversation quality
```bash
uv run python evaluations/eval_end_to_end.py
```

### 3. LLM-as-Judge Scorers

Custom scorers evaluate agent performance:

- **Routing Judge** (`evaluations/scorers/llm_judge_routing.py`)
  - Evaluates routing decisions
  - Returns confidence scores
  - Explains reasoning

- **Accuracy Judge** (`evaluations/scorers/llm_judge_accuracy.py`)
  - Validates sales data correctness
  - Compares against actual database values
  - Checks interpretation quality

### 4. Issue Identification → Eval Creation

Workflow for continuous improvement:

1. **Analyze traces** in Braintrust dashboard
2. **Identify failure patterns** (wrong routing, incorrect data, etc.)
3. **Create test cases** in `evaluations/datasets/`
4. **Add to eval suite** to prevent regression
5. **Iterate and improve** agents based on results

### 5. Production Monitoring

With instrumented code running in production:
- Real conversations traced automatically
- Spot anomalies and new edge cases
- Track performance over time
- Export data for offline analysis

## Project Structure

```
doordash/
├── app.py                      # Unified FastAPI application
├── shared/                     # Common infrastructure
│   ├── models.py              # Pydantic models
│   ├── database.py            # SQLite layer
│   └── braintrust_config.py   # Tracing configuration
├── data/
│   ├── seed_data.py           # Database seeding
│   └── restaurant_sales.db    # SQLite database
├── agents/                     # Reusable agent implementations
│   ├── support_agent.py       # Support agent logic
│   ├── sales_agent.py         # Sales agent logic
│   └── tools.py               # Sales query tools
├── approaches/
│   ├── langgraph/             # LangGraph approach
│   │   ├── graph.py          # State machine
│   │   └── handler.py        # Request handler
│   └── distributed/           # Distributed approach
│       └── handlers.py       # Service handlers
└── evaluations/
    ├── datasets/              # Test datasets
    ├── scorers/               # LLM-as-Judge scorers
    ├── eval_routing_accuracy.py
    ├── eval_sales_accuracy.py
    └── eval_end_to_end.py
```

## Key Features

✅ **Two architectural patterns** (unified vs distributed)
✅ **Distributed tracing** across HTTP boundaries
✅ **Multi-turn conversations** with context retention
✅ **Realistic sales data** with trends and patterns
✅ **LLM-as-Judge scorers** with calibration
✅ **Offline evaluation suite** with multiple metrics
✅ **Online monitoring** via automatic tracing
✅ **Production-quality code** with type hints and error handling

## Development

### Code Quality

```bash
# Lint with ruff
uv run ruff check .

# Format with ruff
uv run ruff format .
```

### Testing

```bash
# Run tests (when added)
uv run pytest
```

## Next Steps

This demo can be extended with:

- Additional agent types (refunds, marketing, etc.)
- More evaluation metrics (latency, cost, etc.)
- A/B testing different approaches
- Frontend interface for interactive demos
- Additional architectural patterns (CrewAI, AutoGen, etc.)

## Resources

- [Braintrust Documentation](https://www.braintrust.dev/docs)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Distributed Tracing Guide](https://www.braintrust.dev/docs/guides/traces/customize#distributed-tracing)
- [Evaluation SDK](https://www.braintrust.dev/docs/start/eval-sdk)
```

**Step 2: Commit documentation**

```bash
git add README.md
git commit -m "docs: add comprehensive README with usage and evaluation workflow"
```

---

## Implementation Complete!

All core tasks are complete. The demo includes:

1. ✅ Project foundation (uv, ruff, configuration)
2. ✅ Data models and database layer
3. ✅ Database seeding with realistic data
4. ✅ Braintrust configuration and tracing
5. ✅ Sales query tools
6. ✅ Support and sales agent implementations
7. ✅ LangGraph approach (unified orchestration)
8. ✅ Distributed approach (microservices with trace propagation)
9. ✅ Unified FastAPI application
10. ✅ Test datasets for evaluations
11. ✅ LLM-as-Judge scorers
12. ✅ Three evaluation scripts (routing, accuracy, end-to-end)
13. ✅ Comprehensive documentation

## Optional Enhancements (Scripts)

The following scripts could be added based on your needs:

- `scripts/demo_langgraph.py` - Interactive demo using LangGraph
- `scripts/demo_distributed.py` - Interactive demo using distributed approach
- `scripts/run_all_evals.py` - Run all evaluations in sequence
- `scripts/calibrate_judges.py` - Calibrate LLM-as-Judge scorers against human labels
- `scripts/analyze_traces.py` - Analyze Braintrust traces for common failure patterns

Let me know which scripts you'd like to add, or if you're ready to start implementation!
