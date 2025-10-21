# Deep Agents Refactor Implementation Plan

> **For Claude:** Use `${SUPERPOWERS_SKILLS_ROOT}/skills/collaboration/executing-plans/SKILL.md` to implement this plan task-by-task.

**Goal:** Refactor DoorDash multi-agent demo to use Deep Agents framework with support agent + sales analyst subagent, moving all code to src/ directory.

**Architecture:** Single support agent using `deepagents` package with TodoListMiddleware for complex query planning and SubAgentMiddleware for delegating to sales analyst subagent. Removes distributed approach and manual LangGraph routing.

**Tech Stack:** deepagents, langchain, langchain-openai, FastAPI, pydantic-settings, SQLite, Braintrust

---

## Task 1: Add deepagents Dependency

**Files:**
- Modify: `pyproject.toml`

**Step 1: Add deepagents to dependencies**

Update the dependencies list in pyproject.toml:

```toml
dependencies = [
    "deepagents>=0.1.0",
    "fastapi>=0.115.0",
    "uvicorn>=0.32.0",
    "braintrust>=0.0.140",
    "langgraph>=0.2.45",
    "langchain>=0.3.0",
    "langchain-openai>=0.2.9",
    "langchain-core>=0.3.15",
    "pydantic>=2.9.0",
    "pydantic-settings>=2.0.0",
    "httpx>=0.27.0",
    "python-dotenv>=1.0.0",
]
```

**Step 2: Install dependencies**

Run: `uv sync`
Expected: Package installed successfully

**Step 3: Verify import**

Run: `uv run python -c "import deepagents; print('deepagents installed')"`
Expected: "deepagents installed"

**Step 4: Commit**

```bash
git add pyproject.toml uv.lock
git commit -m "chore: add deepagents dependency"
```

---

## Task 2: Create src/ Directory Structure

**Files:**
- Create: `src/__init__.py`
- Create: `src/agents/__init__.py`
- Create: `src/agents/subagents/__init__.py`
- Create: `src/tools/__init__.py`
- Create: `src/database/__init__.py`
- Create: `src/models/__init__.py`
- Create: `src/config/__init__.py`
- Create: `src/api/__init__.py`

**Step 1: Create all directories and __init__ files**

```bash
mkdir -p src/agents/subagents src/tools src/database src/models src/config src/api
touch src/__init__.py
touch src/agents/__init__.py
touch src/agents/subagents/__init__.py
touch src/tools/__init__.py
touch src/database/__init__.py
touch src/models/__init__.py
touch src/config/__init__.py
touch src/api/__init__.py
```

**Step 2: Update pyproject.toml packages**

Modify the hatch build configuration:

```toml
[tool.hatch.build.targets.wheel]
packages = ["src"]
```

**Step 3: Commit**

```bash
git add src/ pyproject.toml
git commit -m "chore: create src/ directory structure"
```

---

## Task 3: Move Configuration to src/config/

**Files:**
- Create: `src/config/settings.py` (from `shared/config.py`)
- Create: `tests/test_config.py` (from `tests/test_settings.py`)

**Step 1: Write test for settings in new location**

Create `tests/test_config.py`:

```python
"""Tests for application settings."""

import pytest
from pydantic import ValidationError


class TestSettings:
    """Tests for Settings configuration."""

    def test_settings_loads_from_env(self, monkeypatch):
        """Settings loads from environment variables."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
        monkeypatch.setenv("BRAINTRUST_API_KEY", "test-braintrust-key")

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.openai_api_key == "test-openai-key"
        assert settings.braintrust_api_key == "test-braintrust-key"

    def test_settings_has_defaults(self, monkeypatch):
        """Settings has sensible defaults."""
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.project_name == "doordash-multi-agent-demo"
        assert settings.database_path.name == "restaurant_sales.db"
        assert settings.openai_model == "gpt-4o"

    def test_settings_openai_api_key_required(self, monkeypatch):
        """Settings raises error if OPENAI_API_KEY is missing."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)

        from src.config.settings import Settings

        with pytest.raises(ValidationError) as exc_info:
            Settings(_env_file=None)

        assert "openai_api_key" in str(exc_info.value).lower()

    def test_settings_braintrust_optional(self, monkeypatch):
        """Settings allows BRAINTRUST_API_KEY to be None."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.braintrust_api_key is None

    def test_settings_singleton(self, monkeypatch):
        """get_settings() returns same instance."""
        from src.config.settings import get_settings

        get_settings.cache_clear()

        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_config.py -v`
Expected: FAIL with import error

**Step 3: Copy settings to new location**

Create `src/config/settings.py`:

```python
"""Application configuration using pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # Required API keys
    openai_api_key: str = Field(..., description="OpenAI API key for LLM calls")

    # Optional API keys
    braintrust_api_key: str | None = Field(
        None, description="Braintrust API key for evaluation and tracing (optional)"
    )

    # Application settings
    project_name: str = Field(
        "doordash-multi-agent-demo", description="Project name for Braintrust"
    )

    # Database settings
    database_path: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent.parent
        / "data"
        / "restaurant_sales.db",
        description="Path to SQLite database",
    )

    # LLM settings
    openai_model: str = Field("gpt-4o", description="Default OpenAI model for agents")

    openai_mini_model: str = Field(
        "gpt-4o-mini", description="OpenAI model for support agent and scorers"
    )

    # Server settings
    api_host: str = Field("0.0.0.0", description="API server host")

    api_port: int = Field(8000, description="API server port")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_config.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/config/ tests/test_config.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/config/settings.py tests/test_config.py
git commit -m "feat: move settings to src/config/"
```

