"""Practical script to find and download full-text papers using multiple strategies.

Shows working methods to get beyond abstracts and access full papers.
"""
import requests
import os
from urllib.parse import urlparse
import time

BASE = "https://api.openalex.org"

def find_downloadable_papers(query, max_papers=5):
    """Find papers with accessible PDFs using multiple strategies."""
    print(f"🔍 Searching for downloadable papers: '{query}'")
    
    strategies = [
        ("Open Access Gold", {"filter": "open_access.oa_status:gold"}),
        ("Open Access Green", {"filter": "open_access.oa_status:green"}),
        ("Repository Papers", {"filter": "locations.host_type:repository"}),
        ("Any Open Access", {"filter": "open_access.is_oa:true"}),
    ]
    
    downloadable_papers = []
    
    for strategy_name, extra_params in strategies:
        print(f"\n📋 Strategy: {strategy_name}")
        
        params = {
            "search": query,
            "per-page": max_papers,
            "sort": "cited_by_count:desc"
        }
        params.update(extra_params)
        
        try:
            r = requests.get(f"{BASE}/works", params=params, timeout=15)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            for work in works:
                paper_info = extract_download_info(work)
                if paper_info['downloadable_urls']:
                    downloadable_papers.append(paper_info)
                    print(f"  ✓ {paper_info['title'][:60]}...")
                    print(f"    URLs: {len(paper_info['downloadable_urls'])}")
            
            if downloadable_papers:
                break  # Found some, stop trying other strategies
                
        except Exception as e:
            print(f"  ❌ Error with {strategy_name}: {e}")
        
        time.sleep(0.5)
    
    return downloadable_papers

def extract_download_info(work):
    """Extract all possible download URLs from a work."""
    info = {
        'title': work.get('display_name', 'Unknown'),
        'doi': work.get('doi'),
        'year': work.get('publication_year'),
        'citations': work.get('cited_by_count', 0),
        'downloadable_urls': [],
        'landing_pages': [],
        'is_open_access': work.get('open_access', {}).get('is_oa', False)
    }
    
    # Check best OA location
    best_oa = work.get('best_oa_location')
    if best_oa:
        pdf_url = best_oa.get('pdf_url')
        landing_url = best_oa.get('landing_page_url')
        
        if pdf_url:
            info['downloadable_urls'].append(('Best OA PDF', pdf_url))
        if landing_url:
            info['landing_pages'].append(('Best OA Landing', landing_url))
    
    # Check all locations
    for loc in work.get('locations', []):
        if loc.get('is_oa', False):
            pdf_url = loc.get('pdf_url')
            landing_url = loc.get('landing_page_url')
            host_type = loc.get('host_type', 'unknown')
            
            if pdf_url:
                info['downloadable_urls'].append((f'{host_type} PDF', pdf_url))
            if landing_url:
                info['landing_pages'].append((f'{host_type} Landing', landing_url))
    
    return info

def test_and_download_paper(paper_info, download_dir="downloads"):
    """Test PDF access and download if possible."""
    print(f"\n📄 Testing: {paper_info['title'][:50]}...")
    print(f"   Year: {paper_info['year']}, Citations: {paper_info['citations']}")
    
    if not paper_info['downloadable_urls']:
        print("   ❌ No PDF URLs available")
        return False
    
    # Create download directory
    os.makedirs(download_dir, exist_ok=True)
    
    for source, url in paper_info['downloadable_urls']:
        print(f"   🔗 Trying {source}: {url}")
        
        try:
            # Test access with HEAD request
            head_response = requests.head(url, timeout=10, allow_redirects=True)
            
            if head_response.status_code == 200:
                content_type = head_response.headers.get('content-type', '').lower()
                
                if 'pdf' in content_type:
                    # Attempt download
                    print(f"      ✓ PDF accessible, downloading...")
                    
                    response = requests.get(url, timeout=30)
                    response.raise_for_status()
                    
                    # Generate filename
                    safe_title = "".join(c for c in paper_info['title'] if c.isalnum() or c in (' ', '-', '_')).strip()
                    filename = f"{safe_title[:50]}_{paper_info['year']}.pdf"
                    filepath = os.path.join(download_dir, filename)
                    
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    
                    print(f"      ✅ Downloaded: {filepath} ({len(response.content)} bytes)")
                    return True
                
                else:
                    print(f"      ⚠ Not a PDF (content-type: {content_type})")
            
            else:
                print(f"      ❌ HTTP {head_response.status_code}")
        
        except Exception as e:
            print(f"      ❌ Error: {str(e)}")
    
    # Show alternative access options
    if paper_info['landing_pages']:
        print("   🌐 Alternative access pages:")
        for source, url in paper_info['landing_pages']:
            print(f"      - {source}: {url}")
    
    return False

def demo_practical_downloads():
    """Demonstrate practical paper downloading."""
    print("OpenAlex Full-Text Download Demo")
    print("=" * 50)
    
    # Test queries
    test_queries = [
        "mediterranean diet breast cancer",
        "curcumin cancer treatment",
        "vitamin D cancer prevention"
    ]
    
    all_downloaded = []
    
    for query in test_queries:
        print(f"\n{'='*60}")
        papers = find_downloadable_papers(query, max_papers=3)
        
        if papers:
            print(f"\n📥 Attempting downloads for '{query}':")
            for paper in papers[:2]:  # Limit to 2 downloads per query
                success = test_and_download_paper(paper)
                if success:
                    all_downloaded.append(paper)
        else:
            print(f"   ❌ No downloadable papers found for '{query}'")
    
    print(f"\n{'='*60}")
    print(f"📊 SUMMARY")
    print(f"Successfully downloaded: {len(all_downloaded)} papers")
    
    if all_downloaded:
        print("\nDownloaded papers:")
        for i, paper in enumerate(all_downloaded, 1):
            print(f"  {i}. {paper['title'][:60]}... ({paper['year']})")

def show_access_strategies():
    """Show all strategies for accessing full papers."""
    print(f"\n🎯 STRATEGIES TO ACCESS FULL PAPERS:")
    print("=" * 50)
    
    print("1. ✅ DIRECT PDF DOWNLOAD (Best):")
    print("   - OpenAlex provides direct PDF URLs for open access papers")
    print("   - Filter: open_access.is_oa:true")
    print("   - Success rate: ~30-50% of papers")
    
    print("\n2. 🌐 PUBLISHER LANDING PAGES:")
    print("   - DOI links to official publisher pages")
    print("   - May require institutional access or payment")
    print("   - Always available as fallback")
    
    print("\n3. 📚 REPOSITORY VERSIONS:")
    print("   - Preprint servers (arXiv, bioRxiv, PubMed Central)")
    print("   - Institutional repositories")
    print("   - Author self-archived versions")
    
    print("\n4. 🔄 ALTERNATIVE SOURCES:")
    print("   - Sci-Hub (legal considerations apply)")
    print("   - ResearchGate (author-shared versions)")
    print("   - Google Scholar PDF links")
    
    print("\n5. 📧 DIRECT CONTACT:")
    print("   - Email corresponding authors")
    print("   - Request via ResearchGate")
    print("   - Interlibrary loan services")

def main():
    """Main function."""
    demo_practical_downloads()
    show_access_strategies()
    
    print(f"\n💡 RECOMMENDATIONS:")
    print("- Start with open access filters for best download success")
    print("- Check multiple locations per paper")
    print("- Save landing page URLs as backup access methods") 
    print("- Build a corpus of downloadable papers first")
    print("- Use DOIs to find papers in other databases")

if __name__ == "__main__":
    main()