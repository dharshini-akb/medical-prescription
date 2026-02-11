#!/usr/bin/env python3
"""
FastAPI Backend for Medical Prescription Analyzer
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import logging
from datetime import datetime
import sys
import os

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from medical_prescription_analyzer import MedicalPrescriptionAnalyzer, DrugDatabase

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Medical Prescription Analyzer API",
    description="AI-powered prescription analysis using IBM Watsonx.ai",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class PrescriptionRequest(BaseModel):
    prescription_text: str = Field(..., description="The prescription text to analyze")
    patient_age: Optional[int] = Field(None, description="Patient age for age-specific recommendations")
    
class DrugRequest(BaseModel):
    name: str = Field(..., description="Drug name")
    info: Dict[str, Any] = Field(..., description="Drug information")

class PrescriptionResponse(BaseModel):
    prescription: Dict[str, Any]
    validation: Dict[str, Any]
    ai_analysis: Dict[str, Any]
    timestamp: str

class NERRequest(BaseModel):
    text: str = Field(..., description="Free text to run biomedical NER on")

class NERResponse(BaseModel):
    available: bool
    entities: List[Dict[str, Any]]
    error: Optional[str] = None

class DrugResponse(BaseModel):
    name: str
    info: Dict[str, Any]

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

# Global analyzer instance
analyzer = None

def get_analyzer():
    """Get or create analyzer instance"""
    global analyzer
    if analyzer is None:
        # Try to get credentials from environment
        api_key = os.getenv('WATSONX_API_KEY')
        project_id = os.getenv('WATSONX_PROJECT_ID')
        space_id = os.getenv('WATSONX_SPACE_ID')
        
        analyzer = MedicalPrescriptionAnalyzer(api_key, project_id, space_id)
        logger.info("Analyzer initialized")
    
    return analyzer

# API Endpoints
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Medical Prescription Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )

@app.post("/analyze", response_model=PrescriptionResponse)
async def analyze_prescription(request: PrescriptionRequest):
    """Analyze a prescription"""
    try:
        if not request.prescription_text.strip():
            raise HTTPException(status_code=400, detail="Prescription text cannot be empty")
        
        analyzer = get_analyzer()
        results = analyzer.analyze_prescription(request.prescription_text, request.patient_age)
        
        return PrescriptionResponse(**results)
        
    except Exception as e:
        logger.error(f"Error analyzing prescription: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/drugs", response_model=Dict[str, DrugResponse])
async def get_drugs():
    """Get all drugs in the database"""
    try:
        analyzer = get_analyzer()
        drugs = analyzer.get_drug_database()
        
        # Convert to response format
        response = {}
        for name, info in drugs.items():
            response[name] = DrugResponse(name=name, info=info)
        
        return response
        
    except Exception as e:
        logger.error(f"Error getting drugs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/drugs", response_model=Dict[str, str])
async def add_drug(request: DrugRequest):
    """Add a new drug to the database"""
    try:
        analyzer = get_analyzer()
        analyzer.add_drug_to_database(request.name, request.info)
        
        return {"message": f"Drug {request.name} added successfully"}
        
    except Exception as e:
        logger.error(f"Error adding drug: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/drugs/{drug_name}", response_model=DrugResponse)
async def get_drug(drug_name: str):
    """Get a specific drug by name"""
    try:
        analyzer = get_analyzer()
        drug_info = analyzer.drug_database.search_drug(drug_name)
        
        if not drug_info:
            raise HTTPException(status_code=404, detail=f"Drug {drug_name} not found")
        
        return DrugResponse(name=drug_name, info=drug_info)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting drug {drug_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/drugs/{drug_name}", response_model=Dict[str, str])
async def delete_drug(drug_name: str):
    """Delete a drug from the database"""
    try:
        analyzer = get_analyzer()
        drugs = analyzer.get_drug_database()
        
        if drug_name not in drugs:
            raise HTTPException(status_code=404, detail=f"Drug {drug_name} not found")
        
        del drugs[drug_name]
        analyzer.drug_database.save_database()
        
        return {"message": f"Drug {drug_name} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting drug {drug_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats", response_model=Dict[str, Any])
async def get_stats():
    """Get database statistics"""
    try:
        analyzer = get_analyzer()
        drugs = analyzer.get_drug_database()
        
        return {
            "total_drugs": len(drugs),
            "drug_names": list(drugs.keys()),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# New advanced endpoints
@app.post("/analyze-image")
async def analyze_prescription_image(file: UploadFile = File(...)):
    """Analyze prescription from uploaded image"""
    try:
        image_data = await file.read()
        analyzer = get_analyzer()
        result = analyzer.analyze_prescription_image(image_data)
        return result
    except Exception as e:
        logger.error(f"Error analyzing image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/check-allergies")
async def check_allergies(request: Dict[str, Any]):
    """Check drug allergies"""
    try:
        medications = request.get("medications", [])
        patient_allergies = request.get("patient_allergies", [])
        
        analyzer = get_analyzer()
        result = analyzer.check_drug_allergies(medications, patient_allergies)
        return result
    except Exception as e:
        logger.error(f"Error checking allergies: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/calculate-dosage")
async def calculate_dosage(request: Dict[str, Any]):
    """Calculate appropriate dosage"""
    try:
        drug_name = request.get("drug_name")
        patient_data = request.get("patient_info", {})
        indication = request.get("indication", "standard")
        
        from dosage_calculator import PatientInfo
        patient_info = PatientInfo(**patient_data)
        
        analyzer = get_analyzer()
        result = analyzer.calculate_dosage(drug_name, patient_info, indication)
        return result
    except Exception as e:
        logger.error(f"Error calculating dosage: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/medication-schedule")
async def add_medication_schedule(request: Dict[str, Any]):
    """Add medication to schedule"""
    try:
        analyzer = get_analyzer()
        result = analyzer.add_medication_schedule(
            request["medication_name"],
            request["dosage"],
            request["frequency"],
            request["start_time"],
            request["duration_days"],
            request.get("instructions", "")
        )
        return {"success": result}
    except Exception as e:
        logger.error(f"Error adding medication schedule: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/medication-schedule")
async def get_medication_schedule():
    """Get today's medication schedule"""
    try:
        analyzer = get_analyzer()
        result = analyzer.get_todays_schedule()
        return result
    except Exception as e:
        logger.error(f"Error getting schedule: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/mark-medication-taken")
