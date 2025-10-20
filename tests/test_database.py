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


@pytest.fixture
def test_db(monkeypatch):
    """Create a temporary test database."""
    # Create temp database
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db.close()

    # Create mock settings with temp database path
    mock_settings = Mock()
    mock_settings.database_path = Path(temp_db.name)

    # Patch get_settings to use mock settings
    monkeypatch.setattr("src.database.operations.get_settings", lambda: mock_settings)

    # Initialize schema
    init_database()

    # Seed test data
    with get_db() as conn:
        cursor = conn.cursor()

        # Add test restaurants
        cursor.executemany(
            "INSERT INTO restaurants (id, name, location) VALUES (?, ?, ?)",
            [
                (1, "Test Restaurant 1", "San Francisco, CA"),
                (2, "Test Restaurant 2", "New York, NY"),
                (3, "Test Restaurant 3", "Austin, TX"),
            ]
        )

        # Add test sales data
        base_date = date(2024, 10, 1)
        sales_data = []

        # Restaurant 1: October 2024 data
        for day in range(31):
            current_date = base_date + timedelta(days=day)
            sales_data.append((
                1,  # restaurant_id
                current_date.isoformat(),
                50 + day,  # order_count (increasing trend)
                (50 + day) * 40.0,  # revenue
                40.0,  # avg_order_value
            ))

        # Restaurant 1: September 2024 data (for trend testing)
        sept_date = date(2024, 9, 1)
        for day in range(30):
            current_date = sept_date + timedelta(days=day)
            sales_data.append((
                1,
                current_date.isoformat(),
                45 + day,
                (45 + day) * 38.0,
                38.0,
            ))

        # Restaurant 2: October 2024 data
        for day in range(31):
            current_date = base_date + timedelta(days=day)
            sales_data.append((
                2,
                current_date.isoformat(),
                60,  # constant orders
                60 * 25.0,
                25.0,
            ))

        cursor.executemany(
            """INSERT INTO sales
               (restaurant_id, order_date, order_count, revenue, avg_order_value)
               VALUES (?, ?, ?, ?, ?)""",
            sales_data
        )

        conn.commit()

    yield Path(temp_db.name)

    # Cleanup
    Path(temp_db.name).unlink(missing_ok=True)


class TestDatabaseInitialization:
    """Tests for database initialization."""

    def test_init_database_creates_tables(self, test_db):
        """init_database creates required tables."""
        with get_db() as conn:
            cursor = conn.cursor()

            # Check restaurants table exists
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='restaurants'"
            )
            assert cursor.fetchone() is not None

            # Check sales table exists
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='sales'"
            )
            assert cursor.fetchone() is not None

    def test_init_database_creates_indexes(self, test_db):
        """init_database creates required indexes."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_sales_restaurant_date'"
            )
            assert cursor.fetchone() is not None


class TestRestaurantQueries:
    """Tests for restaurant query functions."""

    def test_get_restaurant_returns_existing_restaurant(self, test_db):
        """get_restaurant returns restaurant data for valid ID."""
        restaurant = get_restaurant(1)

        assert restaurant is not None
        assert restaurant["id"] == 1
        assert restaurant["name"] == "Test Restaurant 1"
        assert restaurant["location"] == "San Francisco, CA"

    def test_get_restaurant_returns_none_for_nonexistent(self, test_db):
        """get_restaurant returns None for non-existent restaurant."""
        restaurant = get_restaurant(999)
        assert restaurant is None

    def test_get_all_restaurants_returns_all(self, test_db):
        """get_all_restaurants returns all restaurants."""
        restaurants = get_all_restaurants()

        assert len(restaurants) == 3
        assert restaurants[0]["name"] == "Test Restaurant 1"
        assert restaurants[1]["name"] == "Test Restaurant 2"
        assert restaurants[2]["name"] == "Test Restaurant 3"


class TestSalesQueries:
    """Tests for sales query functions."""

    def test_get_monthly_sales_calculates_correctly(self, test_db):
        """get_monthly_sales returns correct aggregated data."""
        result = get_monthly_sales(restaurant_id=1, month=10, year=2024)

        assert result is not None
        assert result["total_orders"] == sum(range(50, 81))  # 50 to 80 inclusive
        assert result["days_active"] == 31
        # Revenue should be sum of (50+day)*40 for days 0-30
        expected_revenue = sum((50 + day) * 40.0 for day in range(31))
        assert result["total_revenue"] == expected_revenue

    def test_get_monthly_sales_returns_empty_for_no_data(self, test_db):
        """get_monthly_sales returns empty dict when no data exists."""
        result = get_monthly_sales(restaurant_id=1, month=12, year=2024)
        assert result == {} or result.get("total_orders") is None

    def test_get_revenue_trend_returns_daily_data(self, test_db):
        """get_revenue_trend returns daily breakdown."""
        start = date(2024, 10, 1)
        end = date(2024, 10, 7)

        result = get_revenue_trend(restaurant_id=1, start_date=start, end_date=end)

        assert len(result) == 7  # 7 days of data
        assert result[0]["order_date"] == "2024-10-01"
        assert result[0]["order_count"] == 50
        assert result[6]["order_date"] == "2024-10-07"
        assert result[6]["order_count"] == 56

    def test_get_revenue_trend_returns_empty_for_no_data(self, test_db):
        """get_revenue_trend returns empty list when no data."""
        start = date(2024, 12, 1)
        end = date(2024, 12, 7)

        result = get_revenue_trend(restaurant_id=1, start_date=start, end_date=end)
        assert result == []

    def test_get_top_performing_days_returns_highest_revenue(self, test_db):
        """get_top_performing_days returns days sorted by revenue."""
        result = get_top_performing_days(restaurant_id=1, limit=5)

        assert len(result) == 5
        # Should be in descending order by revenue
        # October has higher orders (50-80) than September (45-74)
        # Last day of October should be top (day 30 = 80 orders * 40)
        assert result[0]["order_count"] == 80
        assert result[0]["order_date"] == "2024-10-31"

        # Verify descending order
        for i in range(len(result) - 1):
            assert result[i]["revenue"] >= result[i + 1]["revenue"]

    def test_get_top_performing_days_respects_limit(self, test_db):
        """get_top_performing_days respects the limit parameter."""
        result = get_top_performing_days(restaurant_id=1, limit=3)
        assert len(result) == 3

    def test_get_average_order_value_calculates_correctly(self, test_db):
        """get_average_order_value calculates average correctly."""
        # Restaurant 2 has constant avg_order_value of 25.0
        result = get_average_order_value(restaurant_id=2)
        assert result == 25.0

    def test_get_average_order_value_with_date_range(self, test_db):
        """get_average_order_value can filter by date range."""
        start = date(2024, 10, 1)
        end = date(2024, 10, 31)

        result = get_average_order_value(
            restaurant_id=2,
            start_date=start,
            end_date=end
        )
        assert result == 25.0

    def test_get_average_order_value_returns_zero_for_no_data(self, test_db):
        """get_average_order_value returns 0.0 when no data."""
        result = get_average_order_value(restaurant_id=999)
        assert result == 0.0


class TestDatabaseContextManager:
    """Tests for database connection context manager."""

    def test_get_db_returns_connection(self, test_db):
        """get_db returns a valid database connection."""
        with get_db() as conn:
            assert isinstance(conn, sqlite3.Connection)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            assert cursor.fetchone()[0] == 1

    def test_get_db_closes_connection_after_use(self, test_db):
        """get_db closes connection when context exits."""
        with get_db() as conn:
            pass

        # Try to use closed connection - should raise
        with pytest.raises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
