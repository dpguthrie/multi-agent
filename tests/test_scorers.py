"""Tests for LLM-as-Judge scorers."""

import pytest
from unittest.mock import patch, MagicMock

from evaluations.scorers import (
    score_routing_accuracy,
    score_sales_data_quality,
    score_conversation_coherence,
)


class TestRoutingScorer:
    """Tests for routing accuracy scorer."""

    def test_score_routing_accuracy_returns_dict(self):
        """score_routing_accuracy returns score dict."""
        result = score_routing_accuracy(
            output={"agent_type": "sales"},
            expected={"expected_agent": "sales"}
        )

        assert isinstance(result, dict)
        assert "name" in result
        assert "score" in result

    def test_score_routing_accuracy_correct_match(self):
        """score_routing_accuracy returns 1.0 for correct routing."""
        result = score_routing_accuracy(
            output={"agent_type": "sales"},
            expected={"expected_agent": "sales"}
        )

        assert result["score"] == 1.0

    def test_score_routing_accuracy_incorrect_match(self):
        """score_routing_accuracy returns 0.0 for incorrect routing."""
        result = score_routing_accuracy(
            output={"agent_type": "support"},
            expected={"expected_agent": "sales"}
        )

        assert result["score"] == 0.0


class TestSalesDataQualityScorer:
    """Tests for sales data quality scorer."""

    def test_score_sales_data_quality_uses_llm(self):
        """score_sales_data_quality uses LLM for evaluation."""
        with patch("evaluations.scorers.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "Score: 8\nReasoning: Data is accurate and relevant."
            mock_llm.return_value.invoke = MagicMock(return_value=mock_response)

            result = score_sales_data_quality(
                output="Here are your sales for October: 100 orders, $5000 revenue",
                expected={"restaurant_id": 1, "expected_data_type": "monthly_sales"}
            )

            assert isinstance(result, dict)
            assert "score" in result
            assert 0 <= result["score"] <= 1

    def test_score_sales_data_quality_has_metadata(self):
        """score_sales_data_quality includes metadata."""
        with patch("evaluations.scorers.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "Score: 7\nReasoning: Good response"
            mock_llm.return_value.invoke = MagicMock(return_value=mock_response)

            result = score_sales_data_quality(
                output="Sales data",
                expected={"restaurant_id": 1}
            )

            assert "metadata" in result


class TestConversationCoherenceScorer:
    """Tests for conversation coherence scorer."""

    def test_score_conversation_coherence_uses_llm(self):
        """score_conversation_coherence uses LLM for evaluation."""
        with patch("evaluations.scorers.ChatOpenAI") as mock_llm:
            mock_response = MagicMock()
            mock_response.content = "Score: 9\nReasoning: Very coherent conversation"
            mock_llm.return_value.invoke = MagicMock(return_value=mock_response)

            result = score_conversation_coherence(
                output={"turns": ["Q: Show sales", "A: Here are your sales"]},
                expected={}
            )

            assert isinstance(result, dict)
            assert "score" in result
