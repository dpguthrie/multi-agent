"""Braintrust configuration and utilities."""

import os
from functools import wraps

import braintrust
from dotenv import load_dotenv

load_dotenv()

# Initialize Braintrust
PROJECT_NAME = "doordash-multi-agent-demo"
braintrust.init(project=PROJECT_NAME, api_key=os.getenv("BRAINTRUST_API_KEY"))


def traced(name: str = None, **kwargs):
    """
    Decorator to trace function calls to Braintrust.

    Usage:
        @traced(name="my_function")
        def my_function(input):
            return output
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **func_kwargs):
            trace_name = name or func.__name__
            with braintrust.start_span(name=trace_name, **kwargs) as span:
                result = await func(*args, **func_kwargs)
                span.log(output=result)
                return result

        @wraps(func)
        def sync_wrapper(*args, **func_kwargs):
            trace_name = name or func.__name__
            with braintrust.start_span(name=trace_name, **kwargs) as span:
                result = func(*args, **func_kwargs)
                span.log(output=result)
                return result

        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def get_current_span():
    """Get current Braintrust span for distributed tracing."""
    return braintrust.current_span()


def export_trace_context() -> str:
    """Export current trace context for distributed tracing."""
    span = get_current_span()
    if span:
        return span.export()
    return None


def start_span_with_parent(name: str, parent: str = None, **kwargs):
    """Start a new span with optional parent context for distributed tracing."""
    return braintrust.start_span(name=name, parent=parent, **kwargs)
