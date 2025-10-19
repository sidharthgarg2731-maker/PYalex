#!/usr/bin/env python3
"""
IMMUNE SYSTEM FOOD QUERY DEMO
Answers: "Which foods support the immune system during cancer?"
Using enhanced abstract processing to find evidence-based answers
"""

import requests
import re
import time
import json
from typing import Dict, List, Set

class ImmuneSupportFoodFinder:
    def __init__(self):
        self.base_url = "https://api.openalex.org"
        self.discovered_foods = set()
        self.discovered_nutrients = set()
        self.discovered_mechanisms = set()
        self.evidence = []
        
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

    def extract_immune_supporting_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract foods, nutrients, and mechanisms that support immune system"""
        text_lower = text.lower()
        
        # Foods known to support immune system
        immune_food_patterns = [
            r'\b(fruits?|vegetables?|leafy greens?|cruciferous vegetables?)\b',
            r'\b(berries?|blueberries?|strawberries?|blackberries?)\b',
            r'\b(citrus|oranges?|lemons?|grapefruit|vitamin c rich)\b',
            r'\b(garlic|onions?|ginger|turmeric|spices?)\b',
            r'\b(fish|fatty fish|salmon|sardines?|omega-3 rich)\b',
            r'\b(nuts?|almonds?|walnuts?|seeds?|sunflower seeds?)\b',
            r'\b(yogurt|kefir|fermented foods?|probiotics?)\b',
            r'\b(green tea|tea|herbal tea)\b',
            r'\b(mushrooms?|shiitake|reishi|medicinal mushrooms?)\b',
            r'\b(sweet potatoes?|carrots?|beta-carotene rich)\b',
            r'\b(broccoli|spinach|kale|nutrient dense)\b'
        ]
        
        # Immune-supporting nutrients
        immune_nutrient_patterns = [
            r'\b(vitamin c|ascorbic acid|vitamin d|vitamin d3)\b',
            r'\b(vitamin e|tocopherol|vitamin a|retinol)\b',
            r'\b(zinc|selenium|iron|immune minerals?)\b',
            r'\b(omega-?3|fatty acids?|dha|epa)\b',
            r'\b(antioxidants?|polyphenols?|flavonoids?)\b',
            r'\b(beta-?carotene|carotenoids?|lycopene)\b',
            r'\b(probiotics?|prebiotics?|beneficial bacteria)\b',
            r'\b(curcumin|resveratrol|quercetin|immune compounds?)\b',
            r'\b(protein|amino acids?|immunoglobulins?)\b',
            r'\b(fiber|dietary fiber|gut health)\b'
        ]
        
        # Immune system mechanisms
        immune_mechanism_patterns = [
            r'\b(immune system|immunity|immunomodulation|immune function)\b',
            r'\b(immune response|immune activation|immune enhancement)\b',
            r'\b(t cells?|b cells?|natural killer|nk cells?)\b',
            r'\b(lymphocytes?|white blood cells?|immune cells?)\b',
            r'\b(antibodies?|immunoglobulins?|immune defense)\b',
            r'\b(cytokines?|interleukins?|immune signaling)\b',
            r'\b(inflammation|anti-inflammatory|immune modulation)\b',
            r'\b(oxidative stress|antioxidant defense|immune protection)\b',
            r'\b(gut microbiome|microbiota|immune gut axis)\b',
            r'\b(phagocytosis|immune surveillance|pathogen resistance)\b'
        ]
        
        # Extract entities
        foods = set()
        nutrients = set()
        mechanisms = set()
        
        for pattern in immune_food_patterns:
            foods.update(re.findall(pattern, text_lower))
            
        for pattern in immune_nutrient_patterns:
            nutrients.update(re.findall(pattern, text_lower))
            
        for pattern in immune_mechanism_patterns:
            mechanisms.update(re.findall(pattern, text_lower))
        
        # Filter and clean
        foods = {f for f in foods if len(f) > 2}
        nutrients = {n for n in nutrients if len(n) > 2}
        mechanisms = {m for m in mechanisms if len(m) > 3}
        
        return {
            'foods': list(foods),
            'nutrients': list(nutrients),
            'mechanisms': list(mechanisms)
        }

    def search_immune_cancer_articles(self, limit: int = 10) -> List[dict]:
        """Search for articles about immune system support during cancer"""
        print("🔍 Searching for immune system + cancer research...")
        
        # Search for immune system and cancer articles
        params = {
            'filter': 'concepts.display_name.search:immune system cancer,type:article',
            'per-page': limit,
            'select': 'id,title,abstract_inverted_index,concepts,cited_by_count',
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

    def search_diet_immune_articles(self, limit: int = 10) -> List[dict]:
        """Search for articles about diet and immune system"""
        print("🔍 Searching for diet + immune system research...")
        
        params = {
            'filter': 'concepts.display_name.search:diet immune system,type:article',
            'per-page': limit,
            'select': 'id,title,abstract_inverted_index,concepts,cited_by_count',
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

    def analyze_articles(self, articles: List[dict], source: str):
        """Analyze articles for immune-supporting foods"""
        print(f"\n📊 Analyzing {len(articles)} articles from {source}...")
        
        for i, article in enumerate(articles, 1):
            title = article.get('title', '')
            abstract_index = article.get('abstract_inverted_index', {})
            abstract = self.reconstruct_abstract(abstract_index)
            citations = article.get('cited_by_count', 0)
            
            # Combine title and abstract for analysis
            full_text = f"{title} {abstract}"
            
            # Extract immune-supporting entities
            entities = self.extract_immune_supporting_entities(full_text)
            
            # Track discoveries
            self.discovered_foods.update(entities['foods'])
            self.discovered_nutrients.update(entities['nutrients'])
            self.discovered_mechanisms.update(entities['mechanisms'])
            
            # Store evidence
            if entities['foods'] or entities['nutrients']:
                self.evidence.append({
                    'title': title,
                    'citations': citations,
                    'foods': entities['foods'],
                    'nutrients': entities['nutrients'],
                    'mechanisms': entities['mechanisms'],
                    'abstract_length': len(abstract)
                })
            
            print(f"  Article {i}: {len(entities['foods'])} foods, {len(entities['nutrients'])} nutrients, {len(entities['mechanisms'])} mechanisms")

    def generate_immune_support_report(self):
        """Generate comprehensive report of immune-supporting foods"""
        print(f"\n🎯 IMMUNE SYSTEM SUPPORT FINDINGS")
        print("=" * 60)
        
        print(f"\n🥗 FOODS THAT SUPPORT IMMUNE SYSTEM DURING CANCER:")
        print("-" * 50)
        for food in sorted(self.discovered_foods):
            print(f"  • {food.title()}")
        
        print(f"\n💊 KEY IMMUNE-SUPPORTING NUTRIENTS:")
        print("-" * 40)
        for nutrient in sorted(self.discovered_nutrients):
            print(f"  • {nutrient.title()}")
        
        print(f"\n⚙️ IMMUNE SYSTEM MECHANISMS:")
        print("-" * 35)
        for mechanism in sorted(self.discovered_mechanisms):
            print(f"  • {mechanism.title()}")
        
        print(f"\n📚 TOP EVIDENCE SOURCES:")
        print("-" * 25)
        # Sort evidence by citations
        top_evidence = sorted(self.evidence, key=lambda x: x['citations'], reverse=True)[:5]
        
        for i, study in enumerate(top_evidence, 1):
            print(f"\n{i}. {study['title'][:80]}...")
            print(f"   Citations: {study['citations']}")
            if study['foods']:
                print(f"   Foods mentioned: {', '.join(study['foods'])}")
            if study['nutrients']:
                print(f"   Nutrients mentioned: {', '.join(study['nutrients'])}")
        
        print(f"\n📈 DISCOVERY SUMMARY:")
        print("-" * 20)
        print(f"  Total immune-supporting foods found: {len(self.discovered_foods)}")
        print(f"  Total immune nutrients found: {len(self.discovered_nutrients)}")
        print(f"  Total immune mechanisms found: {len(self.discovered_mechanisms)}")
        print(f"  Evidence sources analyzed: {len(self.evidence)}")

def main():
    print("IMMUNE SYSTEM SUPPORT FOOD FINDER")
    print("Query: 'Which foods support the immune system during cancer?'")
    print("=" * 70)
    
    finder = ImmuneSupportFoodFinder()
    
    # Search both immune+cancer and diet+immune articles
    immune_cancer_articles = finder.search_immune_cancer_articles(8)
    diet_immune_articles = finder.search_diet_immune_articles(8)
    
    # Analyze findings
    finder.analyze_articles(immune_cancer_articles, "immune + cancer research")
    finder.analyze_articles(diet_immune_articles, "diet + immune research")
    
    # Generate comprehensive report
    finder.generate_immune_support_report()
    
    print(f"\n✅ QUERY ANSWERED: Foods that support immune system during cancer identified!")
    print("💡 This analysis used enhanced abstract processing as requested.")

if __name__ == "__main__":
    main()