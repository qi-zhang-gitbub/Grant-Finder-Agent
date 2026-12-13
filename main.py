"""Grant Finder Agent v0.2: model-powered research planning."""
import argparse
import json
import os
from pathlib import Path
from openai import OpenAI, OpenAIError

from knowledge_loader import load_profile

ROOT = Path(__file__).resolve().parent

def build_plan(request, client, model, profile=None):
    """Send instructions and the user's request to the model."""
    if not request.strip():
        raise ValueError("Enter a non-empty grant research request.")
    instructions = (ROOT / "instructions.md").read_text(encoding="utf-8")
    # Keep profile data separate from trusted system instructions.
    payload = request if profile is None else json.dumps({
        "funding_request": request, "organization_profile": profile
    }, ensure_ascii=False)
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=payload,
        max_output_tokens=1500,
    )
    return response.output_text or "No text returned; try again."

def main():
    parser = argparse.ArgumentParser(description="Grant research planner")
    parser.add_argument("--profile", type=Path, help="Directory containing three profile Markdown files")
    args = parser.parse_args()
    print("Grant Finder Agent v0.2 — research planning only")
    if not os.getenv("OPENAI_API_KEY"):
        print("Set OPENAI_API_KEY as a Codespaces secret first.")
        return 1
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    try:
        profile = load_profile(args.profile) if args.profile else None
        request = input("What funding are you looking for? ")
        client = OpenAI(timeout=60, max_retries=1)
        print(build_plan(request, client, model, profile))
        return 0
    except (ValueError, OSError) as exc:
        print(f"Input or profile error: {exc}")
        return 1
    except EOFError:
        print("Please provide a funding request.")
        return 1
    except OpenAIError as exc:
        print(f"API request failed ({type(exc).__name__}). Check credentials, billing and model access.")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
