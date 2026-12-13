# Grant-Finder-Agent

## Version 0.1 — research planner
This is the first learning milestone, not a live grant search agent. It sends a funding request and Markdown instructions to an LLM and returns a research plan.

### Run in Codespaces
1. Add OPENAI_API_KEY as a Codespaces secret scoped to this repository. Never commit credentials. API billing is separate from ChatGPT.
2. In the terminal run:

```bash
 git pull --ff-only
 python -m venv .venv
 source .venv/bin/activate
 python -m pip install -r requirements.txt
 python -m unittest -v
 python main.py
```

Set OPENAI_MODEL if the default gpt-4.1-mini is unavailable to your API account. Tests use mocks and do not require a key. Do not enter confidential applicant data.

### Architecture
- main.py: CLI, API client and request handling.
- instructions.md: model behavior and research planning rules.
- requirements.txt: Python dependencies.
- test_main.py: offline unit tests.
- .gitignore: excludes local environments, secrets and private data.

Next: organization profiles, search tools, bounded tool execution loop, evidence verification, SQLite and a user interface. Live API execution has not yet been verified.
