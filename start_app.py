#!/usr/bin/env python3
"""
Start both FastAPI Backend and Streamlit Frontend
"""

import subprocess
import sys
import os
import time
import threading
import requests
from pathlib import Path

def check_backend_health():
    """Check if backend is running"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_backend():
    """Start the FastAPI backend in a separate thread"""
    print("🚀 Starting FastAPI Backend...")
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "backend.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except Exception as e:
        print(f"❌ Backend error: {e}")

def start_frontend():
    """Start the Streamlit frontend"""
    print("🎨 Starting Streamlit Frontend...")
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "frontend/streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0",
            "--browser.gatherUsageStats", "false"
        ])
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def main():
    """Main function to start both services"""
    print("🏥 Medical Prescription Analyzer - Full Stack")
    print("=" * 60)
    
    # Check if required directories exist
    backend_dir = Path("backend")
    frontend_dir = Path("frontend")
    
    if not backend_dir.exists():
        print("❌ Backend directory not found!")
        return
    
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        return
    
    print("✅ All directories found")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to start
    print("⏳ Waiting for backend to start...")
    max_attempts = 30
    for i in range(max_attempts):
        if check_backend_health():
            print("✅ Backend is running!")
            break
        time.sleep(1)
        print(f"   Attempt {i+1}/{max_attempts}...")
    else:
        print("❌ Backend failed to start within 30 seconds")
        return
    
    # Start frontend
    print("\n" + "=" * 60)
    print("🎯 Starting Frontend...")
    print("📱 Frontend URL: http://localhost:8501")
    print("🔧 Backend URL: http://localhost:8000")
    print("📖 API Docs: http://localhost:8000/docs")
    print("=" * 60)
    
    try:
        start_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
