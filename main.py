"""Grant Finder Agent v0.1: model-powered research planning."""
import os
from pathlib import Path
from openai import OpenAI, OpenAIError

ROOT = Path(__file__).resolve().parent

def build_plan(request, client, model):
    """Send instructions and the user's request to the model."""
    if not request.strip():
        raise ValueError("Enter a non-empty grant research request.")
    instructions = (ROOT / "instructions.md").read_text(encoding="utf-8")
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=request,
        max_output_tokens=1500,
    )
    return response.output_text or "No text returned; try again."

def main():
    print("Grant Finder Agent v0.1 — research planning only")
    if not os.getenv("OPENAI_API_KEY"):
        print("Set OPENAI_API_KEY as a Codespaces secret first.")
        return 1
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    try:
        request = input("What funding are you looking for? ")
        client = OpenAI(timeout=60, max_retries=1)
        print(build_plan(request, client, model))
        return 0
    except (ValueError, EOFError):
        print("Please provide a funding request.")
        return 1
    except OpenAIError as exc:
        print(f"API request failed ({type(exc).__name__}). Check credentials, billing and model access.")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
