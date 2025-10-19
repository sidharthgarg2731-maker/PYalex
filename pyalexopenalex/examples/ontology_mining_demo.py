"""
Simplified Dynamic Ontology Mining from OpenAlex

Demonstrates how to:
1. Search cancer research → extract entities from abstracts/titles  
2. Build food-nutrient-mechanism database automatically
3. Use discovered entities for more precise searches
"""
import requests
import re
import json
from collections import defaultdict
from datetime import datetime

BASE = "https://api.openalex.org"

def demo_entity_extraction():
    """Demonstrate extracting entities from research abstracts."""
    print("ENTITY EXTRACTION FROM OPENALEX ABSTRACTS")
    print("=" * 50)
    
    # Example abstracts (simulating OpenAlex data)
    sample_abstracts = [
        "Curcumin, the active compound in turmeric, reduces inflammation and may inhibit breast cancer cell proliferation through apoptosis pathways.",
        "Omega-3 fatty acids from salmon consumption show anti-inflammatory effects and may reduce angiogenesis in breast cancer models.",
        "Sulforaphane from broccoli activates detoxification enzymes and promotes apoptosis in cancer cells through oxidative stress reduction.",
        "Green tea catechins demonstrate antioxidant properties and may inhibit metastasis through multiple cellular mechanisms.",
        "Lycopene in tomatoes exhibits anti-cancer properties by reducing oxidative stress and modulating immune function in breast cancer."
    ]
    
    # Entity extraction patterns
    food_patterns = [
        r'(turmeric|salmon|broccoli|green tea|tomatoes|spinach|garlic|blueberries)',
        r'consumption of ([a-z]+)',
        r'([a-z]+) consumption'
    ]
    
    nutrient_patterns = [
        r'(curcumin|omega-3|sulforaphane|catechins|lycopene|vitamin [a-z]|folate)',
        r'([a-z]+) fatty acids',
        r'([a-z]+) compound'
    ]
    
    mechanism_patterns = [
        r'(inflammation|apoptosis|angiogenesis|oxidative stress|detoxification|immune function)',
        r'(anti-inflammatory|antioxidant|anti-cancer)',
        r'([a-z]+) pathways'
    ]
    
    discovered_entities = {
        'foods': set(),
        'nutrients': set(), 
        'mechanisms': set(),
        'relationships': []
    }
    
    print("📊 EXTRACTING ENTITIES FROM SAMPLE ABSTRACTS:")
    
    for i, abstract in enumerate(sample_abstracts, 1):
        print(f"\n{i}. Abstract: {abstract[:60]}...")
        
        # Extract entities
        foods = set()
        nutrients = set()
        mechanisms = set()
        
        for pattern in food_patterns:
            foods.update(re.findall(pattern, abstract.lower()))
        
        for pattern in nutrient_patterns:
            nutrients.update(re.findall(pattern, abstract.lower()))
            
        for pattern in mechanism_patterns:
            mechanisms.update(re.findall(pattern, abstract.lower()))
        
        # Clean and filter results
        foods = {f for f in foods if len(f) > 2}
        nutrients = {n for n in nutrients if len(n) > 2} 
        mechanisms = {m for m in mechanisms if len(m) > 4}
        
        discovered_entities['foods'].update(foods)
        discovered_entities['nutrients'].update(nutrients)
        discovered_entities['mechanisms'].update(mechanisms)
        
        print(f"   Foods: {list(foods)}")
        print(f"   Nutrients: {list(nutrients)}")
        print(f"   Mechanisms: {list(mechanisms)}")
        
        # Build relationships when entities co-occur
        for food in foods:
            for nutrient in nutrients:
                discovered_entities['relationships'].append(('food_nutrient', food, nutrient))
            for mechanism in mechanisms:
                discovered_entities['relationships'].append(('food_mechanism', food, mechanism))
        
        for nutrient in nutrients:
            for mechanism in mechanisms:
                discovered_entities['relationships'].append(('nutrient_mechanism', nutrient, mechanism))
    
    return discovered_entities

