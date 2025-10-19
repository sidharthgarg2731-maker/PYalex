"""Check what data fields OpenAlex provides for works, including abstracts and other metadata.

Shows the full structure of OpenAlex work records and demonstrates abstract retrieval.
"""
import requests
import json

BASE = "https://api.openalex.org"

def get_work_details(work_id_or_doi):
    """Get full details for a specific work."""
    # Handle both OpenAlex IDs and DOIs
    if work_id_or_doi.startswith("http"):
        url = work_id_or_doi.replace("https://openalex.org/", f"{BASE}/works/")
    elif work_id_or_doi.startswith("10."):
        url = f"{BASE}/works/https://doi.org/{work_id_or_doi}"
    else:
        url = f"{BASE}/works/{work_id_or_doi}"
    
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"Error fetching work: {e}")
        return None

def search_works_with_abstracts(query, per_page=3):
    """Search works and show which ones have abstracts."""
    try:
        r = requests.get(f"{BASE}/works", 
                        params={"search": query, "per-page": per_page, "sort": "cited_by_count:desc"}, 
                        timeout=15)
        r.raise_for_status()
        return r.json().get("results", [])
    except Exception as e:
        print(f"Error searching works: {e}")
        return []

def analyze_work_structure(work):
    """Analyze and display the structure of a work record."""
    print("=== Work Record Structure ===")
    
    # Basic metadata
    print(f"Title: {work.get('display_name', 'N/A')}")
    print(f"Year: {work.get('publication_year', 'N/A')}")
    print(f"Type: {work.get('type', 'N/A')}")
    print(f"DOI: {work.get('doi', 'N/A')}")
    print(f"OpenAlex ID: {work.get('id', 'N/A')}")
    print(f"Citations: {work.get('cited_by_count', 0)}")
    
    # Abstract information
    abstract_inverted = work.get('abstract_inverted_index')
    if abstract_inverted:
        # Reconstruct abstract from inverted index
        abstract_text = reconstruct_abstract(abstract_inverted)
        print(f"\n✓ ABSTRACT AVAILABLE ({len(abstract_text)} chars):")
        print(f"  {abstract_text[:200]}{'...' if len(abstract_text) > 200 else ''}")
    else:
        print("\n✗ NO ABSTRACT AVAILABLE")
    
    # Publication venue
    venue = work.get('primary_location', {}).get('source')
    if venue:
        print(f"\nVenue: {venue.get('display_name', 'N/A')}")
        print(f"  Type: {venue.get('type', 'N/A')}")
        print(f"  ISSN: {venue.get('issn', 'N/A')}")
    
    # Authors
    authors = work.get('authorships', [])
    print(f"\nAuthors ({len(authors)}):")
    for i, auth in enumerate(authors[:3]):  # Show first 3
        author = auth.get('author', {})
        print(f"  {i+1}. {author.get('display_name', 'N/A')} (ORCID: {author.get('orcid', 'N/A')})")
    if len(authors) > 3:
        print(f"  ... and {len(authors) - 3} more")
    
    # Concepts/topics
    concepts = work.get('concepts', [])
    print(f"\nConcepts ({len(concepts)}):")
    for concept in concepts[:5]:  # Show top 5
        score = concept.get('score', 0)
        print(f"  - {concept.get('display_name', 'N/A')} (score: {score:.2f})")
    
    # Open access info
    oa_info = work.get('open_access', {})
    print(f"\nOpen Access:")
    print(f"  Is OA: {oa_info.get('is_oa', False)}")
    print(f"  OA Status: {oa_info.get('oa_status', 'N/A')}")
    
    # References and citations
    print(f"\nCitation info:")
    print(f"  References count: {len(work.get('referenced_works', []))}")
    print(f"  Cited by count: {work.get('cited_by_count', 0)}")
    
    return abstract_inverted is not None

def reconstruct_abstract(inverted_index):
    """Reconstruct abstract text from OpenAlex inverted index format."""
    if not inverted_index:
        return ""
    
    # Create word position pairs
    word_positions = []
    for word, positions in inverted_index.items():
        for pos in positions:
            word_positions.append((pos, word))
    
    # Sort by position and join
    word_positions.sort(key=lambda x: x[0])
    return " ".join([word for pos, word in word_positions])

def demo_abstract_availability():
    """Demo: Check abstract availability across different queries."""
    test_queries = [
        "breast cancer diet",
        "machine learning",
        "covid-19 treatment",
        "climate change"
    ]
    
    print("=== Abstract Availability Test ===\n")
    
    for query in test_queries:
        print(f"Query: '{query}'")
        works = search_works_with_abstracts(query, per_page=3)
        
        abstract_count = 0
        for i, work in enumerate(works, 1):
            has_abstract = work.get('abstract_inverted_index') is not None
            if has_abstract:
                abstract_count += 1
            
            title = work.get('display_name', '')[:60]
            year = work.get('publication_year', '')
            abstract_status = "✓ Abstract" if has_abstract else "✗ No abstract"
            print(f"  {i}. {title}... ({year}) - {abstract_status}")
        
        print(f"  → {abstract_count}/{len(works)} have abstracts\n")

def main():
    """Main demonstration."""
    print("OpenAlex Data Fields and Abstract Retrieval Demo")
    print("=" * 50)
    
    # Test 1: Abstract availability across queries
    demo_abstract_availability()
    
    # Test 2: Detailed analysis of a specific work
    print("\n=== Detailed Work Analysis ===")
    
    # Get a work with good metadata
    works = search_works_with_abstracts("breast cancer Mediterranean diet", per_page=1)
    if works:
        print(f"\nAnalyzing: {works[0].get('display_name', '')}")
        has_abstract = analyze_work_structure(works[0])
        
        if has_abstract:
            print(f"\n✓ This work has an abstract - you can extract full text!")
        else:
            print(f"\n✗ This work has no abstract - only title and metadata")
    
    print("\n=== Summary: What You Can Get ===")
    print("✓ Title (display_name)")
    print("✓ Abstract (abstract_inverted_index) - when available")
    print("✓ Authors with affiliations and ORCID")
    print("✓ Publication year and venue")
    print("✓ DOI and OpenAlex ID")
    print("✓ Citation count and reference list")
    print("✓ Subject concepts/topics with confidence scores")
    print("✓ Open access status and URLs")
    print("✓ Publication type (article, book, etc.)")
    print("\n⚠ Abstract availability varies by publication and age")
    print("⚠ Older papers (pre-2000) less likely to have abstracts")
    print("⚠ Some publishers don't provide abstracts to OpenAlex")

if __name__ == "__main__":
    main()