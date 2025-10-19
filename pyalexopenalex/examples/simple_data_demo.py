"""Simple demo: Show what data OpenAlex provides including abstracts."""
import requests
import json

BASE = "https://api.openalex.org"

def get_sample_work():
    """Get a sample work to examine its structure."""
    try:
        r = requests.get(f"{BASE}/works", 
                        params={"search": "breast cancer diet", "per-page": 1}, 
                        timeout=15)
        r.raise_for_status()
        results = r.json().get("results", [])
        return results[0] if results else None
    except Exception as e:
        print(f"Error: {e}")
        return None

def reconstruct_abstract(inverted_index):
    """Reconstruct abstract from inverted index."""
    if not inverted_index:
        return ""
    
    word_positions = []
    for word, positions in inverted_index.items():
        for pos in positions:
            word_positions.append((pos, word))
    
    word_positions.sort(key=lambda x: x[0])
    return " ".join([word for pos, word in word_positions])

def show_work_data(work):
    """Display all available data for a work."""
    if not work:
        print("No work data available")
        return
    
    print("=== OpenAlex Work Data ===\n")
    
    # Basic info
    print(f"Title: {work.get('display_name', 'N/A')}")
    print(f"Year: {work.get('publication_year', 'N/A')}")
    print(f"DOI: {work.get('doi', 'N/A')}")
    print(f"Citations: {work.get('cited_by_count', 0)}")
    
    # Abstract
    abstract_inv = work.get('abstract_inverted_index')
    if abstract_inv:
        abstract = reconstruct_abstract(abstract_inv)
        print(f"\n✓ ABSTRACT ({len(abstract)} chars):")
        print(f"{abstract[:300]}{'...' if len(abstract) > 300 else ''}")
    else:
        print("\n✗ No abstract available")
    
    # Authors
    authors = work.get('authorships', [])
    print(f"\nAuthors ({len(authors)}):")
    for i, auth in enumerate(authors[:3]):
        author = auth.get('author', {})
        name = author.get('display_name', 'Unknown')
        orcid = author.get('orcid', 'No ORCID')
        print(f"  {i+1}. {name} ({orcid})")
    
    # Concepts
    concepts = work.get('concepts', [])
    print(f"\nTop Concepts:")
    for concept in concepts[:5]:
        name = concept.get('display_name', 'Unknown')
        score = concept.get('score', 0)
        print(f"  - {name} (confidence: {score:.2f})")
    
    # Venue
    location = work.get('primary_location', {})
    source = location.get('source', {})
    if source:
        print(f"\nPublished in: {source.get('display_name', 'Unknown')}")
    
    # Open Access
    oa = work.get('open_access', {})
    print(f"\nOpen Access: {oa.get('is_oa', False)} ({oa.get('oa_status', 'unknown')})")
    
    # Full data structure (first few keys)
    print(f"\nAvailable data fields: {list(work.keys())}")

def test_abstract_availability():
    """Test how many works have abstracts."""
    queries = ["breast cancer", "covid", "climate change"]
    
    print("=== Abstract Availability Test ===")
    for query in queries:
        try:
            r = requests.get(f"{BASE}/works", 
                            params={"search": query, "per-page": 5}, 
                            timeout=10)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            with_abstracts = sum(1 for w in works if w.get('abstract_inverted_index'))
            print(f"'{query}': {with_abstracts}/{len(works)} have abstracts")
            
        except Exception as e:
            print(f"'{query}': Error - {e}")

def main():
    print("OpenAlex Data Demonstration")
    print("=" * 40)
    
    # Show detailed data for one work
    work = get_sample_work()
    show_work_data(work)
    
    print("\n" + "=" * 40)
    
    # Test abstract availability
    test_abstract_availability()
    
    print("\n=== Summary ===")
    print("✓ Titles - Always available")
    print("✓ Abstracts - Available for ~60-80% of recent papers")
    print("✓ Authors & affiliations - Usually available") 
    print("✓ Citation counts - Always available")
    print("✓ Subject concepts - Always available")
    print("✓ Publication details - Usually available")
    print("✓ DOIs and URLs - When available")

if __name__ == "__main__":
    main()