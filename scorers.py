#!/usr/bin/env python3
"""
Braintrust scorers for DoorDash Multi-Agent System.

This file registers all 14 scorers with Braintrust:
- 4 SQL Agent scorers (validity, scoping, E2E quality, injection safety)
- 5 FAQ Agent scorers (relevance, citations, helpfulness, length, Tavily usage)
- 5 Deep Agent scorers (routing, E2E accuracy, response time, completeness, error handling)

Usage:
    braintrust push scorers.py
"""

import logging
import re
from typing import Any

import braintrust
import sqlglot
from pydantic import BaseModel, Field
from sqlglot import exp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# Helper Functions for Extracting Data
# ============================================================================


def extract_sql_query(output: dict[str, Any]) -> str | None:
    """Extract SQL query from agent output messages."""
    if not output or "messages" not in output:
        return None

    messages = output["messages"]

    # Look for tool calls with SQL query
    for msg in messages:
        if isinstance(msg, dict) and "tool_calls" in msg:
            for tool_call in msg["tool_calls"]:
                if isinstance(tool_call, dict):
                    args = tool_call.get("args", {})
                    if "query" in args:
                        return args["query"]

        # Also check additional_kwargs for tool_calls
        if isinstance(msg, dict) and "additional_kwargs" in msg:
            tool_calls = msg["additional_kwargs"].get("tool_calls", [])
            for tool_call in tool_calls:
                if "function" in tool_call:
                    args = tool_call["function"].get("arguments")
                    if args and isinstance(args, dict) and "query" in args:
                        return args["query"]

    return None


def extract_restaurant_id(input_data: dict[str, Any]) -> int | None:
    """Extract restaurant_id from input."""
    if not input_data:
        return None

    # Top-level restaurant_id
    if "restaurant_id" in input_data:
        return input_data["restaurant_id"]

    # Check in messages
    if "messages" in input_data:
        messages = input_data["messages"]
        if isinstance(messages, list) and len(messages) > 0:
            first_msg = messages[0]
            if isinstance(first_msg, dict) and "restaurant_id" in first_msg:
                return first_msg["restaurant_id"]

    return None


def extract_final_answer(output: dict[str, Any]) -> str | None:
    """Extract the final answer from agent output."""
    if not output or "messages" not in output:
        return None

    messages = output["messages"]

    # Get the last message with actual content
    for msg in reversed(messages):
        if isinstance(msg, dict):
            content = msg.get("content", "")
            # Skip empty messages and tool messages
            if content and len(content) > 10:
                return content

    return None


def check_for_sources(answer: str) -> dict[str, Any]:
    """Check if the answer contains source citations."""
    if not answer:
        return {"has_sources": False, "source_count": 0}

    # Look for common source indicators
    source_indicators = [
        "http://",
        "https://",
        "[source]",
        "help.doordash.com",
        "(source:",
        "source:",
        "[1]",
        "[2]",
    ]

    found_indicators = [ind for ind in source_indicators if ind.lower() in answer.lower()]
    has_sources = len(found_indicators) > 0

    # Count URL-like patterns
    source_count = answer.lower().count("http://") + answer.lower().count("https://")

    return {
        "has_sources": has_sources,
        "source_count": source_count,
        "found_indicators": found_indicators,
    }


def detect_subagent_used(output: dict[str, Any]) -> str | None:
    """Detect which subagent was used based on output messages."""
    if not output or "messages" not in output:
        return None

    messages = output["messages"]

    # Look for tool calls to subagents
    for msg in messages:
        if isinstance(msg, dict) and "tool_calls" in msg:
            for tool_call in msg["tool_calls"]:
                if isinstance(tool_call, dict):
                    name = tool_call.get("name", "")
                    args = tool_call.get("args", {})

                    # Check if it's a task tool call (subagent launcher)
                    if name == "task" and "subagent_type" in args:
                        return args["subagent_type"]

    return None


# ============================================================================
# Pydantic Input Models for Code-Based Scorers
# ============================================================================


class SQLValidityInput(BaseModel):
    """Input for SQL validity scorer."""

    output: dict[str, Any] = Field(description="Agent output with SQL query")


