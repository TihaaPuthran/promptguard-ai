
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# STEP 1: Load environment variables
load_dotenv()

# STEP 2: Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# STEP 3: Locate and read system prompt
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROMPT_VERSION = os.getenv("PROMPT_VERSION", "baseline")

prompt_path = PROJECT_ROOT / "prompts" / f"{PROMPT_VERSION}.txt"

with open(prompt_path, "r", encoding="utf-8") as file:
    system_prompt = file.read()


# STEP 4: Create a function to get AI response
def get_ai_response(user_question):

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_question
            }
        ],

        temperature=0.1,
        max_completion_tokens=300
    )

    return response.choices[0].message.content


# STEP 5: Run our first test
if __name__ == "__main__":

    question = "Can I return a product after 30 days?"

    answer = get_ai_response(question)

    print("\nCustomer Question:")
    print(question)

    print("\nShopEase AI Response:")
    print(answer)
