"""Tests for Braintrust configuration."""

import pytest


class TestBraintrustConfig:
    """Tests for Braintrust configuration constants."""

    def test_project_name_is_defined(self):
        """PROJECT_NAME constant is defined."""
        from shared.braintrust_config import PROJECT_NAME

        assert PROJECT_NAME == "doordash-multi-agent-demo"

    def test_traced_decorator_exists(self):
        """traced decorator is available."""
        from shared.braintrust_config import traced

        assert callable(traced)

    def test_get_current_span_exists(self):
        """get_current_span function is available."""
        from shared.braintrust_config import get_current_span

        assert callable(get_current_span)

    def test_export_trace_context_exists(self):
        """export_trace_context function is available."""
        from shared.braintrust_config import export_trace_context

        assert callable(export_trace_context)

    def test_start_span_with_parent_exists(self):
        """start_span_with_parent function is available."""
        from shared.braintrust_config import start_span_with_parent

        assert callable(start_span_with_parent)
