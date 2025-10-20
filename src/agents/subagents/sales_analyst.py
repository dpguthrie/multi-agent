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
