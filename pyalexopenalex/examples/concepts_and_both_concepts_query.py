"""Find concept IDs for 'breast cancer' and 'diet' (or 'nutrition'), then query works that have both concepts.
Print top results.
"""
import requests

BASE = "https://api.openalex.org"
CONCEPTS_TO_FIND = ["breast cancer", "diet"]
PER_PAGE = 10


def find_concept(q):
    r = requests.get(f"{BASE}/concepts", params={"search": q, "per-page": 5}, timeout=30)
    r.raise_for_status()
    results = r.json().get("results", [])
    return results[0] if results else None


def query_works_by_concepts(concept_ids, per_page=5):
    # concept_ids: list of full ids or short ids like 'C530470458'
    filters = ",".join([f"concepts.id:{(cid if cid.startswith('C') else cid)}" for cid in concept_ids])
    params = {
        "per-page": per_page,
        "filter": filters,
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
    found = {}
    for q in CONCEPTS_TO_FIND:
        c = find_concept(q)
        if c:
            found[q] = c.get('id')
            print(f"Found concept for '{q}': {c.get('id')} - {c.get('display_name')}")
        else:
            print(f"No concept found for '{q}'")

    if len(found) < 2:
        print("Could not find both concepts; aborting")
        return

    concept_ids = [found[CONCEPTS_TO_FIND[0]], found[CONCEPTS_TO_FIND[1]]]

    print(f"\nQuerying works that have both concepts: {concept_ids}\n")
    works = query_works_by_concepts(concept_ids, per_page=PER_PAGE)
    if not works:
        print("No works found with both concepts")
        return
    for i, w in enumerate(works, 1):
        print(f"{i}. {summarize(w)}")

if __name__ == '__main__':
    main()
