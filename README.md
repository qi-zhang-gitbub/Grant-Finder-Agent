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

Next: organization profiles, search tools, bounded tool execution loop, evidence verification, SQLite and a user interface. V0.1 live API execution was verified in Codespaces.

## Version 0.2 — organization context
Run `python main.py --profile knowledge/example` to use a fictional example profile. Without --profile, the original generic planning mode still works.

To create your own profile locally:

```bash
mkdir -p private/my-org
cp knowledge/example/*.md private/my-org/
python main.py --profile private/my-org
```

Edit the three copied Markdown files before using a real profile. The private/ directory is Git-ignored, but profile contents are transmitted to the model API; include only information you are authorized to share. Do not include personal records, credentials or confidential applications. Unknown legal status must remain unknown.

knowledge_loader.py reads the three expected files and checks completeness and size. main.py passes the profile and request as JSON user input, separate from system instructions. This is direct context loading, not RAG. No live web search yet. V0.2 tests and live execution must be verified in Codespaces.
