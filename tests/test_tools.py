"""Tests for sales agent tools."""

import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from agents.tools import (
    SALES_TOOLS,
    query_average_order_value,
    query_monthly_sales,
    query_revenue_trend,
    query_top_performing_days,
)
from shared.database import get_db, init_database


@pytest.fixture
def test_db_with_data(monkeypatch):
    """Create test database with sample data."""
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db.close()

    # Create mock settings with temp database path
    mock_settings = Mock()
    mock_settings.database_path = Path(temp_db.name)

    # Patch get_settings
    monkeypatch.setattr("shared.database.get_settings", lambda: mock_settings)

    init_database()

    # Add test data
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO restaurants (id, name, location) VALUES (?, ?, ?)",
            (1, "Test Restaurant", "Test City")
        )

        # Add October 2024 sales data
        for day in range(1, 32):
            cursor.execute("""
                INSERT INTO sales (restaurant_id, order_date, order_count, revenue, avg_order_value)
                VALUES (?, ?, ?, ?, ?)
            """, (1, f"2024-10-{day:02d}", 50 + day, (50 + day) * 40.0, 40.0))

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
            restaurant_id=1,
            start_date="2024-10-01",
            end_date="2024-10-07"
        )

        assert isinstance(result, str)
        assert "Revenue trend" in result
        assert "Total Revenue:" in result
        assert "Total Orders:" in result
        assert "Average Daily Revenue:" in result

    def test_returns_no_data_message_for_invalid_range(self, test_db_with_data):
        """query_revenue_trend returns no data message for non-existent dates."""
        result = query_revenue_trend(
            restaurant_id=1,
            start_date="2024-12-01",
            end_date="2024-12-07"
        )

        assert "No sales data found" in result


class TestQueryTopPerformingDays:
    """Tests for query_top_performing_days tool."""

    def test_returns_formatted_list_of_top_days(self, test_db_with_data):
        """query_top_performing_days returns formatted list."""
        result = query_top_performing_days(restaurant_id=1, limit=5)

        assert isinstance(result, str)
        assert "Top 5 performing days" in result
        # Should have numbered list
        assert "1." in result
        assert "2024-10-" in result

    def test_respects_limit_parameter(self, test_db_with_data):
        """query_top_performing_days respects limit."""
        result = query_top_performing_days(restaurant_id=1, limit=3)

        assert "Top 3 performing days" in result
        # Count the lines (excluding header)
        lines = [line for line in result.split("\n") if line.strip() and "Top" not in line]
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
            restaurant_id=1,
            start_date="2024-10-01",
            end_date="2024-10-31"
        )

        assert "from 2024-10-01 to 2024-10-31" in result
        assert "$40.00" in result


class TestSalesTools:
    """Tests for SALES_TOOLS list."""

    def test_sales_tools_list_contains_all_functions(self):
        """SALES_TOOLS list includes all query functions."""
        assert len(SALES_TOOLS) == 4
        assert query_monthly_sales in SALES_TOOLS
        assert query_revenue_trend in SALES_TOOLS
        assert query_top_performing_days in SALES_TOOLS
        assert query_average_order_value in SALES_TOOLS
