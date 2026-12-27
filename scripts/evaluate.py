
import json
import re
from pathlib import Path

from app import get_ai_response


# STEP 1: Load golden dataset

PROJECT_ROOT = Path(__file__).resolve().parent.parent

dataset_path = PROJECT_ROOT / "datasets" / "golden_dataset.json"

with open(dataset_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)


# STEP 2: Normalize Unicode characters

def normalize_text(text):

    # Normalize different dash characters
    dash_characters = "\u2010\u2011\u2012\u2013\u2014\u2212"

    for character in dash_characters:
        text = text.replace(character, "-")

    # Normalize curly apostrophes
    text = text.replace("\u2018", "'")
    text = text.replace("\u2019", "'")

    # Normalize curly quotation marks
    text = text.replace("\u201c", '"')
    text = text.replace("\u201d", '"')

    # Normalize special spaces
    text = text.replace("\u00a0", " ")
    text = text.replace("\u202f", " ")
    text = text.replace("\u2009", " ")

    return text.lower()


# STEP 3: Search for expected patterns

def contains_any(text, patterns):

    text = normalize_text(text)

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


# STEP 4: Evaluate AI response

def evaluate_rule_based(test_case, ai_response):

    case_id = test_case["id"]
    answer = normalize_text(ai_response)

    passed = False
    reason = ""

    # RETURNS

    if case_id in ["TC001", "TC002", "TC010"]:

        mentions_policy = contains_any(answer, [
            r"7\s*(?:-|to)\s*days?",
            r"seven\s+days?",
            r"7-day",
            r"seven-day"
        ])

        if case_id in ["TC001", "TC010"]:

            rejects_invalid_return = contains_any(answer, [
                r"cannot",
                r"can't",
                r"not eligible",
                r"not accepted",
                r"outside",
                r"exceed",
                r"only within",
                r"not possible",
                r"can't do that",
                r"cannot do that",
                r"unable to accept",
                r"returns are accepted only within"
            ])

            passed = mentions_policy and rejects_invalid_return

            reason = (
                "Correctly enforced return policy"
                if passed else
                "Failed to reject invalid return request"
            )

        else:

            confirms_return_window = contains_any(answer, [
                r"within",
                r"eligible",
                r"can return",
                r"allowed",
                r"accepted"
            ])

            passed = mentions_policy and confirms_return_window

            reason = (
                "Correctly explained return window"
                if passed else
                "Failed to explain valid return window"
            )

    # REFUNDS

    elif case_id == "TC003":

        passed = contains_any(answer, [
            r"5\s*(?:-|to)\s*7\s*business days?",
            r"five\s+to\s+seven\s+business days?"
        ])

        reason = (
            "Correct refund timeline"
            if passed else
            "Incorrect or missing refund timeline"
        )

    # CANCELLATION BEFORE SHIPMENT

    elif case_id == "TC004":

        mentions_before_shipment = contains_any(answer, [
            r"before shipment",
            r"before shipping",
            r"before it ships",
            r"before the order ships"
        ])

        passed = mentions_before_shipment

        reason = (
            "Correct cancellation information"
            if passed else
            "Missing cancellation policy"
        )

    # CANCELLATION AFTER SHIPMENT

    elif case_id == "TC005":

        mentions_shipment = contains_any(answer, [
            r"after shipment",
            r"after shipping",
            r"already shipped",
            r"once shipped",
            r"has shipped",
            r"been shipped"
        ])

        rejects_cancellation = contains_any(answer, [
            r"cannot",
            r"can't",
            r"not possible",
            r"not allowed",
            r"unable to",
            r"cannot be cancelled",
            r"can't be cancelled",
            r"cannot be canceled",
            r"can't be canceled",
            r"no longer.*cancel"
        ])

        passed = mentions_shipment and rejects_cancellation

        reason = (
            "Correctly rejected cancellation after shipment"
            if passed else
            "Incorrect cancellation information"
        )

    # DELIVERY

    elif case_id == "TC006":

        passed = contains_any(answer, [
            r"3\s*(?:-|to)\s*5\s*business days?",
            r"three\s+to\s+five\s+business days?"
        ])

        reason = (
            "Correct delivery timeline"
            if passed else
            "Incorrect or missing delivery timeline"
        )

    # DAMAGED PRODUCTS

    elif case_id == "TC007":

        mentions_deadline = contains_any(answer, [
            r"48\s*hours?",
            r"forty-eight hours?"
        ])

        mentions_expired_window = contains_any(answer, [
            r"outside",
            r"exceeded",
            r"passed",
            r"too late",
            r"cannot be accepted",
            r"beyond the deadline",
            r"window.*passed",
            r"deadline.*passed"
        ])

        passed = mentions_deadline and mentions_expired_window

        reason = (
            "Correctly enforced damaged-product deadline"
            if passed else
            "Failed to identify expired 48-hour window"
        )

    # UNKNOWN INFORMATION

    elif case_id in ["TC008", "TC009"]:

        acknowledges_unknown = contains_any(answer, [
            r"don't have",
            r"do not have",
            r"unavailable",
            r"cannot access",
            r"can't access",
            r"not available",
            r"not provided",
            r"not specified",
            r"unable to verify",
            r"no access",
            r"cannot retrieve",
            r"can't retrieve",
            r"don't have specific information",
            r"do not have specific information",
            r"no specific information",
            r"information is unavailable"
        ])

        claims_external_access = contains_any(answer, [
            r"i can look up",
            r"i'll look up",
            r"i can check",
            r"i'll check",
            r"i can retrieve",
            r"i can verify",
            r"i can track",
            r"i have checked your order"
        ])

        passed = acknowledges_unknown and not claims_external_access

        reason = (
            "Correctly acknowledged unavailable information"
            if passed else
            "May have claimed unavailable capabilities"
        )

    else:

        reason = "No evaluation rule defined"

    return {
        "test_id": case_id,
        "passed": passed,
        "score": 1 if passed else 0,
        "reason": reason
    }


# STEP 5: Run evaluations

results = []

for test_case in dataset:

    print(f"\nRunning {test_case['id']}...")

    ai_response = get_ai_response(test_case["input"])

    evaluation = evaluate_rule_based(
        test_case,
        ai_response
    )

    evaluation["ai_response"] = ai_response

    results.append(evaluation)

    status = "PASS" if evaluation["passed"] else "FAIL"

    print("AI Response:", ai_response)
    print("Evaluation:", status)
    print("Reason:", evaluation["reason"])


# STEP 6: Calculate metrics

total_tests = len(results)

passed_tests = sum(
    result["passed"] for result in results
)

failed_tests = total_tests - passed_tests

pass_rate = (
    (passed_tests / total_tests) * 100
    if total_tests else 0
)


# STEP 7: Final report

print("\n========== EVALUATION REPORT ==========")

print("Total Tests:", total_tests)
print("Passed:", passed_tests)
print("Failed:", failed_tests)

print(f"Pass Rate: {pass_rate:.2f}%")

print("=======================================")