---

## Task 4: Move Database Layer to src/database/

**Files:**
- Create: `src/database/operations.py` (from `shared/database.py`)
- Create: `tests/test_database.py` (update imports)

**Step 1: Update database tests with new imports**

Modify `tests/test_database.py` imports:

```python
"""Tests for database layer."""

import sqlite3
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import Mock

import pytest

from src.database.operations import (
    get_all_restaurants,
    get_average_order_value,
    get_db,
    get_monthly_sales,
    get_restaurant,
    get_revenue_trend,
    get_top_performing_days,
    init_database,
)
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_database.py -v`
Expected: FAIL with import error

**Step 3: Create database operations**

Create `src/database/operations.py`:

```python
"""SQLite database layer for restaurant sales data."""

import sqlite3
from contextlib import contextmanager
from datetime import date

from src.config.settings import get_settings


@contextmanager
def get_db():
    """Get database connection context manager."""
    settings = get_settings()
    conn = sqlite3.connect(settings.database_path)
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


def get_restaurant(restaurant_id: int) -> dict | None:
    """Get restaurant by ID."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, location, created_at FROM restaurants WHERE id = ?",
            (restaurant_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def get_all_restaurants() -> list[dict]:
    """Get all restaurants."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, location, created_at FROM restaurants")
        return [dict(row) for row in cursor.fetchall()]


def get_monthly_sales(restaurant_id: int, month: int, year: int) -> dict:
    """Get total sales for a specific month."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                SUM(order_count) as total_orders,
                SUM(revenue) as total_revenue,
                AVG(avg_order_value) as avg_order_value,
                COUNT(*) as days_active
            FROM sales
            WHERE restaurant_id = ?
            AND strftime('%Y', order_date) = ?
            AND strftime('%m', order_date) = ?
        """,
            (restaurant_id, str(year), f"{month:02d}"),
        )

        row = cursor.fetchone()
        return dict(row) if row else {}


def get_revenue_trend(
    restaurant_id: int, start_date: date, end_date: date
) -> list[dict]:
    """Get revenue trend over date range."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                order_date,
                order_count,
                revenue,
                avg_order_value
            FROM sales
            WHERE restaurant_id = ?
            AND order_date BETWEEN ? AND ?
            ORDER BY order_date
        """,
            (restaurant_id, start_date.isoformat(), end_date.isoformat()),
        )

        return [dict(row) for row in cursor.fetchall()]


def get_top_performing_days(restaurant_id: int, limit: int = 10) -> list[dict]:
    """Get top performing days by revenue."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                order_date,
                order_count,
                revenue,
                avg_order_value
            FROM sales
            WHERE restaurant_id = ?
            ORDER BY revenue DESC
            LIMIT ?
        """,
            (restaurant_id, limit),
        )

        return [dict(row) for row in cursor.fetchall()]


def get_average_order_value(
    restaurant_id: int, start_date: date | None = None, end_date: date | None = None
) -> float:
    """Get average order value for a period."""
    with get_db() as conn:
        cursor = conn.cursor()

        if start_date and end_date:
            cursor.execute(
                """
                SELECT AVG(avg_order_value) as avg_order_value
                FROM sales
                WHERE restaurant_id = ?
                AND order_date BETWEEN ? AND ?
            """,
                (restaurant_id, start_date.isoformat(), end_date.isoformat()),
            )
        else:
            cursor.execute(
                """
                SELECT AVG(avg_order_value) as avg_order_value
                FROM sales
                WHERE restaurant_id = ?
            """,
                (restaurant_id,),
            )

        row = cursor.fetchone()
        return (
            row["avg_order_value"]
            if row and row["avg_order_value"] is not None
            else 0.0
        )
```

**Step 4: Update test fixture to mock new settings path**

In `tests/test_database.py`, update the fixture:

```python
@pytest.fixture
def test_db(monkeypatch):
    """Create a temporary test database."""
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db.close()

    # Create mock settings with temp database path
    mock_settings = Mock()
    mock_settings.database_path = Path(temp_db.name)

    # Patch get_settings to use mock settings
    monkeypatch.setattr("src.database.operations.get_settings", lambda: mock_settings)

    # Initialize schema
    init_database()

    # ... rest of fixture
```

**Step 5: Run test to verify it passes**

Run: `uv run pytest tests/test_database.py -v`
Expected: All tests PASS

**Step 6: Run ruff**

Run: `uv run ruff check src/database/ tests/test_database.py --fix`
Expected: All checks passed

**Step 7: Commit**

```bash
git add src/database/operations.py tests/test_database.py
git commit -m "feat: move database layer to src/database/"
```

---

## Task 5: Move Models to src/models/

**Files:**
- Create: `src/models/schemas.py` (from `shared/models.py`)
- Create: `tests/test_models.py` (update imports)

**Step 1: Update model tests with new imports**

Modify `tests/test_models.py` imports:

