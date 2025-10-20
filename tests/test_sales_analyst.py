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
