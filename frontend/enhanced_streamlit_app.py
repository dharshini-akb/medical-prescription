#!/usr/bin/env python3
"""
Enhanced Streamlit Frontend with Advanced Features
"""

import streamlit as st
import requests
import json
from datetime import datetime, time
import base64
from typing import Dict, List, Optional
import io

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="Advanced Medical Prescription Analyzer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except:
        return False, None

def analyze_prescription(prescription_text, patient_age=None):
    """Analyze prescription using API"""
    try:
        payload = {"prescription_text": prescription_text}
        if patient_age is not None:
            payload["patient_age"] = patient_age
            
        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json=payload,
            timeout=180
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def analyze_image(image_data):
    """Analyze prescription image"""
    try:
        files = {"file": ("prescription.jpg", image_data, "image/jpeg")}
        response = requests.post(f"{API_BASE_URL}/analyze-image", files=files, timeout=300)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def check_allergies(medications, patient_allergies):
    """Check drug allergies"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/check-allergies",
            json={"medications": medications, "patient_allergies": patient_allergies},
            timeout=10
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def calculate_dosage(drug_name, patient_info, indication="standard"):
    """Calculate dosage"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/calculate-dosage",
            json={"drug_name": drug_name, "patient_info": patient_info, "indication": indication},
            timeout=10
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def add_patient(patient_data):
    """Add patient"""
    try:
        response = requests.post(f"{API_BASE_URL}/patients", json=patient_data, timeout=10)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def search_patients(query=""):
    """Search patients"""
    try:
        response = requests.get(f"{API_BASE_URL}/patients", params={"query": query}, timeout=10)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def get_analytics():
    """Get analytics"""
    try:
        response = requests.get(f"{API_BASE_URL}/analytics", timeout=10)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def main():
    """Main application"""
    
    # Header
    st.title("🏥 Advanced Medical Prescription Analyzer")
    st.markdown("Comprehensive drug interaction detection, dosage calculation, and patient management")
    
    # Check API health
    api_healthy, api_info = check_api_health()
    if not api_healthy:
        st.error("❌ Backend API is not running. Please start the backend server.")
        st.stop()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page:",
        ["Prescription Analysis", "Image Analysis", "Allergy Checker", "Dosage Calculator", 
         "Patient Management", "Medication Scheduler", "Analytics Dashboard"]
    )
    
    # Initialize session state
    if "patients" not in st.session_state:
        st.session_state.patients = []
    
    # Page routing
    if page == "Prescription Analysis":
        prescription_analysis_page()
    elif page == "Image Analysis":
        image_analysis_page()
    elif page == "Allergy Checker":
        allergy_checker_page()
    elif page == "Dosage Calculator":
        dosage_calculator_page()
    elif page == "Patient Management":
        patient_management_page()
    elif page == "Medication Scheduler":
        medication_scheduler_page()
    elif page == "Analytics Dashboard":
        analytics_dashboard_page()