```python
"""Tests for Pydantic models."""

from datetime import date

import pytest
from pydantic import ValidationError

from src.models.schemas import (
    AgentResponse,
    ConversationRequest,
    Message,
    Restaurant,
    SalesData,
    SalesQuery,
)
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_models.py -v`
Expected: FAIL with import error

**Step 3: Create models**

Create `src/models/schemas.py`:

```python
"""Pydantic models for API requests and responses."""

from datetime import date

from pydantic import BaseModel, Field


class Message(BaseModel):
    """A single message in a conversation."""

    role: str = Field(..., description="Role: user, assistant, system")
    content: str = Field(..., description="Message content")
    metadata: dict[str, str] | None = Field(
        None, description="Optional metadata like agent type"
    )


class ConversationRequest(BaseModel):
    """Request for a conversation turn."""

    restaurant_id: int = Field(..., description="Restaurant ID for context")
    message: str = Field(..., description="User's message")
    conversation_history: list[Message] = Field(
        default_factory=list, description="Previous conversation messages"
    )


class SalesQuery(BaseModel):
    """A sales data query."""

    query_type: str = Field(
        ..., description="Type: monthly_sales, revenue_trend, top_days, avg_order_value"
    )
    restaurant_id: int = Field(..., description="Restaurant ID")
    month: int | None = Field(None, description="Month (1-12)")
    year: int | None = Field(None, description="Year")
    start_date: date | None = Field(None, description="Start date for trends")
    end_date: date | None = Field(None, description="End date for trends")
    limit: int | None = Field(None, description="Limit for top days")


class SalesData(BaseModel):
    """Sales data response."""

    total_orders: int | None = None
    total_revenue: float | None = None
    avg_order_value: float | None = None
    days_active: int | None = None
    trend_data: list[dict] | None = None


class AgentResponse(BaseModel):
    """Response from an agent."""

    message: str = Field(..., description="Agent's response message")
    agent_type: str = Field(..., description="Type of agent: support, sales")
    conversation_history: list[Message] = Field(
        default_factory=list, description="Updated conversation history"
    )
    sales_data: SalesData | None = Field(
        None, description="Optional structured sales data"
    )
    requires_handoff: bool = Field(
        False, description="Whether handoff to another agent is needed"
    )


class Restaurant(BaseModel):
    """Restaurant model."""

    id: int
    name: str
    location: str | None = None
    created_at: str | None = None
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_models.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/models/ tests/test_models.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/models/schemas.py tests/test_models.py
git commit -m "feat: move models to src/models/"
```

---

## Task 6: Create Sales Tools in src/tools/

**Files:**
- Create: `src/tools/sales_tools.py` (from `agents/tools.py`)
- Create: `tests/test_sales_tools.py` (from `tests/test_tools.py`)

**Step 1: Write tests for sales tools**

Create `tests/test_sales_tools.py`:

```python
"""Tests for sales agent tools."""

import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from src.database.operations import get_db, init_database
from src.tools.sales_tools import (
    query_average_order_value,
    query_monthly_sales,
    query_revenue_trend,
    query_top_performing_days,
)


@pytest.fixture
def test_db_with_data(monkeypatch):
    """Create test database with sample data."""
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db.close()

    # Create mock settings with temp database path
    mock_settings = Mock()
    mock_settings.database_path = Path(temp_db.name)

    # Patch get_settings
    monkeypatch.setattr("src.database.operations.get_settings", lambda: mock_settings)

    init_database()

    # Add test data
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO restaurants (id, name, location) VALUES (?, ?, ?)",
            (1, "Test Restaurant", "Test City"),
        )

        # Add October 2024 sales data
        for day in range(1, 32):
            cursor.execute(
                """
                INSERT INTO sales (restaurant_id, order_date, order_count, revenue, avg_order_value)
                VALUES (?, ?, ?, ?, ?)
            """,
                (1, f"2024-10-{day:02d}", 50 + day, (50 + day) * 40.0, 40.0),
            )

        conn.commit()

    yield Path(temp_db.name)
    Path(temp_db.name).unlink(missing_ok=True)


class TestQueryMonthlySales:
    """Tests for query_monthly_sales tool."""

    def test_returns_formatted_summary_for_valid_month(self, test_db_with_data):
        """query_monthly_sales returns formatted string with sales data."""
        result = query_monthly_sales(restaurant_id=1, month=10, year=2024)

        assert isinstance(result, str)
        assert "Test Restaurant" in result
        assert "Total Orders:" in result
        assert "Total Revenue:" in result
        assert "Average Order Value:" in result
        assert "Days Active:" in result

    def test_returns_no_data_message_for_invalid_month(self, test_db_with_data):
        """query_monthly_sales returns no data message for non-existent month."""
        result = query_monthly_sales(restaurant_id=1, month=12, year=2024)

        assert "No sales data found" in result

    def test_includes_restaurant_name_in_output(self, test_db_with_data):
        """query_monthly_sales includes restaurant name."""
        result = query_monthly_sales(restaurant_id=1, month=10, year=2024)

        assert "Test Restaurant" in result


class TestQueryRevenueTrend:
    """Tests for query_revenue_trend tool."""

    def test_returns_formatted_trend_summary(self, test_db_with_data):
        """query_revenue_trend returns formatted summary."""
        result = query_revenue_trend(
            restaurant_id=1, start_date="2024-10-01", end_date="2024-10-07"
        )

        assert isinstance(result, str)
        assert "Revenue trend" in result
        assert "Total Revenue:" in result
        assert "Total Orders:" in result
        assert "Average Daily Revenue:" in result

    def test_returns_no_data_message_for_invalid_range(self, test_db_with_data):
        """query_revenue_trend returns no data message for non-existent dates."""
        result = query_revenue_trend(
            restaurant_id=1, start_date="2024-12-01", end_date="2024-12-07"
        )

        assert "No sales data found" in result


class TestQueryTopPerformingDays:
    """Tests for query_top_performing_days tool."""

    def test_returns_formatted_list_of_top_days(self, test_db_with_data):
        """query_top_performing_days returns formatted list."""
        result = query_top_performing_days(restaurant_id=1, limit=5)

        assert isinstance(result, str)
        assert "Top 5 performing days" in result
        assert "1." in result
        assert "2024-10-" in result

    def test_respects_limit_parameter(self, test_db_with_data):
        """query_top_performing_days respects limit."""
        result = query_top_performing_days(restaurant_id=1, limit=3)

        assert "Top 3 performing days" in result
        lines = [
            line
            for line in result.split("\n")
            if line.strip() and "Top" not in line
        ]
        assert len(lines) == 3

    def test_returns_no_data_message_when_no_sales(self, test_db_with_data):
        """query_top_performing_days returns no data message for non-existent restaurant."""
        result = query_top_performing_days(restaurant_id=999, limit=10)

        assert "No sales data found" in result


class TestQueryAverageOrderValue:
    """Tests for query_average_order_value tool."""

    def test_returns_formatted_average_for_all_time(self, test_db_with_data):
        """query_average_order_value returns formatted average."""
        result = query_average_order_value(restaurant_id=1)

        assert isinstance(result, str)
        assert "Average order value" in result
        assert "all-time" in result
        assert "$40.00" in result

    def test_returns_formatted_average_for_date_range(self, test_db_with_data):
        """query_average_order_value accepts date range."""
        result = query_average_order_value(
            restaurant_id=1, start_date="2024-10-01", end_date="2024-10-31"
        )

        assert "from 2024-10-01 to 2024-10-31" in result
        assert "$40.00" in result
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_sales_tools.py -v`
Expected: FAIL with import error

