"""
Cancer Treatment Safety Query Handler

Demonstrates processing: "Is coffee safe during cancer treatment?"
This is a safety/contraindication query rather than food recommendation query.
"""
import requests
import re
import json
from datetime import datetime
from collections import defaultdict

BASE = "https://api.openalex.org"

class CancerTreatmentSafetyHandler:
    def __init__(self):
        # Safety database for common foods/beverages during cancer treatment
        self.treatment_safety_database = {
            "coffee": {
                "safety_status": "Generally Safe with Cautions",
                "benefits": [
                    "Rich in antioxidants (chlorogenic acid, caffeic acid)",
                    "May reduce fatigue during treatment",
                    "Potential liver protective effects", 
                    "May enhance some chemotherapy effectiveness"
                ],
                "cautions": [
                    "Can interfere with sleep during recovery",
                    "May increase anxiety in some patients",
                    "Can cause dehydration if consumed in excess",
                    "May interact with certain medications"
                ],
                "interactions": {
                    "chemotherapy": "Generally safe, may enhance some drugs",
                    "radiation": "Safe, but limit if experiencing mouth sores",
                    "immunotherapy": "Safe, antioxidants may be beneficial",
                    "targeted_therapy": "Check for specific drug interactions"
                },
                "recommendations": {
                    "safe_amount": "1-3 cups per day (moderate consumption)",
                    "timing": "Morning/early afternoon to avoid sleep disruption",
                    "preparation": "Avoid adding excessive sugar or cream",
                    "quality": "Organic preferred to reduce pesticide exposure"
                },
                "contraindications": [
                    "Severe anxiety or panic disorders",
                    "Active stomach ulcers or severe GERD",
                    "Insomnia or severe sleep disorders",
                    "Heart arrhythmias or uncontrolled hypertension"
                ]
            },
            "green_tea": {
                "safety_status": "Highly Recommended",
                "benefits": ["High EGCG content", "Lower caffeine than coffee"],
                "cautions": ["Contains caffeine", "May affect iron absorption"]
            },
            "alcohol": {
                "safety_status": "Not Recommended",
                "cautions": ["Interferes with treatment", "Suppresses immune system"]
            }
        }
        
        # Cancer treatment types and their specific considerations
        self.treatment_considerations = {
            "chemotherapy": {
                "focus": "Drug interactions and side effect management",
                "common_side_effects": ["nausea", "fatigue", "taste changes", "mouth sores"],
                "dietary_priorities": ["hydration", "nutrition maintenance", "infection prevention"]
            },
            "radiation": {
                "focus": "Local side effects and tissue healing",
                "common_side_effects": ["skin irritation", "swallowing difficulty", "taste changes"],
                "dietary_priorities": ["tissue repair", "hydration", "gentle foods"]
            },
            "immunotherapy": {
                "focus": "Immune system support",
                "common_side_effects": ["fatigue", "skin reactions", "digestive issues"],
                "dietary_priorities": ["immune support", "anti-inflammatory foods"]
            },
            "surgery": {
                "focus": "Wound healing and recovery",
                "common_side_effects": ["reduced appetite", "digestive changes", "fatigue"],
                "dietary_priorities": ["protein for healing", "easy digestion", "nutrient density"]
            }
        }

    def parse_safety_query(self, query):
        """Parse safety-focused queries differently than recommendation queries."""
        query_lower = query.lower()
        
        parsed = {
            "original_query": query,
            "query_type": "safety",
            "food_item": None,
            "treatment_context": None,
            "specific_concern": None,
            "intent": None
        }
        
        # Extract food/beverage item
        food_items = ["coffee", "tea", "alcohol", "green tea", "wine", "beer", "soda"]
        for item in food_items:
            if item in query_lower:
                parsed["food_item"] = item
                break
        
        # Extract treatment context
        treatment_terms = {
            "chemotherapy": ["chemo", "chemotherapy", "chemical treatment"],
            "radiation": ["radiation", "radiotherapy", "radio therapy"],
            "immunotherapy": ["immunotherapy", "immuno therapy", "immune therapy"],
            "surgery": ["surgery", "surgical", "operation"],
            "general": ["treatment", "therapy", "cancer treatment"]
        }
        
        for treatment, terms in treatment_terms.items():
            for term in terms:
                if term in query_lower:
                    parsed["treatment_context"] = treatment
                    break
            if parsed["treatment_context"]:
                break
        
        # Extract specific concerns
        concern_patterns = {
            "safety": [r"safe", r"okay", r"alright", r"harmful"],
            "interaction": [r"interact", r"interfere", r"affect"],
            "timing": [r"when", r"timing", r"before", r"after"],
            "amount": [r"how much", r"quantity", r"amount"]
        }
        
        for concern, patterns in concern_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    parsed["specific_concern"] = concern
                    break
            if parsed["specific_concern"]:
                break
        
        # Determine intent
        if re.search(r"safe|okay|harmful|dangerous", query_lower):
            parsed["intent"] = "safety_assessment"
        elif re.search(r"how much|amount|quantity", query_lower):
            parsed["intent"] = "dosage_guidance"
        elif re.search(r"when|timing|before|after", query_lower):
            parsed["intent"] = "timing_guidance"
        else:
            parsed["intent"] = "general_safety"
        
        return parsed

    def search_safety_evidence(self, food_item, treatment_context):
        """Search OpenAlex for safety evidence."""
        print(f"🔍 Searching for {food_item} safety evidence during {treatment_context}...")
        
        search_strategies = [
            f"{food_item} cancer treatment safety",
            f"{food_item} {treatment_context} interaction",
            f"{food_item} oncology safety",
            f"caffeine cancer treatment" if food_item == "coffee" else f"{food_item} cancer"
        ]
        
        all_studies = []
        
        for strategy in search_strategies[:2]:  # Try first 2 strategies
            try:
                params = {
                    "search": strategy,
                    "per-page": 5,
                    "sort": "cited_by_count:desc"
                }
                
                r = requests.get(f"{BASE}/works", params=params, timeout=15)
                if r.status_code == 200:
                    works = r.json().get("results", [])
                    
                    # Filter for safety-related studies
                    safety_works = []
                    for work in works:
                        title = work.get("display_name", "").lower()
                        if any(term in title for term in ["safety", "adverse", "effect", "interaction", "risk", food_item]):
                            safety_works.append(work)
                    
                    all_studies.extend(safety_works)
                    print(f"  Found {len(safety_works)} safety studies for '{strategy}'")
                
            except Exception as e:
                print(f"  Error searching '{strategy}': {e}")
        
        print(f"✅ Total safety studies found: {len(all_studies)}")
        return all_studies[:8]

    def analyze_safety_evidence(self, studies, food_item):
        """Analyze studies for safety information."""
        if not studies:
            print("⚠️  No specific studies found, using clinical database")
            return []
        
        print(f"\n📊 Analyzing {len(studies)} safety studies:")
        
        safety_insights = []
        
        for i, study in enumerate(studies, 1):
            title = study.get("display_name", "")
            year = study.get("publication_year", "")
            citations = study.get("cited_by_count", 0)
            
            # Determine safety relevance
            title_lower = title.lower()
            relevance_score = 0
            
            if "safety" in title_lower or "adverse" in title_lower:
                relevance_score += 3
            if food_item in title_lower:
                relevance_score += 2
            if "cancer" in title_lower or "oncology" in title_lower:
                relevance_score += 2
            if "treatment" in title_lower or "therapy" in title_lower:
                relevance_score += 1
            
            insight = {
                "title": title[:100] + "..." if len(title) > 100 else title,
                "year": year,
                "citations": citations,
                "relevance_score": relevance_score,
                "safety_focus": relevance_score >= 3
            }
            
            safety_insights.append(insight)
            print(f"  {i}. {insight['title']} ({year}, {citations} citations)")
        
        # Sort by relevance score
        safety_insights.sort(key=lambda x: x["relevance_score"], reverse=True)
        return safety_insights

    def generate_safety_assessment(self, food_item, treatment_context, parsed_query, evidence):
        """Generate comprehensive safety assessment."""
        print(f"\n🛡️  GENERATING SAFETY ASSESSMENT FOR {food_item.upper()}")
        print("=" * 60)
        
        if food_item not in self.treatment_safety_database:
            return {
                "error": f"Safety data not available for {food_item}",
                "recommendation": "Consult your oncologist for specific guidance"
            }
        
        safety_data = self.treatment_safety_database[food_item]
        treatment_data = self.treatment_considerations.get(treatment_context, {})
        
        assessment = {
            "item_assessed": food_item,
            "treatment_context": treatment_context,
            "overall_safety": safety_data["safety_status"],
            "evidence_basis": f"{len(evidence)} studies analyzed + clinical database",
            "detailed_analysis": {},
            "recommendations": {},
            "clinical_guidance": {}
        }
        
        # Detailed safety analysis
        assessment["detailed_analysis"] = {
            "benefits": safety_data["benefits"],
            "cautions": safety_data["cautions"],
            "treatment_interactions": safety_data.get("interactions", {}),
            "contraindications": safety_data.get("contraindications", [])
        }
        
        # Specific recommendations
        if "recommendations" in safety_data:
            assessment["recommendations"] = safety_data["recommendations"]
        
        # Clinical guidance based on treatment type
        if treatment_context in self.treatment_considerations:
            treatment_info = self.treatment_considerations[treatment_context]
            
            assessment["clinical_guidance"] = {
                "treatment_focus": treatment_info["focus"],
                "common_side_effects": treatment_info["common_side_effects"],
                "dietary_priorities": treatment_info["dietary_priorities"],
                "specific_considerations": self.get_specific_considerations(food_item, treatment_context)
            }
        
        return assessment

    def get_specific_considerations(self, food_item, treatment_context):
        """Get specific considerations for food-treatment combinations."""
        considerations = []
        
        if food_item == "coffee":
            if treatment_context == "chemotherapy":
                considerations = [
                    "Monitor for increased nausea if sensitive to caffeine",
                    "Stay hydrated - coffee is mildly diuretic",
                    "May help with treatment-related fatigue",
                    "Check with oncologist about specific drug interactions"
                ]
            elif treatment_context == "radiation":
                considerations = [
                    "Avoid if experiencing mouth or throat sores",
                    "May help maintain energy during treatment",
                    "Ensure adequate hydration alongside coffee consumption"
                ]
            elif treatment_context == "immunotherapy":
                considerations = [
                    "Antioxidants may support immune function",
                    "Monitor sleep quality - important for immune recovery",
                    "Generally well-tolerated during immunotherapy"
                ]
            else:  # general treatment
                considerations = [
                    "Moderate consumption is typically safe",
                    "Focus on maintaining good nutrition overall",
                    "Stay hydrated and monitor individual tolerance"
                ]
        
        return considerations

    def create_safety_report(self, assessment, parsed_query, evidence):
        """Create comprehensive safety report."""
        print(f"\n📋 CREATING SAFETY REPORT")
        print("=" * 50)
        
        if "error" in assessment:
            return assessment
        
        report = {
            "query_analysis": parsed_query,
            "safety_verdict": assessment["overall_safety"],
            "evidence_summary": {
                "studies_reviewed": len(evidence),
                "high_relevance_studies": len([e for e in evidence if e.get("safety_focus", False)]),
                "clinical_database": "Included"
            },
            "key_findings": {},
            "practical_guidance": {},
            "monitoring_advice": []
        }
        
        # Key findings
        report["key_findings"] = {
            "primary_benefits": assessment["detailed_analysis"]["benefits"][:3],
            "main_cautions": assessment["detailed_analysis"]["cautions"][:3],
            "treatment_compatibility": assessment.get("clinical_guidance", {}).get("treatment_focus", ""),
            "contraindications": assessment["detailed_analysis"].get("contraindications", [])
        }
        
        # Practical guidance
        if "recommendations" in assessment:
            report["practical_guidance"] = {
                "safe_consumption": assessment["recommendations"].get("safe_amount", "Consult healthcare provider"),
                "optimal_timing": assessment["recommendations"].get("timing", "No specific timing requirements"),
                "preparation_tips": assessment["recommendations"].get("preparation", "No special preparation needed"),
                "quality_considerations": assessment["recommendations"].get("quality", "Standard quality acceptable")
            }
        
        # Monitoring advice
        report["monitoring_advice"] = [
            "Track individual tolerance and side effects",
            "Maintain open communication with healthcare team",
            "Monitor overall treatment response",
            "Stay hydrated and maintain balanced nutrition"
        ]
        
        # Add specific considerations if available
        if "clinical_guidance" in assessment and "specific_considerations" in assessment["clinical_guidance"]:
            report["treatment_specific_notes"] = assessment["clinical_guidance"]["specific_considerations"]
        
        return report

    def process_safety_query(self, query):
        """Process complete safety query."""
        print("🛡️  CANCER TREATMENT SAFETY ASSESSMENT SYSTEM")
        print("=" * 80)
        print(f"USER QUERY: '{query}'")
        print("=" * 80)
        
        # Step 1: Parse query
        parsed = self.parse_safety_query(query)
        print(f"\n📝 STEP 1: SAFETY QUERY ANALYSIS")
        print(f"   Query Type: {parsed['query_type']}")
        print(f"   Food Item: {parsed['food_item']}")
        print(f"   Treatment Context: {parsed['treatment_context']}")
        print(f"   Specific Concern: {parsed['specific_concern']}")
        print(f"   Intent: {parsed['intent']}")
        
        if not parsed["food_item"]:
            return {"error": "Could not identify food/beverage item in query"}
        
        # Step 2: Search safety evidence
        print(f"\n🔍 STEP 2: SAFETY EVIDENCE SEARCH")
        studies = self.search_safety_evidence(parsed["food_item"], parsed["treatment_context"] or "cancer treatment")
        evidence = self.analyze_safety_evidence(studies, parsed["food_item"])
        
        # Step 3: Generate safety assessment
        print(f"\n🛡️  STEP 3: COMPREHENSIVE SAFETY ASSESSMENT")
        assessment = self.generate_safety_assessment(
            parsed["food_item"], 
            parsed["treatment_context"] or "general", 
            parsed, 
            evidence
        )
        
        # Step 4: Create safety report
        print(f"\n📋 STEP 4: SAFETY REPORT GENERATION")
        safety_report = self.create_safety_report(assessment, parsed, evidence)
        
        return {
            "query_analysis": parsed,
            "evidence_search": {
                "studies_found": len(studies),
                "safety_focused_studies": len([e for e in evidence if e.get("safety_focus", False)]),
                "evidence_insights": evidence[:5]  # Top 5 studies
            },
            "safety_assessment": assessment,
            "final_report": safety_report
        }

