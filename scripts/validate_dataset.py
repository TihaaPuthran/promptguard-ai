
import json
from pathlib import Path

# Locate project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Dataset location
dataset_path = PROJECT_ROOT / "datasets" / "golden_dataset.json"

# Load JSON dataset
with open(dataset_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)

# Basic validation
print("Total test cases:", len(dataset))

# Check required fields
required_fields = ["id", "category", "input", "expected_behavior"]

for test_case in dataset:

    for field in required_fields:

        if field not in test_case:
            raise ValueError(
                f"Missing {field} in {test_case}"
            )

print("All test cases have required fields.")

# Check duplicate IDs
ids = [test["id"] for test in dataset]

if len(ids) != len(set(ids)):
    raise ValueError("Duplicate test case IDs found!")

print("No duplicate IDs found.")
print("Golden Dataset validation successful!")
