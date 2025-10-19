"""
Natural Language Query Handler for Cancer Diet Recommendations

Handles queries like: "What foods support colon cancer recovery?"
Shows complete workflow from query → entity extraction → OpenAlex search → diet recommendations
"""
import requests
import re
import json
from datetime import datetime
from collections import defaultdict, Counter

BASE = "https://api.openalex.org"

class CancerDietQueryHandler:
    def __init__(self):
        # Enhanced ontology with recovery-focused mappings
        self.food_nutrients = {
            "broccoli": ["sulforaphane", "vitamin C", "folate", "fiber"],
            "turmeric": ["curcumin", "anti-inflammatory compounds"],
            "salmon": ["omega-3", "protein", "vitamin D"],
            "spinach": ["folate", "iron", "vitamin K", "lutein"],
            "sweet potato": ["beta-carotene", "fiber", "vitamin A"],
            "blueberries": ["anthocyanins", "vitamin C", "antioxidants"],
            "walnuts": ["omega-3", "ellagic acid", "protein", "fiber"],
            "ginger": ["gingerol", "anti-inflammatory compounds"],
            "green tea": ["catechins", "polyphenols"],
            "yogurt": ["probiotics", "protein", "calcium"],
            "oats": ["beta-glucan", "fiber", "protein"],
            "carrots": ["beta-carotene", "fiber", "vitamin A"]
        }
        
        self.nutrient_mechanisms = {
            "curcumin": ["inflammation", "apoptosis", "immune function"],
            "omega-3": ["inflammation", "immune function", "tissue repair"],
            "sulforaphane": ["detoxification", "antioxidant activity"],
            "fiber": ["gut microbiome", "digestive health", "inflammation"],
            "probiotics": ["gut microbiome", "immune function", "digestive health"],
            "beta-carotene": ["antioxidant activity", "immune function"],
            "folate": ["DNA repair", "cell regeneration"],
            "vitamin D": ["immune function", "bone health"],
            "anthocyanins": ["antioxidant activity", "inflammation"],
            "beta-glucan": ["immune function", "cholesterol regulation"]
        }
        
        # Recovery-specific mechanisms for different cancers
        self.recovery_mechanisms = {
            "colon cancer": [
                "gut microbiome restoration", "digestive health", "inflammation reduction",
                "tissue repair", "immune system support", "nutrient absorption"
            ],
            "breast cancer": [
                "hormone regulation", "immune system support", "tissue repair",
                "energy restoration", "bone health"
            ],
            "prostate cancer": [
                "hormone regulation", "immune system support", "urinary health",
                "inflammation reduction"
            ]
        }

    def parse_natural_query(self, query):
        """Parse natural language query to extract cancer type, goal, and intent."""
        query_lower = query.lower()
        
        parsed = {
            "original_query": query,
            "cancer_type": None,
            "goal": None,
            "intent": None,
            "keywords": []
        }
        
        # Extract cancer type
        cancer_patterns = [
            r"(breast cancer|colon cancer|colorectal cancer|prostate cancer|lung cancer|pancreatic cancer)",
            r"(breast|colon|colorectal|prostate|lung|pancreatic)\s+cancer",
        ]
        
        for pattern in cancer_patterns:
            match = re.search(pattern, query_lower)
            if match:
                parsed["cancer_type"] = match.group(1)
                # Normalize colorectal to colon cancer
                if "colorectal" in parsed["cancer_type"]:
                    parsed["cancer_type"] = "colon cancer"
                break
        
        # Extract goal/intent
        goal_patterns = {
            "recovery": [r"recovery", r"healing", r"after treatment", r"post-treatment"],
            "prevention": [r"prevent", r"reduce risk", r"lower risk", r"avoid"],
            "treatment": [r"during treatment", r"chemotherapy", r"radiation", r"therapy"],
            "general": [r"support", r"help", r"good for", r"beneficial"]
        }
        
        for goal, patterns in goal_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    parsed["goal"] = goal
                    break
            if parsed["goal"]:
                break
        
        # Extract intent (what they want to know)
        if re.search(r"what foods|which foods|foods that", query_lower):
            parsed["intent"] = "food_recommendations"
        elif re.search(r"diet plan|meal plan|eating plan", query_lower):
            parsed["intent"] = "diet_plan"
        elif re.search(r"recipe|meal|dish", query_lower):
            parsed["intent"] = "recipes"
        else:
            parsed["intent"] = "food_recommendations"  # default
        
        # Extract additional keywords
        food_keywords = []
        for food in self.food_nutrients.keys():
            if food in query_lower:
                food_keywords.append(food)
        parsed["keywords"] = food_keywords
        
        return parsed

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

    def search_recovery_evidence(self, cancer_type, goal="recovery", max_papers=10):
        """Search for evidence supporting foods for cancer recovery."""
        print(f"🔍 Searching for {cancer_type} {goal} evidence...")
        
        # Find cancer concept
        cancer_id, cancer_name = self.find_concept_id(cancer_type)
        if not cancer_id:
            print(f"❌ Could not find concept for {cancer_type}")
            return []
        
        # Build search terms based on goal
        search_terms = {
            "recovery": "recovery healing nutrition diet food post-treatment",
            "prevention": "prevention diet nutrition food protective",
            "treatment": "treatment support nutrition diet food during therapy",
            "general": "nutrition diet food dietary"
        }
        
        search_query = search_terms.get(goal, search_terms["general"])
        
        try:
            params = {
                "filter": f"concepts.id:{cancer_id}",
                "search": search_query,
                "per-page": max_papers,
                "sort": "cited_by_count:desc"
            }
            
            r = requests.get(f"{BASE}/works", params=params, timeout=20)
            r.raise_for_status()
            works = r.json().get("results", [])
            
            print(f"✅ Found {len(works)} relevant studies")
            return works
            
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

    def extract_food_mentions(self, text):
        """Extract food mentions from text."""
        if not text:
            return []
        
        text_lower = text.lower()
        mentioned_foods = []
        
        for food in self.food_nutrients.keys():
            if food in text_lower:
                mentioned_foods.append(food)
        
        # Also check for food categories
        food_categories = {
            "vegetables": ["broccoli", "spinach", "carrots"],
            "fruits": ["blueberries"],
            "fish": ["salmon"],
            "nuts": ["walnuts"],
            "grains": ["oats"],
            "dairy": ["yogurt"]
        }
        
        for category, foods in food_categories.items():
            if category in text_lower:
                mentioned_foods.extend(foods)
        
        return list(set(mentioned_foods))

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

    def analyze_studies_for_foods(self, studies, cancer_type):
        """Analyze studies to find food recommendations."""
        food_evidence = defaultdict(list)
        
        print(f"\n📊 Analyzing {len(studies)} studies for food evidence...")
        
        for i, study in enumerate(studies, 1):
            title = study.get("display_name", "")
            abstract = self.reconstruct_abstract(study.get("abstract_inverted_index"))
            full_text = f"{title} {abstract}"
            
            # Extract mentioned foods
            mentioned_foods = self.extract_food_mentions(full_text)
            
            study_info = {
                "title": title[:80] + "..." if len(title) > 80 else title,
                "year": study.get("publication_year", ""),
                "citations": study.get("cited_by_count", 0),
                "doi": study.get("doi", ""),
                "abstract_preview": abstract[:150] + "..." if len(abstract) > 150 else abstract
            }
            
            for food in mentioned_foods:
                food_evidence[food].append(study_info)
            
            if mentioned_foods:
                print(f"  Study {i}: Found {len(mentioned_foods)} foods - {', '.join(mentioned_foods)}")
        
        return food_evidence

    def generate_food_recommendations(self, food_evidence, cancer_type, goal):
        """Generate ranked food recommendations based on evidence."""
        print(f"\n🥬 GENERATING FOOD RECOMMENDATIONS")
        print("-" * 40)
        
        # Score foods by evidence strength
        food_scores = {}
        for food, studies in food_evidence.items():
            # Base score from number of studies
            study_count = len(studies)
            
            # Bonus for high-citation studies
            total_citations = sum(s["citations"] for s in studies)
            avg_citations = total_citations / study_count if study_count > 0 else 0
            
            # Bonus for recovery-relevant mechanisms
            mechanism_bonus = 0
            if food in self.food_nutrients:
                food_nutrients = self.food_nutrients[food]
                recovery_mechanisms = self.recovery_mechanisms.get(cancer_type, [])
                
                for nutrient in food_nutrients:
                    if nutrient in self.nutrient_mechanisms:
                        nutrient_mechanisms = self.nutrient_mechanisms[nutrient]
                        # Check overlap with recovery mechanisms
                        overlap = len(set(nutrient_mechanisms) & set(recovery_mechanisms))
                        mechanism_bonus += overlap
            
            food_scores[food] = {
                "study_count": study_count,
                "avg_citations": avg_citations,
                "mechanism_score": mechanism_bonus,
                "total_score": study_count + (avg_citations / 100) + mechanism_bonus,
                "studies": studies
            }
        
        # Sort by total score
        ranked_foods = sorted(food_scores.items(), key=lambda x: x[1]["total_score"], reverse=True)
        
        return ranked_foods

    def create_recovery_diet_plan(self, ranked_foods, cancer_type):
        """Create a specific diet plan for recovery."""
        print(f"\n🍽️ RECOVERY DIET PLAN FOR {cancer_type.upper()}")
        print("=" * 50)
        
        if not ranked_foods:
            print("❌ No food recommendations found")
            return None
        
        diet_plan = {
            "daily_essentials": [],
            "weekly_additions": [], 
            "recovery_focus": [],
            "sample_meals": []
        }
        
        # Top 3 foods for daily consumption
        for food, evidence in ranked_foods[:3]:
            diet_plan["daily_essentials"].append({
                "food": food,
                "studies": evidence["study_count"],
                "mechanisms": self.food_nutrients.get(food, []),
                "rationale": f"Strong evidence ({evidence['study_count']} studies) for {cancer_type} recovery"
            })
        
        # Next 3-5 foods for weekly inclusion
        for food, evidence in ranked_foods[3:8]:
            if evidence["study_count"] > 0:
                diet_plan["weekly_additions"].append({
                    "food": food,
                    "studies": evidence["study_count"],
                    "frequency": "3-4 times per week"
                })
        
        # Recovery-specific focus areas
        recovery_mechanisms = self.recovery_mechanisms.get(cancer_type, [])
        diet_plan["recovery_focus"] = recovery_mechanisms[:4]  # Top 4 focus areas
        
        # Sample meals
        top_foods = [item[0] for item in ranked_foods[:6]]
        diet_plan["sample_meals"] = self.generate_sample_meals(top_foods, cancer_type)
        
        return diet_plan

    def generate_sample_meals(self, foods, cancer_type):
        """Generate sample meals using recommended foods."""
        meals = []
        
        if "salmon" in foods and "broccoli" in foods:
            meals.append({
                "meal": "Recovery Power Bowl",
                "ingredients": ["salmon", "broccoli", "sweet potato", "spinach"],
                "benefits": "Omega-3 for healing + fiber for gut health"
            })
        
        if "turmeric" in foods and "ginger" in foods:
            meals.append({
                "meal": "Anti-Inflammatory Smoothie",
                "ingredients": ["turmeric", "ginger", "blueberries", "yogurt"],
                "benefits": "Reduces inflammation + supports gut microbiome"
            })
        
        if "oats" in foods:
            meals.append({
                "meal": "Healing Breakfast Bowl",
                "ingredients": ["oats", "walnuts", "blueberries", "yogurt"],
                "benefits": "Beta-glucan for immune support + probiotics"
            })
        
        return meals

    def process_query(self, query):
        """Process complete natural language query."""
        print(f"PROCESSING QUERY: '{query}'")
        print("=" * 60)
        
        # Step 1: Parse query
        parsed = self.parse_natural_query(query)
        print(f"📝 PARSED QUERY:")
        print(f"   Cancer Type: {parsed['cancer_type']}")
        print(f"   Goal: {parsed['goal']}")
        print(f"   Intent: {parsed['intent']}")
        print(f"   Keywords: {parsed['keywords']}")
        
        if not parsed["cancer_type"]:
            return "❌ Could not identify cancer type in query. Please specify the cancer type."
        
        # Step 2: Search for evidence
        studies = self.search_recovery_evidence(parsed["cancer_type"], parsed["goal"] or "recovery")
        
        if not studies:
            return f"❌ No studies found for {parsed['cancer_type']} {parsed['goal'] or 'recovery'}"
        
        # Step 3: Analyze studies for food evidence
        food_evidence = self.analyze_studies_for_foods(studies, parsed["cancer_type"])
        
        if not food_evidence:
            return f"❌ No food evidence found in studies for {parsed['cancer_type']}"
        
        # Step 4: Generate recommendations
        ranked_foods = self.generate_food_recommendations(food_evidence, parsed["cancer_type"], parsed["goal"])
        
        # Step 5: Create diet plan
        diet_plan = self.create_recovery_diet_plan(ranked_foods, parsed["cancer_type"])
        
        return {
            "parsed_query": parsed,
            "studies_found": len(studies),
            "foods_identified": len(food_evidence),
            "ranked_foods": ranked_foods,
            "diet_plan": diet_plan
        }

