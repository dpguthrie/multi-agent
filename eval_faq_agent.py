#!/usr/bin/env python3
"""
FAQ Agent Evaluation Script.

Evaluates the FAQ Agent's performance on help/support questions using:
- Dataset: FAQ Agent test cases (26 cases covering account, menu, operations, etc.)
- Scorers: FAQ Relevance, FAQ Source Citation, FAQ Helpfulness, FAQ Answer Length, FAQ Tavily Usage

This runs the Deep Agent (which routes to FAQ Agent) against each test case
and evaluates the results using registered Braintrust scorers.
"""

import asyncio
import logging

import braintrust
from braintrust import current_span

from bt.datasets import get_faq_agent_dataset
from src.agents.deep_agent import get_deep_agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_faq_agent_eval():
    """Run FAQ Agent evaluation against test dataset."""

    # Initialize Braintrust experiment
    experiment = braintrust.init(
        project="doordash-multi-agent-demo",
        experiment="FAQ Agent Evaluation",
        description="Evaluate FAQ Agent's search, relevance, and answer quality",
    )

    # Get the deep agent (which will route FAQ questions to FAQ Agent)
    agent = get_deep_agent()

    # Get test cases
    test_cases = get_faq_agent_dataset()
    logger.info(f"Running evaluation on {len(test_cases)} FAQ Agent test cases")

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
                        "run_name": f"FAQ Agent Test {i+1}: {metadata['category']}",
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
                        "faq-relevance": "faq-relevance",
                        "faq-source-citation": "faq-source-citation",
                        "faq-helpfulness": "faq-helpfulness",
                        "faq-answer-length": "faq-answer-length",
                        "faq-tavily-usage": "faq-tavily-usage",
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
                        "faq-relevance": 0.0,
                        "faq-source-citation": 0.0,
                        "faq-helpfulness": 0.0,
                        "faq-answer-length": 0.0,
                        "faq-tavily-usage": 0.0,
                    },
                )

    finally:
        # Summarize results
        summary = experiment.summarize()
        logger.info("=" * 80)
        logger.info("FAQ Agent Evaluation Complete")
        logger.info("=" * 80)
        logger.info(f"Experiment URL: {experiment.url}")

        if summary:
            logger.info(f"Total test cases: {len(test_cases)}")
            logger.info(f"View detailed results at: {experiment.url}")


if __name__ == "__main__":
    asyncio.run(run_faq_agent_eval())