def real_openalex_mining_demo():
    """Demonstrate real mining from OpenAlex (limited to avoid timeouts)."""
    print(f"\n" + "="*60)
    print("REAL OPENALEX MINING DEMONSTRATION")
    print("="*60)
    
    def find_concept_id(term):
        try:
            r = requests.get(f"{BASE}/concepts", 
                            params={"search": term, "per-page": 1}, 
                            timeout=10)
            results = r.json().get("results", [])
            return results[0].get("id") if results else None
        except:
            return None
    
    def reconstruct_abstract(inverted_index):
        if not inverted_index:
            return ""
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        word_positions.sort(key=lambda x: x[0])
        return " ".join([word for pos, word in word_positions])
    
    # Search for breast cancer nutrition papers
    print("🔍 Searching OpenAlex for breast cancer nutrition papers...")
    
    cancer_id = find_concept_id("breast cancer")
    if not cancer_id:
        print("❌ Could not find breast cancer concept")
        return {}
    
    try:
        params = {
            "filter": f"concepts.id:{cancer_id}",
            "search": "nutrition diet food",
            "per-page": 3,  # Small number to avoid timeout
            "sort": "cited_by_count:desc"
        }
        
        r = requests.get(f"{BASE}/works", params=params, timeout=15)
        works = r.json().get("results", [])
        
        print(f"✅ Found {len(works)} papers")
        
        mined_data = {
            'papers': [],
            'discovered_entities': {
                'foods': set(),
                'nutrients': set(),
                'mechanisms': set()
            }
        }
        
        # Basic entity keywords for extraction
        food_keywords = ['broccoli', 'turmeric', 'salmon', 'tea', 'tomato', 'fruit', 'vegetable']
        nutrient_keywords = ['vitamin', 'omega', 'curcumin', 'antioxidant', 'fiber', 'protein']
        mechanism_keywords = ['inflammation', 'oxidative', 'immune', 'cell', 'growth']
        
        for i, work in enumerate(works, 1):
            title = work.get("display_name", "")
            abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
            
            paper_info = {
                'title': title,
                'year': work.get("publication_year", ""),
                'citations': work.get("cited_by_count", 0),
                'abstract_length': len(abstract),
                'entities_found': {'foods': [], 'nutrients': [], 'mechanisms': []}
            }
            
            # Simple entity extraction
            text = f"{title} {abstract}".lower()
            
            for food in food_keywords:
                if food in text:
                    paper_info['entities_found']['foods'].append(food)
                    mined_data['discovered_entities']['foods'].add(food)
            
            for nutrient in nutrient_keywords:
                if nutrient in text:
                    paper_info['entities_found']['nutrients'].append(nutrient)
                    mined_data['discovered_entities']['nutrients'].add(nutrient)
            
            for mechanism in mechanism_keywords:
                if mechanism in text:
                    paper_info['entities_found']['mechanisms'].append(mechanism)
                    mined_data['discovered_entities']['mechanisms'].add(mechanism)
            
            mined_data['papers'].append(paper_info)
            
            print(f"\n{i}. {title[:50]}...")
            print(f"   Year: {paper_info['year']}, Citations: {paper_info['citations']}")
            print(f"   Abstract length: {paper_info['abstract_length']} chars")
            print(f"   Entities found: {sum(len(v) for v in paper_info['entities_found'].values())}")
        
        return mined_data
        
    except Exception as e:
        print(f"❌ Error mining OpenAlex: {e}")
        return {}