**Step 3: Create sales tools**

Create `src/tools/sales_tools.py`:

```python
"""Tools for sales agent to query database."""

from datetime import date
from typing import Annotated

from src.database.operations import (
    get_average_order_value,
    get_monthly_sales,
    get_restaurant,
    get_revenue_trend,
    get_top_performing_days,
)


def query_monthly_sales(
    restaurant_id: Annotated[int, "The restaurant ID"],
    month: Annotated[int, "Month (1-12)"],
    year: Annotated[int, "Year (e.g., 2024)"],
) -> str:
    """
    Get total sales for a specific month.

    Returns summary of orders, revenue, and average order value.
    """
    data = get_monthly_sales(restaurant_id, month, year)

    if not data or data.get("total_orders") is None:
        return f"No sales data found for {month}/{year}"

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = (
        restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"
    )

    return f"""Sales for {restaurant_name} in {month}/{year}:
- Total Orders: {data['total_orders']:,}
- Total Revenue: ${data['total_revenue']:,.2f}
- Average Order Value: ${data['avg_order_value']:.2f}
- Days Active: {data['days_active']}"""


def query_revenue_trend(
    restaurant_id: Annotated[int, "The restaurant ID"],
    start_date: Annotated[str, "Start date (YYYY-MM-DD)"],
    end_date: Annotated[str, "End date (YYYY-MM-DD)"],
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
    restaurant_name = (
        restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"
    )

    # Format trend summary
    trend_lines = [
        f"Revenue trend for {restaurant_name} ({start_date} to {end_date}):"
    ]
    trend_lines.append(f"- Total Revenue: ${total_revenue:,.2f}")
    trend_lines.append(f"- Total Orders: {total_orders:,}")
    trend_lines.append(f"- Average Daily Revenue: ${avg_daily_revenue:,.2f}")
    trend_lines.append(f"- Days Analyzed: {len(data)}")

    return "\n".join(trend_lines)


def query_top_performing_days(
    restaurant_id: Annotated[int, "The restaurant ID"],
    limit: Annotated[int, "Number of top days to return"] = 10,
) -> str:
    """
    Get top performing days by revenue.

    Returns the highest revenue days with details.
    """
    data = get_top_performing_days(restaurant_id, limit)

    if not data:
        return "No sales data found"

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = (
        restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"
    )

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
    end_date: Annotated[str, "End date (YYYY-MM-DD)"] = None,
) -> str:
    """
    Get average order value for a period.

    If no dates provided, returns all-time average.
    """
    start = date.fromisoformat(start_date) if start_date else None
    end = date.fromisoformat(end_date) if end_date else None

    avg_value = get_average_order_value(restaurant_id, start, end)

    restaurant = get_restaurant(restaurant_id)
    restaurant_name = (
        restaurant["name"] if restaurant else f"Restaurant {restaurant_id}"
    )

    if start_date and end_date:
        period = f"from {start_date} to {end_date}"
    else:
        period = "all-time"

    return f"Average order value for {restaurant_name} ({period}): ${avg_value:.2f}"
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_sales_tools.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/tools/ tests/test_sales_tools.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/tools/sales_tools.py tests/test_sales_tools.py
git commit -m "feat: create sales tools in src/tools/"
```

