"""
Dynamic Ontology Builder from OpenAlex
Automatically discovers Food-Nutrient-Mechanism relationships by mining abstracts and titles.

Process:
1. Search cancer type in OpenAlex → get research articles
2. Extract entities (foods, nutrients, mechanisms) from titles/abstracts  
3. Build ontology database from discovered entities
4. Use discovered entities to search for more precise articles
5. Iterate to expand the ontology database
"""
import requests
import re
import json
import csv
from collections import defaultdict, Counter
import time

BASE = "https://api.openalex.org"

class DynamicOntologyBuilder:
    def __init__(self):
        # Seed entities to start the discovery process
        self.food_keywords = [
            "broccoli", "turmeric", "salmon", "green tea", "tomatoes", "garlic", "spinach",
            "blueberries", "walnuts", "olive oil", "pomegranate", "kale", "carrots", "ginger",
            "mushrooms", "berries", "citrus", "vegetables", "fruits", "nuts", "fish"
        ]
        
        self.nutrient_keywords = [
            "curcumin", "omega-3", "sulforaphane", "lycopene", "vitamin D", "vitamin C",
            "folate", "anthocyanins", "catechins", "allicin", "beta-carotene", "selenium",
            "polyphenols", "flavonoids", "antioxidants", "fiber", "protein", "calcium"
        ]
        
        self.mechanism_keywords = [
            "inflammation", "apoptosis", "angiogenesis", "oxidative stress", "detoxification",
            "immune function", "cell proliferation", "metastasis", "autophagy", "methylation",
            "DNA repair", "hormone metabolism", "gut microbiome", "cell differentiation"
        ]
        
        # Discovered ontology database (will be built dynamically)
        self.discovered_ontology = {
            "foods": set(),
            "nutrients": set(), 
            "mechanisms": set(),
            "food_nutrient_pairs": defaultdict(set),
            "nutrient_mechanism_pairs": defaultdict(set),
            "mechanism_cancer_pairs": defaultdict(set),
            "evidence_studies": []
        }

    def find_concept_id(self, term):
        """Find OpenAlex concept ID for a term."""
        try:
            r = requests.get(f"{BASE}/concepts", 
                            params={"search": term, "per-page": 1}, 
                            timeout=10)
            r.raise_for_status()
            results = r.json().get("results", [])
            if results:
                return results[0].get("id"), results[0].get("display_name")
        except Exception as e:
            print(f"Warning: Could not find concept for '{term}': {e}")
        return None, None

    def search_cancer_articles(self, cancer_type, per_page=20):
        """Search for articles about a specific cancer type."""
        print(f"🔍 Searching for {cancer_type} articles...")
        
        # Find cancer concept ID
        cancer_id, cancer_name = self.find_concept_id(cancer_type)
        if not cancer_id:
            print(f"❌ Could not find concept for {cancer_type}")
            return []
        
        try:
            params = {
                "filter": f"concepts.id:{cancer_id}",
                "search": "diet nutrition food",  # Focus on nutrition-related papers
                "per-page": per_page,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=20)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            print(f"✅ Found {len(works)} articles")
            return works
            
        except Exception as e:
            print(f"❌ Error searching articles: {e}")
            return []

    def reconstruct_abstract(self, inverted_index):
        """Reconstruct abstract from OpenAlex inverted index."""
        if not inverted_index:
            return ""
        
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        
        word_positions.sort(key=lambda x: x[0])
        return " ".join([word for pos, word in word_positions])

    def extract_entities_from_text(self, text):
        """Enhanced entity extraction from both titles and abstracts."""
        if not text:
            return {"foods": set(), "nutrients": set(), "mechanisms": set()}
        
        text_lower = text.lower()
        extracted = {"foods": set(), "nutrients": set(), "mechanisms": set()}
        
        # Extract known entities with improved matching
        for food in self.food_keywords:
            # Check for exact match and plural forms
            if food in text_lower or f"{food}s" in text_lower:
                extracted["foods"].add(food)
        
        for nutrient in self.nutrient_keywords:
            # Check for various forms (vitamin-d, vitamin d, etc.)
            nutrient_variants = [
                nutrient,
                nutrient.replace("-", " "),
                nutrient.replace(" ", "-"),
                nutrient.replace("vitamin ", "vitamin-")
            ]
            if any(variant in text_lower for variant in nutrient_variants):
                extracted["nutrients"].add(nutrient)
        
        for mechanism in self.mechanism_keywords:
            # Check for mechanism and related terms
            mechanism_variants = [
                mechanism,
                f"{mechanism}al",  # inflammation -> inflammatory
                f"{mechanism}ory", # inflammation -> inflammatory  
                f"anti-{mechanism}", # anti-inflammatory
                f"{mechanism} response",
                f"{mechanism} pathway"
            ]
            if any(variant in text_lower for variant in mechanism_variants):
                extracted["mechanisms"].add(mechanism)
        
        # Extract new potential entities using enhanced patterns
        new_foods = self.extract_food_patterns(text_lower)
        new_nutrients = self.extract_nutrient_patterns(text_lower)
        new_mechanisms = self.extract_mechanism_patterns(text_lower)
        
        extracted["foods"].update(new_foods)
        extracted["nutrients"].update(new_nutrients)
        extracted["mechanisms"].update(new_mechanisms)
        
        # Extract relationships from abstract context
        relationships = self.extract_relationships_from_context(text_lower)
        
        return extracted, relationships

    def extract_relationships_from_context(self, text):
        """Extract relationships between entities from contextual clues in abstracts."""
        relationships = {
            "food_nutrient": [],
            "nutrient_mechanism": [], 
            "food_mechanism": []
        }
        
        # Look for relationship patterns in abstracts
        relationship_patterns = {
            "contains": r"([a-z]+)\s+(?:contains?|rich in|source of)\s+([a-z\-\s]+)",
            "reduces": r"([a-z\-\s]+)\s+(?:reduces?|decreases?|inhibits?)\s+([a-z\-\s]+)",
            "increases": r"([a-z\-\s]+)\s+(?:increases?|enhances?|promotes?)\s+([a-z\-\s]+)",
            "affects": r"([a-z\-\s]+)\s+(?:affects?|influences?|modulates?)\s+([a-z\-\s]+)",
            "via": r"([a-z\-\s]+)\s+via\s+([a-z\-\s]+)",
            "through": r"([a-z\-\s]+)\s+through\s+([a-z\-\s]+)"
        }
        
        for relation_type, pattern in relationship_patterns.items():
            matches = re.findall(pattern, text)
            for match in matches:
                entity1, entity2 = match[0].strip(), match[1].strip()
                
                # Classify the relationship type
                if self.is_food_term(entity1) and self.is_nutrient_term(entity2):
                    relationships["food_nutrient"].append((entity1, entity2, relation_type))
                elif self.is_nutrient_term(entity1) and self.is_mechanism_term(entity2):
                    relationships["nutrient_mechanism"].append((entity1, entity2, relation_type))
                elif self.is_food_term(entity1) and self.is_mechanism_term(entity2):
                    relationships["food_mechanism"].append((entity1, entity2, relation_type))
        
        return relationships

    def is_food_term(self, term):
        """Check if a term is likely a food."""
        food_indicators = ["diet", "food", "fruit", "vegetable", "fish", "meat", "oil", "tea", "coffee"]
        return any(indicator in term for indicator in food_indicators) or term in self.food_keywords

    def is_nutrient_term(self, term):
        """Check if a term is likely a nutrient."""
        nutrient_indicators = ["vitamin", "mineral", "acid", "antioxidant", "compound", "extract"]
        return any(indicator in term for indicator in nutrient_indicators) or term in self.nutrient_keywords

    def is_mechanism_term(self, term):
        """Check if a term is likely a biological mechanism."""
        mechanism_indicators = ["inflammation", "oxidation", "metabolism", "signaling", "pathway", "response"]
        return any(indicator in term for indicator in mechanism_indicators) or term in self.mechanism_keywords

    def extract_food_patterns(self, text):
        """Enhanced food entity extraction from abstracts using comprehensive patterns."""
        foods = set()
        
        # Enhanced patterns for foods in scientific abstracts
        food_patterns = [
            r"consumption of ([a-z\s]+?)(?:\s|,|\.|;|$)",
            r"intake of ([a-z\s]+?)(?:\s|,|\.|;|$)", 
            r"eating ([a-z\s]+?)(?:\s|,|\.|;|$)",
            r"([a-z]+) consumption",
            r"([a-z]+) intake", 
            r"dietary ([a-z\s]+?)(?:\s|,|\.|;|$)",
            r"([a-z]+) supplementation",
            r"([a-z]+) extract",
            r"([a-z]+) oil",
            r"([a-z]+) juice",
            r"([a-z]+) tea",
            r"fresh ([a-z]+)",
            r"cooked ([a-z]+)",
            r"raw ([a-z]+)"
        ]
        
        for pattern in food_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # Clean up the match
                if isinstance(match, tuple):
                    match = match[0] if match[0] else match[1]
                
                food = match.strip()
                # Filter valid foods
                if (len(food) > 3 and 
                    food not in self.mechanism_keywords and 
                    food not in self.nutrient_keywords and
                    not any(exclude in food for exclude in ['treatment', 'therapy', 'study', 'patient', 'group', 'control'])):
                    foods.add(food)
        
        return foods

    def extract_nutrient_patterns(self, text):
        """Enhanced nutrient extraction from abstracts."""
        nutrients = set()
        
        # Enhanced patterns for nutrients in abstracts
        nutrient_patterns = [
            r"vitamin ([a-z0-9\-]+)",
            r"([a-z\-]+) vitamin",
            r"([a-z\-]+) supplementation",
            r"([a-z\-]+) levels?",
            r"([a-z\-]+) deficiency",
            r"([a-z\-]+) content", 
            r"([a-z\-]+) concentration",
            r"serum ([a-z\-]+)",
            r"plasma ([a-z\-]+)",
            r"([a-z\-]+) compounds?",
            r"([a-z\-]+) metabolites?",
            r"([a-z\-]+) acid",
            r"([a-z\-]+) antioxidant"
        ]
        
        for pattern in nutrient_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                nutrient = match.strip()
                # Filter valid nutrients
                if (len(nutrient) > 2 and 
                    nutrient not in self.food_keywords and
                    not any(exclude in nutrient for exclude in ['human', 'patient', 'study', 'group', 'control', 'effect'])):
                    nutrients.add(nutrient)
        
        return nutrients

    def extract_mechanism_patterns(self, text):
        """Enhanced mechanism extraction from abstracts."""
        mechanisms = set()
        
        # Enhanced patterns for biological mechanisms
        mechanism_patterns = [
            r"([a-z\-]+) pathway",
            r"([a-z\-]+) signaling",
            r"([a-z\-]+) response",
            r"([a-z\-]+) activity",
            r"([a-z\-]+) function",
            r"([a-z\-]+) process",
            r"([a-z\-]+) metabolism",
            r"([a-z\-]+) regulation",
            r"([a-z\-]+) expression",
            r"([a-z\-]+) synthesis",
            r"([a-z\-]+) production",
            r"([a-z\-]+) inhibition",
            r"([a-z\-]+) activation",
            r"([a-z\-]+) suppression",
            r"oxidative ([a-z\-]+)",
            r"cellular ([a-z\-]+)",
            r"molecular ([a-z\-]+)",
            r"inflammatory ([a-z\-]+)",
            r"immune ([a-z\-]+)",
            r"metabolic ([a-z\-]+)"
        ]
        
        for pattern in mechanism_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                mechanism = match.strip()
                # Filter valid mechanisms
                if (len(mechanism) > 3 and 
                    mechanism not in self.food_keywords and
                    mechanism not in self.nutrient_keywords and
                    not any(exclude in mechanism for exclude in ['study', 'group', 'treatment', 'patient', 'control'])):
                    mechanisms.add(mechanism)
        
        return mechanisms

    def build_relationships(self, entities, study_info):
        """Build relationships between discovered entities."""
        foods = entities["foods"]
        nutrients = entities["nutrients"]
        mechanisms = entities["mechanisms"]
        
        # Build food-nutrient relationships (when both appear in same text)
        for food in foods:
            for nutrient in nutrients:
                self.discovered_ontology["food_nutrient_pairs"][food].add(nutrient)
        
        # Build nutrient-mechanism relationships
        for nutrient in nutrients:
            for mechanism in mechanisms:
                self.discovered_ontology["nutrient_mechanism_pairs"][nutrient].add(mechanism)
        
        # Build mechanism-cancer relationships
        cancer_type = study_info.get("cancer_type", "unknown")
        for mechanism in mechanisms:
            self.discovered_ontology["mechanism_cancer_pairs"][mechanism].add(cancer_type)
        
        # Update discovered entities
        self.discovered_ontology["foods"].update(foods)
        self.discovered_ontology["nutrients"].update(nutrients)
        self.discovered_ontology["mechanisms"].update(mechanisms)

    def mine_ontology_from_articles(self, cancer_type, max_articles=20):
        """Mine ontology relationships from research articles."""
        print(f"🔬 MINING ONTOLOGY FROM {cancer_type.upper()} RESEARCH")
        print("=" * 60)
        
        # Step 1: Get initial articles
        articles = self.search_cancer_articles(cancer_type, per_page=max_articles)
        
        if not articles:
            print("❌ No articles found")
            return None
        
        # Step 2: Extract entities from each article (title + abstract)
        print(f"\n📊 Extracting entities from {len(articles)} articles...")
        
        total_relationships = 0
        
        for i, article in enumerate(articles, 1):
            print(f"  Processing article {i}/{len(articles)}")
            
            # Get title and abstract
            title = article.get("display_name", "")
            abstract = self.reconstruct_abstract(article.get("abstract_inverted_index"))
            
            print(f"    Title: {title[:60]}...")
            if abstract:
                print(f"    Abstract length: {len(abstract)} characters")
                print(f"    Abstract preview: {abstract[:100]}...")
            else:
                print("    No abstract available")
            
            # Combine title and abstract for comprehensive analysis
            full_text = f"{title} {abstract}" if abstract else title
            
            # Extract entities and relationships
            entities, relationships = self.extract_entities_from_text(full_text)
            
            print(f"    Found: {len(entities['foods'])} foods, {len(entities['nutrients'])} nutrients, {len(entities['mechanisms'])} mechanisms")
            
            if relationships:
                relationship_count = sum(len(v) for v in relationships.values())
                total_relationships += relationship_count
                print(f"    Discovered {relationship_count} relationships")
            
            # Build study info with more details
            study_info = {
                "title": title,
                "abstract": abstract[:500] + "..." if abstract and len(abstract) > 500 else abstract,
                "year": article.get("publication_year", ""),
                "citations": article.get("cited_by_count", 0),
                "doi": article.get("doi", ""),
                "cancer_type": cancer_type,
                "entities_found": {
                    "foods": list(entities["foods"]),
                    "nutrients": list(entities["nutrients"]), 
                    "mechanisms": list(entities["mechanisms"])
                },
                "relationships_found": relationships if relationships else {}
            }
            
            # Build relationships from discovered entities
            self.build_relationships(entities, study_info)
            
            # Process discovered relationships
            if relationships:
                self.process_discovered_relationships(relationships, study_info)
            
            # Store evidence
            self.discovered_ontology["evidence_studies"].append(study_info)
        
        print(f"\n📈 MINING SUMMARY:")
        print(f"   Total articles processed: {len(articles)}")
        print(f"   Total relationships discovered: {total_relationships}")
        print(f"   Unique foods found: {len(self.discovered_ontology['foods'])}")
        print(f"   Unique nutrients found: {len(self.discovered_ontology['nutrients'])}")
        print(f"   Unique mechanisms found: {len(self.discovered_ontology['mechanisms'])}")
        
        return self.discovered_ontology

    def process_discovered_relationships(self, relationships, study_info):
        """Process relationships discovered from abstract analysis."""
        
        # Process food-nutrient relationships
        for food, nutrient, relation_type in relationships.get("food_nutrient", []):
            self.discovered_ontology["food_nutrient_pairs"][food].add(nutrient)
            # Also add individual entities
            self.discovered_ontology["foods"].add(food)
            self.discovered_ontology["nutrients"].add(nutrient)
        
        # Process nutrient-mechanism relationships  
        for nutrient, mechanism, relation_type in relationships.get("nutrient_mechanism", []):
            self.discovered_ontology["nutrient_mechanism_pairs"][nutrient].add(mechanism)
            self.discovered_ontology["nutrients"].add(nutrient)
            self.discovered_ontology["mechanisms"].add(mechanism)
        
        # Process food-mechanism relationships (direct)
        for food, mechanism, relation_type in relationships.get("food_mechanism", []):
            # Create indirect relationship through discovered nutrients
            self.discovered_ontology["mechanisms"].add(mechanism)
            self.discovered_ontology["foods"].add(food)

    def search_precise_articles(self, food, nutrient, mechanism, cancer_type):
        """Search for precise articles using discovered entities."""
        print(f"  🎯 Precise search: {cancer_type} + {food} + {nutrient} + {mechanism}")
        
        # Find cancer concept ID
        cancer_id, _ = self.find_concept_id(cancer_type)
        if not cancer_id:
            return []
        
        try:
            params = {
                "filter": f"concepts.id:{cancer_id}",
                "search": f"{food} {nutrient} {mechanism}",
                "per-page": 5,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=15)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            print(f"    ✅ Found {len(works)} precise articles")
            return works
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            return []

    def iterative_ontology_expansion(self, cancer_type, iterations=2):
        """Iteratively expand ontology using discovered entities."""
        print(f"🔄 ITERATIVE ONTOLOGY EXPANSION")
        print("=" * 50)
        
        # Initial mining
        self.mine_ontology_from_articles(cancer_type, max_articles=10)
        
        # Iterative expansion
        for iteration in range(iterations):
            print(f"\n🔄 ITERATION {iteration + 1}")
            print("-" * 30)
            
            # Get combinations of discovered entities
            combinations = []
            for food in list(self.discovered_ontology["foods"])[:5]:  # Top 5 foods
                for nutrient in self.discovered_ontology["food_nutrient_pairs"][food]:
                    for mechanism in self.discovered_ontology["nutrient_mechanism_pairs"][nutrient]:
                        combinations.append((food, nutrient, mechanism))
            
            print(f"Testing {len(combinations)} entity combinations...")
            
            # Search for precise articles using combinations
            new_studies = []
            for food, nutrient, mechanism in combinations[:10]:  # Limit to prevent API overload
                precise_articles = self.search_precise_articles(food, nutrient, mechanism, cancer_type)
                new_studies.extend(precise_articles)
                time.sleep(0.5)  # Rate limiting
            
            print(f"Found {len(new_studies)} new precise studies")
            
            # Mine entities from new studies
            for study in new_studies:
                title = study.get("display_name", "")
                abstract = self.reconstruct_abstract(study.get("abstract_inverted_index"))
                full_text = f"{title} {abstract}"
                
                entities = self.extract_entities_from_text(full_text)
                study_info = {
                    "title": title,
                    "year": study.get("publication_year", ""),
                    "citations": study.get("cited_by_count", 0),
                    "cancer_type": cancer_type,
                    "iteration": iteration + 1
                }
                
                self.build_relationships(entities, study_info)

    def generate_ontology_database(self):
        """Generate the final ontology database."""
        print(f"\n📋 GENERATING FINAL ONTOLOGY DATABASE")
        print("=" * 50)
        
        database = {
            "foods": {},
            "nutrients": {},
            "mechanisms": {},
            "cancer_processes": {},
            "summary": {}
        }
        
        # Build food-nutrient mappings
        for food in self.discovered_ontology["foods"]:
            nutrients = list(self.discovered_ontology["food_nutrient_pairs"][food])
            if nutrients:
                database["foods"][food] = nutrients
        
        # Build nutrient-mechanism mappings
        for nutrient in self.discovered_ontology["nutrients"]:
            mechanisms = list(self.discovered_ontology["nutrient_mechanism_pairs"][nutrient])
            if mechanisms:
                database["nutrients"][nutrient] = mechanisms
        
        # Build mechanism-cancer mappings
        for mechanism in self.discovered_ontology["mechanisms"]:
            cancers = list(self.discovered_ontology["mechanism_cancer_pairs"][mechanism])
            if cancers:
                database["mechanisms"][mechanism] = cancers
        
        # Summary statistics
        database["summary"] = {
            "total_foods": len(database["foods"]),
            "total_nutrients": len(database["nutrients"]),
            "total_mechanisms": len(database["mechanisms"]),
            "total_studies": len(self.discovered_ontology["evidence_studies"]),
            "food_nutrient_pairs": sum(len(nutrients) for nutrients in database["foods"].values()),
            "nutrient_mechanism_pairs": sum(len(mechanisms) for mechanisms in database["nutrients"].values())
        }
        
        return database

    def save_discovered_ontology(self, cancer_type, database):
        """Save the discovered ontology to files."""
        import os
        from datetime import datetime
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        cancer_safe = cancer_type.replace(" ", "_").lower()
        
        os.makedirs('outputs', exist_ok=True)
        
        # Save JSON database
        json_file = f"outputs/{cancer_safe}_discovered_ontology_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(database, f, indent=2, ensure_ascii=False)
        
        # Save human-readable summary
        summary_file = f"outputs/{cancer_safe}_ontology_summary_{timestamp}.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"DISCOVERED ONTOLOGY FOR {cancer_type.upper()}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            f.write("SUMMARY STATISTICS:\n")
            f.write("-" * 20 + "\n")
            for key, value in database["summary"].items():
                f.write(f"{key.replace('_', ' ').title()}: {value}\n")
            
            f.write(f"\nDISCOVERED FOODS:\n")
            f.write("-" * 20 + "\n")
            for food, nutrients in database["foods"].items():
                f.write(f"{food}: {', '.join(nutrients)}\n")
            
            f.write(f"\nDISCOVERED NUTRIENTS:\n")
            f.write("-" * 20 + "\n")
            for nutrient, mechanisms in database["nutrients"].items():
                f.write(f"{nutrient}: {', '.join(mechanisms)}\n")
        
        print(f"\n💾 SAVED DISCOVERED ONTOLOGY:")
        print(f"  📊 Database: {json_file}")
        print(f"  📋 Summary: {summary_file}")

