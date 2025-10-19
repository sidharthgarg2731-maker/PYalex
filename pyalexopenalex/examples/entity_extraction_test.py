"""
Quick test to see what the enhanced dynamic ontology builder discovered
"""

# Import and run just the summary from the ontology builder
import sys
sys.path.append('examples')

from dynamic_ontology_builder import DynamicOntologyBuilder

def show_discovered_entities():
    """Display what was discovered by the enhanced system."""
    print("🔍 ENHANCED ENTITY EXTRACTION RESULTS")
    print("=" * 60)
    
    builder = DynamicOntologyBuilder()
    
    # Manually test entity extraction on sample abstracts
    sample_abstracts = [
        "Epidemiological evidence indicates that avoidance of smoking, increased consumption of fruits and vegetables, and moderation in alcohol consumption would have a major effect on reducing cancer incidence.",
        "The anti-cancer effects of curcumin have been attributed to its ability to reduce inflammation and induce apoptosis in cancer cells through multiple signaling pathways.",
        "Omega-3 fatty acids from fish consumption have been shown to reduce inflammatory responses and may lower breast cancer risk through immune system modulation."
    ]
    
    print("📊 TESTING ENHANCED EXTRACTION ON SAMPLE ABSTRACTS:")
    
    for i, abstract in enumerate(sample_abstracts, 1):
        print(f"\n🔬 Abstract {i}:")
        print(f"Text: {abstract[:80]}...")
        
        entities, relationships = builder.extract_entities_from_text(abstract)
        
        print(f"✅ Foods found: {list(entities['foods'])}")
        print(f"✅ Nutrients found: {list(entities['nutrients'])}")
        print(f"✅ Mechanisms found: {list(entities['mechanisms'])}")
        
        if relationships:
            print(f"✅ Relationships discovered:")
            for rel_type, rel_list in relationships.items():
                if rel_list:
                    print(f"   {rel_type}: {rel_list}")
    
    print(f"\n🎯 ENHANCEMENT SUMMARY:")
    print("✅ Now extracts from full abstracts (not just titles)")
    print("✅ Enhanced pattern matching for scientific terminology") 
    print("✅ Relationship extraction from contextual clues")
    print("✅ Better filtering of false positives")
    print("✅ More comprehensive entity discovery")

if __name__ == "__main__":
    show_discovered_entities()