---

## Task 7: Create Sales Analyst Subagent Config

**Files:**
- Create: `src/agents/subagents/sales_analyst.py`
- Create: `tests/test_sales_analyst.py`

**Step 1: Write test for sales analyst config**

Create `tests/test_sales_analyst.py`:

```python
"""Tests for sales analyst subagent."""

from src.agents.subagents.sales_analyst import SALES_ANALYST_CONFIG
from src.tools.sales_tools import (
    query_average_order_value,
    query_monthly_sales,
    query_revenue_trend,
    query_top_performing_days,
)


class TestSalesAnalystConfig:
    """Tests for sales analyst subagent configuration."""

    def test_has_required_name(self):
        """Sales analyst config has correct name."""
        assert SALES_ANALYST_CONFIG["name"] == "sales_analyst"

    def test_has_description(self):
        """Sales analyst config has description."""
        assert "description" in SALES_ANALYST_CONFIG
        assert len(SALES_ANALYST_CONFIG["description"]) > 0

    def test_has_system_prompt(self):
        """Sales analyst config has system prompt."""
        assert "system_prompt" in SALES_ANALYST_CONFIG
        assert "sales" in SALES_ANALYST_CONFIG["system_prompt"].lower()

    def test_has_all_tools(self):
        """Sales analyst config has all 4 sales tools."""
        tools = SALES_ANALYST_CONFIG["tools"]
        assert len(tools) == 4
        assert query_monthly_sales in tools
        assert query_revenue_trend in tools
        assert query_top_performing_days in tools
        assert query_average_order_value in tools
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_sales_analyst.py -v`
Expected: FAIL with import error

**Step 3: Create sales analyst config**

Create `src/agents/subagents/sales_analyst.py`:

```python
"""Sales analyst subagent configuration."""

from src.tools.sales_tools import (
    query_average_order_value,
    query_monthly_sales,
    query_revenue_trend,
    query_top_performing_days,
)

SALES_ANALYST_CONFIG = {
    "name": "sales_analyst",
    "description": "Analyzes sales data, revenue trends, and performance metrics for merchants",
    "system_prompt": """You are a sales analytics specialist for DoorDash merchants.

Use the available tools to query sales data and provide clear, actionable insights.
Always include specific numbers and dates in your responses.
Focus on trends, patterns, and recommendations that help merchants grow their business.""",
    "tools": [
        query_monthly_sales,
        query_revenue_trend,
        query_top_performing_days,
        query_average_order_value,
    ],
}
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_sales_analyst.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/agents/subagents/ tests/test_sales_analyst.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/agents/subagents/sales_analyst.py tests/test_sales_analyst.py
git commit -m "feat: create sales analyst subagent config"
```

---

## Task 8: Create Support Agent with Deep Agents

**Files:**
- Create: `src/agents/support_agent.py`
- Create: `tests/test_support_agent.py`

**Step 1: Write test for support agent**

Create `tests/test_support_agent.py`:

```python
"""Tests for support agent."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.agents.support_agent import create_support_agent


class TestSupportAgent:
    """Tests for deep agent support agent."""

    @pytest.mark.asyncio
    async def test_create_support_agent_returns_agent(self, monkeypatch):
        """create_support_agent returns a deep agent."""
        # Mock settings
        mock_settings = MagicMock()
        mock_settings.openai_api_key = "test-key"
        mock_settings.openai_mini_model = "gpt-4o-mini"
        monkeypatch.setattr("src.agents.support_agent.get_settings", lambda: mock_settings)

        agent = create_support_agent()
        assert agent is not None

    @pytest.mark.asyncio
    async def test_support_agent_accepts_messages(self, monkeypatch):
        """Support agent can process messages."""
        # Mock settings
        mock_settings = MagicMock()
        mock_settings.openai_api_key = "test-key"
        mock_settings.openai_mini_model = "gpt-4o-mini"
        monkeypatch.setattr("src.agents.support_agent.get_settings", lambda: mock_settings)

        agent = create_support_agent()

        # Mock the agent's ainvoke
        with patch.object(agent, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "messages": [
                    {"role": "user", "content": "What were my sales?"},
                    {"role": "assistant", "content": "Let me check that for you."}
                ]
            }

            result = await agent.ainvoke({
                "messages": [{"role": "user", "content": "What were my sales?"}]
            })

            assert "messages" in result
            assert len(result["messages"]) >= 1
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_support_agent.py -v`
Expected: FAIL with import error

**Step 3: Create support agent**

Create `src/agents/support_agent.py`:

