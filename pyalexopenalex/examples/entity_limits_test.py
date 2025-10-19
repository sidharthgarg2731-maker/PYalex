"""Quick demo: Test entity limits and combinations for OpenAlex queries."""
import requests
import time

BASE = "https://api.openalex.org"

def find_concept(term):
    """Find concept ID for a term."""
    try:
        r = requests.get(f"{BASE}/concepts", params={"search": term, "per-page": 1}, timeout=10)
        r.raise_for_status()
        results = r.json().get("results", [])
        return results[0].get("id") if results else None
    except:
        return None

def query_multiple_concepts(concept_ids, per_page=3):
    """Query works with multiple concept filters."""
    if not concept_ids:
        return []
    filter_str = ",".join([f"concepts.id:{cid}" for cid in concept_ids if cid])
    try:
        r = requests.get(f"{BASE}/works", 
                        params={"filter": filter_str, "per-page": per_page, "sort": "cited_by_count:desc"}, 
                        timeout=15)
        r.raise_for_status()
        return r.json().get("results", [])
    except:
        return []

# Test entities from user's mechanism
test_entities = {
    "breast cancer": "cancer_type",
    "turmeric": "food", 
    "vitamin D": "nutrient",
    "inflammation": "biological_concept",
    "nausea": "symptom",
    "prevention": "goal",
    "vegan": "diet_type",
    "oxidative stress": "biological_concept",
    "omega-3": "nutrient"
}

print("=== Entity Recognition Test ===")
found_concepts = {}
for term, entity_type in test_entities.items():
    concept_id = find_concept(term)
    if concept_id:
        found_concepts[term] = concept_id
        print(f"✓ {term} ({entity_type}) -> {concept_id}")
    else:
        print(f"✗ {term} ({entity_type}) -> Not found")
    time.sleep(0.3)

print(f"\nFound {len(found_concepts)} out of {len(test_entities)} entities")

print("\n=== Combination Limits Test ===")
concept_list = list(found_concepts.values())

# Test different combination sizes
for combo_size in [1, 2, 3, 4, 5]:
    if combo_size <= len(concept_list):
        test_concepts = concept_list[:combo_size]
        works = query_multiple_concepts(test_concepts, per_page=5)
        terms = list(found_concepts.keys())[:combo_size]
        print(f"{combo_size} entities {terms}: {len(works)} results")
        if works and combo_size <= 3:
            print(f"  Top: {works[0].get('display_name', '')} (cited: {works[0].get('cited_by_count', 0)})")
        time.sleep(0.5)

print("\n=== Practical Recommendations ===")
print("• 1-2 entities: Good results, broad coverage")
print("• 3-4 entities: More specific, fewer results") 
print("• 5+ entities: Risk of zero results")
print("• Cancer + nutrient/food: Often good combination")
print("• Symptoms alone: May not map well to OpenAlex concepts")
print("• Use concept + search term for flexibility")