"""Find OpenAlex concept for 'breast cancer' and query works filtered to that concept + 'diet'."""
import requests

CONCEPT_QUERY = "breast cancer"
WORKS_QUERY = "diet"
PER_PAGE = 5

BASE = "https://api.openalex.org"


def get_top_concept(q):
    r = requests.get(f"{BASE}/concepts", params={"search": q, "per-page": 5}, timeout=30)
    r.raise_for_status()
    results = r.json().get("results", [])
    if not results:
        return None
    return results[0]


def query_works_by_concept(concept_id, query, per_page=5):
    # concept_id should be like 'C123456789' or full URL 'https://openalex.org/C123456789'
    # ensure numeric ID segment
    if concept_id.startswith("http"):
        concept_id = concept_id.rstrip('/').split('/')[-1]
    params = {
        "search": query,
        "filter": f"concepts.id:{concept_id}",
        "per-page": per_page,
        "sort": "cited_by_count:desc",
    }
    r = requests.get(f"{BASE}/works", params=params, timeout=30)
    r.raise_for_status()
    return r.json().get("results", [])


def summarize(item):
    title = item.get('display_name')
    year = item.get('publication_year')
    doi = item.get('doi') or item.get('id')
    cited = item.get('cited_by_count', 0)
    return f"{title} ({year}) — cited: {cited} — {doi}"


def main():
    print("Searching concepts for:", CONCEPT_QUERY)
    c = get_top_concept(CONCEPT_QUERY)
    if not c:
        print("No concept found")
        return
    print("Top concept:", c.get('id'), '-', c.get('display_name'))
    concept_id = c.get('id')

    print(f"\nQuerying works for concept {concept_id} and search '{WORKS_QUERY}'...\n")
    works = query_works_by_concept(concept_id, WORKS_QUERY, PER_PAGE)
    if not works:
        print("No works found for that concept + query")
        return
    for i, w in enumerate(works, start=1):
        print(f"{i}. {summarize(w)}")

if __name__ == '__main__':
    main()