def main():
    """Demonstrate the dynamic ontology builder."""
    print("DYNAMIC ONTOLOGY BUILDER FROM OPENALEX")
    print("Automatically discovers Food-Nutrient-Mechanism relationships")
    print("=" * 60)
    
    builder = DynamicOntologyBuilder()
    
    # Handle specific query: "Which foods support the immune system during cancer?"
    query = "Which foods support the immune system during cancer?"
    print(f"\n🔍 PROCESSING QUERY: {query}")
    print("=" * 60)
    
    # For immune system query, focus on cancer + immune system
    cancer_type = "cancer immune system"
    
    # Mine and expand ontology with focus on immune-supporting foods
    builder.iterative_ontology_expansion(cancer_type, iterations=1)
    
    # Generate final database
    database = builder.generate_ontology_database()
    
    # Save results
    builder.save_discovered_ontology(cancer_type, database)
    
    # Show results
    print(f"\n📈 DISCOVERY RESULTS:")
    print(f"  Foods discovered: {database['summary']['total_foods']}")
    print(f"  Nutrients discovered: {database['summary']['total_nutrients']}")
    print(f"  Mechanisms discovered: {database['summary']['total_mechanisms']}")
    print(f"  Studies analyzed: {database['summary']['total_studies']}")
    print(f"  Food-nutrient pairs: {database['summary']['food_nutrient_pairs']}")
    
    print(f"\n💡 NEXT STEPS:")
    print("1. Review discovered ontology in JSON file")
    print("2. Validate discovered relationships manually")
    print("3. Use discovered database for diet recommendations")
    print("4. Run for other cancer types to expand database")

if __name__ == "__main__":
    main()