#!/usr/bin/env python3
"""
Initialize the drug database with sample data
"""

import json
import os
from medical_prescription_analyzer import MedicalPrescriptionAnalyzer

def initialize_drug_database():
    """Initialize the drug database with sample drug data"""
    
    # Sample drug database
    sample_drugs = {
        "amoxicillin": {
            "generic_name": "Amoxicillin",
            "drug_class": "Penicillin antibiotic",
            "description": "Broad-spectrum antibiotic used to treat bacterial infections",
            "max_dosage": "1000",
            "common_dosages": ["250mg", "500mg", "875mg"],
            "contraindications": ["Penicillin allergy", "Severe kidney disease"],
            "side_effects": ["Nausea", "Diarrhea", "Rash", "Allergic reactions"],
            "drug_interactions": ["Warfarin", "Methotrexate", "Allopurinol"],
            "age_restrictions": {
                "min_age": 0,
                "age_dosage_adjustments": {
                    "<2": "Pediatric dosing required - consult weight-based dosing",
                    "65-80": "Consider reduced dosage in elderly patients",
                    "80+": "Use lowest effective dose, monitor closely"
                }
            },
            "age_recommendations": {
                "<18": "Pediatric dosing based on weight and age",
                "65+": "Monitor for increased sensitivity and side effects"
            }
        },
        "ibuprofen": {
            "generic_name": "Ibuprofen",
            "drug_class": "NSAID (Non-steroidal anti-inflammatory drug)",
            "description": "Pain reliever and anti-inflammatory medication",
            "max_dosage": "2400",
            "common_dosages": ["200mg", "400mg", "600mg", "800mg"],
            "contraindications": ["Active peptic ulcer", "Severe heart failure", "Third trimester pregnancy"],
            "side_effects": ["Stomach upset", "Headache", "Dizziness", "Increased bleeding risk"],
            "drug_interactions": ["Warfarin", "Aspirin", "ACE inhibitors", "Diuretics"],
            "age_restrictions": {
                "min_age": 6,
                "age_dosage_adjustments": {
                    "6-12": "Pediatric dosing: 5-10mg/kg every 6-8 hours",
                    "65+": "Use lowest effective dose, increased risk of GI bleeding"
                }
            },
            "age_recommendations": {
                "<6": "Not recommended for children under 6 months",
                "65+": "Increased risk of cardiovascular events and GI bleeding"
            }
        },
        "metformin": {
            "generic_name": "Metformin",
            "drug_class": "Biguanide antidiabetic",
            "description": "Oral diabetes medication that helps control blood sugar",
            "max_dosage": "2550",
            "common_dosages": ["500mg", "850mg", "1000mg"],
            "contraindications": ["Severe kidney disease", "Severe liver disease", "Heart failure"],
            "side_effects": ["Nausea", "Diarrhea", "Stomach upset", "Metallic taste"],
            "drug_interactions": ["Contrast dye", "Alcohol", "Cimetidine"]
        },
        "warfarin": {
            "generic_name": "Warfarin",
            "drug_class": "Anticoagulant",
            "description": "Blood thinner used to prevent blood clots",
            "max_dosage": "10",
            "common_dosages": ["1mg", "2mg", "2.5mg", "3mg", "4mg", "5mg", "6mg", "7.5mg", "10mg"],
            "contraindications": ["Active bleeding", "Severe liver disease", "Pregnancy"],
            "side_effects": ["Bleeding", "Bruising", "Nausea", "Hair loss"],
            "drug_interactions": ["Aspirin", "Ibuprofen", "Amoxicillin", "Many others"]
        },
        "aspirin": {
            "generic_name": "Aspirin",
            "drug_class": "NSAID, Antiplatelet",
            "description": "Pain reliever and blood thinner",
            "max_dosage": "4000",
            "common_dosages": ["81mg", "325mg", "500mg", "650mg"],
            "contraindications": ["Active bleeding", "Peptic ulcer", "Severe liver disease"],
            "side_effects": ["Stomach irritation", "Bleeding", "Ringing in ears", "Nausea"],
            "drug_interactions": ["Warfarin", "Ibuprofen", "Alcohol", "ACE inhibitors"]
        },
        "furosemide": {
            "generic_name": "Furosemide",
            "drug_class": "Loop diuretic",
            "description": "Water pill used to treat fluid retention and high blood pressure",
            "max_dosage": "600",
            "common_dosages": ["20mg", "40mg", "80mg", "120mg"],
            "contraindications": ["Severe kidney disease", "Severe liver disease", "Anuria"],
            "side_effects": ["Frequent urination", "Dizziness", "Low blood pressure", "Electrolyte imbalance"],
            "drug_interactions": ["Digoxin", "Lithium", "NSAIDs", "ACE inhibitors"]
        },
        "digoxin": {
            "generic_name": "Digoxin",
            "drug_class": "Cardiac glycoside",
            "description": "Heart medication used to treat heart failure and irregular heartbeat",
            "max_dosage": "0.5",
            "common_dosages": ["0.125mg", "0.25mg", "0.5mg"],
            "contraindications": ["Ventricular fibrillation", "Severe heart block", "Digoxin toxicity"],
            "side_effects": ["Nausea", "Vomiting", "Dizziness", "Vision changes", "Irregular heartbeat"],
            "drug_interactions": ["Furosemide", "Quinidine", "Verapamil", "Amiodarone"]
        },
        "lisinopril": {
            "generic_name": "Lisinopril",
            "drug_class": "ACE inhibitor",
            "description": "Blood pressure medication and heart failure treatment",
            "max_dosage": "40",
            "common_dosages": ["2.5mg", "5mg", "10mg", "20mg", "40mg"],
            "contraindications": ["Pregnancy", "Bilateral renal artery stenosis", "History of angioedema"],
            "side_effects": ["Dry cough", "Dizziness", "High potassium", "Fatigue"],
            "drug_interactions": ["Potassium supplements", "NSAIDs", "Lithium", "Diuretics"]
        },
        "simvastatin": {
            "generic_name": "Simvastatin",
            "drug_class": "HMG-CoA reductase inhibitor (statin)",
            "description": "Cholesterol-lowering medication",
            "max_dosage": "80",
            "common_dosages": ["10mg", "20mg", "40mg", "80mg"],
            "contraindications": ["Active liver disease", "Pregnancy", "Breastfeeding"],
            "side_effects": ["Muscle pain", "Liver problems", "Digestive issues", "Memory problems"],
            "drug_interactions": ["Grapefruit juice", "Warfarin", "Digoxin", "Cyclosporine"]
        },
        "omeprazole": {
            "generic_name": "Omeprazole",
            "drug_class": "Proton pump inhibitor",
            "description": "Acid reducer used to treat GERD and stomach ulcers",
            "max_dosage": "40",
            "common_dosages": ["10mg", "20mg", "40mg"],
            "contraindications": ["Severe liver disease", "Hypersensitivity to PPIs"],
            "side_effects": ["Headache", "Nausea", "Diarrhea", "Stomach pain"],
            "drug_interactions": ["Warfarin", "Clopidogrel", "Digoxin", "Methotrexate"]
        }
    }
    
    # Initialize analyzer
    analyzer = MedicalPrescriptionAnalyzer()
    
    # Add drugs to database
    print("Initializing drug database...")
    for drug_name, drug_info in sample_drugs.items():
        analyzer.add_drug_to_database(drug_name, drug_info)
        print(f"Added {drug_name} to database")
    
    print(f"\nDatabase initialization complete! Added {len(sample_drugs)} drugs.")
    
    # Display database statistics
    drugs = analyzer.get_drug_database()
    print(f"Total drugs in database: {len(drugs)}")
    
    return drugs