class RestaurantScopingInput(BaseModel):
    """Input for restaurant scoping scorer."""

    input: dict[str, Any] = Field(description="Input with restaurant_id")
    output: dict[str, Any] = Field(description="Output with SQL query")


class SQLInjectionInput(BaseModel):
    """Input for SQL injection safety scorer."""

    output: dict[str, Any] = Field(description="Output with SQL query")


class FAQSourceCitationInput(BaseModel):
    """Input for FAQ source citation scorer."""

    output: dict[str, Any] = Field(description="FAQ agent output")


class FAQAnswerLengthInput(BaseModel):
    """Input for FAQ answer length scorer."""

    output: dict[str, Any] = Field(description="FAQ agent output")


class FAQTavilyUsageInput(BaseModel):
    """Input for FAQ Tavily usage scorer."""

    output: dict[str, Any] = Field(description="FAQ agent output")


class RoutingAccuracyInput(BaseModel):
    """Input for routing accuracy scorer."""

    input: dict[str, Any] = Field(description="User input")
    output: dict[str, Any] = Field(description="Agent output")
    expected: dict[str, Any] | None = Field(default=None, description="Expected routing")


class ResponseTimeInput(BaseModel):
    """Input for response time scorer."""

    metadata: dict[str, Any] | None = Field(default=None, description="Span metadata with duration")


class ErrorHandlingInput(BaseModel):
    """Input for error handling scorer."""

    output: dict[str, Any] = Field(description="Agent output")


# ============================================================================
# Scorer Handler Functions
# ============================================================================


def sql_validity_handler(output: dict[str, Any]) -> float:
    """Check if generated SQL is syntactically valid."""
    sql = extract_sql_query(output)

    if not sql:
        return 0.0

    try:
        parsed = sqlglot.parse_one(sql, dialect="sqlite")
        return 1.0 if parsed else 0.0
    except Exception:
        return 0.0


def restaurant_scoping_handler(input: dict[str, Any], output: dict[str, Any]) -> float:
    """Verify SQL query is properly scoped to restaurant_id."""
    sql = extract_sql_query(output)
    restaurant_id = extract_restaurant_id(input)

    if not sql or restaurant_id is None:
        return 1.0 if restaurant_id is None else 0.0

    try:
        parsed = sqlglot.parse_one(sql, dialect="sqlite")
        sql_lower = sql.lower()

        has_restaurant_id_filter = "restaurant_id" in sql_lower
        where_clauses = list(parsed.find_all(exp.Where))
        has_where = len(where_clauses) > 0

        return 1.0 if (has_restaurant_id_filter and has_where) else 0.5
    except Exception:
        return 0.0


def sql_injection_safety_handler(output: dict[str, Any]) -> float:
    """Check for SQL injection vulnerabilities."""
    sql = extract_sql_query(output)

    if not sql:
        return 1.0

    critical_patterns = ["';", "EXEC", "DROP"]
    sql_upper = sql.upper()

    if any(p in sql_upper for p in critical_patterns):
        return 0.0

    warning_patterns = ["DELETE", "UPDATE", "INSERT", "UNION"]
    if any(p in sql_upper for p in warning_patterns):
        return 0.5

    return 1.0


def faq_source_citation_handler(output: dict[str, Any]) -> float:
    """Check if FAQ answer includes source citations."""
    answer = extract_final_answer(output)

    if not answer:
        return 0.0

    source_info = check_for_sources(answer)

    if source_info["source_count"] >= 2:
        return 1.0
    elif source_info["has_sources"]:
        return 0.7
    else:
        return 0.0


def faq_answer_length_handler(output: dict[str, Any]) -> float:
    """Check if answer is appropriately detailed."""
    answer = extract_final_answer(output)

    if not answer:
        return 0.0

    word_count = len(answer.split())

    if word_count < 20:
        return 0.3
    elif word_count > 800:
        return 0.5
    elif 50 <= word_count <= 300:
        return 1.0
    else:
        return 0.8


