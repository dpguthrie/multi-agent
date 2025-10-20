"""LLM-as-Judge scorers for Braintrust evaluations."""

import re

from langchain_openai import ChatOpenAI

from src.config.settings import get_settings


def score_routing_accuracy(output: dict, expected: dict) -> dict:
    """
    Score routing accuracy - exact match scorer.

    Args:
        output: Agent response with agent_type
        expected: Expected agent type

    Returns:
        Score dict with name and score (0.0 or 1.0)
    """
    actual_agent = output.get("agent_type", "unknown")
    expected_agent = expected.get("expected_agent", "unknown")

    score = 1.0 if actual_agent == expected_agent else 0.0

    return {
        "name": "Routing Accuracy",
        "score": score,
        "metadata": {
            "actual": actual_agent,
            "expected": expected_agent
        }
    }


def score_sales_data_quality(output: str, expected: dict) -> dict:
    """
    Score sales data quality using LLM-as-Judge.

    Args:
        output: Agent's response text
        expected: Expected data context

    Returns:
        Score dict with normalized score (0.0-1.0)
    """
    settings = get_settings()
    llm = ChatOpenAI(model=settings.openai_mini_model, temperature=0)

    prompt = f"""You are evaluating the quality of a sales data response.

Expected data type: {expected.get('expected_data_type', 'unknown')}
Restaurant ID: {expected.get('restaurant_id', 'unknown')}

Agent Response:
{output}

Evaluate on a scale of 0-10:
- Does it include relevant sales data?
- Is the data type correct (monthly sales, trends, top days, etc.)?
- Is it formatted clearly?
- Is it actionable for a merchant?

Provide your score and brief reasoning in this format:
Score: [0-10]
Reasoning: [Your reasoning]
"""

    response = llm.invoke(prompt)
    content = response.content

    # Extract score
    score_match = re.search(r'Score:\s*(\d+)', content)
    if score_match:
        raw_score = int(score_match.group(1))
        normalized_score = raw_score / 10.0
    else:
        normalized_score = 0.0

    # Extract reasoning
    reasoning_match = re.search(r'Reasoning:\s*(.+)', content, re.DOTALL)
    reasoning = reasoning_match.group(1).strip() if reasoning_match else "No reasoning provided"

    return {
        "name": "Sales Data Quality",
        "score": normalized_score,
        "metadata": {
            "reasoning": reasoning,
            "raw_score": raw_score if score_match else 0
        }
    }


def score_conversation_coherence(output: dict, expected: dict) -> dict:
    """
    Score multi-turn conversation coherence using LLM-as-Judge.

    Args:
        output: Conversation turns
        expected: Expected context (may be empty)

    Returns:
        Score dict with normalized score (0.0-1.0)
    """
    settings = get_settings()
    llm = ChatOpenAI(model=settings.openai_mini_model, temperature=0)

    conversation_text = "\n".join(output.get("turns", []))

    prompt = f"""You are evaluating the coherence of a multi-turn conversation between a merchant and an AI agent.

Conversation:
{conversation_text}

Evaluate on a scale of 0-10:
- Does the agent maintain context across turns?
- Are responses relevant to previous questions?
- Is the conversation flow natural?
- Does the agent avoid repetition and confusion?

Provide your score and brief reasoning in this format:
Score: [0-10]
Reasoning: [Your reasoning]
"""

    response = llm.invoke(prompt)
    content = response.content

    # Extract score
    score_match = re.search(r'Score:\s*(\d+)', content)
    if score_match:
        raw_score = int(score_match.group(1))
        normalized_score = raw_score / 10.0
    else:
        normalized_score = 0.0

    # Extract reasoning
    reasoning_match = re.search(r'Reasoning:\s*(.+)', content, re.DOTALL)
    reasoning = reasoning_match.group(1).strip() if reasoning_match else "No reasoning provided"

    return {
        "name": "Conversation Coherence",
        "score": normalized_score,
        "metadata": {
            "reasoning": reasoning,
            "raw_score": raw_score if score_match else 0
        }
    }