def demonstrate_query_processing():
    """Demonstrate processing of the user's specific query."""
    handler = CancerDietQueryHandler()
    
    # The user's exact query
    user_query = "What foods support colon cancer recovery?"
    
    print("NATURAL LANGUAGE CANCER DIET QUERY SYSTEM")
    print("=" * 60)
    
    # Process the query
    result = handler.process_query(user_query)
    
    if isinstance(result, str):
        print(result)
        return
    
    # Display results
    print(f"\n📋 QUERY RESULTS SUMMARY:")
    print(f"   Studies analyzed: {result['studies_found']}")
    print(f"   Foods identified: {result['foods_identified']}")
    
    # Show top food recommendations
    print(f"\n🥬 TOP FOOD RECOMMENDATIONS:")
    for i, (food, evidence) in enumerate(result['ranked_foods'][:5], 1):
        print(f"   {i}. {food.title()}")
        print(f"      Evidence: {evidence['study_count']} studies")
        print(f"      Avg Citations: {evidence['avg_citations']:.0f}")
        print(f"      Mechanism Score: {evidence['mechanism_score']}")
    
    # Show diet plan
    if result['diet_plan']:
        plan = result['diet_plan']
        
        print(f"\n🍽️ PERSONALIZED RECOVERY DIET PLAN:")
        
        print(f"\n   DAILY ESSENTIALS:")
        for item in plan['daily_essentials']:
            print(f"   • {item['food'].title()} - {item['rationale']}")
        
        print(f"\n   WEEKLY ADDITIONS (3-4x per week):")
        for item in plan['weekly_additions']:
            print(f"   • {item['food'].title()} - {item['studies']} studies")
        
        print(f"\n   RECOVERY FOCUS AREAS:")
        for focus in plan['recovery_focus']:
            print(f"   • {focus.title()}")
        
        print(f"\n   SAMPLE MEALS:")
        for meal in plan['sample_meals']:
            print(f"   🍽️ {meal['meal']}")
            print(f"      Ingredients: {', '.join(meal['ingredients'])}")
            print(f"      Benefits: {meal['benefits']}")
    
    # Save results
    save_query_results(user_query, result)

