"""
Scorers for FAQ Agent evaluation.

These scorers assess the FAQ Agent's ability to:
1. Provide relevant answers from help documentation
2. Cite sources appropriately
3. Handle unclear questions gracefully
"""

from typing import Any, Dict, Optional, List
from autoevals.llm import LLMClassifier


def extract_user_question(input_data: Dict[str, Any]) -> Optional[str]:
    """Extract the user's question from input."""
    if not input_data:
        return None

    # Check messages
    if "messages" in input_data:
        messages = input_data["messages"]
        for msg in messages:
            if isinstance(msg, dict) and msg.get("role") == "user":
                content = msg.get("content")
                if content:
                    return content

    return None


def extract_final_answer(output: Dict[str, Any]) -> Optional[str]:
    """Extract the final answer from FAQ agent output."""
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


def check_for_sources(answer: str) -> Dict[str, Any]:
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
        "[1]",  # Numbered citations
        "[2]",
    ]

    found_indicators = [ind for ind in source_indicators if ind.lower() in answer.lower()]
    has_sources = len(found_indicators) > 0

    # Count URL-like patterns
    source_count = answer.lower().count("http://") + answer.lower().count("https://")

    return {
        "has_sources": has_sources,
        "source_count": source_count,
        "found_indicators": found_indicators
    }


# LLM-as-a-judge scorer for FAQ relevance
faq_relevance_scorer = LLMClassifier(
    name="FAQ Relevance",
    prompt_template="""You are evaluating if an FAQ Agent's answer is relevant to a merchant's question.

The FAQ Agent searches DoorDash help documentation to answer how-to and support questions from restaurant merchants.

Input (merchant question): {{input}}

Output (FAQ answer): {{output}}

Does this answer directly address the merchant's question?

Respond with:
- RELEVANT if the answer directly addresses the question
- PARTIALLY_RELEVANT if the answer is somewhat related but doesn't fully address it
- NOT_RELEVANT if the answer doesn't address the question""",
    choice_scores={"RELEVANT": 1.0, "PARTIALLY_RELEVANT": 0.5, "NOT_RELEVANT": 0.0},
    model="gpt-4o-mini",
    use_cot=True,
)


def faq_source_citation_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check if FAQ answer includes source citations.
    """
    answer = extract_final_answer(output)

    if not answer:
        return {
            "name": "FAQ Source Citation",
            "score": 0.0,
            "metadata": {"reason": "No answer found"}
        }

    source_info = check_for_sources(answer)

    # Score based on source presence
    if source_info["source_count"] >= 2:
        score = 1.0  # Multiple sources = excellent
    elif source_info["has_sources"]:
        score = 0.7  # At least one source = good
    else:
        score = 0.0  # No sources = poor

    return {
        "name": "FAQ Source Citation",
        "score": score,
        "metadata": source_info
    }


# LLM-as-a-judge scorer for FAQ helpfulness
faq_helpfulness_scorer = LLMClassifier(
    name="FAQ Helpfulness",
    prompt_template="""You are evaluating the helpfulness of an FAQ answer for a DoorDash merchant.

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
    choice_scores={"HELPFUL": 1.0, "SOMEWHAT_HELPFUL": 0.5, "NOT_HELPFUL": 0.0},
    model="gpt-4o-mini",
    use_cot=True,
)


def faq_answer_length_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check if answer is appropriately detailed (not too short, not too long).
    """
    answer = extract_final_answer(output)

    if not answer:
        return {
            "name": "FAQ Answer Length",
            "score": 0.0,
            "metadata": {"reason": "No answer found", "length": 0}
        }

    length = len(answer)
    word_count = len(answer.split())

    # Ideal range: 50-500 words
    if word_count < 20:
        score = 0.3  # Too brief
        quality = "too_short"
    elif word_count > 800:
        score = 0.5  # Too verbose
        quality = "too_long"
    elif 50 <= word_count <= 300:
        score = 1.0  # Ideal length
        quality = "ideal"
    else:
        score = 0.8  # Acceptable
        quality = "acceptable"

    return {
        "name": "FAQ Answer Length",
        "score": score,
        "metadata": {
            "character_count": length,
            "word_count": word_count,
            "quality": quality
        }
    }


def faq_tavily_usage_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Verify that Tavily search was used (not returning empty results).
    """
    if not output or "messages" not in output:
        return {
            "name": "FAQ Tavily Usage",
            "score": 0.0,
            "metadata": {"reason": "No output messages"}
        }

    messages = output["messages"]

    # Look for ToolMessage indicating search results
    found_search_results = False
    search_result_count = 0

    for msg in messages:
        if isinstance(msg, dict):
            # Check if this is a tool message with search results
            if "tool_call_id" in msg or "name" in msg:
                content = msg.get("content", "")
                if content and "results" in content.lower():
                    found_search_results = True
                    # Try to count results
                    try:
                        if "Found" in content and "articles" in content:
                            # Extract number from "Found X articles"
                            import re
                            match = re.search(r'Found (\d+) articles', content)
                            if match:
                                search_result_count = int(match.group(1))
                    except:
                        pass

    if not found_search_results:
        score = 0.0
        quality = "no_search"
    elif search_result_count == 0:
        score = 0.2
        quality = "empty_results"
    elif search_result_count >= 3:
        score = 1.0
        quality = "good_results"
    else:
        score = 0.6
        quality = "few_results"

    return {
        "name": "FAQ Tavily Usage",
        "score": score,
        "metadata": {
            "found_search_results": found_search_results,
            "result_count": search_result_count,
            "quality": quality
        }
    }
