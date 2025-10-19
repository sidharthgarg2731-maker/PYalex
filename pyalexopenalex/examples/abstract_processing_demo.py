#!/usr/bin/env python3
"""
ABSTRACT PROCESSING DEMO
Enhanced entity extraction from research abstracts (not just titles)
Shows the improvement requested: "not only basis of title but abstract also"
"""

import requests
import re
import time
import json
from typing import Dict, List, Tuple, Set

class AbstractProcessor:
    def __init__(self):
        self.base_url = "https://api.openalex.org"
        
    def reconstruct_abstract(self, abstract_inverted_index: dict) -> str:
        """Reconstruct full abstract from inverted index"""
        if not abstract_inverted_index:
            return ""
        
        word_positions = []
        for word, positions in abstract_inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        
        word_positions.sort()
        return ' '.join([word for _, word in word_positions])

    def extract_entities_from_text(self, text: str) -> Dict[str, List[str]]:
        """Enhanced extraction from both titles AND abstracts"""
        text_lower = text.lower()
        
        # Enhanced food patterns
        food_patterns = [
            r'\b(fruits?|vegetables?|tomatoes?|carrots?|broccoli|spinach|kale)\b',
            r'\b(fish|salmon|tuna|sardines?|seafood)\b',
            r'\b(nuts?|almonds?|walnuts?|seeds?)\b',
            r'\b(grains?|rice|wheat|oats|quinoa)\b',
            r'\b(dairy|milk|cheese|yogurt)\b',
            r'\b(meat|beef|chicken|turkey|pork)\b',
            r'\b(alcohol|wine|beer|spirits?)\b',
            r'\b(tea|coffee|beverages?)\b',
            r'\b(berries?|strawberries?|blueberries?)\b',
            r'\b(citrus|oranges?|lemons?|grapefruit)\b'
        ]
        
        # Enhanced nutrient patterns  
        nutrient_patterns = [
            r'\b(vitamin [a-e]|vitamin d3?|vitamins?)\b',
            r'\b(omega-?3|fatty acids?|polyunsaturated)\b',
            r'\b(antioxidants?|polyphenols?|flavonoids?)\b',
            r'\b(fiber|dietary fiber|soluble fiber)\b',
            r'\b(calcium|iron|zinc|selenium|magnesium)\b',
            r'\b(folate|folic acid|b vitamins?)\b',
            r'\b(carotenoids?|beta-?carotene|lycopene)\b',
            r'\b(curcumin|resveratrol|quercetin)\b',
            r'\b(phytochemicals?|isoflavones?|lignans?)\b'
        ]
        
        # Enhanced mechanism patterns
        mechanism_patterns = [
            r'\b(inflammation|inflammatory|anti-inflammatory)\b',
            r'\b(oxidative stress|antioxidant|free radicals?)\b',
            r'\b(apoptosis|cell death|programmed death)\b',
            r'\b(angiogenesis|blood vessel|vascularization)\b',
            r'\b(metastasis|invasion|tumor spread)\b',
            r'\b(immune system|immunity|immunomodulation)\b',
            r'\b(hormone|hormonal|estrogen|testosterone)\b',
            r'\b(dna repair|genetic damage|mutagenesis)\b',
            r'\b(cell cycle|proliferation|growth factors?)\b',
            r'\b(signaling pathways?|molecular targets?)\b'
        ]
        
        # Extract entities
        foods = set()
        nutrients = set()
        mechanisms = set()
        
        for pattern in food_patterns:
            foods.update(re.findall(pattern, text_lower))
            
        for pattern in nutrient_patterns:
            nutrients.update(re.findall(pattern, text_lower))
            
        for pattern in mechanism_patterns:
            mechanisms.update(re.findall(pattern, text_lower))
        
        # Filter out common false positives
        foods = {f for f in foods if len(f) > 2 and f not in ['and', 'the', 'for', 'with']}
        nutrients = {n for n in nutrients if len(n) > 2}
        mechanisms = {m for m in mechanisms if len(m) > 3}
        
        return {
            'foods': list(foods),
            'nutrients': list(nutrients), 
            'mechanisms': list(mechanisms)
        }

    def search_cancer_articles(self, cancer_type: str, limit: int = 5) -> List[dict]:
        """Search for cancer research articles"""
        print(f"🔍 Searching for {cancer_type} research articles...")
        
        params = {
            'filter': f'concepts.display_name.search:{cancer_type},type:article',
            'per-page': limit,
            'select': 'id,title,abstract_inverted_index,concepts',
            'sort': 'cited_by_count:desc'
        }
        
        try:
            response = requests.get(f"{self.base_url}/works", params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            return data.get('results', [])
        except Exception as e:
            print(f"❌ Error searching articles: {e}")
            return []

    def demonstrate_enhancement(self, cancer_type: str = "breast cancer"):
        """Demonstrate enhanced abstract processing vs title-only"""
        articles = self.search_cancer_articles(cancer_type, limit=5)
        
        if not articles:
            print("❌ No articles found")
            return
            
        print(f"\n📊 COMPARING TITLE-ONLY vs TITLE+ABSTRACT EXTRACTION")
        print("=" * 70)
        
        total_title_entities = 0
        total_abstract_entities = 0
        
        for i, article in enumerate(articles, 1):
            title = article.get('title', '')
            abstract_index = article.get('abstract_inverted_index', {})
            abstract = self.reconstruct_abstract(abstract_index)
            
            # Extract from title only
            title_entities = self.extract_entities_from_text(title)
            title_count = sum(len(v) for v in title_entities.values())
            total_title_entities += title_count
            
            # Extract from title + abstract  
            full_text = f"{title} {abstract}"
            full_entities = self.extract_entities_from_text(full_text)
            full_count = sum(len(v) for v in full_entities.values())
            total_abstract_entities += full_count
            
            print(f"\n📄 Article {i}:")
            print(f"   Title: {title[:80]}...")
            print(f"   Abstract length: {len(abstract)} characters")
            print(f"   📊 Title only: {title_count} entities")
            print(f"      Foods: {title_entities['foods']}")
            print(f"      Nutrients: {title_entities['nutrients']}")
            print(f"      Mechanisms: {title_entities['mechanisms']}")
            print(f"   📊 Title + Abstract: {full_count} entities") 
            print(f"      Foods: {full_entities['foods']}")
            print(f"      Nutrients: {full_entities['nutrients']}")
            print(f"      Mechanisms: {full_entities['mechanisms']}")
            print(f"   🎯 Improvement: +{full_count - title_count} entities from abstract")
            
        print(f"\n🎯 OVERALL ENHANCEMENT RESULTS:")
        print("=" * 50)
        print(f"📈 Title-only extraction: {total_title_entities} total entities")
        print(f"📈 Title+Abstract extraction: {total_abstract_entities} total entities")
        improvement = total_abstract_entities - total_title_entities
        if total_title_entities > 0:
            percentage = (improvement / total_title_entities) * 100
            print(f"📈 Enhancement: +{improvement} entities ({percentage:.1f}% improvement)")
        else:
            print(f"📈 Enhancement: +{improvement} entities (from zero baseline)")
        print(f"✅ Now extracting from FULL ABSTRACTS as requested!")

def main():
    print("ABSTRACT PROCESSING ENHANCEMENT DEMO")
    print("Showing improvement: 'not only basis of title but abstract also'")
    print("=" * 70)
    
    processor = AbstractProcessor()
    processor.demonstrate_enhancement("breast cancer")

if __name__ == "__main__":
    main()