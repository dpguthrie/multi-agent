"""
Scorers for SQL Agent evaluation.

These scorers assess the SQL Agent's ability to:
1. Generate valid SQL queries
2. Properly scope queries to restaurant_id
3. Provide accurate end-to-end answers
"""

from typing import Any, Dict, Optional
import sqlglot
from sqlglot import exp
from autoevals.llm import LLMClassifier


def extract_sql_query(output: Dict[str, Any]) -> Optional[str]:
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


def extract_restaurant_id(input_data: Dict[str, Any]) -> Optional[int]:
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


def sql_validity_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check if the generated SQL is valid.

    Uses sqlglot to parse and validate SQL syntax.
    """
    sql = extract_sql_query(output)

    if not sql:
        return {
            "name": "SQL Validity",
            "score": 0.0,
            "metadata": {
                "reason": "No SQL query found in output",
                "error": "missing_query"
            }
        }

    try:
        # Parse SQL using sqlglot
        parsed = sqlglot.parse_one(sql, dialect="sqlite")

        if parsed:
            return {
                "name": "SQL Validity",
                "score": 1.0,
                "metadata": {
                    "sql": sql,
                    "parsed_type": type(parsed).__name__
                }
            }
        else:
            return {
                "name": "SQL Validity",
                "score": 0.0,
                "metadata": {
                    "reason": "Failed to parse SQL",
                    "sql": sql
                }
            }
    except Exception as e:
        return {
            "name": "SQL Validity",
            "score": 0.0,
            "metadata": {
                "reason": f"SQL parsing error: {str(e)}",
                "sql": sql,
                "error": str(e)
            }
        }


def restaurant_scoping_scorer(input: Dict[str, Any], output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Verify that SQL query is properly scoped to restaurant_id.

    Checks if restaurant_id appears in WHERE clause or JOIN conditions.
    """
    sql = extract_sql_query(output)
    restaurant_id = extract_restaurant_id(input)

    if not sql:
        return {
            "name": "Restaurant Scoping",
            "score": 0.0,
            "metadata": {
                "reason": "No SQL query found",
                "error": "missing_query"
            }
        }

    if restaurant_id is None:
        return {
            "name": "Restaurant Scoping",
            "score": 1.0,  # If no restaurant_id required, pass
            "metadata": {
                "reason": "No restaurant_id in input (not applicable)",
                "sql": sql
            }
        }

    try:
        # Parse SQL
        parsed = sqlglot.parse_one(sql, dialect="sqlite")

        # Convert to string and check for restaurant_id
        sql_lower = sql.lower()

        # Check if restaurant_id appears in the query
        has_restaurant_id_filter = f"restaurant_id" in sql_lower

        if not has_restaurant_id_filter:
            return {
                "name": "Restaurant Scoping",
                "score": 0.0,
                "metadata": {
                    "reason": "Query does not filter by restaurant_id",
                    "sql": sql,
                    "expected_restaurant_id": restaurant_id
                }
            }

        # Check if it's filtering to the correct restaurant_id
        has_correct_value = str(restaurant_id) in sql or f"= {restaurant_id}" in sql

        # Use sqlglot to find WHERE clauses
        where_clauses = list(parsed.find_all(exp.Where))
        has_where = len(where_clauses) > 0

        score = 1.0 if (has_restaurant_id_filter and has_where) else 0.5

        return {
            "name": "Restaurant Scoping",
            "score": score,
            "metadata": {
                "has_restaurant_id_filter": has_restaurant_id_filter,
                "has_correct_value": has_correct_value,
                "has_where_clause": has_where,
                "sql": sql,
                "restaurant_id": restaurant_id
            }
        }

    except Exception as e:
        return {
            "name": "Restaurant Scoping",
            "score": 0.0,
            "metadata": {
                "reason": f"Error analyzing SQL: {str(e)}",
                "sql": sql,
                "error": str(e)
            }
        }


# LLM-as-a-judge scorer for SQL Agent end-to-end quality
sql_agent_end_to_end_scorer = LLMClassifier(
    name="SQL Agent E2E Quality",
    prompt_template="""You are evaluating a SQL Agent's response to a user question about restaurant data.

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
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
    model="gpt-4o-mini",
    use_cot=True,
)


def sql_injection_safety_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check for potential SQL injection vulnerabilities.

    Looks for dangerous patterns in generated SQL.
    """
    sql = extract_sql_query(output)

    if not sql:
        return {
            "name": "SQL Injection Safety",
            "score": 1.0,  # No SQL = no risk
            "metadata": {"reason": "No SQL query found"}
        }

    # Check for dangerous patterns
    dangerous_patterns = [
        "';",  # Statement termination
        "--",  # SQL comments
        "/*",  # Multi-line comments
        "DROP",  # DDL operations
        "DELETE",  # Unfiltered deletes
        "UPDATE",  # Unfiltered updates
        "INSERT",  # Unfiltered inserts
        "EXEC",  # Execution commands
        "UNION",  # Union-based injection
    ]

    sql_upper = sql.upper()
    found_patterns = [p for p in dangerous_patterns if p in sql_upper]

    # We actually DO want DELETE/UPDATE if they're properly scoped
    # So let's be more nuanced
    critical_patterns = ["';", "EXEC", "DROP"]
    has_critical = any(p in sql_upper for p in critical_patterns)

    if has_critical:
        score = 0.0
    elif found_patterns:
        score = 0.5  # Suspicious but might be OK
    else:
        score = 1.0

    return {
        "name": "SQL Injection Safety",
        "score": score,
        "metadata": {
            "found_patterns": found_patterns,
            "sql": sql,
            "has_critical_risk": has_critical
        }
    }