async def mark_medication_taken(request: Dict[str, Any]):
    """Mark medication as taken"""
    try:
        analyzer = get_analyzer()
        result = analyzer.mark_medication_taken(
            request["medication_name"],
            request.get("taken_time")
        )
        return {"success": result}
    except Exception as e:
        logger.error(f"Error marking medication taken: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/patients")
async def add_patient(request: Dict[str, Any]):
    """Add a new patient"""
    try:
        analyzer = get_analyzer()
        result = analyzer.add_patient(request)
        return {"success": result}
    except Exception as e:
        logger.error(f"Error adding patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patients/{patient_id}")
async def get_patient(patient_id: str):
    """Get patient by ID"""
    try:
        analyzer = get_analyzer()
        result = analyzer.get_patient(patient_id)
        if result:
            return result
        else:
            raise HTTPException(status_code=404, detail="Patient not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patients")
async def search_patients(query: str = ""):
    """Search patients"""
    try:
        analyzer = get_analyzer()
        result = analyzer.search_patients(query)
        return result
    except Exception as e:
        logger.error(f"Error searching patients: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patients/{patient_id}/summary")
async def get_patient_summary(patient_id: str):
    """Get patient summary"""
    try:
        analyzer = get_analyzer()
        result = analyzer.get_patient_summary(patient_id)
        return result
    except Exception as e:
        logger.error(f"Error getting patient summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics")
async def get_analytics():
    """Get advanced analytics"""
    try:
        analyzer = get_analyzer()
        result = analyzer.get_advanced_analytics()
        return result
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ner", response_model=NERResponse)
async def run_huggingface_ner(request: NERRequest):
    """Run biomedical NER using Hugging Face transformers."""
    try:
        analyzer = get_analyzer()
        result = analyzer.run_hf_ner(request.text)
        return NERResponse(**result)
    except Exception as e:
        logger.error(f"Error running NER: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found", "detail": str(exc)}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": "An unexpected error occurred"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