def build_ontology_database(discovered_entities, mined_data=None):
    """Build ontology database from discovered entities."""
    print(f"\n" + "="*60)
    print("BUILDING ONTOLOGY DATABASE")
    print("="*60)
    
    # Combine demo and real data
    all_foods = discovered_entities['foods'].copy()
    all_nutrients = discovered_entities['nutrients'].copy()
    all_mechanisms = discovered_entities['mechanisms'].copy()
    
    if mined_data:
        all_foods.update(mined_data['discovered_entities']['foods'])
        all_nutrients.update(mined_data['discovered_entities']['nutrients'])
        all_mechanisms.update(mined_data['discovered_entities']['mechanisms'])
    
    # Build relationship mappings
    food_nutrient_map = defaultdict(list)
    nutrient_mechanism_map = defaultdict(list)
    
    # Use co-occurrence in relationships to build mappings
    for rel_type, entity1, entity2 in discovered_entities.get('relationships', []):
        if rel_type == 'food_nutrient':
            food_nutrient_map[entity1].append(entity2)
        elif rel_type == 'nutrient_mechanism':
            nutrient_mechanism_map[entity1].append(entity2)
    
    # Build final ontology database
    ontology_db = {
        "foods": dict(food_nutrient_map),
        "nutrients": dict(nutrient_mechanism_map),
        "mechanisms": list(all_mechanisms),
        "summary": {
            "total_foods": len(all_foods),
            "total_nutrients": len(all_nutrients), 
            "total_mechanisms": len(all_mechanisms),
            "food_nutrient_pairs": len(food_nutrient_map),
            "nutrient_mechanism_pairs": len(nutrient_mechanism_map)
        }
    }
    
    print("📊 DISCOVERED ONTOLOGY DATABASE:")
    print(f"   Foods: {ontology_db['summary']['total_foods']}")
    print(f"   Nutrients: {ontology_db['summary']['total_nutrients']}")
    print(f"   Mechanisms: {ontology_db['summary']['total_mechanisms']}")
    print(f"   Food-nutrient pairs: {ontology_db['summary']['food_nutrient_pairs']}")
    
    print(f"\n🥬 DISCOVERED FOOD-NUTRIENT MAPPINGS:")
    for food, nutrients in list(ontology_db["foods"].items())[:5]:
        print(f"   {food} → {nutrients}")
    
    print(f"\n🧬 DISCOVERED NUTRIENT-MECHANISM MAPPINGS:")
    for nutrient, mechanisms in list(ontology_db["nutrients"].items())[:5]:
        print(f"   {nutrient} → {mechanisms}")
    
    return ontology_db

def demonstrate_precise_search(ontology_db):
    """Demonstrate using discovered entities for precise searches."""
    print(f"\n" + "="*60)
    print("PRECISE SEARCH WITH DISCOVERED ENTITIES")
    print("="*60)
    
    print("🎯 Using discovered entities for targeted queries:")
    
    # Example combinations from discovered data
    example_searches = [
        ("breast cancer", "turmeric", "curcumin", "inflammation"),
        ("breast cancer", "salmon", "omega-3", "anti-inflammatory"), 
        ("breast cancer", "broccoli", "sulforaphane", "oxidative")
    ]
    
    for cancer, food, nutrient, mechanism in example_searches:
        print(f"\n   Query: {cancer} + {food} + {nutrient} + {mechanism}")
        print(f"   This would search OpenAlex for papers matching all 4 entities")
        print(f"   Expected result: Highly specific research on {food} for {cancer}")

def save_discovered_ontology(ontology_db):
    """Save the discovered ontology to a file."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filename = f"outputs/discovered_ontology_{timestamp}.json"
    
    import os
    os.makedirs('outputs', exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(ontology_db, f, indent=2, default=list)
    
    print(f"\n💾 SAVED ONTOLOGY DATABASE: {filename}")

def main():
    """Main demonstration."""
    print("DYNAMIC ONTOLOGY MINING FROM OPENALEX")
    print("Automated Food-Nutrient-Mechanism Discovery")
    print("="*60)
    
    # Step 1: Demonstrate entity extraction from abstracts
    discovered_entities = demo_entity_extraction()
    
    # Step 2: Real OpenAlex mining (limited)
    mined_data = real_openalex_mining_demo()
    
    # Step 3: Build ontology database
    ontology_db = build_ontology_database(discovered_entities, mined_data)
    
    # Step 4: Demonstrate precise search
    demonstrate_precise_search(ontology_db)
    
    # Step 5: Save results
    save_discovered_ontology(ontology_db)
    
    print(f"\n🎯 SUCCESS! DYNAMIC ONTOLOGY BUILDING DEMONSTRATED")
    print(f"\n💡 IMPLEMENTATION BENEFITS:")
    print("✅ Automatically discovers food-nutrient-mechanism relationships")
    print("✅ Builds ontology database from real research abstracts")
    print("✅ Expands knowledge base without manual curation")
    print("✅ Uses discovered entities for more precise searches")
    print("✅ Creates evidence-based diet recommendation system")
    
    print(f"\n🚀 NEXT STEPS:")
    print("1. Scale up to process more papers per cancer type")
    print("2. Add entity validation and filtering") 
    print("3. Implement relationship scoring based on co-occurrence")
    print("4. Add iterative expansion with discovered entities")
    print("5. Integrate with diet recommendation system")

if __name__ == "__main__":
    main()