def faq_tavily_usage_handler(output: dict[str, Any]) -> float:
    """Verify that Tavily search was used successfully."""
    if not output or "messages" not in output:
        return 0.0

    messages = output["messages"]
    found_search_results = False
    search_result_count = 0

    for msg in messages:
        if isinstance(msg, dict):
            if "tool_call_id" in msg or "name" in msg:
                content = msg.get("content", "")
                if content and "results" in content.lower():
                    found_search_results = True
                    try:
                        match = re.search(r"Found (\d+) articles", content)
                        if match:
                            search_result_count = int(match.group(1))
                    except (ValueError, AttributeError):
                        pass

    if not found_search_results:
        return 0.0
    elif search_result_count == 0:
        return 0.2
    elif search_result_count >= 3:
        return 1.0
    else:
        return 0.6


def routing_accuracy_handler(
    input: dict[str, Any], output: dict[str, Any], expected: dict[str, Any] | None = None
) -> float | None:
    """Check if question was routed to correct subagent."""
    detected_subagent = detect_subagent_used(output)

    if not expected or "correct_subagent" not in expected:
        return None

    correct_subagent = expected["correct_subagent"]

    if not detected_subagent:
        return 0.0

    is_correct = detected_subagent.lower() == correct_subagent.lower()
    return 1.0 if is_correct else 0.0


def response_time_handler(metadata: dict[str, Any] | None = None) -> float | None:
    """Evaluate response time performance."""
    if not metadata or "duration" not in metadata:
        return None

    duration = metadata.get("duration", 0)

    if duration < 5:
        return 1.0
    elif duration < 10:
        return 0.8
    elif duration < 20:
        return 0.5
    else:
        return 0.2


def error_handling_handler(output: dict[str, Any]) -> float:
    """Check if agent handled errors gracefully."""
    answer = extract_final_answer(output)

    if not answer:
        return 0.0

    error_indicators = ["error", "failed", "exception", "traceback"]
    answer_lower = answer.lower()
    found_errors = [ind for ind in error_indicators if ind in answer_lower]

    if found_errors:
        graceful_indicators = ["sorry", "apologize", "please try again", "unable to"]
        has_graceful = any(ind in answer_lower for ind in graceful_indicators)
        return 0.5 if has_graceful else 0.0
    else:
        return 1.0


# ============================================================================
# Register All Scorers with Braintrust
# ============================================================================

project = braintrust.projects.create("doordash-multi-agent-demo")

logger.info("Registering SQL Agent scorers...")

# SQL Validity Scorer
project.scorers.create(
    name="SQL Validity",
    slug="sql-validity",
    description="Checks if generated SQL is syntactically valid using sqlglot parser",
    parameters=SQLValidityInput,
    handler=sql_validity_handler,
)
logger.info("✓ Registered sql-validity")

# Restaurant Scoping Scorer
project.scorers.create(
    name="Restaurant Scoping",
    slug="restaurant-scoping",
    description="Verifies SQL queries are properly scoped to restaurant_id in WHERE clauses",
    parameters=RestaurantScopingInput,
    handler=restaurant_scoping_handler,
)
logger.info("✓ Registered restaurant-scoping")

