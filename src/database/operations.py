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
