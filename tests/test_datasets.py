"""Tests for evaluation datasets."""

import pytest
import json
from pathlib import Path

from evaluations.datasets import (
    load_routing_dataset,
    load_sales_accuracy_dataset,
    load_multi_turn_dataset,
)


class TestRoutingDataset:
    """Tests for routing accuracy dataset."""

    def test_load_routing_dataset_returns_list(self):
        """load_routing_dataset returns list of test cases."""
        dataset = load_routing_dataset()

        assert isinstance(dataset, list)
        assert len(dataset) > 0

    def test_routing_dataset_has_required_fields(self):
        """Each routing test case has required fields."""
        dataset = load_routing_dataset()

        for case in dataset:
            assert "input" in case
            assert "expected_agent" in case
            assert case["expected_agent"] in ["support", "sales"]


class TestSalesAccuracyDataset:
    """Tests for sales accuracy dataset."""

    def test_load_sales_accuracy_dataset_returns_list(self):
        """load_sales_accuracy_dataset returns list of test cases."""
        dataset = load_sales_accuracy_dataset()

        assert isinstance(dataset, list)
        assert len(dataset) > 0

    def test_sales_dataset_has_required_fields(self):
        """Each sales test case has required fields."""
        dataset = load_sales_accuracy_dataset()

        for case in dataset:
            assert "input" in case
            assert "restaurant_id" in case
            assert "expected_data_type" in case


class TestMultiTurnDataset:
    """Tests for multi-turn conversation dataset."""

    def test_load_multi_turn_dataset_returns_list(self):
        """load_multi_turn_dataset returns list of conversations."""
        dataset = load_multi_turn_dataset()

        assert isinstance(dataset, list)
        assert len(dataset) > 0

    def test_multi_turn_dataset_has_conversation_turns(self):
        """Each multi-turn test case has conversation turns."""
        dataset = load_multi_turn_dataset()

        for case in dataset:
            assert "turns" in case
            assert isinstance(case["turns"], list)
            assert len(case["turns"]) >= 2