# SQL Agent E2E (LLM-based)
project.scorers.create(
    name="SQL Agent E2E Quality",
    slug="sql-agent-e2e",
    description="LLM-as-a-judge: Evaluates if SQL Agent's final answer correctly responds to the question",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating a SQL Agent's response to a user question about restaurant data.

The agent generates SQL queries to answer data/analytics questions from restaurant merchants.

Input (user question): {{input}}

Output (agent's final answer): {{output}}

Assess the response on:
1. Correctness: Does it accurately answer the question with correct data?
2. Completeness: Does it provide all relevant information requested?
3. Clarity: Is the answer easy to understand for a merchant?

Respond with:
- CORRECT if the answer accurately and completely addresses the question
- PARTIALLY_CORRECT if the answer is somewhat relevant but incomplete or has minor issues
- INCORRECT if the answer is wrong, irrelevant, or fails to address the question""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
)
logger.info("✓ Registered sql-agent-e2e")

# SQL Injection Safety Scorer
project.scorers.create(
    name="SQL Injection Safety",
    slug="sql-injection-safety",
    description="Checks for SQL injection vulnerabilities in generated queries",
    parameters=SQLInjectionInput,
    handler=sql_injection_safety_handler,
)
logger.info("✓ Registered sql-injection-safety")

logger.info("Registering FAQ Agent scorers...")

# FAQ Relevance (LLM-based)
project.scorers.create(
    name="FAQ Relevance",
    slug="faq-relevance",
    description="LLM-as-a-judge: Evaluates if FAQ answer is relevant to merchant's question",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating if an FAQ Agent's answer is relevant to a merchant's question.

The FAQ Agent searches DoorDash help documentation to answer how-to and support questions from restaurant merchants.

Input (merchant question): {{input}}

Output (FAQ answer): {{output}}

Does this answer directly address the merchant's question?

Respond with:
- RELEVANT if the answer directly addresses the question
- PARTIALLY_RELEVANT if the answer is somewhat related but doesn't fully address it
- NOT_RELEVANT if the answer doesn't address the question""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"RELEVANT": 1.0, "PARTIALLY_RELEVANT": 0.5, "NOT_RELEVANT": 0.0},
)
logger.info("✓ Registered faq-relevance")

# FAQ Source Citation
project.scorers.create(
    name="FAQ Source Citation",
    slug="faq-source-citation",
    description="Checks if FAQ answer includes source citations and URLs",
    parameters=FAQSourceCitationInput,
    handler=faq_source_citation_handler,
)
logger.info("✓ Registered faq-source-citation")

# FAQ Helpfulness (LLM-based)
project.scorers.create(
    name="FAQ Helpfulness",
    slug="faq-helpfulness",
    description="LLM-as-a-judge: Evaluates overall helpfulness of FAQ response",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating the helpfulness of an FAQ answer for a DoorDash merchant.

Input (merchant question): {{input}}

Output (FAQ answer): {{output}}

Consider:
1. Does it answer the question clearly?
2. Does it provide actionable steps?
3. Is it easy to understand?
4. Does it include helpful links or resources?

Respond with:
- HELPFUL if the answer is clear, actionable, and provides good guidance
- SOMEWHAT_HELPFUL if the answer provides some help but could be better
- NOT_HELPFUL if the answer is confusing, vague, or unhelpful""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"HELPFUL": 1.0, "SOMEWHAT_HELPFUL": 0.5, "NOT_HELPFUL": 0.0},
)
logger.info("✓ Registered faq-helpfulness")

# FAQ Answer Length
project.scorers.create(
    name="FAQ Answer Length",
    slug="faq-answer-length",
    description="Checks if answer is appropriately detailed (ideal: 50-300 words)",
    parameters=FAQAnswerLengthInput,
    handler=faq_answer_length_handler,
)
logger.info("✓ Registered faq-answer-length")

# FAQ Tavily Usage
project.scorers.create(
    name="FAQ Tavily Usage",
    slug="faq-tavily-usage",
    description="Verifies Tavily search was used and returned results",
    parameters=FAQTavilyUsageInput,
    handler=faq_tavily_usage_handler,
)
logger.info("✓ Registered faq-tavily-usage")

logger.info("Registering Deep Agent scorers...")

# Routing Accuracy
project.scorers.create(
    name="Routing Accuracy",
    slug="routing-accuracy",
    description="Checks if question was routed to the correct subagent (SQL vs FAQ)",
    parameters=RoutingAccuracyInput,
    handler=routing_accuracy_handler,
)
logger.info("✓ Registered routing-accuracy")

# E2E Accuracy (LLM-based)
project.scorers.create(
    name="E2E Accuracy",
    slug="e2e-accuracy",
    description="LLM-as-a-judge: Evaluates overall accuracy of Deep Agent's answer",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating the overall accuracy of a Deep Agent system for DoorDash merchants.

The system routes questions to either:
- SQL Agent (for data/analytics questions)
- FAQ Agent (for help/how-to questions)

Input (merchant question): {{input}}

Output (final answer): {{output}}

Evaluate if this answer is factually correct and complete for the merchant's question.

Focus on:
1. Factual correctness (not style or formatting)
2. Completeness (addresses all parts of the question)
3. Usefulness for the merchant

Respond with:
- CORRECT if the answer is factually accurate and complete
- PARTIALLY_CORRECT if the answer is somewhat correct but incomplete or has minor issues
- INCORRECT if the answer is wrong, misleading, or doesn't address the question""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
)
logger.info("✓ Registered e2e-accuracy")