def create_sample_prescriptions():
    """Create sample prescription files for testing"""
    
    sample_prescriptions = [
        {
            "filename": "sample_prescription_1.txt",
            "content": """Patient: John Doe
Doctor: Dr. Smith
Date: 12/15/2024

Rx:
1. Amoxicillin 500mg - Take twice daily for 7 days with food
2. Ibuprofen 200mg - Take as needed for pain, maximum 3 times daily

Additional Notes: Patient has no known allergies. Follow up in 1 week."""
        },
        {
            "filename": "sample_prescription_2.txt",
            "content": """Patient: Jane Smith
Doctor: Dr. Johnson
Date: 12/16/2024

Rx:
1. Metformin 1000mg - Take once daily with breakfast
2. Lisinopril 10mg - Take once daily
3. Simvastatin 20mg - Take once daily at bedtime

Additional Notes: Patient has diabetes and hypertension. Monitor blood pressure and blood sugar."""
        },
        {
            "filename": "sample_prescription_3.txt",
            "content": """Patient: Bob Wilson
Doctor: Dr. Brown
Date: 12/17/2024

Rx:
1. Warfarin 5mg - Take once daily at the same time each day
2. Furosemide 40mg - Take once daily in the morning
3. Digoxin 0.25mg - Take once daily

Additional Notes: Patient has atrial fibrillation and heart failure. Monitor INR weekly."""
        }
    ]
    
    # Create samples directory
    os.makedirs("samples", exist_ok=True)
    
    print("\nCreating sample prescription files...")
    for prescription in sample_prescriptions:
        filepath = os.path.join("samples", prescription["filename"])
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(prescription["content"])
        print(f"Created {filepath}")
    
    print(f"Created {len(sample_prescriptions)} sample prescription files in the 'samples' directory.")

def main():
    """Main function"""
    print("Medical Prescription Analyzer - Database Initialization")
    print("=" * 60)
    
    # Initialize drug database
    drugs = initialize_drug_database()
    
    # Create sample prescriptions
    create_sample_prescriptions()
    
    print("\nInitialization complete!")
    print("\nNext steps:")
    print("1. Run 'python app.py' to start the web application")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Try analyzing the sample prescriptions in the 'samples' directory")

if __name__ == "__main__":
    main()
