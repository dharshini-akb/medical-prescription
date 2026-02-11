#!/usr/bin/env python3
"""
Demo script for Medical Prescription Analyzer
"""

import json
from medical_prescription_analyzer import MedicalPrescriptionAnalyzer

def demo_prescription_analysis():
    """Demonstrate prescription analysis capabilities"""
    
    print("Medical Prescription Analyzer - Demo")
    print("=" * 50)
    
    # Initialize analyzer (without Watsonx for demo)
    analyzer = MedicalPrescriptionAnalyzer()
    
    # Add some sample drugs to database
    print("Setting up drug database...")
    sample_drugs = {
        "amoxicillin": {
            "generic_name": "Amoxicillin",
            "drug_class": "Penicillin antibiotic",
            "description": "Broad-spectrum antibiotic",
            "max_dosage": "1000",
            "contraindications": ["Penicillin allergy"],
            "side_effects": ["Nausea", "Diarrhea", "Rash"],
            "drug_interactions": ["Warfarin", "Methotrexate"]
        },
        "ibuprofen": {
            "generic_name": "Ibuprofen",
            "drug_class": "NSAID",
            "description": "Pain reliever and anti-inflammatory",
            "max_dosage": "2400",
            "contraindications": ["Active peptic ulcer", "Severe heart failure"],
            "side_effects": ["Stomach upset", "Headache", "Dizziness"],
            "drug_interactions": ["Warfarin", "Aspirin", "ACE inhibitors"]
        },
        "metformin": {
            "generic_name": "Metformin",
            "drug_class": "Biguanide antidiabetic",
            "description": "Oral diabetes medication",
            "max_dosage": "2550",
            "contraindications": ["Severe kidney disease", "Severe liver disease"],
            "side_effects": ["Nausea", "Diarrhea", "Stomach upset"],
            "drug_interactions": ["Contrast dye", "Alcohol"]
        }
    }
    
    for drug_name, drug_info in sample_drugs.items():
        analyzer.add_drug_to_database(drug_name, drug_info)
    
    print(f"✓ Added {len(sample_drugs)} drugs to database")
    
    # Sample prescriptions for demonstration
    sample_prescriptions = [
        {
            "name": "Simple Antibiotic Prescription",
            "text": """
            Patient: John Doe
            Doctor: Dr. Smith
            Date: 12/15/2024
            
            Rx:
            1. Amoxicillin 500mg - Take twice daily for 7 days with food
            2. Ibuprofen 200mg - Take as needed for pain, maximum 3 times daily
            
            Additional Notes: Patient has no known allergies.
            """
        },
        {
            "name": "Diabetes Management Prescription",
            "text": """
            Patient: Jane Smith
            Doctor: Dr. Johnson
            Date: 12/16/2024
            
            Rx:
            1. Metformin 1000mg - Take once daily with breakfast
            2. Ibuprofen 400mg - Take twice daily for joint pain
            
            Additional Notes: Patient has diabetes. Monitor blood sugar levels.
            """
        },
        {
            "name": "Complex Prescription with Potential Issues",
            "text": """
            Patient: Bob Wilson
            Doctor: Dr. Brown
            Date: 12/17/2024
            
            Rx:
            1. Amoxicillin 2000mg - Take once daily
            2. Ibuprofen 800mg - Take 4 times daily
            3. Unknown Drug 500mg - Take as directed
            
            Additional Notes: Patient has multiple conditions.
            """
        }
    ]
    
    # Analyze each prescription
    for i, prescription in enumerate(sample_prescriptions, 1):
        print(f"\n{'='*60}")
        print(f"DEMO {i}: {prescription['name']}")
        print('='*60)
        
        print("\nPrescription Text:")
        print("-" * 30)
        print(prescription['text'].strip())
        
        print("\nAnalyzing prescription...")
        results = analyzer.analyze_prescription(prescription['text'])
        
        # Display results
        print("\nAnalysis Results:")
        print("-" * 30)
        
        # Prescription details
        presc = results['prescription']
        print(f"Patient: {presc['patient_name']}")
        print(f"Doctor: {presc['doctor_name']}")
        print(f"Date: {presc['date']}")
        print(f"Number of medications: {len(presc['medications'])}")
        
        # Medications
        print("\nMedications:")
        for j, med in enumerate(presc['medications'], 1):
            print(f"  {j}. {med['name']}")
            print(f"     Dosage: {med['dosage'] or 'Not specified'}")
            print(f"     Frequency: {med['frequency'] or 'Not specified'}")
            print(f"     Duration: {med['duration'] or 'Not specified'}")
            print(f"     Instructions: {med['instructions'] or 'Not specified'}")
        
        # Validation results
        validation = results['validation']
        print(f"\nValidation Status: {'✓ VALID' if validation['is_valid'] else '✗ INVALID'}")
        
        if validation['warnings']:
            print("\nWarnings:")
            for warning in validation['warnings']:
                print(f"  ⚠️  {warning}")
        
        if validation['errors']:
            print("\nErrors:")
            for error in validation['errors']:
                print(f"  ❌ {error}")
        
        if validation['suggestions']:
            print("\nSuggestions:")
            for suggestion in validation['suggestions']:
                print(f"  💡 {suggestion}")
        
        if validation['drug_interactions']:
            print("\nDrug Interactions:")
            for interaction in validation['drug_interactions']:
                print(f"  ⚠️  {interaction}")
        
        # AI Analysis (if available)
        if results.get('ai_analysis') and not results['ai_analysis'].get('error'):
            ai_analysis = results['ai_analysis']
            print("\nAI Analysis:")
            print("-" * 30)
            
            if ai_analysis.get('drug_interactions'):
                print("AI Detected Drug Interactions:")
                for interaction in ai_analysis['drug_interactions']:
                    print(f"  ⚠️  {interaction}")
            
            if ai_analysis.get('dosage_concerns'):
                print("AI Dosage Concerns:")
                for concern in ai_analysis['dosage_concerns']:
                    print(f"  ⚠️  {concern}")
            
            if ai_analysis.get('recommendations'):
                print("AI Recommendations:")
                for recommendation in ai_analysis['recommendations']:
                    print(f"  💡 {recommendation}")
        elif results.get('ai_analysis', {}).get('error'):
            print(f"\nAI Analysis: Not available ({results['ai_analysis']['error']})")
        else:
            print("\nAI Analysis: Not available (Watsonx.ai not configured)")
    
    print(f"\n{'='*60}")
    print("DEMO COMPLETE")
    print('='*60)
    
    # Display database statistics
    drugs = analyzer.get_drug_database()
    print(f"\nDrug Database Statistics:")
    print(f"Total drugs: {len(drugs)}")
    print("Available drugs:")
    for drug_name in drugs.keys():
        print(f"  - {drug_name}")
    
    print(f"\nTo run the web application:")
    print(f"  python app.py")
    print(f"  Then open http://localhost:5000 in your browser")

if __name__ == "__main__":
    demo_prescription_analysis()
