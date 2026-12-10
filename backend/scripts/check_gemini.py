"""
Check that the Gemini connection works: API key, model and structured output.

Run from the backend/ folder:
    python -m scripts.check_gemini

This makes one real (very small) API call.
"""

import sys
import time

from pydantic import BaseModel, Field

from app.agents.llm_client import GeminiClient, LLMError


class CheckAnswer(BaseModel):
    answer: int = Field(description="The numeric answer")
    explanation: str = Field(description="One short sentence")


def main() -> None:
    try:
        client = GeminiClient()
    except LLMError as error:
        sys.exit(f"Not configured: {error}")

    print(f"Main model:     {client.model}")
    print(f"Fallback model: {client.fallback_model or '(none)'}")
    print("Sending a test question...")

    start = time.time()
    try:
        result = client.generate_structured(
            system_instruction="You are a careful calculator.",
            prompt="What is 17 + 25?",
            response_model=CheckAnswer,
        )
    except LLMError as error:
        sys.exit(f"FAILED: {error}")

    print(f"Answered by:    {client.last_model_used} in {time.time() - start:.1f}s")
    print(f"Result:         {result.answer} ({result.explanation})")
    print("OK: Gemini is connected." if result.answer == 42 else "WARNING: unexpected answer.")


if __name__ == "__main__":
    main()