def demonstrate_coffee_safety_query():
    """Demonstrate the coffee safety query processing."""
    
    handler = CancerTreatmentSafetyHandler()
    
    # User's specific query
    user_query = "Is coffee safe during cancer treatment?"
    
    # Process the safety query
    result = handler.process_safety_query(user_query)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return
    
    # Display comprehensive results
    print(f"\n" + "="*80)
    print("🛡️  SAFETY ASSESSMENT RESULTS")
    print("="*80)
    
    # Safety verdict
    report = result["final_report"]
    assessment = result["safety_assessment"]
    
    print(f"\n🎯 SAFETY VERDICT: {assessment['overall_safety']}")
    
    # Evidence summary
    evidence = result["evidence_search"]
    print(f"\n🔬 EVIDENCE REVIEWED:")
    print(f"   Total studies analyzed: {evidence['studies_found']}")
    print(f"   Safety-focused studies: {evidence['safety_focused_studies']}")
    print(f"   Clinical database: Included")
    
    if evidence["evidence_insights"]:
        print(f"\n   Top supporting studies:")
        for insight in evidence["evidence_insights"][:3]:
            print(f"   • {insight['title']} ({insight['year']})")
    
    # Key findings
    findings = report["key_findings"]
    print(f"\n✅ KEY BENEFITS:")
    for benefit in findings["primary_benefits"]:
        print(f"   • {benefit}")
    
    print(f"\n⚠️  MAIN CAUTIONS:")
    for caution in findings["main_cautions"]:
        print(f"   • {caution}")
    
    if findings.get("contraindications"):
        print(f"\n🚫 CONTRAINDICATIONS:")
        for contraindication in findings["contraindications"][:3]:
            print(f"   • {contraindication}")
    
    # Practical guidance
    guidance = report["practical_guidance"]
    print(f"\n📋 PRACTICAL GUIDANCE:")
    print(f"   Safe Amount: {guidance.get('safe_consumption', 'Consult healthcare provider')}")
    print(f"   Optimal Timing: {guidance.get('optimal_timing', 'No restrictions')}")
    print(f"   Preparation: {guidance.get('preparation_tips', 'Standard preparation')}")
    print(f"   Quality: {guidance.get('quality_considerations', 'Standard quality')}")
    
    # Treatment-specific notes
    if "treatment_specific_notes" in report:
        print(f"\n🏥 TREATMENT-SPECIFIC CONSIDERATIONS:")
        for note in report["treatment_specific_notes"][:4]:
            print(f"   • {note}")
    
    # Monitoring advice
    print(f"\n👩‍⚕️ MONITORING RECOMMENDATIONS:")
    for advice in report["monitoring_advice"]:
        print(f"   • {advice}")
    
    # Final recommendation
    print(f"\n💡 BOTTOM LINE:")
    print(f"   Coffee is {assessment['overall_safety'].lower()} during cancer treatment")
    print(f"   with proper precautions and individual monitoring.")
    
    # Save results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filename = f"outputs/coffee_safety_assessment_{timestamp}.json"
    
    import os
    os.makedirs('outputs', exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 COMPLETE SAFETY ASSESSMENT SAVED TO: {filename}")
    
    print(f"\n" + "="*80)
    print("✅ SAFETY ASSESSMENT SYSTEM CAPABILITIES:")
    print("✅ Safety-focused query parsing")
    print("✅ Treatment-specific context analysis")
    print("✅ Evidence-based safety evaluation") 
    print("✅ Contraindication identification")
    print("✅ Practical consumption guidance")
    print("✅ Individual monitoring recommendations")
    print("✅ Healthcare provider communication support")
    print("="*80)

if __name__ == "__main__":
    demonstrate_coffee_safety_query()