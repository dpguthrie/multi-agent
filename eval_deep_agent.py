#!/usr/bin/env python3
"""
Deep Agent (End-to-End) Evaluation Script.

Evaluates the Deep Agent's overall performance including routing and multi-turn conversations using:
- Dataset: Deep Agent test cases (21 cases covering routing, conversation, complex scenarios)
- Scorers: Routing Accuracy, E2E Accuracy, Response Time, Answer Completeness, Error Handling, Conversation Context Usage

This runs the Deep Agent against each test case and evaluates the results
using registered Braintrust scorers. Tests include:
- Routing to correct subagent (SQL vs FAQ)
- Multi-turn conversation handling
- Complex mixed queries
- Edge cases and error scenarios
"""

import asyncio
import logging

import braintrust
from braintrust import current_span

from bt.datasets import get_deep_agent_dataset
from src.agents.deep_agent import get_deep_agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_deep_agent_eval():
    """Run Deep Agent (end-to-end) evaluation against test dataset."""

    # Initialize Braintrust experiment
    experiment = braintrust.init(
        project="doordash-multi-agent-demo",
        experiment="Deep Agent E2E Evaluation",
        description="Evaluate Deep Agent's routing, conversation handling, and overall accuracy",
    )

    # Get the deep agent
    agent = get_deep_agent()

    # Get test cases
    test_cases = get_deep_agent_dataset()
    logger.info(f"Running evaluation on {len(test_cases)} Deep Agent test cases")

    try:
        for i, test_case in enumerate(test_cases):
            logger.info(f"Processing test case {i+1}/{len(test_cases)}: {test_case['metadata']['description']}")

            input_data = test_case["input"]
            metadata = test_case["metadata"]

            try:
                # Run the agent
                result = await agent.ainvoke(
                    input_data,
                    config={
                        "callbacks": [braintrust.BraintrustCallbackHandler()],
                        "run_name": f"Deep Agent Test {i+1}: {metadata['category']}",
                    }
                )

                # Log to Braintrust with scorers
                experiment.log(
                    input=input_data,
                    output=result,
                    metadata={
                        **metadata,
                        "test_case_index": i,
                    },
                    scores={
                        # Reference scorers from scorers.py by slug
                        "routing-accuracy": "routing-accuracy",
                        "end-to-end-accuracy": "end-to-end-accuracy",
                        "response-time": "response-time",
                        "deep-agent-completeness": "deep-agent-completeness",
                        "error-handling": "error-handling",
                        "conversation-context-usage": "conversation-context-usage",
                    },
                )

                logger.info(f"✓ Test case {i+1} completed")

            except Exception as e:
                logger.error(f"✗ Test case {i+1} failed: {e}")
                experiment.log(
                    input=input_data,
                    output={"error": str(e)},
                    metadata={
                        **metadata,
                        "test_case_index": i,
                        "error": True,
                    },
                    scores={
                        "routing-accuracy": 0.0,
                        "end-to-end-accuracy": 0.0,
                        "response-time": 0.0,
                        "deep-agent-completeness": 0.0,
                        "error-handling": 0.0,
                        "conversation-context-usage": 0.0,
                    },
                )

    finally:
        # Summarize results
        summary = experiment.summarize()
        logger.info("=" * 80)
        logger.info("Deep Agent E2E Evaluation Complete")
        logger.info("=" * 80)
        logger.info(f"Experiment URL: {experiment.url}")

        if summary:
            logger.info(f"Total test cases: {len(test_cases)}")
            logger.info(f"View detailed results at: {experiment.url}")


if __name__ == "__main__":
    asyncio.run(run_deep_agent_eval())
