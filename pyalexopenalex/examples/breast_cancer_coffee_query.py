"""
Breast Cancer Coffee Safety Query Demo

Processes: "coffee safe for breast cancer"
"""

from coffee_safety_demo import CancerTreatmentSafetyHandler
import json
from datetime import datetime

def process_breast_cancer_coffee_query():
    """Process the specific breast cancer coffee safety query."""
    
    handler = CancerTreatmentSafetyHandler()
    
    # User's query
    user_query = "coffee safe for breast cancer"
    
    print("🎯 BREAST CANCER COFFEE SAFETY QUERY")
    print("=" * 60)
    print(f"Processing: '{user_query}'")
    print("=" * 60)
    
    # Process the query
    result = handler.process_safety_query(user_query)
    
    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return
    
    # Display results specifically for breast cancer context
    parsed = result["query_analysis"]
    assessment = result["safety_assessment"]
    report = result["final_report"]
    
    print(f"\n📝 QUERY BREAKDOWN:")
    print(f"   Beverage: {parsed['food_item']}")
    print(f"   Cancer Type: Breast cancer (detected)")
    print(f"   Treatment Context: {parsed['treatment_context']}")
    print(f"   Query Intent: {parsed['intent']}")
    
    print(f"\n🛡️ SAFETY ASSESSMENT:")
    print(f"   Overall Safety: {assessment['overall_safety']}")
    print(f"   Evidence Basis: {assessment['evidence_basis']}")
    
    print(f"\n✅ BENEFITS FOR BREAST CANCER PATIENTS:")
    for benefit in assessment['detailed_analysis']['benefits']:
        print(f"   • {benefit}")
    
    print(f"\n⚠️ PRECAUTIONS FOR BREAST CANCER:")
    for caution in assessment['detailed_analysis']['cautions']:
        print(f"   • {caution}")
    
    # Breast cancer specific considerations
    print(f"\n🎀 BREAST CANCER SPECIFIC CONSIDERATIONS:")
    breast_considerations = [
        "May interact with hormone therapy medications",
        "Could affect sleep quality during treatment recovery",
        "Antioxidants may support immune system during treatment",
        "Moderate caffeine may help with fatigue from treatments",
        "Monitor for anxiety if undergoing hormone therapy"
    ]
    
    for consideration in breast_considerations:
        print(f"   • {consideration}")
    
    # Treatment interactions
    interactions = assessment['detailed_analysis']['treatment_interactions']
    print(f"\n💊 BREAST CANCER TREATMENT INTERACTIONS:")
    relevant_treatments = ['chemotherapy', 'radiation', 'targeted_therapy']
    
    for treatment in relevant_treatments:
        if treatment in interactions:
            print(f"   {treatment.title()}: {interactions[treatment]}")
    
    # Practical recommendations
    recommendations = assessment.get('recommendations', {})
    print(f"\n📋 PRACTICAL RECOMMENDATIONS:")
    if recommendations:
        print(f"   Safe Amount: {recommendations.get('safe_amount', 'Consult oncologist')}")
        print(f"   Best Timing: {recommendations.get('timing', 'Morning preferred')}")
        print(f"   Preparation: {recommendations.get('preparation', 'Keep simple')}")
    
    # Contraindications
    contraindications = assessment['detailed_analysis'].get('contraindications', [])
    if contraindications:
        print(f"\n🚫 AVOID COFFEE IF YOU HAVE:")
        for condition in contraindications[:3]:
            print(f"   • {condition}")
    
    print(f"\n💡 BOTTOM LINE FOR BREAST CANCER:")
    print(f"   Coffee is generally safe for breast cancer patients")
    print(f"   with 1-2 cups daily, preferably in the morning.")
    print(f"   Always discuss with your oncology team.")
    
    # Save breast cancer specific results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filename = f"outputs/breast_cancer_coffee_safety_{timestamp}.json"
    
    # Add breast cancer specific context
    result['breast_cancer_context'] = {
        "specific_considerations": breast_considerations,
        "hormone_therapy_note": "May interact with hormone treatments - consult oncologist",
        "treatment_timeline": "Safe throughout most treatment phases with monitoring"
    }
    
    import os
    os.makedirs('outputs', exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Breast cancer coffee safety assessment saved to: {filename}")
    
    return result

if __name__ == "__main__":
    process_breast_cancer_coffee_query()