"""Bounded sponsorship discovery using shared research tools."""
from pathlib import Path
from urllib.parse import urlsplit
from pydantic import BaseModel
from workflow import parse, Plan
from tools.search import search_web
from tools.extract import extract_webpage
from validators import is_directory

CATEGORIES = ("FIRST sponsorship", "engineering employers", "local businesses",
              "corporate foundations", "STEM grants", "in-kind support", "employee giving")

class Prospect(BaseModel):
    organization: str
    source_url: str
    support_type: str
    evidence: str
    fit: str
    eligibility: str
    next_action: str

class Prospects(BaseModel):
    prospects: list[Prospect]

def run_sponsor(request, client, search_client, model, profile=None, log=print, **kwargs):
    if not request.strip():
        raise ValueError("Enter a sponsorship request")
    instructions = Path(__file__).with_name("sponsor_instructions.md").read_text(encoding="utf-8")
    context = {"request": request, "profile": profile, "categories": CATEGORIES}
    plan = parse(client, model, Plan, instructions + "\nGenerate seven distinct short public search queries, one per category in order. Never include private information.", context)
    if len(plan.queries) != 7 or len({q.strip().casefold() for q in plan.queries}) != 7 or any(not q.strip() or len(q)>400 for q in plan.queries):
        raise ValueError("Invalid sponsor search plan")
    results = {}
    searches = extracts = successes = 0
    for category, query in zip(CATEGORIES, plan.queries):
        log(f"[Sponsor search: {category}] {query}")
        try:
            rows = search_web(query, search_client)
            searches += 1
            for row in rows:
                if row["url"].startswith("https://"):
                    results.setdefault(row["url"], row)
        except Exception as exc:
            log(f"Search failed: {type(exc).__name__}")
    if not results:
        return "No sponsor leads found."
    leads = parse(client, model, Prospects, instructions + "\nSelect up to seven distinct organizations from search results. Use exact source URLs.", {**context, "results": list(results.values())})
    pages = {}
    seen = set()
    output = []
    for lead in leads.prospects:
        key = "".join(c for c in lead.organization.casefold() if c.isalnum())
        if not key or key in seen or lead.source_url not in results or len(seen)>=7:
            continue
        seen.add(key)
        log(f"[Sponsor lookup] {lead.organization}")
        try:
            rows = search_web(lead.organization[:300] + " official STEM sponsorship community giving", search_client)
        except Exception as exc:
            log(f"Lookup failed: {type(exc).__name__}")
            rows = []
        candidates = {r["url"]:r for r in rows if r["url"].startswith("https://") and not is_directory(r["url"])}
        if not is_directory(lead.source_url):
            candidates.setdefault(lead.source_url, results[lead.source_url])
        if candidates:
            from workflow import Selection
            selected = parse(client, model, Selection, instructions + "\nSelect at most one official organization page URL from supplied candidates, or none if uncertain.", {"organization":lead.organization,"candidates":list(candidates.values())})
            for url in selected.urls[:1]:
                if url not in candidates:
                    continue
                extracts += 1
                try:
                    for row in extract_webpage(url, search_client, set(candidates)):
                        if row["url"] == url and row["content"]:
                            pages[url] = row["content"]
                            successes += 1
                except Exception as exc:
                    log(f"Extraction failed: {type(exc).__name__}")
        output.append({"lead":lead.model_dump(),"lookup":list(candidates.values())})
    batch = parse(client, model, Prospects, instructions + "\nReturn distinct sponsor prospects from supplied evidence. Prefer exact extracted URLs. Evidence must be one verbatim passage. Next action is a suggested research or outreach step, not a claim of eligibility.", {**context,"leads":output,"pages":pages})
    lines = [f"Sponsor research: {searches}/7 initial searches; {len(seen)} targeted lookups; {successes}/{extracts} extractions"]
    seen_final = set()
    allowed = set(results) | set(pages) | {r["url"] for item in output for r in item["lookup"]}
    for p in batch.prospects:
        key = "".join(c for c in p.organization.casefold() if c.isalnum())
        if not key or key in seen_final or p.source_url not in allowed or len(seen_final)>=7:
            continue
        seen_final.add(key)
        normalize = lambda s: " ".join(s.split()).casefold()
        supported = bool(p.evidence.strip()) and normalize(p.evidence) in normalize(pages.get(p.source_url,""))
        status = "Extracted evidence match (official ownership not independently verified)" if supported else "Unverified outreach lead"
        lines.extend(["", f"{p.organization} — {status}", f"Support: {p.support_type}", f"Fit: {p.fit}", f"Eligibility (reported): {p.eligibility}", f"Source: {p.source_url}", f"Evidence (reported): {p.evidence}", f"Suggested next action: {p.next_action}"])
    return "\n".join(lines)
