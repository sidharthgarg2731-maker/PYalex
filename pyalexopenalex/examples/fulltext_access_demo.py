"""Check OpenAlex for full-text PDF access and download options.

Shows what full-text resources are available beyond abstracts and how to access them.
"""
import requests
import json
from urllib.parse import urlparse

BASE = "https://api.openalex.org"

def analyze_fulltext_access(work):
    """Analyze what full-text access options are available for a work."""
    print(f"=== Full-Text Access Analysis ===")
    print(f"Title: {work.get('display_name', 'N/A')[:80]}...")
    print(f"DOI: {work.get('doi', 'N/A')}")
    print(f"Year: {work.get('publication_year', 'N/A')}")
    
    # Check if OpenAlex has full text
    has_fulltext = work.get('has_fulltext', False)
    fulltext_origin = work.get('fulltext_origin', 'N/A')
    print(f"\nOpenAlex full-text: {has_fulltext} (origin: {fulltext_origin})")
    
    # Open Access information
    oa_info = work.get('open_access', {})
    is_oa = oa_info.get('is_oa', False)
    oa_status = oa_info.get('oa_status', 'closed')
    print(f"Open Access: {is_oa} (status: {oa_status})")
    
    # Best OA location (primary free access)
    best_oa = work.get('best_oa_location')
    if best_oa:
        print(f"\n✓ BEST FREE ACCESS:")
        print(f"  URL: {best_oa.get('landing_page_url', 'N/A')}")
        print(f"  PDF: {best_oa.get('pdf_url', 'No direct PDF')}")
        print(f"  Host: {best_oa.get('host_type', 'N/A')}")
        print(f"  License: {best_oa.get('license', 'N/A')}")
    
    # All locations (multiple access points)
    locations = work.get('locations', [])
    print(f"\nAll access locations ({len(locations)}):")
    
    pdf_links = []
    free_links = []
    
    for i, loc in enumerate(locations):
        url = loc.get('landing_page_url', '')
        pdf_url = loc.get('pdf_url', '')
        is_oa = loc.get('is_oa', False)
        host_type = loc.get('host_type', 'unknown')
        
        print(f"  {i+1}. {host_type} - OA: {is_oa}")
        print(f"     Landing: {url}")
        if pdf_url:
            print(f"     PDF: {pdf_url}")
            pdf_links.append(pdf_url)
        
        if is_oa:
            free_links.append(url)
    
    return {
        'has_fulltext': has_fulltext,
        'is_open_access': is_oa,
        'pdf_links': pdf_links,
        'free_access_links': free_links,
        'best_oa_location': best_oa
    }

def test_download_pdf(pdf_url):
    """Test if a PDF URL is accessible for download."""
    if not pdf_url:
        return False, "No PDF URL provided"
    
    try:
        # Make a HEAD request to check if PDF is accessible
        response = requests.head(pdf_url, timeout=10, allow_redirects=True)
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '').lower()
            content_length = response.headers.get('content-length', 'unknown')
            
            if 'pdf' in content_type:
                return True, f"PDF accessible ({content_length} bytes)"
            else:
                return False, f"Not a PDF (content-type: {content_type})"
        else:
            return False, f"HTTP {response.status_code}"
    
    except Exception as e:
        return False, f"Error: {str(e)}"

def download_pdf(pdf_url, filename):
    """Download a PDF file."""
    try:
        print(f"Downloading: {pdf_url}")
        response = requests.get(pdf_url, timeout=30)
        response.raise_for_status()
        
        with open(filename, 'wb') as f:
            f.write(response.content)
        
        return True, f"Downloaded to {filename} ({len(response.content)} bytes)"
    
    except Exception as e:
        return False, f"Download failed: {str(e)}"

def search_open_access_papers(query, per_page=5):
    """Search specifically for open access papers."""
    try:
        params = {
            "search": query,
            "filter": "open_access.is_oa:true",  # Only open access papers
            "per-page": per_page,
            "sort": "cited_by_count:desc"
        }
        
        r = requests.get(f"{BASE}/works", params=params, timeout=15)
        r.raise_for_status()
        return r.json().get("results", [])
    
    except Exception as e:
        print(f"Error searching: {e}")
        return []

def demo_fulltext_access():
    """Demonstrate full-text access for breast cancer diet papers."""
    print("OpenAlex Full-Text Access Demo")
    print("=" * 50)
    
    # Search for open access papers first
    print("Searching for open access papers on 'breast cancer diet'...\n")
    works = search_open_access_papers("breast cancer diet", per_page=3)
    
    if not works:
        print("No open access papers found. Searching all papers...")
        # Fallback to regular search
        r = requests.get(f"{BASE}/works", 
                        params={"search": "breast cancer diet", "per-page": 3}, 
                        timeout=15)
        works = r.json().get("results", [])
    
    for i, work in enumerate(works, 1):
        print(f"\n{'='*20} PAPER {i} {'='*20}")
        access_info = analyze_fulltext_access(work)
        
        # Test PDF access
        if access_info['pdf_links']:
            pdf_url = access_info['pdf_links'][0]
            accessible, message = test_download_pdf(pdf_url)
            print(f"\nPDF Download Test: {message}")
            
            if accessible:
                print(f"✓ This PDF can be downloaded!")
                # Uncomment to actually download:
                # success, msg = download_pdf(pdf_url, f"paper_{i}.pdf")
                # print(f"Download result: {msg}")
        
        print(f"\n{'='*50}")

def main():
    """Main demonstration."""
    demo_fulltext_access()
    
    print(f"\n=== SUMMARY: Full-Text Access Options ===")
    print("1. ✓ Open Access Papers:")
    print("   - Many papers have direct PDF links")
    print("   - Can be downloaded programmatically")
    print("   - Filter searches with 'open_access.is_oa:true'")
    
    print("\n2. ⚠ Subscription/Paywall Papers:")
    print("   - Landing page links only (publisher website)")
    print("   - Need institutional access or payment")
    print("   - Some may have preprint versions")
    
    print("\n3. 🔄 Alternative Access:")
    print("   - Check multiple locations (repository versions)")
    print("   - Look for preprint servers (arXiv, bioRxiv)")
    print("   - Use DOI to find alternative sources")
    
    print("\n4. 📚 What You Can Do:")
    print("   - Download open access PDFs directly")
    print("   - Get landing page URLs for all papers") 
    print("   - Identify which papers are freely available")
    print("   - Build corpus of downloadable papers for analysis")
    
    print(f"\n💡 TIP: Start with open access filter to get downloadable papers first!")

if __name__ == "__main__":
    main()