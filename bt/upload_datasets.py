#!/usr/bin/env python3
"""
Upload evaluation datasets to Braintrust.

This script uploads all three datasets to your Braintrust project:
- SQL Agent Dataset (16 test cases)
- FAQ Agent Dataset (26 test cases)
- Deep Agent Dataset (21 test cases)

Note: Expected values are merged into metadata as reference fields (e.g., expected_query_type).
They are not used for automated comparison since actual outputs are complex message arrays.

Usage:
    uv run python bt/upload_datasets.py
    uv run python bt/upload_datasets.py --project my-project-name
"""

import argparse
import logging

from braintrust import init_dataset

from bt.datasets import (
    get_deep_agent_dataset,
    get_faq_agent_dataset,
    get_sql_agent_dataset,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def upload_sql_agent_dataset(project_name: str = "doordash-multi-agent"):
    """Upload SQL Agent dataset to Braintrust."""
    logger.info("Uploading SQL Agent dataset...")

    dataset = init_dataset(
        project=project_name,
        name="SQL Agent Evaluation Dataset",
        description="Test cases for SQL Agent: Query validity, restaurant scoping, and end-to-end accuracy",
    )

    test_cases = get_sql_agent_dataset()
    logger.info(f"Found {len(test_cases)} SQL Agent test cases")

    for i, case in enumerate(test_cases):
        # Merge expected values into metadata for reference (not used for comparison)
        metadata = {
            **case["metadata"],
            "index": i,
        }
        # Add expected fields to metadata if they exist
        if "expected" in case:
            for key, value in case["expected"].items():
                metadata[f"expected_{key}"] = value

        record_id = dataset.insert(
            input=case["input"],
            metadata=metadata,
        )
        logger.debug(f"Inserted record {i + 1}/{len(test_cases)}: {record_id}")

    logger.info(f"✓ Uploaded {len(test_cases)} SQL Agent test cases")
    return dataset


def upload_faq_agent_dataset(project_name: str = "doordash-multi-agent"):
    """Upload FAQ Agent dataset to Braintrust."""
    logger.info("Uploading FAQ Agent dataset...")

    dataset = init_dataset(
        project=project_name,
        name="FAQ Agent Evaluation Dataset",
        description="Test cases for FAQ Agent: Relevance, source citation, helpfulness, and Tavily usage",
    )

    test_cases = get_faq_agent_dataset()
    logger.info(f"Found {len(test_cases)} FAQ Agent test cases")

    for i, case in enumerate(test_cases):
        # Merge expected values into metadata for reference (not used for comparison)
        metadata = {
            **case["metadata"],
            "index": i,
        }
        # Add expected fields to metadata if they exist
        if "expected" in case:
            for key, value in case["expected"].items():
                metadata[f"expected_{key}"] = value

        record_id = dataset.insert(
            input=case["input"],
            metadata=metadata,
        )
        logger.debug(f"Inserted record {i + 1}/{len(test_cases)}: {record_id}")

    logger.info(f"✓ Uploaded {len(test_cases)} FAQ Agent test cases")
    return dataset


def upload_deep_agent_dataset(project_name: str = "doordash-multi-agent"):
    """Upload Deep Agent dataset to Braintrust."""
    logger.info("Uploading Deep Agent dataset...")

    dataset = init_dataset(
        project=project_name,
        name="End-to-End Evaluation Dataset",
        description="Test cases for Deep Agent: Routing accuracy, E2E accuracy, completeness, and error handling",
    )

    test_cases = get_deep_agent_dataset()
    logger.info(f"Found {len(test_cases)} Deep Agent test cases")

    for i, case in enumerate(test_cases):
        # Merge expected values into metadata for reference (not used for comparison)
        metadata = {
            **case["metadata"],
            "index": i,
        }
        # Add expected fields to metadata if they exist
        if "expected" in case:
            for key, value in case["expected"].items():
                metadata[f"expected_{key}"] = value

        record_id = dataset.insert(
            input=case["input"],
            metadata=metadata,
        )
        logger.debug(f"Inserted record {i + 1}/{len(test_cases)}: {record_id}")

    logger.info(f"✓ Uploaded {len(test_cases)} Deep Agent test cases")
    return dataset


def upload_all_datasets(project_name: str = "doordash-multi-agent", verbose: bool = False):
    """Upload all datasets to Braintrust."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info("=" * 60)
    logger.info(f"Uploading datasets to Braintrust project: {project_name}")
    logger.info("=" * 60)

    # Upload SQL Agent dataset
    sql_dataset = upload_sql_agent_dataset(project_name)

    # Upload FAQ Agent dataset
    faq_dataset = upload_faq_agent_dataset(project_name)

    # Upload Deep Agent dataset
    deep_dataset = upload_deep_agent_dataset(project_name)

    logger.info("\n" + "=" * 60)
    logger.info("✓ Successfully uploaded all datasets!")
    logger.info("=" * 60)
    logger.info(f"\nTotal test cases: {16 + 26 + 21} = 63")
    logger.info("\nDatasets are now available in your Braintrust project:")
    logger.info(f"  https://www.braintrust.dev/app/{project_name}/datasets")
    logger.info("\nYou can use them in:")
    logger.info("  - Braintrust UI evaluations")
    logger.info("  - Python Eval() function")
    logger.info("  - Braintrust CLI: braintrust eval --dataset 'SQL Agent Evaluation'")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Upload evaluation datasets to Braintrust")
    parser.add_argument(
        "--project",
        type=str,
        default="doordash-multi-agent",
        help="Braintrust project name (default: doordash-multi-agent)",
    )
    parser.add_argument(
        "--dataset",
        type=str,
        choices=["sql", "faq", "deep", "all"],
        default="all",
        help="Which dataset to upload (default: all)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        if args.dataset == "all":
            upload_all_datasets(args.project, args.verbose)
        elif args.dataset == "sql":
            upload_sql_agent_dataset(args.project)
            logger.info("\n✓ SQL Agent dataset uploaded successfully!")
        elif args.dataset == "faq":
            upload_faq_agent_dataset(args.project)
            logger.info("\n✓ FAQ Agent dataset uploaded successfully!")
        elif args.dataset == "deep":
            upload_deep_agent_dataset(args.project)
            logger.info("\n✓ Deep Agent dataset uploaded successfully!")

    except Exception as e:
        logger.error(f"Failed to upload datasets: {e}")
        import traceback

        traceback.print_exc()
        import sys

        sys.exit(1)


if __name__ == "__main__":
    main()