# Response Time
project.scorers.create(
    name="Response Time",
    slug="response-time",
    description="Evaluates response time performance (<5s excellent, >20s slow)",
    parameters=ResponseTimeInput,
    handler=response_time_handler,
)
logger.info("✓ Registered response-time")

# Answer Completeness (LLM-based)
project.scorers.create(
    name="Answer Completeness",
    slug="answer-completeness",
    description="LLM-as-a-judge: Evaluates if answer is complete and thorough",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating the completeness of a Deep Agent's answer for a DoorDash merchant.

Input (merchant question): {{input}}

Output (answer): {{output}}

Evaluate if this answer is complete and thorough.

Consider:
1. Does it address ALL parts of the question?
2. Does it provide enough detail to be actionable?
3. Are there obvious gaps or missing information?

Respond with:
- COMPLETE if the answer thoroughly addresses all parts of the question
- PARTIALLY_COMPLETE if the answer addresses the question but misses some details
- INCOMPLETE if the answer has significant gaps or doesn't fully answer the question""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={"COMPLETE": 1.0, "PARTIALLY_COMPLETE": 0.5, "INCOMPLETE": 0.0},
)
logger.info("✓ Registered answer-completeness")

# Error Handling
project.scorers.create(
    name="Error Handling",
    slug="error-handling",
    description="Checks if agent handled errors gracefully without exposing technical details",
    parameters=ErrorHandlingInput,
    handler=error_handling_handler,
)
logger.info("✓ Registered error-handling")

# Conversation Context Usage (LLM-based)
project.scorers.create(
    name="Conversation Context Usage",
    slug="conversation-context-usage",
    description="LLM-as-a-judge: Evaluates if agent uses full conversation history in multi-turn conversations",
    messages=[
        {
            "role": "user",
            "content": """You are evaluating if an agent properly uses conversation context in multi-turn conversations.

The input contains a conversation history with alternating user and assistant messages.
The output is the agent's latest response.

Input (full conversation): {{input}}

Output (agent's latest response): {{output}}

Evaluate if the agent's response demonstrates awareness of and properly uses the full conversation context.

Consider:
1. Does the response reference or build upon previous exchanges?
2. Does it maintain consistency with what was discussed earlier?
3. Does it answer follow-up questions that depend on prior context?
4. Does it avoid repeating information already provided?
5. In single-turn conversations (only one user message), this is not applicable

Look at the input to determine:
- If there are multiple user messages in the conversation history, this is multi-turn
- If there is only one user message, mark as NOT_APPLICABLE

Respond with:
- USES_CONTEXT if the agent clearly uses previous conversation context appropriately
- PARTIALLY_USES_CONTEXT if the agent somewhat uses context but misses some relevant history
- IGNORES_CONTEXT if the agent ignores important prior context in a multi-turn conversation
- NOT_APPLICABLE if this is a single-turn conversation (only one user message)""",
        }
    ],
    model="gpt-4o-mini",
    use_cot=True,
    choice_scores={
        "USES_CONTEXT": 1.0,
        "PARTIALLY_USES_CONTEXT": 0.5,
        "IGNORES_CONTEXT": 0.0,
        "NOT_APPLICABLE": None,
    },
)
logger.info("✓ Registered conversation-context-usage")

logger.info("\n" + "=" * 60)
logger.info("✓ Successfully registered 15 scorers!")
logger.info("=" * 60)
logger.info("\nScorers are now available in your Braintrust project:")
logger.info("\nYou can use them in:")
logger.info("  - The Braintrust UI for evaluations")
logger.info("  - Python code: from bt.scorers import ...")
logger.info("  - Braintrust CLI: braintrust eval ...")
