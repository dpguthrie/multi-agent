"""Load evaluation datasets."""

import json
from pathlib import Path

DATASETS_DIR = Path(__file__).parent / "data"


def load_routing_dataset() -> list[dict]:
    """Load routing accuracy test cases."""
    file_path = DATASETS_DIR / "routing_cases.json"
    with open(file_path) as f:
        return json.load(f)


def load_sales_accuracy_dataset() -> list[dict]:
    """Load sales accuracy test cases."""
    file_path = DATASETS_DIR / "sales_accuracy_cases.json"
    with open(file_path) as f:
        return json.load(f)


def load_multi_turn_dataset() -> list[dict]:
    """Load multi-turn conversation test cases."""
    file_path = DATASETS_DIR / "multi_turn_cases.json"
    with open(file_path) as f:
        return json.load(f)
