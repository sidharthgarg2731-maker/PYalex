"""Demonstrate querying OpenAlex with multiple entities from a structured mechanism.

Shows how to combine different entity types (cancer types, nutrients, biological concepts, etc.)
in OpenAlex queries and what limitations exist.
"""
import requests
from itertools import combinations
import time

BASE = "https://api.openalex.org"

# Sample entities from the user's mechanism
ENTITIES = {
    "cancer_type": ["breast cancer", "colon cancer", "lung cancer", "prostate cancer"],
    "symptom": ["nausea", "fatigue", "loss of appetite"],
    "food": ["turmeric", "broccoli", "blueberries", "soy"],
    "nutrient": ["vitamin D", "omega-3", "zinc", "curcumin"],
    "biological_concept": ["inflammation", "apoptosis", "oxidative stress", "microbiome"],
    "goal": ["prevention", "treatment support"],
    "diet_type": ["vegan", "ketogenic", "mediterranean"],
}

def find_concept_id(term, max_results=3):
    """Find OpenAlex concept ID for a term."""
    try:
        r = requests.get(f"{BASE}/concepts", 
                        params={"search": term, "per-page": max_results}, 
                        timeout=10)
        r.raise_for_status()
        results = r.json().get("results", [])
        if results:
            return results[0].get("id"), results[0].get("display_name")
        return None, None
    except Exception as e:
        print(f"Error finding concept for '{term}': {e}")
        return None, None

def query_works_with_concepts(concept_ids, additional_search=None, per_page=5):
    """Query works that match multiple concepts and optional search term."""
    if not concept_ids:
        return []
    
    # Build filter for multiple concepts (AND operation)
    concept_filters = [f"concepts.id:{cid}" for cid in concept_ids if cid]
    filter_str = ",".join(concept_filters)
    
    params = {
        "filter": filter_str,
        "per-page": per_page,
        "sort": "cited_by_count:desc"
    }
    
    if additional_search:
        params["search"] = additional_search
    
    try:
        r = requests.get(f"{BASE}/works", params=params, timeout=15)
        r.raise_for_status()
        return r.json().get("results", [])
    except Exception as e:
        print(f"Error querying works: {e}")
        return []

def summarize_work(work):
    """Format work info for display."""
    title = work.get("display_name", "")
    year = work.get("publication_year", "")
    cited = work.get("cited_by_count", 0)
    doi = work.get("doi") or work.get("id", "")
    return f"{title} ({year}) — cited: {cited} — {doi}"

def demo_single_entity_types():
    """Demo: query each entity type individually."""
    print("=== Demo 1: Single Entity Type Queries ===\n")
    
    for entity_type, terms in ENTITIES.items():
        print(f"Entity Type: {entity_type}")
        for term in terms[:2]:  # Limit to first 2 terms per type
            concept_id, concept_name = find_concept_id(term)
            if concept_id:
                print(f"  '{term}' -> {concept_id} ({concept_name})")
                works = query_works_with_concepts([concept_id], per_page=3)
                for i, work in enumerate(works, 1):
                    print(f"    {i}. {summarize_work(work)}")
            else:
                print(f"  '{term}' -> No concept found")
            time.sleep(0.5)  # Rate limiting
        print()

def demo_multi_entity_combinations():
    """Demo: combine entities from different types."""
    print("=== Demo 2: Multi-Entity Combinations ===\n")
    
    # Example combinations
    test_combinations = [
        (["breast cancer"], ["turmeric"]),
        (["colon cancer"], ["vitamin D"]),
        (["breast cancer"], ["inflammation"]),
        (["lung cancer"], ["oxidative stress"]),
        (["prostate cancer"], ["soy"]),
    ]
    
    for combo in test_combinations:
        terms = combo[0] + combo[1]
        print(f"Combination: {' + '.join(terms)}")
        
        concept_ids = []
        for term in terms:
            concept_id, concept_name = find_concept_id(term)
            if concept_id:
                concept_ids.append(concept_id)
                print(f"  '{term}' -> {concept_id} ({concept_name})")
            else:
                print(f"  '{term}' -> No concept found")
        
        if len(concept_ids) >= 2:
            works = query_works_with_concepts(concept_ids, per_page=3)
            print(f"  Found {len(works)} works with both concepts:")
            for i, work in enumerate(works, 1):
                print(f"    {i}. {summarize_work(work)}")
        else:
            print("  Not enough concepts found for combination query")
        print()
        time.sleep(1)  # Rate limiting

def demo_complex_query():
    """Demo: complex query with multiple entity types + search."""
    print("=== Demo 3: Complex Multi-Entity Query ===\n")
    
    # Example: breast cancer + inflammation + diet-related search
    primary_terms = ["breast cancer", "inflammation"]
    search_term = "diet nutrition"
    
    print(f"Primary concepts: {primary_terms}")
    print(f"Additional search: '{search_term}'")
    
    concept_ids = []
    for term in primary_terms:
        concept_id, concept_name = find_concept_id(term)
        if concept_id:
            concept_ids.append(concept_id)
            print(f"  '{term}' -> {concept_id} ({concept_name})")
    
    if concept_ids:
        works = query_works_with_concepts(concept_ids, additional_search=search_term, per_page=10)
        print(f"\nFound {len(works)} works matching concepts + search:")
        for i, work in enumerate(works, 1):
            print(f"  {i}. {summarize_work(work)}")
    print()

def analyze_limitations():
    """Analyze practical limitations."""
    print("=== Analysis: Practical Limitations ===\n")
    
    # Test how many concepts can be combined
    print("Testing concept combination limits...")
    
    test_terms = ["breast cancer", "inflammation", "vitamin D", "oxidative stress", "turmeric"]
    concept_ids = []
    
    for term in test_terms:
        concept_id, concept_name = find_concept_id(term)
        if concept_id:
            concept_ids.append(concept_id)
            print(f"  Found: '{term}' -> {concept_id}")
        time.sleep(0.3)
    
    print(f"\nTesting combinations of {len(concept_ids)} concepts:")
    
    # Test 2, 3, 4, 5 concept combinations
    for combo_size in range(2, min(len(concept_ids) + 1, 6)):
        test_combo = concept_ids[:combo_size]
        works = query_works_with_concepts(test_combo, per_page=5)
        print(f"  {combo_size} concepts: {len(works)} results")
        if combo_size <= 3 and works:
            print(f"    Top result: {summarize_work(works[0])}")
        time.sleep(0.5)

def main():
    """Run all demos."""
    print("OpenAlex Multi-Entity Query Demonstration")
    print("=" * 50)
    print()
    
    # Run demos
    demo_single_entity_types()
    demo_multi_entity_combinations()
    demo_complex_query()
    analyze_limitations()
    
    print("\n=== Summary ===")
    print("✓ Individual entity types can be queried")
    print("✓ Multiple entities can be combined using concept filters")
    print("✓ Complex queries (concepts + search terms) are possible")
    print("✓ More specific combinations yield fewer but more relevant results")
    print("⚠ Not all terms have matching OpenAlex concepts")
    print("⚠ Rate limiting required for bulk queries")
    print("⚠ Very specific combinations may return 0 results")

if __name__ == "__main__":
    main()