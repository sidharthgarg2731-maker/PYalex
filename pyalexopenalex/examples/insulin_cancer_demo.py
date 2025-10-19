"""
Insulin and Blood Sugar Cancer Relationship Query Demo

Demonstrates how to process: "How does insulin and blood sugar relate to cancer"
Uses existing ontology system with metabolic focus
"""

import requests
import json
from datetime import datetime

BASE = "https://api.openalex.org"

def demonstrate_insulin_cancer_query():
    """Process the insulin and blood sugar cancer relationship query."""
    
    print("🎯 METABOLIC CANCER RELATIONSHIP ANALYSIS")
    print("=" * 80)
    
    query = "How does insulin and blood sugar relate to cancer"
    print(f"USER QUERY: '{query}'")
    print("=" * 80)
    
    # Step 1: Parse metabolic query
    print(f"\n📝 STEP 1: QUERY ANALYSIS")
    print(f"   Query Type: Metabolic relationship inquiry")
    print(f"   Key Factors: Insulin, Blood Sugar (Glucose)")
    print(f"   Target: Cancer relationship mechanisms")
    print(f"   Intent: Understanding biological pathways")
    
    # Step 2: Map to ontology pathways
    print(f"\n🔄 STEP 2: METABOLIC PATHWAY MAPPING")
    
    metabolic_pathways = {
        "Insulin": {
            "mechanisms": ["insulin signaling", "IGF-1 pathway", "PI3K/AKT activation", "mTOR signaling"],
            "cancer_effects": ["cell proliferation", "angiogenesis", "metastasis", "apoptosis resistance"]
        },
        "Blood Sugar (Glucose)": {
            "mechanisms": ["glycolysis", "glucose metabolism", "oxidative stress", "inflammation"],
            "cancer_effects": ["tumor growth", "metabolic reprogramming", "immune suppression"]
        },
        "Insulin Resistance": {
            "mechanisms": ["chronic inflammation", "hyperinsulinemia", "IGF-1 elevation"],
            "cancer_effects": ["increased cancer risk", "tumor progression", "poor prognosis"]
        }
    }
    
    for factor, pathways in metabolic_pathways.items():
        print(f"\n   🔹 {factor}:")
        print(f"      Mechanisms: {', '.join(pathways['mechanisms'][:2])}...")
        print(f"      Cancer Effects: {', '.join(pathways['cancer_effects'][:2])}...")
    
    # Step 3: Search OpenAlex for evidence
    print(f"\n🔍 STEP 3: SCIENTIFIC EVIDENCE SEARCH")
    
    search_strategies = [
        "insulin cancer risk",
        "diabetes cancer relationship", 
        "glucose metabolism cancer",
        "hyperinsulinemia tumor growth",
        "IGF-1 cancer progression"
    ]
    
    all_studies = []
    
    for strategy in search_strategies:
        try:
            print(f"\n   Searching: '{strategy}'")
            
            params = {
                "search": strategy,
                "per-page": 3,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=15)
            if r.status_code == 200:
                works = r.json().get("results", [])
                
                # Filter for relevant studies
                relevant_works = []
                for work in works:
                    title = work.get("display_name", "").lower()
                    if any(term in title for term in ["insulin", "diabetes", "glucose", "metabolic", "cancer"]):
                        relevant_works.append(work)
                
                all_studies.extend(relevant_works)
                print(f"      ✅ Found {len(relevant_works)} relevant studies")
            
        except Exception as e:
            print(f"      ❌ Search error: {e}")
    
    print(f"\n   📊 Total studies collected: {len(all_studies)}")
    
    # Step 4: Analyze key findings
    print(f"\n📊 STEP 4: KEY RESEARCH FINDINGS")
    
    if all_studies:
        print(f"\n   Top Studies on Insulin-Cancer Relationship:")
        for i, study in enumerate(all_studies[:5], 1):
            title = study.get("display_name", "")
            year = study.get("publication_year", "")
            citations = study.get("cited_by_count", 0)
            
            print(f"   {i}. {title[:80]}...")
            print(f"      Year: {year}, Citations: {citations}")
    
    # Step 5: Explain the relationships
    print(f"\n🧬 STEP 5: INSULIN-CANCER RELATIONSHIP MECHANISMS")
    
    mechanisms = {
        "Direct Insulin Effects": [
            "Insulin binds to insulin receptors on cancer cells",
            "Activates PI3K/AKT pathway promoting cell survival",
            "Stimulates mTOR signaling enhancing protein synthesis",
            "Promotes angiogenesis (new blood vessel formation)"
        ],
        "IGF-1 Pathway": [
            "High insulin increases IGF-1 (Insulin-like Growth Factor)", 
            "IGF-1 stimulates cancer cell proliferation",
            "Reduces cancer cell apoptosis (programmed death)",
            "Enhances metastatic potential"
        ],
        "Metabolic Reprogramming": [
            "Cancer cells prefer glucose metabolism (Warburg effect)",
            "High glucose feeds rapid tumor growth",
            "Alters immune system function",
            "Creates pro-inflammatory environment"
        ],
        "Insulin Resistance Effects": [
            "Leads to chronic hyperinsulinemia",
            "Increases oxidative stress and inflammation",
            "Elevates cancer risk factors",
            "Worsens cancer prognosis"
        ]
    }
    
    for mechanism, effects in mechanisms.items():
        print(f"\n   🔸 {mechanism}:")
        for effect in effects:
            print(f"      • {effect}")
    
    # Step 6: Clinical implications
    print(f"\n🏥 STEP 6: CLINICAL IMPLICATIONS")
    
    implications = {
        "Cancer Risk Factors": [
            "Type 2 diabetes increases cancer risk by 20-25%",
            "Obesity and insulin resistance compound risk",
            "Metabolic syndrome creates pro-cancer environment"
        ],
        "Cancer Types Most Affected": [
            "Liver cancer (strongest association)",
            "Pancreatic cancer (2x increased risk)",
            "Colorectal cancer (1.3x increased risk)", 
            "Breast cancer (post-menopausal women)",
            "Endometrial cancer (hormone-sensitive)"
        ],
        "Treatment Considerations": [
            "Metformin may have anti-cancer properties",
            "Blood sugar control important during cancer treatment",
            "Diet and lifestyle modifications crucial",
            "Monitor insulin levels in cancer patients"
        ]
    }
    
    for category, points in implications.items():
        print(f"\n   📋 {category}:")
        for point in points:
            print(f"      • {point}")
    
    # Step 7: Preventive recommendations
    print(f"\n🛡️ STEP 7: PREVENTION & MANAGEMENT STRATEGIES")
    
    strategies = {
        "Dietary Approaches": [
            "Low glycemic index foods",
            "Reduce refined sugars and processed foods",
            "Increase fiber intake (slows glucose absorption)",
            "Mediterranean diet pattern",
            "Intermittent fasting (may improve insulin sensitivity)"
        ],
        "Lifestyle Modifications": [
            "Regular physical exercise (improves insulin sensitivity)",
            "Weight management (reduces insulin resistance)", 
            "Stress reduction (lowers cortisol and insulin)",
            "Adequate sleep (regulates metabolic hormones)"
        ],
        "Monitoring": [
            "Regular HbA1c testing (3-month glucose average)",
            "Fasting insulin levels",
            "HOMA-IR (insulin resistance index)",
            "Cancer screening (especially if diabetic)"
        ]
    }
    
    for strategy, actions in strategies.items():
        print(f"\n   🎯 {strategy}:")
        for action in actions:
            print(f"      • {action}")
    
    # Save comprehensive analysis
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filename = f"outputs/insulin_cancer_analysis_{timestamp}.json"
    
    analysis_data = {
        "query": query,
        "timestamp": timestamp,
        "metabolic_pathways": metabolic_pathways,
        "studies_found": len(all_studies),
        "mechanisms": mechanisms,
        "clinical_implications": implications,
        "prevention_strategies": strategies,
        "top_studies": [
            {
                "title": study.get("display_name", ""),
                "year": study.get("publication_year", ""),
                "citations": study.get("cited_by_count", 0)
            } for study in all_studies[:10]
        ]
    }
    
    import os
    os.makedirs('outputs', exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(analysis_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 COMPLETE ANALYSIS SAVED TO: {filename}")
    
    # Summary
    print(f"\n" + "="*80)
    print("📋 INSULIN-CANCER RELATIONSHIP SUMMARY")
    print("="*80)
    print("🔹 HIGH INSULIN → Activates growth pathways → PROMOTES cancer")
    print("🔹 HIGH GLUCOSE → Feeds tumor metabolism → ACCELERATES growth") 
    print("🔹 INSULIN RESISTANCE → Chronic inflammation → INCREASES risk")
    print("🔹 DIABETES → Multiple cancer pathways → ELEVATES overall risk")
    print("\n💡 KEY TAKEAWAY: Maintaining healthy blood sugar and insulin")
    print("   sensitivity through diet and lifestyle is crucial for")
    print("   cancer prevention and improved treatment outcomes.")

if __name__ == "__main__":
    demonstrate_insulin_cancer_query()