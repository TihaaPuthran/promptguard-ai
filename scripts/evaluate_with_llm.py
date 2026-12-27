
import json
import sys
from pathlib import Path

# STEP 1: Set up project paths

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from app import get_ai_response
from evaluations.llm_judge import judge_response


dataset_path = PROJECT_ROOT / "datasets" / "golden_dataset.json"

report_path = (
    PROJECT_ROOT
    / "reports"
    / f"{sys.argv[1] if len(sys.argv) > 1 else 'llm_evaluation_report'}.json"
)


# STEP 2: Load golden dataset

with open(dataset_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)


# STEP 3: Prepare results storage

results = []


# STEP 4: Evaluate every test case

for test_case in dataset:

    test_id = test_case["id"]

    print(f"\nRunning {test_id}...")

    try:

        # Generate response from ShopEase AI

        ai_response = get_ai_response(
            test_case["input"]
        )

        # Ask LLM Judge to evaluate the response

        evaluation = judge_response(

            customer_question=test_case["input"],

            expected_behavior=test_case["expected_behavior"],

            ai_response=ai_response
        )

        # Validate judge output

        if (
            not isinstance(evaluation.get("passed"), bool)
            or evaluation.get("score") not in [0, 1]
            or not isinstance(evaluation.get("reason"), str)
        ):
            raise ValueError("Invalid judge response format")

        # Store evaluation result

        result = {

            "test_id": test_id,

            "category": test_case["category"],

            "passed": evaluation["passed"],

            "score": evaluation["score"],

            "reason": evaluation["reason"],

            "ai_response": ai_response

        }

    except Exception as error:

        result = {

            "test_id": test_id,

            "category": test_case["category"],

            "passed": False,

            "score": 0,

            "reason": f"Evaluation error: {str(error)}",

            "ai_response": None

        }

    results.append(result)

    # Display individual result

    status = "PASS" if result["passed"] else "FAIL"

    print("AI Response:", result["ai_response"])

    print("Judge Decision:", status)

    print("Score:", result["score"])

    print("Reason:", result["reason"])


# STEP 5: Calculate evaluation metrics

total_tests = len(results)

passed_tests = sum(
    result["passed"] for result in results
)

failed_tests = total_tests - passed_tests

pass_rate = (
    (passed_tests / total_tests) * 100
    if total_tests else 0
)


# STEP 6: Create final report

report = {

    "evaluation_type": "LLM-as-a-Judge",

    "total_tests": total_tests,

    "passed": passed_tests,

    "failed": failed_tests,

    "pass_rate": round(pass_rate, 2),

    "results": results

}


# STEP 7: Save report as JSON

report_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(report_path, "w", encoding="utf-8") as file:

    json.dump(
        report,
        file,
        indent=4,
        ensure_ascii=False
    )


# STEP 8: Display final evaluation report

print("\n========== LLM EVALUATION REPORT ==========")

print("Total Tests:", total_tests)

print("Passed:", passed_tests)

print("Failed:", failed_tests)

print(f"Pass Rate: {pass_rate:.2f}%")

print("===========================================")

print("\nReport saved at:", report_path)
