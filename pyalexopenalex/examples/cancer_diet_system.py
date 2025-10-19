"""
Cancer Diet Recommendation System using OpenAlex and Ontology Structure

Maps the user's ontology to OpenAlex queries:
(Food) —contains→ (Nutrient) —affects→ (Biological Mechanism) —regulates→ (Cancer Process) 
—influences→ (Outcome) —supported_by→ (Study) —authored_by→ (Author)
(Recipe) —includes→ (Food)

Generates evidence-based diet plans for specific cancer types.
"""
import requests
import json
import csv
import os
from datetime import datetime
from collections import defaultdict, Counter

BASE = "https://api.openalex.org"

class CancerDietRecommendationSystem:
    def __init__(self):
        # Define the ontology mappings
        self.food_nutrients = {
            # Foods and their key nutrients
            "broccoli": ["sulforaphane", "vitamin C", "folate", "fiber"],
            "blueberries": ["anthocyanins", "vitamin C", "antioxidants"],
            "turmeric": ["curcumin", "anti-inflammatory compounds"],
            "salmon": ["omega-3", "protein", "vitamin D"],
            "spinach": ["folate", "iron", "vitamin K", "lutein"],
            "tomatoes": ["lycopene", "vitamin C", "potassium"],
            "green tea": ["epigallocatechin gallate", "catechins", "polyphenols"],
            "garlic": ["allicin", "sulfur compounds", "selenium"],
            "walnuts": ["omega-3", "ellagic acid", "protein"],
            "sweet potato": ["beta-carotene", "fiber", "vitamin A"],
            "olive oil": ["oleic acid", "vitamin E", "polyphenols"],
            "pomegranate": ["ellagic acid", "anthocyanins", "vitamin C"]
        }
        
        self.nutrient_mechanisms = {
            # Nutrients and biological mechanisms they affect
            "curcumin": ["inflammation", "apoptosis", "angiogenesis", "oxidative stress"],
            "omega-3": ["inflammation", "immune function", "cell membrane"],
            "sulforaphane": ["detoxification", "apoptosis", "oxidative stress"],
            "lycopene": ["oxidative stress", "cell proliferation", "angiogenesis"],
            "vitamin D": ["cell differentiation", "apoptosis", "immune function"],
            "folate": ["DNA synthesis", "methylation", "cell division"],
            "anthocyanins": ["oxidative stress", "inflammation", "angiogenesis"],
            "fiber": ["gut microbiome", "inflammation", "hormone metabolism"]
        }
        
        self.cancer_processes = {
            # Cancer-specific processes to target
            "breast cancer": ["hormone metabolism", "angiogenesis", "metastasis", "cell proliferation"],
            "colon cancer": ["gut microbiome", "inflammation", "cell proliferation", "DNA damage"],
            "prostate cancer": ["hormone metabolism", "oxidative stress", "inflammation", "angiogenesis"],
            "lung cancer": ["oxidative stress", "DNA damage", "inflammation", "angiogenesis"],
            "pancreatic cancer": ["inflammation", "oxidative stress", "angiogenesis", "metabolism"]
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
                concept = results[0]
                return concept.get("id"), concept.get("display_name")
            return None, None
        except Exception as e:
            print(f"Warning: Could not find concept for '{term}': {e}")
            return None, None

    def query_evidence_chain(self, cancer_type, food, nutrient, mechanism):
        """Query OpenAlex for evidence supporting: cancer_type + food/nutrient + mechanism."""
        print(f"  🔍 Querying: {cancer_type} + {food}/{nutrient} + {mechanism}")
        
        # Find concept IDs
        concepts = {}
        for term in [cancer_type, nutrient, mechanism]:
            concept_id, concept_name = self.find_concept_id(term)
            if concept_id:
                concepts[term] = {"id": concept_id, "name": concept_name}
        
        if len(concepts) < 2:
            print(f"    ❌ Insufficient concepts found")
            return []
        
        # Query with available concepts + food as search term
        concept_ids = [c["id"] for c in concepts.values()]
        concept_filter = ",".join([f"concepts.id:{cid}" for cid in concept_ids])
        
        try:
            params = {
                "filter": concept_filter,
                "search": food,  # Use food as search term
                "per-page": 10,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=15)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            print(f"    ✅ Found {len(works)} studies")
            return works
            
        except Exception as e:
            print(f"    ❌ Query error: {e}")
            return []

    def extract_study_evidence(self, work):
        """Extract key evidence from a study."""
        return {
            "title": work.get("display_name", ""),
            "year": work.get("publication_year", ""),
            "citations": work.get("cited_by_count", 0),
            "doi": work.get("doi", ""),
            "journal": work.get("primary_location", {}).get("source", {}).get("display_name", ""),
            "abstract": self.reconstruct_abstract(work.get("abstract_inverted_index")),
            "concepts": [c.get("display_name", "") for c in work.get("concepts", [])[:5]],
            "open_access": work.get("open_access", {}).get("is_oa", False)
        }

    def reconstruct_abstract(self, inverted_index):
        """Reconstruct abstract from OpenAlex format."""
        if not inverted_index:
            return ""
        
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        
        word_positions.sort(key=lambda x: x[0])
        return " ".join([word for pos, word in word_positions])

    def generate_diet_recommendations(self, cancer_type):
        """Generate evidence-based diet recommendations for a cancer type."""
        print(f"🎯 Generating diet recommendations for: {cancer_type}")
        print("=" * 60)
        
        if cancer_type.lower() not in self.cancer_processes:
            print(f"❌ Cancer type '{cancer_type}' not in knowledge base")
            return None
        
        recommendations = {
            "cancer_type": cancer_type,
            "recommended_foods": [],
            "evidence_summary": {},
            "study_count": 0,
            "strong_evidence_foods": [],
            "moderate_evidence_foods": []
        }
        
        # Get target mechanisms for this cancer
        target_mechanisms = self.cancer_processes[cancer_type.lower()]
        print(f"🎯 Target mechanisms: {', '.join(target_mechanisms)}")
        
        # Analyze each food-nutrient-mechanism chain
        for food, nutrients in self.food_nutrients.items():
            print(f"\n📊 Analyzing: {food}")
            
            food_evidence = {
                "food": food,
                "nutrients": nutrients,
                "mechanisms_targeted": [],
                "studies": [],
                "evidence_strength": 0
            }
            
            for nutrient in nutrients:
                if nutrient in self.nutrient_mechanisms:
                    nutrient_mechanisms = self.nutrient_mechanisms[nutrient]
                    
                    # Find mechanisms relevant to this cancer
                    relevant_mechanisms = [m for m in nutrient_mechanisms if m in target_mechanisms]
                    
                    for mechanism in relevant_mechanisms:
                        # Query for evidence
                        studies = self.query_evidence_chain(cancer_type, food, nutrient, mechanism)
                        
                        if studies:
                            food_evidence["mechanisms_targeted"].append(mechanism)
                            
                            # Extract evidence from top studies
                            for study in studies[:3]:  # Top 3 studies
                                evidence = self.extract_study_evidence(study)
                                evidence["nutrient"] = nutrient
                                evidence["mechanism"] = mechanism
                                food_evidence["studies"].append(evidence)
                            
                            # Calculate evidence strength
                            food_evidence["evidence_strength"] += len(studies)
            
            # Categorize evidence strength
            if food_evidence["evidence_strength"] >= 10:
                recommendations["strong_evidence_foods"].append(food_evidence)
            elif food_evidence["evidence_strength"] >= 3:
                recommendations["moderate_evidence_foods"].append(food_evidence)
            
            if food_evidence["studies"]:
                recommendations["recommended_foods"].append(food_evidence)
                recommendations["study_count"] += len(food_evidence["studies"])
        
        return recommendations

    def create_diet_plan(self, recommendations):
        """Create a structured diet plan from recommendations."""
        if not recommendations:
            return None
        
        print(f"\n🍽️ CREATING DIET PLAN FOR {recommendations['cancer_type'].upper()}")
        print("=" * 60)
        
        diet_plan = {
            "cancer_type": recommendations["cancer_type"],
            "daily_foods": {},
            "weekly_plan": {},
            "recipes": [],
            "evidence_summary": {}
        }
        
        # Categorize foods by strength
        strong_foods = [f["food"] for f in recommendations["strong_evidence_foods"]]
        moderate_foods = [f["food"] for f in recommendations["moderate_evidence_foods"]]
        
        print(f"🟢 STRONG EVIDENCE FOODS ({len(strong_foods)}):")
        for food in strong_foods:
            print(f"  • {food.title()}")
        
        print(f"\n🟡 MODERATE EVIDENCE FOODS ({len(moderate_foods)}):")
        for food in moderate_foods:
            print(f"  • {food.title()}")
        
        # Create daily recommendations
        diet_plan["daily_foods"] = {
            "must_include_daily": strong_foods[:3],  # Top 3 strong evidence
            "include_regularly": moderate_foods[:5],  # Top 5 moderate evidence
            "beneficial_additions": strong_foods[3:] + moderate_foods[5:]
        }
        
        # Create sample recipes
        diet_plan["recipes"] = self.generate_sample_recipes(strong_foods + moderate_foods)
        
        return diet_plan

    def generate_sample_recipes(self, recommended_foods):
        """Generate sample recipes using recommended foods."""
        recipes = []
        
        if "broccoli" in recommended_foods and "garlic" in recommended_foods:
            recipes.append({
                "name": "Anti-Cancer Broccoli Garlic Stir-Fry",
                "ingredients": ["broccoli", "garlic", "olive oil", "ginger"],
                "mechanism": "Combines sulforaphane and allicin for enhanced detoxification"
            })
        
        if "turmeric" in recommended_foods and "salmon" in recommended_foods:
            recipes.append({
                "name": "Turmeric-Crusted Salmon",
                "ingredients": ["salmon", "turmeric", "olive oil", "lemon"],
                "mechanism": "Omega-3 + curcumin for anti-inflammatory effects"
            })
        
        if "blueberries" in recommended_foods and "spinach" in recommended_foods:
            recipes.append({
                "name": "Antioxidant Power Smoothie",
                "ingredients": ["blueberries", "spinach", "walnuts", "green tea"],
                "mechanism": "High antioxidant combination for oxidative stress reduction"
            })
        
        return recipes

    def save_recommendations(self, recommendations, diet_plan):
        """Save recommendations and diet plan to files."""
        if not recommendations:
            return
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        cancer_safe = recommendations["cancer_type"].replace(" ", "_").lower()
        
        # Save detailed evidence
        os.makedirs('outputs', exist_ok=True)
        
        # CSV with all evidence
        csv_file = f"outputs/{cancer_safe}_diet_evidence_{timestamp}.csv"
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "food", "nutrient", "mechanism", "study_title", "year", "citations", 
                "journal", "doi", "abstract_preview", "open_access"
            ])
            
            for food_rec in recommendations["recommended_foods"]:
                for study in food_rec["studies"]:
                    writer.writerow([
                        food_rec["food"], study["nutrient"], study["mechanism"],
                        study["title"], study["year"], study["citations"],
                        study["journal"], study["doi"], 
                        study["abstract"][:200] + "..." if study["abstract"] else "",
                        study["open_access"]
                    ])
        
        # Human-readable diet plan
        plan_file = f"outputs/{cancer_safe}_diet_plan_{timestamp}.txt"
        with open(plan_file, 'w', encoding='utf-8') as f:
            f.write(f"EVIDENCE-BASED DIET PLAN FOR {recommendations['cancer_type'].upper()}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Based on {recommendations['study_count']} scientific studies\n")
            f.write("=" * 60 + "\n\n")
            
            if diet_plan:
                f.write("DAILY FOOD RECOMMENDATIONS:\n")
                f.write("-" * 30 + "\n")
                f.write("Must include daily:\n")
                for food in diet_plan["daily_foods"]["must_include_daily"]:
                    f.write(f"  • {food.title()}\n")
                
                f.write("\nInclude regularly (3-4x/week):\n")
                for food in diet_plan["daily_foods"]["include_regularly"]:
                    f.write(f"  • {food.title()}\n")
                
                f.write(f"\nSAMPLE RECIPES:\n")
                f.write("-" * 30 + "\n")
                for recipe in diet_plan["recipes"]:
                    f.write(f"\n{recipe['name']}:\n")
                    f.write(f"  Ingredients: {', '.join(recipe['ingredients'])}\n")
                    f.write(f"  Mechanism: {recipe['mechanism']}\n")
        
        print(f"\n💾 SAVED RESULTS:")
        print(f"  📊 Evidence data: {csv_file}")
        print(f"  📋 Diet plan: {plan_file}")

