"""Query OpenAlex for specific entity combinations and store abstracts + metadata.

Example: colon cancer + vitamin D combination with full data extraction and storage.
"""
import requests
import csv
import json
import os
from datetime import datetime

BASE = "https://api.openalex.org"

def find_concept_id(term):
    """Find OpenAlex concept ID for a term."""
    try:
        r = requests.get(f"{BASE}/concepts", 
                        params={"search": term, "per-page": 1}, 
                        timeout=10)
        r.raise_for_status()
        results = r.json().get("results", [])
        if results:
            concept = results[0]
            return concept.get("id"), concept.get("display_name")
        return None, None
    except Exception as e:
        print(f"Error finding concept for '{term}': {e}")
        return None, None

def query_works_by_concepts(concept_ids, per_page=50):
    """Query works that match multiple concepts."""
    if not concept_ids:
        return []
    
    # Build filter for multiple concepts (AND operation)
    concept_filters = [f"concepts.id:{cid}" for cid in concept_ids if cid]
    filter_str = ",".join(concept_filters)
    
    try:
        r = requests.get(f"{BASE}/works", 
                        params={
                            "filter": filter_str,
                            "per-page": per_page,
                            "sort": "cited_by_count:desc"
                        }, 
                        timeout=20)
        r.raise_for_status()
        return r.json().get("results", [])
    except Exception as e:
        print(f"Error querying works: {e}")
        return []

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

def extract_work_data(work):
    """Extract comprehensive data from a work record."""
    data = {}
    
    # Basic metadata
    data['openalex_id'] = work.get('id', '')
    data['title'] = work.get('display_name', '')
    data['doi'] = work.get('doi', '')
    data['publication_year'] = work.get('publication_year', '')
    data['publication_date'] = work.get('publication_date', '')
    data['cited_by_count'] = work.get('cited_by_count', 0)
    data['type'] = work.get('type', '')
    data['language'] = work.get('language', '')
    
    # Abstract
    abstract_inverted = work.get('abstract_inverted_index')
    if abstract_inverted:
        data['abstract'] = reconstruct_abstract(abstract_inverted)
        data['has_abstract'] = True
        data['abstract_length'] = len(data['abstract'])
    else:
        data['abstract'] = ''
        data['has_abstract'] = False
        data['abstract_length'] = 0
    
    # Authors
    authorships = work.get('authorships', [])
    authors_list = []
    for auth in authorships:
        author = auth.get('author', {})
        author_name = author.get('display_name', '')
        author_orcid = author.get('orcid', '')
        if author_name:
            if author_orcid:
                authors_list.append(f"{author_name} ({author_orcid})")
            else:
                authors_list.append(author_name)
    
    data['authors'] = '; '.join(authors_list)
    data['author_count'] = len(authorships)
    
    # Publication venue
    primary_location = work.get('primary_location', {})
    source = primary_location.get('source', {})
    data['journal'] = source.get('display_name', '') if source else ''
    data['journal_issn'] = source.get('issn', '') if source else ''
    data['publisher'] = source.get('host_organization_name', '') if source else ''
    
    # Concepts/topics
    concepts = work.get('concepts', [])
    concept_names = [c.get('display_name', '') for c in concepts[:10]]  # Top 10 concepts
    concept_scores = [str(c.get('score', 0)) for c in concepts[:10]]
    data['concepts'] = '; '.join(concept_names)
    data['concept_scores'] = '; '.join(concept_scores)
    
    # Open Access
    oa_info = work.get('open_access', {})
    data['is_open_access'] = oa_info.get('is_oa', False)
    data['oa_status'] = oa_info.get('oa_status', '')
    
    # Best OA location for downloads
    best_oa = work.get('best_oa_location')
    if best_oa:
        data['pdf_url'] = best_oa.get('pdf_url', '')
        data['landing_page_url'] = best_oa.get('landing_page_url', '')
    else:
        data['pdf_url'] = ''
        data['landing_page_url'] = ''
    
    # Referenced works count
    data['references_count'] = work.get('referenced_works_count', 0)
    
    return data

def save_to_csv(works_data, filename):
    """Save extracted work data to CSV."""
    if not works_data:
        print("No data to save")
        return
    
    # Define CSV columns
    fieldnames = [
        'openalex_id', 'title', 'abstract', 'has_abstract', 'abstract_length',
        'authors', 'author_count', 'publication_year', 'publication_date',
        'doi', 'journal', 'journal_issn', 'publisher', 'cited_by_count',
        'concepts', 'concept_scores', 'is_open_access', 'oa_status',
        'pdf_url', 'landing_page_url', 'references_count', 'type', 'language'
    ]
    
    os.makedirs('outputs', exist_ok=True)
    filepath = os.path.join('outputs', filename)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(works_data)
    
    print(f"✅ Saved {len(works_data)} works to {filepath}")
    return filepath

