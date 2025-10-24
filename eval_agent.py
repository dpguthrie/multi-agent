#!/usr/bin/env python3
"""
SQL Agent Evaluation Script.

Evaluates the SQL Agent's performance on data/analytics questions using:
- Dataset: SQL Agent test cases (16 cases covering sales, orders, menu, etc.)
- Scorers: SQL Validity, Restaurant Scoping, SQL Agent E2E Quality, SQL Injection Safety

This runs the Deep Agent (which routes to SQL Agent) against each test case
and evaluates the results using registered Braintrust scorers.
"""

import logging

import braintrust
from autoevals import LLMClassifier
from braintrust_langchain import set_global_handler
from langchain_core.messages.base import messages_to_dict

from src.agents.deep_agent import get_deep_agent
from src.config import get_settings
from src.tracing import ImprovedBraintrustCallbackHandler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


settings = get_settings()
project_name = settings.project_name

logger = braintrust.init_logger(project_name)
handler = ImprovedBraintrustCallbackHandler(logger=logger)
set_global_handler(handler)


# ============================================================================
# LLM Judge Scorers using LLMClassifier
# ============================================================================

# SQL Agent E2E Quality prompt
sql_e2e_quality_prompt = """You are evaluating a SQL Agent's response to a user question about restaurant data.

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
- INCORRECT if the answer is wrong, irrelevant, or fails to address the question"""

sql_e2e_quality_scorer = LLMClassifier(
    name="SQL Agent E2E Quality",
    prompt_template=sql_e2e_quality_prompt,
    choice_scores={"CORRECT": 1.0, "PARTIALLY_CORRECT": 0.5, "INCORRECT": 0.0},
    use_cot=True,
    model="gpt-4o-mini",
)

# Answer Completeness prompt
answer_completeness_prompt = """You are evaluating the completeness of a SQL Agent's answer for a DoorDash merchant.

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
- INCOMPLETE if the answer has significant gaps or doesn't fully answer the question"""

answer_completeness_scorer = LLMClassifier(
    name="Answer Completeness",
    prompt_template=answer_completeness_prompt,
    choice_scores={"COMPLETE": 1.0, "PARTIALLY_COMPLETE": 0.5, "INCOMPLETE": 0.0},
    use_cot=True,
    model="gpt-4o-mini",
)

# Conversation Context Usage prompt
conversation_context_prompt = """You are evaluating if an agent properly uses conversation context in multi-turn conversations.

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
- NOT_APPLICABLE if this is a single-turn conversation (only one user message)"""

conversation_context_scorer = LLMClassifier(
    name="Conversation Context Usage",
    prompt_template=conversation_context_prompt,
    choice_scores={
        "USES_CONTEXT": 1.0,
        "PARTIALLY_USES_CONTEXT": 0.5,
        "IGNORES_CONTEXT": 0.0,
        "NOT_APPLICABLE": None,
    },
    use_cot=True,
    model="gpt-4o-mini",
)


def task(input: dict):
    agent = get_deep_agent()
    result = agent.invoke(input)  # type: ignore
    return {"messages": messages_to_dict(result["messages"])}


braintrust.Eval(
    name=project_name,
    data=braintrust.init_dataset(project=project_name, name="SQL Agent Evaluation Dataset"),
    task=task,
    scores=[  # type: ignore
        sql_e2e_quality_scorer,
        answer_completeness_scorer,
        conversation_context_scorer,
    ],
    metadata={
        "agent": "all",
        "version": "1.0",
        "model": settings.openai_model,
    },
)