def prescription_analysis_page():
    """Prescription analysis page"""
    st.header("📋 Prescription Analysis")
    
    # Sample prescriptions
    with st.expander("📝 Sample Prescriptions"):
        sample_prescriptions = {
            "Simple Antibiotic": """
Patient: John Doe
Doctor: Dr. Smith
Date: 2024-01-15

Rx: Amoxicillin 500mg twice daily for 7 days
Instructions: Take with food
            """,
            "Complex Cardiac": """
Patient: Jane Smith, Age: 75
Doctor: Dr. Johnson
Date: 2024-01-15

Rx:
1. Warfarin 5mg daily
2. Metoprolol 50mg twice daily
3. Lisinopril 10mg daily
4. Atorvastatin 20mg daily

Instructions: Monitor INR weekly
            """,
            "Pediatric Prescription": """
Patient: Bobby Wilson, Age: 8
Doctor: Dr. Brown
Date: 2024-01-15

Rx: Amoxicillin 250mg three times daily for 10 days
Weight: 25kg
Instructions: Take with food, complete full course
            """
        }
        
        selected_sample = st.selectbox("Select a sample prescription:", list(sample_prescriptions.keys()))
        if st.button("Load Sample"):
            st.session_state.prescription_text = sample_prescriptions[selected_sample]
    
    # Patient age input
    col1, col2 = st.columns([1, 2])
    with col1:
        patient_age = st.number_input(
            "Patient Age (optional):",
            min_value=0,
            max_value=120,
            value=st.session_state.get("patient_age", None),
            help="Enter patient age for age-specific recommendations"
        )
    
    # Prescription input
    prescription_text = st.text_area(
        "Enter prescription text:",
        value=st.session_state.get("prescription_text", ""),
        height=200,
        placeholder="Enter prescription text here..."
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        analyze_button = st.button("🔍 Analyze Prescription", type="primary")
    with col2:
        if st.button("🗑️ Clear"):
            st.session_state.prescription_text = ""
            st.rerun()
    
    # Analysis results
    if analyze_button and prescription_text.strip():
        with st.spinner("Analyzing prescription..."):
            success, results = analyze_prescription(prescription_text, patient_age)
        
        if success:
            display_analysis_results(results)
        else:
            st.error(f"❌ Analysis failed: {results.get('error', 'Unknown error')}")

def image_analysis_page():
    """Image analysis page"""
    st.header("📷 Prescription Image Analysis")
    st.markdown("Upload an image of a prescription to extract and analyze the text using OCR")
    
    uploaded_file = st.file_uploader(
        "Choose a prescription image",
        type=['png', 'jpg', 'jpeg'],
        help="Upload a clear image of the prescription"
    )
    
    if uploaded_file is not None:
        # Display the uploaded image
        st.image(uploaded_file, caption="Uploaded Prescription", use_column_width=True)
        
        # Analyze button
        if st.button("🔍 Analyze Image", type="primary"):
            with st.spinner("Processing image and analyzing prescription..."):
                image_data = uploaded_file.read()
                success, results = analyze_image(image_data)
            
            if success:
                display_image_analysis_results(results)
            else:
                st.error(f"❌ Image analysis failed: {results.get('error', 'Unknown error')}")

def allergy_checker_page():
    """Allergy checker page"""
    st.header("🚨 Drug Allergy Checker")
    st.markdown("Check for potential drug allergies and cross-reactions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Medications")
        medications_text = st.text_area(
            "Enter medication names (one per line):",
            height=150,
            placeholder="Amoxicillin\nIbuprofen\nMetformin"
        )
        medications = [med.strip() for med in medications_text.split('\n') if med.strip()]
    
    with col2:
        st.subheader("Patient Allergies")
        allergies_text = st.text_area(
            "Enter known allergies (one per line):",
            height=150,
            placeholder="Penicillin\nSulfa\nAspirin"
        )
        patient_allergies = [allergy.strip() for allergy in allergies_text.split('\n') if allergy.strip()]
    
    if st.button("🔍 Check Allergies", type="primary"):
        if medications and patient_allergies:
            with st.spinner("Checking for allergies..."):
                success, results = check_allergies(medications, patient_allergies)
            
            if success:
                display_allergy_results(results)
            else:
                st.error(f"❌ Allergy check failed: {results.get('error', 'Unknown error')}")
        else:
            st.warning("Please enter both medications and allergies to check")

def dosage_calculator_page():
    """Dosage calculator page"""
    st.header("💊 Dosage Calculator")
    st.markdown("Calculate appropriate dosages based on patient characteristics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Patient Information")
        age = st.number_input("Age", min_value=0, max_value=120, value=30)
        weight = st.number_input("Weight (kg)", min_value=1.0, max_value=300.0, value=70.0)
        height = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0)
        gender = st.selectbox("Gender", ["male", "female"])
        creatinine_clearance = st.number_input("Creatinine Clearance (mL/min)", min_value=0.0, value=None)
        liver_function = st.selectbox("Liver Function", ["normal", "mild_impairment", "moderate_impairment", "severe_impairment"])
    
    with col2:
        st.subheader("Drug Information")
        drug_name = st.text_input("Drug Name", placeholder="amoxicillin")
        indication = st.selectbox("Indication", ["standard", "mild", "severe"])
        
        if st.button("🧮 Calculate Dosage", type="primary"):
            if drug_name:
                patient_info = {
                    "age": age,
                    "weight": weight,
                    "height": height,
                    "gender": gender,
                    "creatinine_clearance": creatinine_clearance,
                    "liver_function": liver_function
                }
                
                with st.spinner("Calculating dosage..."):
                    success, results = calculate_dosage(drug_name, patient_info, indication)
                
                if success:
                    display_dosage_results(results)
                else:
                    st.error(f"❌ Dosage calculation failed: {results.get('error', 'Unknown error')}")
            else:
                st.warning("Please enter a drug name")

