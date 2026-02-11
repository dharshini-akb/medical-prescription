#!/usr/bin/env python3
"""
Streamlit Frontend for Medical Prescription Analyzer
"""

import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime
import time
import os

# Page configuration
st.set_page_config(
    page_title="Medical Prescription Analyzer",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .medication-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #667eea;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .error-box {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .info-box {
        background: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Helper functions
@st.cache_data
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
            timeout=30
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def get_drugs():
    """Get all drugs from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/drugs", timeout=10)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

def add_drug(name, info):
    """Add drug to database via API"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/drugs",
            json={"name": name, "info": info},
            timeout=10
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

# Main app
def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>💊 Medical Prescription Analyzer</h1>
        <p>AI-powered prescription validation and analysis using IBM Watsonx.ai</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check API health
    api_healthy, health_data = check_api_health()
    
    if not api_healthy:
        st.error("⚠️ Backend API is not running. Please start the FastAPI server first.")
        st.code("python backend/main.py", language="bash")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Navigation")
        page = st.selectbox(
            "Choose a page",
            ["Prescription Analysis", "Drug Database", "API Status", "Settings"]
        )
        
        st.header("📊 Quick Stats")
        if api_healthy:
            try:
                success, stats = requests.get(f"{API_BASE_URL}/stats", timeout=5).json()
                if success:
                    st.metric("Total Drugs", stats.get("total_drugs", 0))
            except:
                st.write("Stats unavailable")
    
    # Main content based on selected page
    if page == "Prescription Analysis":
        prescription_analysis_page()
    elif page == "Drug Database":
        drug_database_page()
    elif page == "API Status":
        api_status_page(health_data)
    elif page == "Settings":
        settings_page()

def prescription_analysis_page():
    """Prescription analysis page"""
    st.header("📋 Prescription Analysis")
    
    # Sample prescriptions
    with st.expander("📝 Sample Prescriptions"):
        sample_prescriptions = {
            "Simple Antibiotic": """Patient: John Doe
Doctor: Dr. Smith
Date: 12/15/2024

Rx:
1. Amoxicillin 500mg - Take twice daily for 7 days with food
2. Ibuprofen 200mg - Take as needed for pain, maximum 3 times daily

Additional Notes: Patient has no known allergies.""",
            
            "Diabetes Management": """Patient: Jane Smith
Doctor: Dr. Johnson
Date: 12/16/2024

Rx:
1. Metformin 1000mg - Take once daily with breakfast
2. Lisinopril 10mg - Take once daily
3. Simvastatin 20mg - Take once daily at bedtime

Additional Notes: Patient has diabetes and hypertension.""",
            
            "Complex Prescription": """Patient: Bob Wilson
Doctor: Dr. Brown
Date: 12/17/2024

Rx:
1. Warfarin 5mg - Take once daily at the same time each day
2. Furosemide 40mg - Take once daily in the morning
3. Digoxin 0.25mg - Take once daily

Additional Notes: Patient has atrial fibrillation and heart failure."""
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

def display_analysis_results(results):
    """Display analysis results"""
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
            with st.container():
                st.markdown(f"### {i}. {med['name']}")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Dosage:** {med['dosage'] or 'Not specified'}")
                    st.write(f"**Frequency:** {med['frequency'] or 'Not specified'}")
                with col2:
                    st.write(f"**Duration:** {med['duration'] or 'Not specified'}")
                    st.write(f"**Instructions:** {med['instructions'] or 'Not specified'}")
    
    # Validation results
    with st.expander("✅ Validation Results", expanded=True):
        validation = results["validation"]
        
        # Status
        if validation["is_valid"]:
            st.markdown('<div class="success-box">✅ <strong>Prescription is VALID</strong></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="error-box">❌ <strong>Prescription is INVALID</strong></div>', unsafe_allow_html=True)
        
        # Warnings
        if validation["warnings"]:
            st.write("⚠️ **Warnings:**")
            for warning in validation["warnings"]:
                st.markdown(f'<div class="warning-box">⚠️ {warning}</div>', unsafe_allow_html=True)
        
        # Errors
        if validation["errors"]:
            st.write("❌ **Errors:**")
            for error in validation["errors"]:
                st.markdown(f'<div class="error-box">❌ {error}</div>', unsafe_allow_html=True)
        
        # Suggestions
        if validation["suggestions"]:
            st.write("💡 **Suggestions:**")
            for suggestion in validation["suggestions"]:
                st.markdown(f'<div class="info-box">💡 {suggestion}</div>', unsafe_allow_html=True)
        
        # Drug interactions
        if validation["drug_interactions"]:
            st.write("⚠️ **Drug Interactions:**")
            for interaction in validation["drug_interactions"]:
                st.markdown(f'<div class="warning-box">⚠️ {interaction}</div>', unsafe_allow_html=True)
    
    # AI Analysis
    if results.get("ai_analysis"):
        with st.expander("🤖 AI Analysis", expanded=False):
            ai_analysis = results["ai_analysis"]
            
            if ai_analysis.get("error"):
                st.error(f"AI Analysis Error: {ai_analysis['error']}")
            else:
                # AI Detected Drug Interactions
                if ai_analysis.get("drug_interactions"):
                    st.write("🤖 **AI Detected Drug Interactions:**")
                    for interaction in ai_analysis["drug_interactions"]:
                        st.markdown(f'<div class="warning-box">⚠️ {interaction}</div>', unsafe_allow_html=True)
                
                # AI Dosage Concerns
                if ai_analysis.get("dosage_concerns"):
                    st.write("🤖 **AI Dosage Concerns:**")
                    for concern in ai_analysis["dosage_concerns"]:
                        st.markdown(f'<div class="warning-box">⚠️ {concern}</div>', unsafe_allow_html=True)
                
                # AI Contraindications
                if ai_analysis.get("contraindications"):
                    st.write("🤖 **AI Contraindications:**")
                    for contraindication in ai_analysis["contraindications"]:
                        st.markdown(f'<div class="error-box">❌ {contraindication}</div>', unsafe_allow_html=True)
                
                # AI Recommendations
                if ai_analysis.get("recommendations"):
                    st.write("🤖 **AI Recommendations:**")
                    for recommendation in ai_analysis["recommendations"]:
                        st.markdown(f'<div class="info-box">💡 {recommendation}</div>', unsafe_allow_html=True)
                
                # AI Alternatives
                if ai_analysis.get("alternatives"):
                    st.write("🤖 **AI Alternative Medications:**")
                    for alternative in ai_analysis["alternatives"]:
                        st.markdown(f'<div class="info-box">💊 {alternative}</div>', unsafe_allow_html=True)

def drug_database_page():
    """Drug database management page"""
    st.header("💊 Drug Database")
    
    # Get drugs
    success, drugs_data = get_drugs()
    
    if not success:
        st.error(f"❌ Failed to load drugs: {drugs_data.get('error', 'Unknown error')}")
        return
    
    # Display drugs
    if drugs_data:
        st.write(f"**Total drugs in database:** {len(drugs_data)}")
        
        # Search and filter
        search_term = st.text_input("🔍 Search drugs:", placeholder="Enter drug name...")
        
        # Filter drugs
        filtered_drugs = {}
        if search_term:
            for name, drug in drugs_data.items():
                if search_term.lower() in name.lower() or search_term.lower() in drug.get("info", {}).get("generic_name", "").lower():
                    filtered_drugs[name] = drug
        else:
            filtered_drugs = drugs_data
        
        # Display drugs
        for name, drug in filtered_drugs.items():
            with st.expander(f"💊 {name}", expanded=False):
                info = drug.get("info", {})
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Generic Name:** {info.get('generic_name', 'N/A')}")
                    st.write(f"**Drug Class:** {info.get('drug_class', 'N/A')}")
                    st.write(f"**Max Dosage:** {info.get('max_dosage', 'N/A')}")
                
                with col2:
                    st.write(f"**Description:** {info.get('description', 'N/A')}")
                
                # Side effects
                if info.get('side_effects'):
                    st.write("**Side Effects:**")
                    for effect in info['side_effects']:
                        st.write(f"• {effect}")
                
                # Contraindications
                if info.get('contraindications'):
                    st.write("**Contraindications:**")
                    for contraindication in info['contraindications']:
                        st.write(f"• {contraindication}")
                
                # Drug interactions
                if info.get('drug_interactions'):
                    st.write("**Drug Interactions:**")
                    for interaction in info['drug_interactions']:
                        st.write(f"• {interaction}")
    else:
        st.info("No drugs in database. Add some drugs to get started.")
    
    # Add new drug
    with st.expander("➕ Add New Drug", expanded=False):
        with st.form("add_drug_form"):
            drug_name = st.text_input("Drug Name:")
            generic_name = st.text_input("Generic Name:")
            drug_class = st.text_input("Drug Class:")
            description = st.text_area("Description:")
            max_dosage = st.text_input("Max Dosage:")
            
            col1, col2 = st.columns(2)
            with col1:
                side_effects = st.text_area("Side Effects (one per line):")
                contraindications = st.text_area("Contraindications (one per line):")
            
            with col2:
                drug_interactions = st.text_area("Drug Interactions (one per line):")
            
            if st.form_submit_button("Add Drug"):
                if drug_name:
                    # Process text areas
                    side_effects_list = [s.strip() for s in side_effects.split('\n') if s.strip()]
                    contraindications_list = [c.strip() for c in contraindications.split('\n') if c.strip()]
                    interactions_list = [i.strip() for i in drug_interactions.split('\n') if i.strip()]
                    
                    drug_info = {
                        "generic_name": generic_name,
                        "drug_class": drug_class,
                        "description": description,
                        "max_dosage": max_dosage,
                        "side_effects": side_effects_list,
                        "contraindications": contraindications_list,
                        "drug_interactions": interactions_list
                    }
                    
                    success, result = add_drug(drug_name, drug_info)
                    if success:
                        st.success(f"✅ Drug {drug_name} added successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ Failed to add drug: {result.get('error', 'Unknown error')}")

def api_status_page(health_data):
    """API status page"""
    st.header("🔧 API Status")
    
    if health_data:
        st.success("✅ Backend API is running")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Status", health_data.get("status", "Unknown"))
        with col2:
            st.metric("Version", health_data.get("version", "Unknown"))
        with col3:
            st.metric("Timestamp", health_data.get("timestamp", "Unknown"))
        
        # API endpoints
        st.subheader("📡 Available Endpoints")
        endpoints = [
            ("GET", "/", "Root endpoint"),
            ("GET", "/health", "Health check"),
            ("POST", "/analyze", "Analyze prescription"),
            ("GET", "/drugs", "Get all drugs"),
            ("POST", "/drugs", "Add new drug"),
            ("GET", "/drugs/{name}", "Get specific drug"),
            ("DELETE", "/drugs/{name}", "Delete drug"),
            ("GET", "/stats", "Get statistics")
        ]
        
        df = pd.DataFrame(endpoints, columns=["Method", "Endpoint", "Description"])
        st.dataframe(df, use_container_width=True)
        
        # Test API
        st.subheader("🧪 Test API")
        if st.button("Test Prescription Analysis"):
            test_prescription = "Patient: Test\nDoctor: Dr. Test\nRx: Amoxicillin 500mg twice daily"
            with st.spinner("Testing..."):
                success, result = analyze_prescription(test_prescription)
                if success:
                    st.success("✅ API test successful!")
                else:
                    st.error(f"❌ API test failed: {result.get('error', 'Unknown error')}")
    else:
        st.error("❌ Backend API is not running")

def settings_page():
    """Settings page"""
    st.header("⚙️ Settings")
    
    st.subheader("🔗 API Configuration")
    api_url = st.text_input("API Base URL", value=API_BASE_URL)
    
    if st.button("Update API URL"):
        os.environ["API_BASE_URL"] = api_url
        st.success("API URL updated! Please restart the app.")
    
    st.subheader("📊 Application Info")
    st.write(f"**Streamlit Version:** {st.__version__}")
    import sys
    st.write(f"**Python Version:** {sys.version}")
    st.write(f"**Current Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    st.subheader("🔄 Actions")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Refresh Data"):
            st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Cache"):
            st.cache_data.clear()
            st.success("Cache cleared!")

if __name__ == "__main__":
    main()
