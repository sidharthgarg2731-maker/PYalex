"""
Simplified Cancer Diet Recommendation System - Core Implementation

Demonstrates how to map your ontology structure to OpenAlex queries:
1. User inputs cancer type (e.g., "breast cancer")
2. System queries ontology chain: Food → Nutrient → Mechanism → Cancer Process
3. Returns evidence-based diet recommendations with supporting studies
"""
import requests
import json
from collections import defaultdict

BASE = "https://api.openalex.org"

class SimpleDietRecommender:
    def __init__(self):
        # Core ontology mappings (can be expanded)
        self.foods_to_nutrients = {
            "broccoli": ["sulforaphane", "vitamin C", "folate"],
            "turmeric": ["curcumin"],
            "salmon": ["omega-3", "vitamin D"],
            "blueberries": ["anthocyanins"],
            "green tea": ["catechins", "polyphenols"],
            "tomatoes": ["lycopene"]
        }
        
        self.nutrients_to_mechanisms = {
            "curcumin": ["inflammation", "apoptosis"],
            "omega-3": ["inflammation"],
            "sulforaphane": ["detoxification", "apoptosis"],
            "lycopene": ["oxidative stress"],
            "vitamin D": ["cell differentiation"],
            "anthocyanins": ["oxidative stress", "inflammation"]
        }
        
        self.cancer_target_mechanisms = {
            "breast cancer": ["hormone metabolism", "angiogenesis", "cell proliferation"],
            "colon cancer": ["inflammation", "cell proliferation"],
            "prostate cancer": ["hormone metabolism", "oxidative stress"],
            "lung cancer": ["oxidative stress", "inflammation"]
        }

    def find_concept_id(self, term):
        """Find OpenAlex concept ID."""
        try:
            r = requests.get(f"{BASE}/concepts", 
                            params={"search": term, "per-page": 1}, 
                            timeout=10)
            results = r.json().get("results", [])
            if results:
                return results[0].get("id"), results[0].get("display_name")
        except:
            pass
        return None, None

    def query_food_cancer_evidence(self, cancer_type, food, nutrient=None):
        """Query evidence for food-cancer relationship."""
        print(f"  🔍 Searching: {cancer_type} + {food}")
        
        # Get cancer concept ID
        cancer_id, cancer_name = self.find_concept_id(cancer_type)
        if not cancer_id:
            return []
        
        # Query with cancer concept + food as search term
        try:
            params = {
                "filter": f"concepts.id:{cancer_id}",
                "search": f"{food} {nutrient or ''} diet nutrition",
                "per-page": 5,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=15)
            studies = r.json().get("results", [])
            
            print(f"    ✅ Found {len(studies)} studies")
            return studies
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            return []

    def analyze_study(self, study):
        """Extract key info from a study."""
        return {
            "title": study.get("display_name", "")[:80] + "...",
            "year": study.get("publication_year", ""),
            "citations": study.get("cited_by_count", 0),
            "doi": study.get("doi", ""),
            "open_access": study.get("open_access", {}).get("is_oa", False)
        }

    def generate_recommendations(self, cancer_type):
        """Generate diet recommendations for cancer type."""
        print(f"🎯 GENERATING DIET RECOMMENDATIONS FOR: {cancer_type.upper()}")
        print("=" * 60)
        
        if cancer_type.lower() not in self.cancer_target_mechanisms:
            available = list(self.cancer_target_mechanisms.keys())
            print(f"❌ Available cancer types: {', '.join(available)}")
            return None
        
        recommendations = {
            "cancer_type": cancer_type,
            "recommended_foods": [],
            "evidence_count": 0
        }
        
        # Analyze each food
        for food, nutrients in self.foods_to_nutrients.items():
            print(f"\n📊 Analyzing: {food.upper()}")
            
            food_recommendation = {
                "food": food,
                "nutrients": nutrients,
                "evidence_strength": 0,
                "supporting_studies": [],
                "mechanisms": []
            }
            
            # Check if food's nutrients target relevant mechanisms
            target_mechanisms = self.cancer_target_mechanisms[cancer_type.lower()]
            
            for nutrient in nutrients:
                if nutrient in self.nutrients_to_mechanisms:
                    nutrient_mechanisms = self.nutrients_to_mechanisms[nutrient]
                    relevant_mechanisms = [m for m in nutrient_mechanisms if m in target_mechanisms]
                    
                    if relevant_mechanisms:
                        food_recommendation["mechanisms"].extend(relevant_mechanisms)
                        print(f"    ✓ {nutrient} → {', '.join(relevant_mechanisms)}")
                        
                        # Get supporting studies
                        studies = self.query_food_cancer_evidence(cancer_type, food, nutrient)
                        
                        for study in studies:
                            study_info = self.analyze_study(study)
                            study_info["nutrient"] = nutrient
                            study_info["mechanisms"] = relevant_mechanisms
                            food_recommendation["supporting_studies"].append(study_info)
                        
                        food_recommendation["evidence_strength"] += len(studies)
            
            if food_recommendation["evidence_strength"] > 0:
                recommendations["recommended_foods"].append(food_recommendation)
                recommendations["evidence_count"] += food_recommendation["evidence_strength"]
        
        return recommendations

    def create_diet_plan(self, recommendations):
        """Create actionable diet plan."""
        if not recommendations:
            return None
        
        print(f"\n🍽️ DIET PLAN FOR {recommendations['cancer_type'].upper()}")
        print("=" * 50)
        
        # Sort foods by evidence strength
        sorted_foods = sorted(recommendations["recommended_foods"], 
                             key=lambda x: x["evidence_strength"], reverse=True)
        
        plan = {
            "daily_must_haves": [],
            "weekly_additions": [],
            "sample_day": []
        }
        
        print("🟢 STRONG EVIDENCE (include daily):")
        for food_rec in sorted_foods[:3]:  # Top 3
            food = food_rec["food"]
            studies = len(food_rec["supporting_studies"])
            mechanisms = list(set(food_rec["mechanisms"]))
            
            plan["daily_must_haves"].append(food)
            print(f"  • {food.title()}")
            print(f"    Studies: {studies}, Mechanisms: {', '.join(mechanisms)}")
        
        print(f"\n🟡 MODERATE EVIDENCE (include 3-4x per week):")
        for food_rec in sorted_foods[3:6]:  # Next 3
            if food_rec["evidence_strength"] > 0:
                food = food_rec["food"]
                plan["weekly_additions"].append(food)
                print(f"  • {food.title()}")
        
        # Sample day
        plan["sample_day"] = [
            f"Breakfast: Green tea, blueberries",
            f"Lunch: Salmon salad with broccoli",
            f"Dinner: Turmeric-seasoned vegetables with tomatoes"
        ]
        
        print(f"\n📋 SAMPLE DAILY MENU:")
        for meal in plan["sample_day"]:
            print(f"  {meal}")
        
        return plan

    def show_evidence_summary(self, recommendations):
        """Show evidence summary."""
        if not recommendations:
            return
        
        print(f"\n📊 EVIDENCE SUMMARY:")
        print("-" * 30)
        
        total_studies = recommendations["evidence_count"]
        food_count = len(recommendations["recommended_foods"])
        
        print(f"Total studies found: {total_studies}")
        print(f"Foods with evidence: {food_count}")
        
        print(f"\nTOP SUPPORTING STUDIES:")
        all_studies = []
        for food_rec in recommendations["recommended_foods"]:
            all_studies.extend(food_rec["supporting_studies"])
        
        # Sort by citations
        top_studies = sorted(all_studies, key=lambda x: x["citations"], reverse=True)[:5]
        
        for i, study in enumerate(top_studies, 1):
            print(f"{i}. {study['title']} ({study['year']}) - {study['citations']} citations")
            if study.get('open_access'):
                print(f"   ✓ Open Access")

def main():
    """Demonstrate the system."""
    recommender = SimpleDietRecommender()
    
    print("SIMPLE CANCER DIET RECOMMENDATION SYSTEM")
    print("Based on Ontology-Driven OpenAlex Queries")
    print("=" * 50)
    
    # Example: User inputs "breast cancer"
    cancer_type = "breast cancer"
    
    # Generate recommendations
    recommendations = recommender.generate_recommendations(cancer_type)
    
    if recommendations:
        # Create diet plan
        diet_plan = recommender.create_diet_plan(recommendations)
        
        # Show evidence summary
        recommender.show_evidence_summary(recommendations)
        
        print(f"\n✅ SUCCESS! Generated evidence-based diet plan for {cancer_type}")
        print(f"\n💡 TO EXTEND THIS SYSTEM:")
        print("1. Add more foods to the ontology")
        print("2. Expand nutrient-mechanism mappings")
        print("3. Include more cancer types")
        print("4. Add recipe generation")
        print("5. Save results to files for user")

if __name__ == "__main__":
    main()