def patient_management_page():
    """Patient management page"""
    st.header("👥 Patient Management")
    
    tab1, tab2, tab3 = st.tabs(["Add Patient", "Search Patients", "Patient Details"])
    
    with tab1:
        st.subheader("Add New Patient")
        
        col1, col2 = st.columns(2)
        
        with col1:
            patient_id = st.text_input("Patient ID", placeholder="P001")
            first_name = st.text_input("First Name")
            last_name = st.text_input("Last Name")
            date_of_birth = st.date_input("Date of Birth")
            gender = st.selectbox("Gender", ["male", "female", "other"])
            phone = st.text_input("Phone Number")
            email = st.text_input("Email")
        
        with col2:
            address = st.text_area("Address")
            emergency_contact = st.text_input("Emergency Contact")
            blood_type = st.selectbox("Blood Type", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", None])
            height = st.number_input("Height (cm)", min_value=50.0, value=None)
            weight = st.number_input("Weight (kg)", min_value=1.0, value=None)
            allergies = st.text_area("Allergies (one per line)")
            medical_conditions = st.text_area("Medical Conditions (one per line)")
        
        if st.button("➕ Add Patient", type="primary"):
            patient_data = {
                "patient_id": patient_id,
                "first_name": first_name,
                "last_name": last_name,
                "date_of_birth": date_of_birth.isoformat(),
                "gender": gender,
                "phone": phone,
                "email": email,
                "address": address,
                "emergency_contact": emergency_contact,
                "blood_type": blood_type,
                "height": height,
                "weight": weight,
                "allergies": [a.strip() for a in allergies.split('\n') if a.strip()],
                "medical_conditions": [c.strip() for c in medical_conditions.split('\n') if c.strip()]
            }
            
            success, result = add_patient(patient_data)
            if success and result.get("success"):
                st.success("✅ Patient added successfully!")
            else:
                st.error(f"❌ Failed to add patient: {result.get('error', 'Unknown error')}")
    
    with tab2:
        st.subheader("Search Patients")
        search_query = st.text_input("Search by name or ID")
        
        if st.button("🔍 Search"):
            success, patients = search_patients(search_query)
            if success:
                if patients:
                    for patient in patients:
                        st.write(f"**{patient['name']}** (ID: {patient['patient_id']}) - Age: {patient['age']}, Gender: {patient['gender']}")
                else:
                    st.info("No patients found")
            else:
                st.error(f"❌ Search failed: {patients.get('error', 'Unknown error')}")
    
    with tab3:
        st.subheader("Patient Details")
        patient_id = st.text_input("Enter Patient ID")
        
        if st.button("📋 Get Patient Details"):
            if patient_id:
                # This would need to be implemented in the backend
                st.info("Patient details feature coming soon!")

def medication_scheduler_page():
    """Medication scheduler page"""
    st.header("⏰ Medication Scheduler")
    st.markdown("Schedule and track medication reminders")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Add Medication Schedule")
        medication_name = st.text_input("Medication Name")
        dosage = st.text_input("Dosage", placeholder="500mg")
        frequency = st.selectbox("Frequency", ["once_daily", "twice_daily", "three_times_daily", "every_6_hours", "every_8_hours"])
        start_time = st.time_input("Start Time", value=time(8, 0))
        duration_days = st.number_input("Duration (days)", min_value=1, value=7)
        instructions = st.text_area("Instructions", placeholder="Take with food")
        
        if st.button("➕ Add to Schedule", type="primary"):
            if medication_name and dosage:
                # This would need to be implemented
                st.success("✅ Medication added to schedule!")
            else:
                st.warning("Please fill in medication name and dosage")
    
    with col2:
        st.subheader("Today's Schedule")
        st.info("Medication schedule feature coming soon!")

def analytics_dashboard_page():
    """Analytics dashboard page"""
    st.header("📊 Analytics Dashboard")
    st.markdown("System analytics and insights")
    
    if st.button("🔄 Refresh Analytics"):
        with st.spinner("Loading analytics..."):
            success, analytics = get_analytics()
        
        if success:
            display_analytics(analytics)
        else:
            st.error(f"❌ Failed to load analytics: {analytics.get('error', 'Unknown error')}")

def display_analysis_results(results):
    """Display prescription analysis results"""
    st.success("✅ Analysis completed successfully!")
    
    # Prescription details
    with st.expander("📋 Prescription Details", expanded=True):
        presc = results["prescription"]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.write(f"**Patient:** {presc['patient_name']}")
        with col2:
            st.write(f"**Doctor:** {presc['doctor_name']}")
        with col3:
            st.write(f"**Date:** {presc['date']}")
        with col4:
            age_display = f"**Age:** {presc.get('patient_age', 'Not specified')}"
            st.write(age_display)
        
        st.write(f"**Number of medications:** {len(presc['medications'])}")
        
        # Medications
        for i, med in enumerate(presc['medications'], 1):
            st.write(f"**{i}. {med['name']}**")
            st.write(f"   - Dosage: {med['dosage']}")
            st.write(f"   - Frequency: {med['frequency']}")
            st.write(f"   - Duration: {med['duration']}")
            if med['instructions']:
                st.write(f"   - Instructions: {med['instructions']}")
    
    # Validation results
    validation = results["validation"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        if validation["is_valid"]:
            st.success("✅ Prescription is valid")
        else:
            st.error("❌ Prescription has issues")
        
        if validation["warnings"]:
            st.warning("⚠️ Warnings:")
            for warning in validation["warnings"]:
                st.write(f"• {warning}")
        
        if validation["errors"]:
            st.error("❌ Errors:")
            for error in validation["errors"]:
                st.write(f"• {error}")
    
    with col2:
        if validation["suggestions"]:
            st.info("💡 Suggestions:")
            for suggestion in validation["suggestions"]:
                st.write(f"• {suggestion}")
        
        if validation["drug_interactions"]:
            st.error("🚨 Drug Interactions:")
            for interaction in validation["drug_interactions"]:
                st.write(f"• {interaction}")
    
    # AI Analysis
    if results.get("ai_analysis"):
        with st.expander("🤖 AI Analysis", expanded=False):
            ai_analysis = results["ai_analysis"]
            if ai_analysis.get("summary"):
                st.write(f"**Summary:** {ai_analysis['summary']}")
            if ai_analysis.get("recommendations"):
                st.write("**Recommendations:**")
                for rec in ai_analysis["recommendations"]:
                    st.write(f"• {rec}")

def display_image_analysis_results(results):
    """Display image analysis results"""
    st.success("✅ Image analysis completed!")
    
    # Image quality
    if "image_quality" in results:
        quality = results["image_quality"]
        st.write(f"**Image Quality:** {quality['quality_level']}")
        st.write(f"**Confidence:** {results.get('confidence', 0):.2f}")
    
    # Extracted text
    with st.expander("📝 Extracted Text", expanded=True):
        st.text(results["extracted_text"])
    
    # Structured data
    if "structured_data" in results:
        with st.expander("📊 Structured Data", expanded=True):
            data = results["structured_data"]
            st.write(f"**Patient:** {data.get('patient_name', 'Unknown')}")
            st.write(f"**Doctor:** {data.get('doctor_name', 'Unknown')}")
            st.write(f"**Date:** {data.get('date', 'Unknown')}")
            
            if data.get('medications'):
                st.write("**Medications:**")
                for med in data['medications']:
                    st.write(f"• {med['name']} - {med['dosage']} - {med['frequency']}")
    
    # Analysis results
    if "analysis" in results:
        with st.expander("🔍 Analysis Results", expanded=True):
            display_analysis_results(results["analysis"])

def display_allergy_results(results):
    """Display allergy check results"""
    if results["has_allergies"]:
        st.error("🚨 ALLERGY ALERT!")
    else:
        st.success("✅ No allergies detected")
    
    if results["allergic_medications"]:
        st.error("**Allergic Medications:**")
        for med in results["allergic_medications"]:
            st.write(f"• {med['medication']} - {med['severity'].upper()} severity")
    
    if results["cross_reactions"]:
        st.warning("**Cross-Reactions:**")
        for reaction in results["cross_reactions"]:
            st.write(f"• {reaction['medication']} may react with {reaction['allergy']}")
    
    if results["warnings"]:
        st.warning("**Warnings:**")
        for warning in results["warnings"]:
            st.write(f"• {warning}")
    
    if results["alternatives"]:
        st.info("**Alternative Medications:**")
        for alt in results["alternatives"]:
            st.write(f"• {alt}")

def display_dosage_results(results):
    """Display dosage calculation results"""
    st.success("✅ Dosage calculated successfully!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Drug:** {results['drug_name']}")
        st.write(f"**Recommended Dosage:** {results['recommended_dosage']} {results['dosage_unit']}")
        st.write(f"**Frequency:** {results['frequency']}")
        st.write(f"**Total Daily Dose:** {results['total_daily_dose']} {results['dosage_unit']}")
    
    with col2:
        if results["adjustments"]:
            st.info("**Adjustments Made:**")
            for adj in results["adjustments"]:
                st.write(f"• {adj}")
        
        if results["warnings"]:
            st.warning("**Warnings:**")
            for warning in results["warnings"]:
                st.write(f"• {warning}")
        
        if results["contraindications"]:
            st.error("**Contraindications:**")
            for contra in results["contraindications"]:
                st.write(f"• {contra}")

def display_analytics(analytics):
    """Display analytics dashboard"""
    st.success("✅ Analytics loaded successfully!")
    
    # System health
    if "system_health" in analytics:
        health = analytics["system_health"]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Watsonx.ai Available", "✅" if health.get("watsonx_available") else "❌")
        with col2:
            st.metric("Modules Loaded", health.get("modules_loaded", 0))
        with col3:
            st.metric("System Status", "Healthy" if health.get("watsonx_available") else "Limited")
    
    # Patient statistics
    if "patient_statistics" in analytics:
        stats = analytics["patient_statistics"]
        st.subheader("Patient Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Patients", stats.get("total_patients", 0))
        with col2:
            st.metric("Pediatric", stats.get("age_groups", {}).get("pediatric", 0))
        with col3:
            st.metric("Adult", stats.get("age_groups", {}).get("adult", 0))
        with col4:
            st.metric("Elderly", stats.get("age_groups", {}).get("elderly", 0))
        
        # Common allergies
        if stats.get("common_allergies"):
            st.subheader("Most Common Allergies")
            for allergy in stats["common_allergies"][:5]:
                st.write(f"• {allergy['allergy']} ({allergy['count']} patients)")
    
    # Drug database statistics
    if "drug_database" in analytics:
        db_stats = analytics["drug_database"]
        st.subheader("Drug Database")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Drugs", db_stats.get("total_drugs", 0))
        with col2:
            st.metric("Drugs with Age Restrictions", db_stats.get("drugs_with_age_restrictions", 0))

if __name__ == "__main__":
    main()