def save_abstracts_text(works_data, filename):
    """Save just the abstracts to a text file for easy reading."""
    os.makedirs('outputs', exist_ok=True)
    filepath = os.path.join('outputs', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"Abstracts Collection\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total papers: {len(works_data)}\n")
        f.write("=" * 80 + "\n\n")
        
        for i, work in enumerate(works_data, 1):
            f.write(f"[{i}] {work['title']}\n")
            f.write(f"Year: {work['publication_year']}, Citations: {work['cited_by_count']}\n")
            f.write(f"DOI: {work['doi']}\n")
            f.write(f"Authors: {work['authors'][:200]}{'...' if len(work['authors']) > 200 else ''}\n")
            
            if work['has_abstract']:
                f.write(f"\nAbstract ({work['abstract_length']} chars):\n")
                f.write(work['abstract'])
            else:
                f.write("\n[No abstract available]")
            
            f.write(f"\n\n{'-' * 80}\n\n")
    
    print(f"✅ Saved abstracts to {filepath}")
    return filepath

def analyze_combination(entity1, entity2, max_papers=50):
    """Analyze a specific entity combination and store results."""
    print(f"🔍 Analyzing combination: {entity1} + {entity2}")
    print("=" * 60)
    
    # Find concept IDs
    concept1_id, concept1_name = find_concept_id(entity1)
    concept2_id, concept2_name = find_concept_id(entity2)
    
    if not concept1_id:
        print(f"❌ Could not find concept for '{entity1}'")
        return None
    
    if not concept2_id:
        print(f"❌ Could not find concept for '{entity2}'")
        return None
    
    print(f"✓ '{entity1}' -> {concept1_id} ({concept1_name})")
    print(f"✓ '{entity2}' -> {concept2_id} ({concept2_name})")
    
    # Query works
    print(f"\n🔎 Querying works with both concepts...")
    works = query_works_by_concepts([concept1_id, concept2_id], per_page=max_papers)
    
    if not works:
        print("❌ No works found with both concepts")
        return None
    
    print(f"✅ Found {len(works)} works")
    
    # Extract data from all works
    print(f"\n📊 Extracting metadata and abstracts...")
    works_data = []
    abstracts_available = 0
    
    for i, work in enumerate(works, 1):
        print(f"  Processing {i}/{len(works)}: {work.get('display_name', '')[:50]}...")
        work_data = extract_work_data(work)
        works_data.append(work_data)
        
        if work_data['has_abstract']:
            abstracts_available += 1
    
    print(f"✅ Processed {len(works_data)} works")
    print(f"✅ Abstracts available: {abstracts_available}/{len(works_data)} ({abstracts_available/len(works_data)*100:.1f}%)")
    
    # Generate safe filename
    safe_entity1 = "".join(c for c in entity1 if c.isalnum() or c in (' ', '-')).strip().replace(' ', '_')
    safe_entity2 = "".join(c for c in entity2 if c.isalnum() or c in (' ', '-')).strip().replace(' ', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    
    # Save to files
    print(f"\n💾 Saving results...")
    csv_file = save_to_csv(works_data, f"{safe_entity1}_{safe_entity2}_{timestamp}.csv")
    txt_file = save_abstracts_text(works_data, f"{safe_entity1}_{safe_entity2}_abstracts_{timestamp}.txt")
    
    # Summary statistics
    print(f"\n📈 SUMMARY STATISTICS:")
    print(f"Total papers: {len(works_data)}")
    print(f"With abstracts: {abstracts_available} ({abstracts_available/len(works_data)*100:.1f}%)")
    print(f"Average citations: {sum(w['cited_by_count'] for w in works_data) / len(works_data):.1f}")
    print(f"Year range: {min(w['publication_year'] for w in works_data if w['publication_year'])} - {max(w['publication_year'] for w in works_data if w['publication_year'])}")
    print(f"Open access: {sum(1 for w in works_data if w['is_open_access'])} papers")
    
    return {
        'works_data': works_data,
        'csv_file': csv_file,
        'txt_file': txt_file,
        'abstracts_available': abstracts_available
    }

def main():
    """Main function - analyze the colon cancer + vitamin D example."""
    print("OpenAlex Entity Combination Analysis with Abstract Storage")
    print("=" * 70)
    
    # Analyze the example combination
    result = analyze_combination("colon cancer", "vitamin D", max_papers=50)
    
    if result:
        print(f"\n🎯 SUCCESS!")
        print(f"CSV data: {result['csv_file']}")
        print(f"Text abstracts: {result['txt_file']}")
        print(f"Ready for analysis: {result['abstracts_available']} abstracts extracted")
        
        # Show sample of data
        print(f"\n📋 SAMPLE RECORDS:")
        for i, work in enumerate(result['works_data'][:3], 1):
            print(f"{i}. {work['title']}")
            print(f"   Abstract: {'✓ Available' if work['has_abstract'] else '✗ Missing'} ({work['abstract_length']} chars)")
            print(f"   Citations: {work['cited_by_count']}, Year: {work['publication_year']}")
    
    print(f"\n💡 Next steps:")
    print("- Open the CSV file in Excel/Python for data analysis")
    print("- Read the text file for human-readable abstracts")
    print("- Use abstract text for content analysis, sentiment analysis, etc.")
    print("- Filter by open access papers for PDF downloads")

if __name__ == "__main__":
    main()