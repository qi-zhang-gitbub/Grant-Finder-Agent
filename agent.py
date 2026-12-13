"""V0.3–0.4: bounded tool-calling research agent."""
import argparse
import json
import os
from pathlib import Path
from openai import OpenAI, OpenAIError
from tavily import TavilyClient
from knowledge_loader import load_profile
from tools.definitions import SEARCH_TOOL
from tools.search import search_web

ROOT = Path(__file__).resolve().parent
MAX_SEARCHES = 5
MAX_ROUNDS = 6

def run_agent(request, client, search_client, model, profile=None, log=print):
    if not request.strip():
        raise ValueError("Enter a funding request.")
    instructions = (ROOT / "agent_instructions.md").read_text(encoding="utf-8")
    history = [{"role": "user", "content": json.dumps({
        "funding_request": request, "organization_profile": profile
    }, ensure_ascii=False)}]
    attempts = 0
    for round_index in range(MAX_ROUNDS):
        allow_search = attempts < MAX_SEARCHES and round_index < MAX_ROUNDS - 1
        response = client.responses.create(
            model=model, instructions=instructions, input=history,
            tools=[SEARCH_TOOL] if allow_search else [],
            parallel_tool_calls=False if allow_search else None,
            max_output_tokens=2500, store=False,
        )
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text or "No report returned."
        if not allow_search:
            return "Research stopped at its execution limit; no final report returned."
        history.extend(response.output)
        for call in calls:
            if attempts >= MAX_SEARCHES:
                result = {"error": "Search budget exhausted."}
            elif call.name != "search_web":
                result = {"error": "Unknown tool."}
            else:
                attempts += 1
                try:
                    query = json.loads(call.arguments)["query"]
                    log(f"[Search {attempts}/{MAX_SEARCHES}] {query}")
                    result = {"results": search_web(query, search_client)}
                except Exception as exc:
                    result = {"error": f"Search failed: {type(exc).__name__}"}
            history.append({"type": "function_call_output",
                            "call_id": call.call_id,
                            "output": json.dumps(result, ensure_ascii=False)})
    return "Research stopped at its execution limit."

def main():
    parser = argparse.ArgumentParser(description="Live grant discovery")
    parser.add_argument("--profile", type=Path)
    args = parser.parse_args()
    if not all(os.getenv(k) for k in ("OPENAI_API_KEY", "TAVILY_API_KEY")):
        print("Configure both API keys as Codespaces secrets.")
        return 1
    try:
        profile = load_profile(args.profile) if args.profile else None
        request = input("What funding are you looking for? ")
        print(run_agent(request, OpenAI(timeout=60, max_retries=0),
                        TavilyClient(api_key=os.environ["TAVILY_API_KEY"]),
                        os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), profile))
        return 0
    except (ValueError, OSError, EOFError, OpenAIError) as exc:
        print(f"Execution failed: {type(exc).__name__}. Check input and API access.")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
