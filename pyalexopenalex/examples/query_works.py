"""Query OpenAlex for a free-text search and print top works.

Falls back to requests if pyalex isn't available.
"""
from __future__ import annotations
import sys

QUERY = "diet plans meals for breast cancer"
PER_PAGE = 5


def run_with_pyalex(query: str, per_page: int = 5):
    from pyalex import Works
    w = Works()
    results = w.search(query, per_page=per_page)
    # pyalex returns dict-like results; take first page's results
    # If pyalex returns an iterator, this handles basic sequences.
    if isinstance(results, dict) and "results" in results:
        items = results["results"]
    else:
        items = results
    return items


def run_with_requests(query: str, per_page: int = 5):
    import requests
    url = "https://api.openalex.org/works"
    params = {"search": query, "per-page": per_page, "sort": "cited_by_count:desc"}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json().get("results", [])


def summarize_item(item: dict) -> str:
    title = item.get("display_name") or item.get("title") or "(no title)"
    year = item.get("publication_year") or item.get("display_date") or "(no year)"
    doi = item.get("doi") or item.get("ids", {}).get("doi") or item.get("id")
    cited = item.get("cited_by_count", 0)
    return f"{title} ({year}) — cited: {cited} — {doi}"


def main():
    query = QUERY
    per_page = PER_PAGE
    # try pyalex first
    try:
        items = run_with_pyalex(query, per_page=per_page)
        source = "pyalex"
    except Exception as e:
        print("pyalex not available or failed, falling back to requests:", e, file=sys.stderr)
        items = run_with_requests(query, per_page=per_page)
        source = "requests"

    print(f"Using {source} — top {len(items)} results for query: '{query}'\n")
    for i, item in enumerate(items, start=1):
        print(f"{i}. {summarize_item(item)}")


if __name__ == "__main__":
    main()
