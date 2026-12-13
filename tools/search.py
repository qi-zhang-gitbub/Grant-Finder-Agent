"""Tavily adapter: one basic search per invocation."""
def search_web(query, client):
    if not isinstance(query, str) or not query.strip() or len(query) > 400:
        raise ValueError("Search query must contain 1–400 characters.")
    response = client.search(query=query, search_depth="basic",
                             max_results=5, include_answer=False,
                             include_raw_content=False)
    return [{"title": str(r.get("title", ""))[:300],
             "url": str(r.get("url", ""))[:2000],
             "content": str(r.get("content", ""))[:2500]}
            for r in response.get("results", [])[:5]]
