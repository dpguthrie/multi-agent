"""Seed database with sample restaurant sales data."""

import random
from datetime import date, timedelta

from src.config.settings import get_settings
from src.database.operations import get_db, init_database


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
