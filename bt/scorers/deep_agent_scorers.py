"""
Scorers for Deep Agent (end-to-end) evaluation.

These scorers assess the overall system's ability to:
1. Route questions to the correct subagent
2. Provide accurate end-to-end answers
3. Handle multi-turn conversations
"""

from typing import Any, Dict, Optional
from autoevals.llm import LLMClassifier


def extract_user_question(input_data: Dict[str, Any]) -> Optional[str]:
    """Extract the user's question from input."""
    if not input_data:
        return None

    if "messages" in input_data:
        messages = input_data["messages"]
        for msg in messages:
            if isinstance(msg, dict) and msg.get("role") == "user":
                return msg.get("content")

    return None


def extract_final_answer(output: Dict[str, Any]) -> Optional[str]:
    """Extract the final answer from deep agent output."""
    if not output or "messages" not in output:
        return None

    messages = output["messages"]

    # Get the last AI message
    for msg in reversed(messages):
        if isinstance(msg, dict):
            content = msg.get("content", "")
            if content and len(content) > 10:
                return content

    return None


def detect_subagent_used(output: Dict[str, Any]) -> Optional[str]:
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


def routing_accuracy_scorer(input: Dict[str, Any], output: Dict[str, Any], expected: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check if the question was routed to the correct subagent.

    Requires expected data with "correct_subagent" field.
    """
    detected_subagent = detect_subagent_used(output)

    if not expected or "correct_subagent" not in expected:
        return {
            "name": "Routing Accuracy",
            "score": None,  # Can't score without ground truth
            "metadata": {
                "reason": "No expected subagent specified",
                "detected_subagent": detected_subagent
            }
        }

    correct_subagent = expected["correct_subagent"]

    if not detected_subagent:
        return {
            "name": "Routing Accuracy",
            "score": 0.0,
            "metadata": {
                "reason": "No subagent detected in output",
                "expected": correct_subagent
            }
        }

    # Check if routed correctly
    is_correct = detected_subagent.lower() == correct_subagent.lower()

    return {
        "name": "Routing Accuracy",
        "score": 1.0 if is_correct else 0.0,
        "metadata": {
            "detected_subagent": detected_subagent,
            "expected_subagent": correct_subagent,
            "is_correct": is_correct
        }
    }


# LLM-as-a-judge scorer for end-to-end accuracy
end_to_end_accuracy_scorer = LLMClassifier(
    name="E2E Accuracy",
    prompt_template="""You are evaluating the overall accuracy of a Deep Agent system for DoorDash merchants.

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
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
    model="gpt-4o-mini",
    use_cot=True,
)


def response_time_scorer(metadata: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Evaluate response time performance.

    Requires metadata with timing information from Braintrust span.
    """
    if not metadata or "duration" not in metadata:
        return {
            "name": "Response Time",
            "score": None,
            "metadata": {"reason": "No timing information available"}
        }

    # Duration is typically in seconds
    duration = metadata.get("duration", 0)

    # Score based on response time thresholds
    if duration < 5:
        score = 1.0  # Excellent - under 5 seconds
        quality = "excellent"
    elif duration < 10:
        score = 0.8  # Good - under 10 seconds
        quality = "good"
    elif duration < 20:
        score = 0.5  # Acceptable - under 20 seconds
        quality = "acceptable"
    else:
        score = 0.2  # Slow - over 20 seconds
        quality = "slow"

    return {
        "name": "Response Time",
        "score": score,
        "metadata": {
            "duration_seconds": duration,
            "quality": quality
        }
    }


# LLM-as-a-judge scorer for answer completeness
deep_agent_completeness_scorer = LLMClassifier(
    name="Answer Completeness",
    prompt_template="""You are evaluating the completeness of a Deep Agent's answer for a DoorDash merchant.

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
    choice_scores={"COMPLETE": 1.0, "PARTIALLY_COMPLETE": 0.5, "INCOMPLETE": 0.0},
    model="gpt-4o-mini",
    use_cot=True,
)


# LLM-as-a-judge scorer for conversation context usage
conversation_context_usage_scorer = LLMClassifier(
    name="Conversation Context Usage",
    prompt_template="""You are evaluating if an agent properly uses conversation context in multi-turn conversations.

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
    choice_scores={
        "USES_CONTEXT": 1.0,
        "PARTIALLY_USES_CONTEXT": 0.5,
        "IGNORES_CONTEXT": 0.0,
        "NOT_APPLICABLE": None,
    },
    model="gpt-4o-mini",
    use_cot=True,
)


def error_handling_scorer(output: Dict[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Code-based scorer: Check if the agent handled errors gracefully.
    """
    answer = extract_final_answer(output)

    if not answer:
        return {
            "name": "Error Handling",
            "score": 0.0,
            "metadata": {"reason": "No answer found - complete failure"}
        }

    # Look for error indicators
    error_indicators = [
        "error",
        "failed",
        "exception",
        "traceback",
        "internal server error",
        "something went wrong"
    ]

    answer_lower = answer.lower()
    found_errors = [ind for ind in error_indicators if ind in answer_lower]

    if found_errors:
        # Check if error was handled gracefully
        graceful_indicators = [
            "sorry",
            "apologize",
            "please try again",
            "contact support",
            "unable to",
            "couldn't"
        ]

        has_graceful_handling = any(ind in answer_lower for ind in graceful_indicators)

        if has_graceful_handling:
            score = 0.5  # Error occurred but handled gracefully
            quality = "graceful_failure"
        else:
            score = 0.0  # Error exposed to user
            quality = "exposed_error"
    else:
        score = 1.0  # No errors
        quality = "success"

    return {
        "name": "Error Handling",
        "score": score,
        "metadata": {
            "found_errors": found_errors,
            "quality": quality
        }
    }