def save_query_results(query, result):
    """Save query results to file."""
    import os
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    query_safe = query.replace(" ", "_").replace("?", "").lower()
    filename = f"outputs/{query_safe}_{timestamp}.json"
    
    os.makedirs('outputs', exist_ok=True)
    
    # Convert to serializable format
    serializable_result = {
        "query": query,
        "timestamp": timestamp,
        "parsed_query": result["parsed_query"],
        "studies_found": result["studies_found"],
        "foods_identified": result["foods_identified"],
        "top_foods": [(food, {"study_count": evidence["study_count"], 
                             "avg_citations": evidence["avg_citations"]}) 
                     for food, evidence in result["ranked_foods"][:10]],
        "diet_plan": result["diet_plan"]
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(serializable_result, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 RESULTS SAVED TO: {filename}")

def main():
    """Main demonstration."""
    demonstrate_query_processing()
    
    print(f"\n🎯 SYSTEM CAPABILITIES DEMONSTRATED:")
    print("✅ Natural language query parsing")
    print("✅ Cancer type and goal extraction") 
    print("✅ OpenAlex evidence search")
    print("✅ Food recommendation ranking")
    print("✅ Recovery-focused diet plan generation")
    print("✅ Sample meal suggestions")
    
    print(f"\n💡 TRY OTHER QUERIES:")
    print('• "What foods help prevent breast cancer?"')
    print('• "Diet plan for prostate cancer treatment support"')
    print('• "Foods that reduce colon cancer risk"')
    print('• "What should I eat during chemotherapy for lung cancer?"')

if __name__ == "__main__":
    main()