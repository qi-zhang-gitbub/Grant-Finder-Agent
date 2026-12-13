"""Extract a single previously discovered public URL."""
from urllib.parse import urlsplit

def extract_webpage(url, client, discovered):
    if url not in discovered or len(url) > 2000:
        raise ValueError("URL must come from search results.")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        raise ValueError("Expected public HTTPS URL.")
    response = client.extract(urls=[url], extract_depth="basic")
    return [{"url": r.get("url", url), "content": str(r.get("raw_content", ""))[:16000]}
            for r in response.get("results", [])[:1] if r.get("raw_content")]
