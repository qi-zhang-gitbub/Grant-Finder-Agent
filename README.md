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

## V0.3–0.4 — live research agent
Configure TAVILY_API_KEY and OPENAI_API_KEY as Codespaces secrets. Run:

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python agent.py --profile knowledge/example
```

The original main.py remains the research planner. agent.py implements a bounded Responses API function-calling loop, with tools/definitions.py describing the tool and tools/search.py executing Tavily searches. It allows at most five basic search invocations and six model rounds per run. Search excerpts are not full-page verification. Treat results as candidates and verify official sources manually. Search queries are transmitted to Tavily; do not provide confidential information. Model output is not a validated eligibility decision. Live execution and new tests are not yet verified.

## V0.4.1 — research quality
The current agent supplies today's date, requires initial research tool calls, supports official-page extraction and separates evidence-supported opportunities from unverified leads. Maximum 10 search attempts, 5 extraction attempts and 16 model rounds. Duplicate queries consume an attempt but do not invoke Tavily. Only previously discovered HTTPS URLs can be extracted. These are process guardrails; official-source classification and factual accuracy still depend on the model and human review. Run the same agent.py command. No new credentials needed. New tests and live execution require verification.

## V0.4.2
CLI now performs a structured extraction pass and renders Python-validated candidates, unverified leads and exclusions. Set `--min-award` and `--max-award` explicitly to change the default USD 1000–25000 filter. The original run_agent function defaults to legacy mode for existing tests. Dates and award ranges are checked on model-extracted fields; exact evidence quote matching is not semantic verification. Official-source classification remains model-based. Run `python -m unittest -v` and the usual agent command. Additional model call increases cost. Live execution not yet verified.

## V0.4.3 — staged workflow
Default CLI now uses workflow.py: six planned category searches, exact-URL deduplication, model-ranked source selection, up to five extractions (one per hostname), structured extraction and deterministic validation. Three model calls on a complete run. Use --legacy for V0.4.2 or --request "your complete request" to avoid multiline shell input. Metrics count result URLs, not unique grants. Exact returned extraction URLs are used for evidence; different paths are not assumed equivalent. Unknown award bounds remain unverified with a potential-overlap explanation. Category relevance and official-source classification remain model-dependent. Tests and live execution pending.

## V0.4.4
Broad discovery uses six queries followed by up to five named-program official-source searches and five page extractions. Four model calls on a complete run. Known grant directories are blocked from official verification. Dates use America/New_York. Evidence remains a single contiguous application-window quote; separate amount and eligibility evidence and a persistent funder registry are future work. Official classification for other domains remains model-based. Tests and live API execution pending.

## V0.5 — sponsorship mode
Run `python agent.py --profile knowledge/art --mode sponsor --request "Find cash and in-kind FTC sponsors in Maryland"`.
Grant mode remains the default. Sponsor mode uses seven initial searches, up to seven organization lookups and seven extractions. Evidence matches do not establish official ownership, current funding or eligibility. No outreach is sent. ART tax status and budgets are unconfirmed. Live execution pending.

## V0.5.1 sponsor qualification
Use `--mode sponsor --depth 3 --csv sponsors.csv` for a small run. Four tracks, three initial searches per track, up to depth candidates per track (default 8, maximum 12). Each candidate may incur one lookup, one extraction and two model calls. Evidence is selected by passage index. Scores are heuristic model ratings with fixed default weights; source ownership and relevance are not independently verified. Dates require matching source text. CSV overwrites the specified path when records exist. Tests and live execution pending.

## V0.5.2
Sponsor mode adds qualification-first sorting, track-specific weights, rolling application evidence, relative contact links and bounded gap-driven follow-ups (`--followups 0–3`, default 1). Each round adds at most one search, one extraction and two model calls per prospect. The strongest single-source assessment is retained; evidence is not merged across pages. Official ownership, eligibility and current availability remain unverified. Tests and live execution pending.

## V0.5.3 multi-source intelligence
Sponsor research retains all successfully extracted pages for each organization within the existing follow-up budget. Assessments use globally indexed passages with source URLs. CSV adds facts_json, evidence_sources, source_authority, contact_source, deadline_source and opportunity_status. Authority is heuristic and official hostname is model-reported, not independently verified. Historical expired cycles are separated from organization ineligibility. Facts are model interpretations linked to exact extracted passages, not independently verified entailments. State is in-memory per run; no persistent database yet. Tests and live execution pending.
