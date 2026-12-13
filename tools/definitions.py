SEARCH_TOOL = {
    "type": "function",
    "name": "search_web",
    "description": "Search public web pages for grant opportunities and official eligibility evidence. Results are excerpts, not verified facts.",
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Public search terms; no private applicant information."}},
        "required": ["query"],
        "additionalProperties": False
    },
    "strict": True
}
