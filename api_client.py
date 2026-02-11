#!/usr/bin/env python3
"""
API Client for Medical Prescription Analyzer
"""

import requests
import json
from typing import Dict, Any, Optional

class PrescriptionAnalyzerClient:
    """Client for interacting with the Medical Prescription Analyzer API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def analyze_prescription(self, prescription_text: str) -> Dict[str, Any]:
        """Analyze a prescription"""
        try:
            response = self.session.post(
                f"{self.base_url}/analyze",
                json={"prescription_text": prescription_text}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_drugs(self) -> Dict[str, Any]:
        """Get all drugs in database"""
        try:
            response = self.session.get(f"{self.base_url}/drugs")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_drug(self, drug_name: str) -> Dict[str, Any]:
        """Get specific drug by name"""
        try:
            response = self.session.get(f"{self.base_url}/drugs/{drug_name}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def add_drug(self, name: str, info: Dict[str, Any]) -> Dict[str, Any]:
        """Add new drug to database"""
        try:
            response = self.session.post(
                f"{self.base_url}/drugs",
                json={"name": name, "info": info}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def delete_drug(self, drug_name: str) -> Dict[str, Any]:
        """Delete drug from database"""
        try:
            response = self.session.delete(f"{self.base_url}/drugs/{drug_name}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            response = self.session.get(f"{self.base_url}/stats")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e)}

def main():
    """Demo the API client"""
    print("🧪 Medical Prescription Analyzer API Client Demo")
    print("=" * 60)
    
    # Initialize client
    client = PrescriptionAnalyzerClient()
    
    # Check health
    print("1. Checking API health...")
    health = client.health_check()
    if "error" in health:
        print(f"❌ API not available: {health['error']}")
        print("Please start the backend first: python start_backend.py")
        return
    else:
        print(f"✅ API is healthy: {health['status']}")
    
    # Get stats
    print("\n2. Getting database statistics...")
    stats = client.get_stats()
    if "error" in stats:
        print(f"❌ Error getting stats: {stats['error']}")
    else:
        print(f"✅ Database has {stats['total_drugs']} drugs")
    
    # Analyze sample prescription
    print("\n3. Analyzing sample prescription...")
    sample_prescription = """
    Patient: John Doe
    Doctor: Dr. Smith
    Date: 12/15/2024
    
    Rx:
    1. Amoxicillin 500mg - Take twice daily for 7 days with food
    2. Ibuprofen 200mg - Take as needed for pain
    """
    
    analysis = client.analyze_prescription(sample_prescription)
    if "error" in analysis:
        print(f"❌ Analysis failed: {analysis['error']}")
    else:
        print("✅ Analysis completed successfully!")
        print(f"   Patient: {analysis['prescription']['patient_name']}")
        print(f"   Doctor: {analysis['prescription']['doctor_name']}")
        print(f"   Medications: {len(analysis['prescription']['medications'])}")
        print(f"   Valid: {analysis['validation']['is_valid']}")
        
        if analysis['validation']['warnings']:
            print(f"   Warnings: {len(analysis['validation']['warnings'])}")
        
        if analysis['validation']['errors']:
            print(f"   Errors: {len(analysis['validation']['errors'])}")
    
    print("\n🎉 Demo completed!")

if __name__ == "__main__":
    main()
