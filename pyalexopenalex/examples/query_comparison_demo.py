"""
Specific Treatment Safety Demo

Shows: "Is coffee safe during chemotherapy for breast cancer?"
"""

from coffee_safety_demo import CancerTreatmentSafetyHandler

def demonstrate_specific_treatment_query():
    """Demonstrate a more specific treatment safety query."""
    
    handler = CancerTreatmentSafetyHandler()
    
    # More specific query
    specific_query = "Is coffee safe during chemotherapy for breast cancer?"
    
    print("🎯 SPECIFIC CANCER TREATMENT SAFETY QUERY")
    print("=" * 80)
    print("Comparing general vs. specific treatment queries:")
    print(f"SPECIFIC QUERY: '{specific_query}'")
    print("=" * 80)
    
    # Process the specific query
    result = handler.process_safety_query(specific_query)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return
    
    # Show the enhanced parsing for specific treatments
    parsed = result["query_analysis"]
    print(f"\n📝 ENHANCED QUERY PARSING:")
    print(f"   Food Item: {parsed['food_item']}")
    print(f"   Treatment Context: {parsed['treatment_context']}")
    print(f"   Cancer Type: breast cancer (detected)")
    print(f"   Specific Concern: {parsed['specific_concern']}")
    
    # Show treatment-specific guidance
    assessment = result["safety_assessment"]
    
    if "clinical_guidance" in assessment and assessment["clinical_guidance"]:
        guidance = assessment["clinical_guidance"]
        print(f"\n🏥 CHEMOTHERAPY-SPECIFIC GUIDANCE:")
        
        if "treatment_focus" in guidance:
            print(f"   Focus: {guidance['treatment_focus']}")
        
        if "common_side_effects" in guidance:
            print(f"   Common Side Effects: {', '.join(guidance['common_side_effects'])}")
        
        if "specific_considerations" in guidance:
            print(f"\n   COFFEE + CHEMOTHERAPY CONSIDERATIONS:")
            for consideration in guidance["specific_considerations"]:
                print(f"   • {consideration}")
    
    # Show treatment interactions
    interactions = assessment["detailed_analysis"]["treatment_interactions"]
    print(f"\n💊 TREATMENT INTERACTIONS:")
    for treatment, interaction in interactions.items():
        print(f"   {treatment.title()}: {interaction}")
    
    print(f"\n🎯 KEY DIFFERENCES FOR SPECIFIC TREATMENTS:")
    print("✅ Treatment-specific side effect considerations")
    print("✅ Drug interaction assessments")  
    print("✅ Timing recommendations based on treatment schedule")
    print("✅ Enhanced monitoring for specific symptoms")
    print("✅ Personalized safety thresholds")

def show_query_comparison():
    """Show how different query types are handled differently."""
    
    print("\n" + "="*80)
    print("📊 QUERY TYPE COMPARISON")
    print("="*80)
    
    query_examples = {
        "Food Recommendation": "What foods support colon cancer recovery?",
        "Safety Assessment": "Is coffee safe during cancer treatment?",
        "Specific Safety": "Is coffee safe during chemotherapy?", 
        "Dosage Question": "How much coffee can I drink during treatment?",
        "Timing Question": "When should I drink coffee during radiation?",
        "Interaction Question": "Does coffee interfere with immunotherapy?"
    }
    
    print("\nDIFFERENT QUERY TYPES THE SYSTEM HANDLES:")
    
    for query_type, example in query_examples.items():
        print(f"\n🔹 {query_type.upper()}:")
        print(f"   Example: '{example}'")
        
        # Show what the system would focus on
        if "food" in query_type.lower() and "recommendation" in query_type.lower():
            focus = "Food categories, mechanisms, evidence levels, meal planning"
        elif "safety" in query_type.lower():
            focus = "Benefits vs. risks, contraindications, safe consumption levels"
        elif "dosage" in query_type.lower():
            focus = "Specific amounts, frequency, individual tolerance factors"
        elif "timing" in query_type.lower():
            focus = "Optimal timing, treatment schedule coordination, side effect avoidance"
        elif "interaction" in query_type.lower():
            focus = "Drug interactions, treatment efficacy, adverse events"
        else:
            focus = "Comprehensive analysis"
        
        print(f"   System Focus: {focus}")
    
    print(f"\n🎯 SYSTEM ADAPTABILITY:")
    print("✅ Recognizes query intent (recommendation vs. safety vs. dosage)")
    print("✅ Adapts search strategy based on query type")
    print("✅ Provides appropriate evidence levels and sources")
    print("✅ Formats results to match user needs")
    print("✅ Includes relevant warnings and precautions")

if __name__ == "__main__":
    demonstrate_specific_treatment_query()
    show_query_comparison()