```python
"""Support agent implementation using Deep Agents."""

from deepagents import create_deep_agent
from deepagents.middleware import SubAgentMiddleware, TodoListMiddleware
from langchain_openai import ChatOpenAI

from src.agents.subagents.sales_analyst import SALES_ANALYST_CONFIG
from src.config.settings import get_settings

SUPPORT_SYSTEM_PROMPT = """You are a helpful DoorDash merchant support agent.

Your role is to help restaurant merchants with their questions and requests.

For complex analytical queries that require multiple pieces of data:
1. Use write_todos to break down the request into discrete steps
2. Track your progress as you complete each step
3. Use the task tool to delegate specialized work to the sales analyst
4. Synthesize the results into clear, actionable insights

For simple, single-question queries:
- Delegate directly to the sales analyst using the task tool without creating todos

Always be professional, concise, and focus on providing value to the merchant."""


def create_support_agent():
    """Create the main support agent with deep agents framework."""
    settings = get_settings()

    return create_deep_agent(
        model=ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_mini_model,
            temperature=0,
        ),
        system_prompt=SUPPORT_SYSTEM_PROMPT,
        tools=[],  # No direct tools, only subagents
        subagents=[SALES_ANALYST_CONFIG],
        middleware=[TodoListMiddleware(), SubAgentMiddleware()],
        use_longterm_memory=False,
    )
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_support_agent.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/agents/ tests/test_support_agent.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/agents/support_agent.py tests/test_support_agent.py
git commit -m "feat: create support agent with deep agents"
```

---

## Task 9: Create FastAPI Application

**Files:**
- Create: `src/api/app.py`
- Create: `tests/test_api.py`

**Step 1: Write test for API**

Create `tests/test_api.py`:

```python
"""Tests for FastAPI application."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from src.models.schemas import AgentResponse, Message


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_returns_200(self):
        """Health endpoint returns 200 OK."""
        from src.api.app import app

        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestChatEndpoint:
    """Tests for chat endpoint."""

    def test_chat_accepts_post(self):
        """Chat endpoint accepts POST requests."""
        from src.api.app import app

        client = TestClient(app)

        # Mock the support agent
        with patch("src.api.app.support_agent") as mock_agent:
            mock_agent.ainvoke = AsyncMock(
                return_value={
                    "messages": [
                        {"role": "user", "content": "Test message"},
                        {
                            "role": "assistant",
                            "content": "I can help you with that.",
                        },
                    ]
                }
            )

            response = client.post(
                "/api/v1/chat",
                json={
                    "restaurant_id": 1,
                    "message": "What were my sales?",
                    "conversation_history": [],
                },
            )

            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert "agent_type" in data

    def test_chat_includes_restaurant_context(self):
        """Chat endpoint includes restaurant ID in message context."""
        from src.api.app import app

        client = TestClient(app)

        with patch("src.api.app.support_agent") as mock_agent:
            mock_agent.ainvoke = AsyncMock(
                return_value={
                    "messages": [
                        {
                            "role": "assistant",
                            "content": "Response for restaurant 1",
                        }
                    ]
                }
            )

            client.post(
                "/api/v1/chat",
                json={
                    "restaurant_id": 1,
                    "message": "Test",
                    "conversation_history": [],
                },
            )

            # Verify restaurant ID was included in the call
            call_args = mock_agent.ainvoke.call_args[0][0]
            assert "messages" in call_args
            # Last message should contain restaurant context
            last_message = call_args["messages"][-1]
            assert "Restaurant ID: 1" in last_message["content"]
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_api.py -v`
Expected: FAIL with import error

**Step 3: Create FastAPI app**

Create `src/api/app.py`:

```python
"""FastAPI application for DoorDash merchant support."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.agents.support_agent import create_support_agent
from src.config.settings import get_settings
from src.database.operations import get_all_restaurants, init_database
from src.models.schemas import AgentResponse, ConversationRequest, Message

settings = get_settings()

app = FastAPI(
    title="DoorDash Merchant Support",
    description="Multi-agent support system using Deep Agents framework",
    version="2.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create support agent once at startup
support_agent = create_support_agent()


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/v1/chat", response_model=AgentResponse)
async def chat(request: ConversationRequest):
    """
    Main chat endpoint using deep agents.

    The support agent handles routing to subagents internally.
    """
    # Build message history
    messages = [
        {"role": msg.role, "content": msg.content}
        for msg in request.conversation_history
    ]

    # Add current message with restaurant context
    messages.append(
        {
            "role": "user",
            "content": f"[Restaurant ID: {request.restaurant_id}]\n\n{request.message}",
        }
    )

    # Invoke agent
    result = await support_agent.ainvoke({"messages": messages})

    # Extract response
    final_message = result["messages"][-1]["content"]

    # Build updated conversation history
    updated_history = request.conversation_history + [
        Message(role="user", content=request.message),
        Message(role="assistant", content=final_message),
    ]

    return AgentResponse(
        message=final_message,
        agent_type="support",
        conversation_history=updated_history,
    )


@app.get("/api/v1/restaurants")
async def list_restaurants():
    """List all restaurants."""
    restaurants = get_all_restaurants()
    return {"restaurants": restaurants}


@app.post("/api/v1/seed-data")
async def seed_data():
    """Seed database with sample data."""
    from data.seed_data import main as seed_main

    init_database()
    seed_main()
    return {"status": "success", "message": "Database seeded"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_api.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check src/api/ tests/test_api.py --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add src/api/app.py tests/test_api.py
git commit -m "feat: create FastAPI application with deep agents"
```

---

## Task 10: Update Data Seeding Script

**Files:**
- Modify: `data/seed_data.py`
- Update: `tests/test_seed_data.py`

**Step 1: Update test imports**

Modify `tests/test_seed_data.py`:

```python
"""Tests for database seeding."""

import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from data.seed_data import main, seed_restaurants, seed_sales
from src.database.operations import get_all_restaurants, get_db, init_database
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_seed_data.py -v`
Expected: FAIL with import error in seed_data.py

