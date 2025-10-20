"""Tests for database seeding."""

import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from data.seed_data import main, seed_restaurants, seed_sales
from src.database.operations import get_all_restaurants, get_db, init_database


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


class TestSeedRestaurants:
    """Tests for restaurant seeding."""

    def test_seed_restaurants_creates_five_restaurants(self, clean_db):
        """seed_restaurants creates exactly 5 restaurants."""
        seed_restaurants()

        restaurants = get_all_restaurants()
        assert len(restaurants) == 5

    def test_seed_restaurants_creates_correct_data(self, clean_db):
        """seed_restaurants creates restaurants with correct names and locations."""
        seed_restaurants()

        restaurants = get_all_restaurants()

        # Check first restaurant
        assert restaurants[0]["id"] == 1
        assert restaurants[0]["name"] == "The Golden Spoon"
        assert restaurants[0]["location"] == "San Francisco, CA"

        # Check all names are present
        names = [r["name"] for r in restaurants]
        assert "The Golden Spoon" in names
        assert "Pizza Paradise" in names
        assert "Taco Fiesta" in names
        assert "Sushi Haven" in names
        assert "Burger Boulevard" in names


class TestSeedSales:
    """Tests for sales data seeding."""

    def test_seed_sales_creates_data_for_six_months(self, clean_db):
        """seed_sales creates approximately 6 months of data."""
        seed_restaurants()
        seed_sales()

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM sales")
            total_sales = cursor.fetchone()["count"]

            # 5 restaurants * ~180 days = ~900 records
            assert total_sales >= 850  # Allow some variance
            assert total_sales <= 950

    def test_seed_sales_covers_all_restaurants(self, clean_db):
        """seed_sales creates data for all 5 restaurants."""
        seed_restaurants()
        seed_sales()

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT restaurant_id FROM sales ORDER BY restaurant_id
            """)
            restaurant_ids = [row["restaurant_id"] for row in cursor.fetchall()]

            assert restaurant_ids == [1, 2, 3, 4, 5]

    def test_seed_sales_creates_realistic_weekend_patterns(self, clean_db):
        """seed_sales creates higher sales on weekends."""
        seed_restaurants()
        seed_sales()

        with get_db() as conn:
            cursor = conn.cursor()

            # Get average orders for weekdays vs weekends for restaurant 1
            cursor.execute("""
                SELECT
                    CASE
                        WHEN CAST(strftime('%w', order_date) AS INTEGER) IN (0, 6)
                        THEN 'weekend'
                        ELSE 'weekday'
                    END as day_type,
                    AVG(order_count) as avg_orders
                FROM sales
                WHERE restaurant_id = 1
                GROUP BY day_type
            """)

            results = {row["day_type"]: row["avg_orders"] for row in cursor.fetchall()}

            # Weekends should have more orders than weekdays
            assert results["weekend"] > results["weekday"]


class TestMain:
    """Tests for main seeding function."""

    def test_main_seeds_both_restaurants_and_sales(self, clean_db):
        """main() seeds both restaurants and sales data."""
        main()

        # Check restaurants exist
        restaurants = get_all_restaurants()
        assert len(restaurants) == 5

        # Check sales data exists
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM sales")
            total_sales = cursor.fetchone()["count"]
            assert total_sales >= 850
