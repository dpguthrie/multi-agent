#!/usr/bin/env python3
"""
Example evaluation script for DoorDash Multi-Agent System.

This script demonstrates how to run evaluations using the datasets and scorers.

Usage:
    # Run all evaluations
    uv run python bt/examples/run_evaluation.py

    # Run specific agent
    uv run python bt/examples/run_evaluation.py --agent sql
    uv run python bt/examples/run_evaluation.py --agent faq
    uv run python bt/examples/run_evaluation.py --agent deep
"""

import argparse
import logging
from typing import Any, Dict

from braintrust import Eval, init

# Import datasets
from bt.datasets import (
    get_sql_agent_dataset,
    get_faq_agent_dataset,
    get_deep_agent_dataset,
    get_sql_agent_dataset_by_category,
)

# Import scorers
from bt.scorers import (
    SQL_AGENT_SCORERS,
    FAQ_AGENT_SCORERS,
    DEEP_AGENT_SCORERS,
)

# Import agents
from src.agents.sql import get_sql_agent
from src.agents.faq import get_faq_agent
from src.agents.deep_agent import get_deep_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def run_sql_agent_evaluation(category: str | None = None):
    """
    Run evaluation on SQL Agent.

    Args:
        category: Optional category filter (e.g., "sales", "orders")
    """
    logger.info("Starting SQL Agent evaluation...")

    # Get agent
    agent = get_sql_agent()

    # Get dataset
    if category:
        dataset_fn = lambda: get_sql_agent_dataset_by_category(category)
        eval_name = f"SQL Agent - {category.title()} Questions"
    else:
        dataset_fn = get_sql_agent_dataset
        eval_name = "SQL Agent - Full Dataset"

    # Run evaluation
    result = Eval(
        name=eval_name,
        data=dataset_fn,
        task=lambda input: agent.invoke(input),
        scores=SQL_AGENT_SCORERS,
        metadata={
            "agent": "sql",
            "version": "1.0",
            "category": category,
        }
    )

    logger.info(f"SQL Agent evaluation complete!")
    logger.info(f"Results: {result.url}")
    return result


def run_faq_agent_evaluation(category: str | None = None):
    """
    Run evaluation on FAQ Agent.

    Args:
        category: Optional category filter (e.g., "menu", "operations")
    """
    logger.info("Starting FAQ Agent evaluation...")

    # Get agent
    agent = get_faq_agent()

    # Get dataset
    if category:
        from bt.datasets import get_faq_agent_dataset_by_category
        dataset_fn = lambda: get_faq_agent_dataset_by_category(category)
        eval_name = f"FAQ Agent - {category.title()} Questions"
    else:
        dataset_fn = get_faq_agent_dataset
        eval_name = "FAQ Agent - Full Dataset"

    # Run evaluation
    result = Eval(
        name=eval_name,
        data=dataset_fn,
        task=lambda input: agent.invoke(input),
        scores=FAQ_AGENT_SCORERS,
        metadata={
            "agent": "faq",
            "version": "1.0",
            "category": category,
        }
    )

    logger.info(f"FAQ Agent evaluation complete!")
    logger.info(f"Results: {result.url}")
    return result


def run_deep_agent_evaluation(category: str | None = None):
    """
    Run evaluation on Deep Agent (end-to-end).

    Args:
        category: Optional category filter (e.g., "routing", "conversation")
    """
    logger.info("Starting Deep Agent evaluation...")

    # Get agent
    agent = get_deep_agent()

    # Get dataset
    if category:
        from bt.datasets import get_deep_agent_dataset_by_category
        dataset_fn = lambda: get_deep_agent_dataset_by_category(category)
        eval_name = f"Deep Agent - {category.title()}"
    else:
        dataset_fn = get_deep_agent_dataset
        eval_name = "Deep Agent - Full Dataset"

    # Run evaluation
    result = Eval(
        name=eval_name,
        data=dataset_fn,
        task=lambda input: agent.invoke(input),
        scores=DEEP_AGENT_SCORERS,
        metadata={
            "agent": "deep",
            "version": "1.0",
            "category": category,
        }
    )

    logger.info(f"Deep Agent evaluation complete!")
    logger.info(f"Results: {result.url}")
    return result


def run_quick_evaluation():
    """
    Run a quick evaluation with just a few test cases from each agent.

    Useful for smoke testing and debugging.
    """
    logger.info("Running quick evaluation (first 3 cases from each agent)...")

    # SQL Agent - Sales only
    logger.info("\n=== SQL Agent - Sales Questions ===")
    run_sql_agent_evaluation(category="sales")

    # FAQ Agent - Menu only
    logger.info("\n=== FAQ Agent - Menu Questions ===")
    run_faq_agent_evaluation(category="menu")

    # Deep Agent - Routing only
    logger.info("\n=== Deep Agent - Routing ===")
    run_deep_agent_evaluation(category="routing")

    logger.info("\n✓ Quick evaluation complete!")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run Braintrust evaluations on DoorDash Multi-Agent System"
    )
    parser.add_argument(
        "--agent",
        choices=["sql", "faq", "deep", "all", "quick"],
        default="quick",
        help="Which agent to evaluate (default: quick)"
    )
    parser.add_argument(
        "--category",
        type=str,
        help="Filter by category (e.g., 'sales', 'menu', 'routing')"
    )
    parser.add_argument(
        "--project",
        type=str,
        default="doordash-multi-agent",
        help="Braintrust project name"
    )

    args = parser.parse_args()

    # Initialize Braintrust
    init(project=args.project)
    logger.info(f"Initialized Braintrust project: {args.project}")

    # Run evaluations
    if args.agent == "quick":
        run_quick_evaluation()
    elif args.agent == "sql":
        run_sql_agent_evaluation(category=args.category)
    elif args.agent == "faq":
        run_faq_agent_evaluation(category=args.category)
    elif args.agent == "deep":
        run_deep_agent_evaluation(category=args.category)
    elif args.agent == "all":
        logger.info("Running all evaluations...")
        run_sql_agent_evaluation()
        run_faq_agent_evaluation()
        run_deep_agent_evaluation()
        logger.info("\n✓ All evaluations complete!")


if __name__ == "__main__":
    main()