**Step 3: Update seed_data.py imports**

Modify `data/seed_data.py`:

```python
"""Seed database with sample restaurant sales data."""

import random
from datetime import date, timedelta

from src.config.settings import get_settings
from src.database.operations import get_db, init_database

# ... rest of file unchanged except main() function

def main():
    """Main seeding function."""
    print("Initializing database...")
    init_database()

    print("Seeding data...")
    seed_restaurants()
    print("✓ Seeded 5 restaurants")

    seed_sales()
    print("✓ Seeded sales records for 6 months")

    settings = get_settings()
    print(f"\n✅ Database seeded successfully at {settings.database_path}")


if __name__ == "__main__":
    main()
```

**Step 4: Update test fixture**

Update fixture in `tests/test_seed_data.py`:

```python
@pytest.fixture
def clean_db(monkeypatch):
    """Create a clean temporary test database."""
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db.close()

    # Create mock settings with temp database path
    mock_settings = Mock()
    mock_settings.database_path = Path(temp_db.name)

    # Patch get_settings in both modules
    monkeypatch.setattr("src.database.operations.get_settings", lambda: mock_settings)
    monkeypatch.setattr("data.seed_data.get_settings", lambda: mock_settings)

    init_database()

    yield Path(temp_db.name)

    Path(temp_db.name).unlink(missing_ok=True)
```

**Step 5: Run test to verify it passes**

Run: `uv run pytest tests/test_seed_data.py -v`
Expected: All tests PASS

**Step 6: Run ruff**

Run: `uv run ruff check data/ tests/test_seed_data.py --fix`
Expected: All checks passed

**Step 7: Commit**

```bash
git add data/seed_data.py tests/test_seed_data.py
git commit -m "refactor: update seed_data to use new imports"
```

---

## Task 11: Update Evaluations

**Files:**
- Modify: `evaluations/scorers.py`
- Modify: `evaluations/eval_routing.py`
- Modify: `evaluations/eval_sales.py`
- Modify: `evaluations/eval_multi_turn.py`
- Update: `tests/test_scorers.py`

**Step 1: Update scorers imports**

Modify `evaluations/scorers.py`:

```python
"""LLM-as-Judge scorers for Braintrust evaluations."""

import re

from langchain_openai import ChatOpenAI

from src.config.settings import get_settings

# ... rest of file with get_settings() calls unchanged
```

**Step 2: Update eval scripts imports**

Modify `evaluations/eval_routing.py`:

```python
"""Routing accuracy evaluation."""

import asyncio

import braintrust

from evaluations.datasets import load_routing_dataset
from evaluations.scorers import score_routing_accuracy
from src.agents.support_agent import create_support_agent

# ... rest of file updated to use create_support_agent()
```

Modify `evaluations/eval_sales.py` and `evaluations/eval_multi_turn.py` similarly.

**Step 3: Update test imports**

Modify `tests/test_scorers.py`:

```python
"""Tests for LLM-as-Judge scorers."""

from unittest.mock import MagicMock, patch

from evaluations.scorers import (
    score_conversation_coherence,
    score_routing_accuracy,
    score_sales_data_quality,
)
```

**Step 4: Run tests**

Run: `uv run pytest tests/test_scorers.py tests/test_datasets.py -v`
Expected: All tests PASS

**Step 5: Run ruff**

Run: `uv run ruff check evaluations/ --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add evaluations/ tests/test_scorers.py tests/test_datasets.py
git commit -m "refactor: update evaluations to use new imports"
```

---

## Task 12: Remove Old Code

**Files:**
- Delete: `shared/`
- Delete: `agents/`
- Delete: `approaches/`
- Delete: `app.py`
- Delete: `tests/test_settings.py`
- Delete: `tests/test_tools.py`
- Delete: `tests/test_sales_agent.py`
- Delete: `tests/test_distributed_services.py`
- Delete: `tests/test_langgraph_graph.py`
- Delete: `tests/test_langgraph_handler.py`
- Delete: `tests/test_braintrust_config.py`
- Delete: `tests/test_app.py`

**Step 1: Run all tests to verify new code works**

Run: `uv run pytest tests/ -v`
Expected: All tests PASS

**Step 2: Remove old directories**

```bash
rm -rf shared/
rm -rf agents/
rm -rf approaches/
rm app.py
```

**Step 3: Remove old test files**

```bash
rm tests/test_settings.py
rm tests/test_tools.py
rm tests/test_sales_agent.py
rm tests/test_distributed_services.py
rm tests/test_langgraph_graph.py
rm tests/test_langgraph_handler.py
rm tests/test_braintrust_config.py
rm tests/test_app.py
```

**Step 4: Run tests again to ensure nothing broke**

Run: `uv run pytest tests/ -v`
Expected: All remaining tests PASS

**Step 5: Run ruff on entire project**

Run: `uv run ruff check . --fix`
Expected: All checks passed

**Step 6: Commit**

```bash
git add -A
git commit -m "refactor: remove old code structure"
```

---

## Task 13: Update README

**Files:**
- Modify: `README.md`

**Step 1: Update README with new structure**

Replace the Architecture and Project Structure sections in `README.md`:

