#!/usr/bin/env python3
"""
Start FastAPI Backend Server
"""

import uvicorn
import os
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def main():
    """Start the FastAPI backend server"""
    print("🚀 Starting Medical Prescription Analyzer Backend...")
    print("=" * 60)
    
    # Check if backend directory exists
    if not backend_dir.exists():
        print("❌ Backend directory not found!")
        print("Please ensure the backend/ directory exists with main.py")
        return
    
    # Check if main.py exists
    main_py = backend_dir / "main.py"
    if not main_py.exists():
        print("❌ main.py not found in backend directory!")
        return
    
    print("✅ Backend files found")
    print("🌐 Starting FastAPI server...")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("=" * 60)
    
    try:
        uvicorn.run(
            "backend.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == "__main__":
    main()
