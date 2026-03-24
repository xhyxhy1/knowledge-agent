"""URL parser: fetch web page and extract clean text."""
from __future__ import annotations


def parse_url(url: str) -> str:
    """Fetch URL; try Jina Reader first (no key needed), fallback to bs4."""
    import httpx
    from bs4 import BeautifulSoup

    # Try Jina Reader for cleaner Markdown output
    try:
        jina_url = f"https://r.jina.ai/{url}"
        r = httpx.get(jina_url, timeout=15, follow_redirects=True,
                      headers={"Accept": "text/markdown"})
        if r.status_code == 200 and len(r.text) > 200:
            return r.text
    except Exception:
        pass

    # Fallback: raw fetch + beautifulsoup
    r = httpx.get(url, timeout=15, follow_redirects=True,
                  headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    # Remove script/style
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return soup.get_text(separator="\n")
