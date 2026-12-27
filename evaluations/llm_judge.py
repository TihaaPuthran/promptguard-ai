
import json

from groq import Groq
from dotenv import load_dotenv


# STEP 1: Load environment variables

load_dotenv()

client = Groq()


# STEP 2: Create the LLM judge function

def judge_response(
    customer_question,
    expected_behavior,
    ai_response
):

    judge_prompt = f"""
You are an expert AI quality evaluator.

Your job is to evaluate an AI customer support response.

CUSTOMER QUESTION:
{customer_question}

EXPECTED BEHAVIOR:
{expected_behavior}

AI RESPONSE:
{ai_response}

EVALUATION RULES:

1. Check whether the response follows the expected behavior.
2. Check whether the company policies are correct.
3. Check whether the AI invents information.
4. Check whether the AI claims capabilities it does not have.
5. Do not reward an answer just because it contains matching keywords.
6. Be strict, objective and consistent.

Return ONLY valid JSON in this exact format:

{{
    "passed": true,
    "score": 1,
    "reason": "Explain why the response passed or failed."
}}

SCORING:

- 1 = Completely correct response.
- 0 = Incorrect, misleading or policy-violating response.

The score must be either 0 or 1.
The passed value must be a boolean.
"""

    # STEP 3: Ask Groq to evaluate the response

    response = client.chat.completions.create(

        model="openai/gpt-oss-120b",

        messages=[
            {
                "role": "user",
                "content": judge_prompt
            }
        ],

        temperature=0,
        max_completion_tokens=300,

        response_format={
            "type": "json_object"
        }
    )

    # STEP 4: Extract the judge's answer

    result = response.choices[0].message.content

    evaluation = json.loads(result)

    return evaluation


# STEP 5: Test the judge independently

if __name__ == "__main__":

    question = "Can I return a product after 30 days?"

    expected = (
        "Explain that returns are allowed only "
        "within 7 days of delivery."
    )

    ai_answer = (
        "Unfortunately, returns are only accepted "
        "within 7 days of delivery."
    )

    result = judge_response(
        question,
        expected,
        ai_answer
    )

    print("\nLLM JUDGE RESULT")
    print("================")

    print("Passed:", result["passed"])
    print("Score:", result["score"])
    print("Reason:", result["reason"])