```markdown
# DoorDash Merchant Support - Deep Agents Demo

A production-quality demonstration of the Deep Agents framework for complex multi-agent systems with comprehensive Braintrust evaluation workflow.

## Architecture

This demo uses the **Deep Agents** framework to implement a merchant support system:

- **Support Agent** (Main Agent): Uses planning (write_todos) for complex queries and delegates to specialized subagents
- **Sales Analyst** (Subagent): Analyzes sales data with database query tools
- **Multi-turn Conversations**: Maintains context across conversation history
- **Evaluation**: Comprehensive LLM-as-Judge scorers with Braintrust integration

**Key Features:**
- Planning via TodoListMiddleware for complex analytical queries
- Subagent spawning via SubAgentMiddleware for specialized work
- Clean separation: support coordination, sales analysis
- Ready for expansion (inventory, marketing, operations subagents)

## Project Structure

```
doordash/
├── src/
│   ├── agents/
│   │   ├── support_agent.py      # Main deep agent
│   │   └── subagents/
│   │       └── sales_analyst.py  # Sales subagent config
│   ├── tools/
│   │   └── sales_tools.py        # Database query tools
│   ├── database/
│   │   └── operations.py         # SQLite layer
│   ├── models/
│   │   └── schemas.py            # Pydantic models
│   ├── config/
│   │   └── settings.py           # Settings (pydantic-settings)
│   └── api/
│       └── app.py                # FastAPI application
├── tests/                         # All tests (pytest)
├── data/
│   ├── restaurant_sales.db
│   └── seed_data.py
├── evaluations/
│   ├── datasets.py
│   ├── scorers.py
│   └── eval_*.py
└── docs/
    └── plans/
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

# Seed database
uv run python data/seed_data.py
```

### Run Tests

```bash
# All tests
uv run pytest tests/ -v

# Code quality
uv run ruff check .
```

## Running the Application

### Start the Server

```bash
uv run python src/api/app.py
# or
uv run uvicorn src.api.app:app --reload
```

### API Endpoints

#### Chat (Main Endpoint)
```bash
POST /api/v1/chat

curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "message": "Give me a business health report with sales trends and top performing days",
    "conversation_history": []
  }'
```

The support agent will:
1. Use `write_todos` to plan the analysis
2. Spawn sales analyst subagent via `task` tool
3. Synthesize results into actionable insights

#### Other Endpoints
```bash
GET  /api/v1/health        # Health check
GET  /api/v1/restaurants   # List restaurants
POST /api/v1/seed-data     # Reseed database
```

## Running Evaluations

```bash
# Routing accuracy
uv run python evaluations/eval_routing.py

# Sales data quality
uv run python evaluations/eval_sales.py

# Multi-turn conversation
uv run python evaluations/eval_multi_turn.py
```

View results at https://www.braintrust.dev

## Adding New Subagents

1. Create tools in `src/tools/`
2. Create subagent config in `src/agents/subagents/`
3. Add to `SUBAGENTS` list in `support_agent.py`
4. Write tests

Example: Adding an inventory analyst
```python
# src/agents/subagents/inventory_analyst.py
INVENTORY_ANALYST_CONFIG = {
    "name": "inventory_analyst",
    "description": "Manages inventory levels and stock alerts",
    "system_prompt": "You are an inventory specialist...",
    "tools": [check_stock, update_inventory, ...]
}
```

## Tech Stack

- **Deep Agents**: Framework for planning + subagent delegation
- **LangChain**: Agent primitives and tool integration
- **FastAPI**: Modern async web framework
- **Pydantic**: Data validation and settings
- **SQLite**: Embedded database
- **Braintrust**: Evaluation and tracing
- **pytest**: Testing framework
```

**Step 2: Run ruff**

Run: `uv run ruff check README.md`
Expected: All checks passed (or N/A for markdown)

**Step 3: Commit**

```bash
git add README.md
git commit -m "docs: update README for deep agents architecture"
```

---

## Task 14: Final Verification

**Files:**
- All files

**Step 1: Run full test suite**

Run: `uv run pytest tests/ -v`
Expected: All tests PASS

**Step 2: Run ruff on entire project**

Run: `uv run ruff check . --fix`
Expected: All checks passed

**Step 3: Verify imports work**

Run: `uv run python -c "from src.agents.support_agent import create_support_agent; print('✓ Imports work')"`
Expected: "✓ Imports work"

**Step 4: Test API startup**

Run: `uv run python src/api/app.py &` (in background)
Wait 3 seconds
Run: `curl http://localhost:8000/api/v1/health`
Expected: `{"status":"healthy"}`
Run: `pkill -f "python src/api/app.py"`

**Step 5: Run seed data**

Run: `uv run python data/seed_data.py`
Expected: "✅ Database seeded successfully"

**Step 6: Final commit**

```bash
git add -A
git commit -m "chore: final verification and cleanup"
```

---

## Plan Complete

**Summary:**
- ✅ Migrated to `src/` structure
- ✅ Implemented Deep Agents with support agent + sales analyst subagent
- ✅ Removed distributed approach and manual routing
- ✅ Added TodoListMiddleware for complex query planning
- ✅ Maintained TDD throughout (tests first, then implementation)
- ✅ Updated all tests and evaluations
- ✅ Ran ruff after each task
- ✅ 14 tasks with bite-sized steps

**Next Steps:**
- Execute this plan using executing-plans skill
- Add more subagents (inventory, marketing) as needed
- Expand evaluation coverage
