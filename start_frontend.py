#!/usr/bin/env python3
"""
Start Streamlit Frontend
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Start the Streamlit frontend"""
    print("🎨 Starting Medical Prescription Analyzer Frontend...")
    print("=" * 60)
    
    # Check if frontend directory exists
    frontend_dir = Path(__file__).parent / "frontend"
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        print("Please ensure the frontend/ directory exists with streamlit_app.py")
        return
    
    # Check if streamlit_app.py exists
    app_py = frontend_dir / "streamlit_app.py"
    if not app_py.exists():
        print("❌ streamlit_app.py not found in frontend directory!")
        return
    
    print("✅ Frontend files found")
    print("🌐 Starting Streamlit app...")
    print("📱 Frontend URL: http://localhost:8501")
    print("=" * 60)
    
    try:
        # Start Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            str(app_py),
            "--server.port", "8501",
            "--server.address", "0.0.0.0",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped by user")
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")

if __name__ == "__main__":
    main()