def main():
    """Main function to demonstrate the system."""
    system = CancerDietRecommendationSystem()
    
    # Test with breast cancer
    cancer_type = "breast cancer"
    
    print("CANCER DIET RECOMMENDATION SYSTEM")
    print("Using Ontology-Based OpenAlex Queries")
    print("=" * 50)
    
    # Generate recommendations
    recommendations = system.generate_diet_recommendations(cancer_type)
    
    if recommendations:
        # Create diet plan
        diet_plan = system.create_diet_plan(recommendations)
        
        # Save results
        system.save_recommendations(recommendations, diet_plan)
        
        print(f"\n📈 SUMMARY:")
        print(f"  Cancer type: {recommendations['cancer_type']}")
        print(f"  Foods analyzed: {len(system.food_nutrients)}")
        print(f"  Strong evidence foods: {len(recommendations['strong_evidence_foods'])}")
        print(f"  Moderate evidence foods: {len(recommendations['moderate_evidence_foods'])}")
        print(f"  Total studies found: {recommendations['study_count']}")
        
        print(f"\n💡 NEXT STEPS:")
        print("  1. Review the generated diet plan")
        print("  2. Check the evidence CSV for study details")
        print("  3. Modify cancer type to test other cancers")
        print("  4. Add more foods to the ontology as needed")

if __name__ == "__main__":
    main()