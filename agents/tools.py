"""Tools for sales agent to query database."""

from datetime import date
from typing import Annotated

from shared.database import (
    DATABASE_PATH,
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
