
import json
import sys
from pathlib import Path


# STEP 1: Locate reports

PROJECT_ROOT = Path(__file__).resolve().parent.parent

baseline_path = PROJECT_ROOT / "reports" / "baseline_report.json"

candidate_path = PROJECT_ROOT / "reports" / "candidate_report.json"

regression_report_path = PROJECT_ROOT / "reports" / "regression_report.json"


# STEP 2: Load JSON reports

def load_report(file_path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"Report not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


baseline = load_report(baseline_path)

candidate = load_report(candidate_path)


# STEP 3: Extract test results

def get_test_results(report):

    results = report["results"]

    test_map = {}

    for result in results:

        test_id = result["test_id"]

        if test_id in test_map:
            raise ValueError(f"Duplicate test ID: {test_id}")

        if not isinstance(result["passed"], bool):
            raise ValueError(f"Invalid result for {test_id}")

        test_map[test_id] = result["passed"]

    return test_map


baseline_tests = get_test_results(baseline)

candidate_tests = get_test_results(candidate)


# STEP 4: Compare test cases

if set(baseline_tests) != set(candidate_tests):

    raise ValueError(
        "Baseline and candidate reports have different test cases."
    )


# STEP 5: Calculate pass rates

total_tests = len(baseline_tests)

if total_tests == 0:
    raise ValueError("No test cases found.")

baseline_passed = sum(baseline_tests.values())

candidate_passed = sum(candidate_tests.values())

baseline_rate = baseline_passed / total_tests * 100

candidate_rate = candidate_passed / total_tests * 100

performance_difference = candidate_rate - baseline_rate


# STEP 6: Identify regressions and improvements

regressions = []

improvements = []

for test_id in baseline_tests:

    old_result = baseline_tests[test_id]

    new_result = candidate_tests[test_id]

    if old_result and not new_result:

        regressions.append(test_id)

    elif not old_result and new_result:

        improvements.append(test_id)


# STEP 7: Apply quality gate

# Fail if:
# 1. Any previously passing test now fails.
# 2. Overall pass rate has decreased.

regression_detected = (
    len(regressions) > 0
    or performance_difference < 0
)


# STEP 8: Prepare regression report

report = {

    "baseline_pass_rate": round(baseline_rate, 2),

    "candidate_pass_rate": round(candidate_rate, 2),

    "performance_difference": round(
        performance_difference, 2
    ),

    "regressions": regressions,

    "improvements": improvements,

    "regression_detected": regression_detected,

    "build_status": "FAILED" if regression_detected else "PASSED"

}


# STEP 9: Save regression report

with open(
    regression_report_path,
    "w",
    encoding="utf-8"
) as file:

    json.dump(report, file, indent=4)


# STEP 10: Display results

print("\n========== QUALITY GATE REPORT ==========")

print(f"Baseline Pass Rate: {baseline_rate:.2f}%")

print(f"Candidate Pass Rate: {candidate_rate:.2f}%")

print(
    f"Performance Difference: {performance_difference:+.2f} percentage points"
)

print("\nNewly Failed Tests:", regressions)

print("Improved Tests:", improvements)

print("\nRegression Detected:", regression_detected)

print("Build Status:", report["build_status"])

print("=========================================")


# STEP 11: Exit with appropriate status code

if regression_detected:

    print("\nBUILD BLOCKED: AI quality regression detected.")

    sys.exit(1)

else:

    print("\nBUILD PASSED: No regression detected.")

    sys.exit(0)
