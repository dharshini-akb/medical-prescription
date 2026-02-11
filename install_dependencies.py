#!/usr/bin/env python3
"""
Install required dependencies for Medical Prescription Analyzer
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Install all required dependencies"""
    print("📦 Installing Medical Prescription Analyzer Dependencies")
    print("=" * 60)
    
    # Core dependencies (required)
    core_packages = [
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "pydantic>=2.0.0",
        "streamlit>=1.28.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0"
    ]
    
    # Optional dependencies
    optional_packages = [
        "ibm-watsonx-ai>=1.0.0",
        "flask>=2.3.0",
        "flask-cors>=4.0.0",
        "nltk>=3.8.0",
        "spacy>=3.6.0",
        "python-docx>=0.8.11",
        "PyPDF2>=3.0.0",
        "Pillow>=10.0.0",
        "opencv-python>=4.8.0",
        "pytesseract>=0.3.10",
        "loguru>=0.7.0",
        "pytest>=7.4.0",
        "pytest-cov>=4.1.0",
        "black>=23.0.0",
        "flake8>=6.0.0",
        "mypy>=1.5.0",
        "beautifulsoup4>=4.12.0"
    ]
    
    print("Installing core dependencies...")
    failed_core = []
    for package in core_packages:
        print(f"Installing {package}...")
        if install_package(package):
            print(f"✅ {package} installed successfully")
        else:
            print(f"❌ Failed to install {package}")
            failed_core.append(package)
    
    print("\nInstalling optional dependencies...")
    failed_optional = []
    for package in optional_packages:
        print(f"Installing {package}...")
        if install_package(package):
            print(f"✅ {package} installed successfully")
        else:
            print(f"⚠️  Failed to install {package} (optional)")
            failed_optional.append(package)
    
    print("\n" + "=" * 60)
    print("Installation Summary")
    print("=" * 60)
    
    if not failed_core:
        print("✅ All core dependencies installed successfully!")
    else:
        print("❌ Some core dependencies failed to install:")
        for package in failed_core:
            print(f"   - {package}")
        print("\nPlease install these manually:")
        for package in failed_core:
            print(f"   pip install {package}")
    
    if failed_optional:
        print(f"\n⚠️  {len(failed_optional)} optional dependencies failed to install:")
        for package in failed_optional:
            print(f"   - {package}")
        print("\nThese are optional and the app will work without them.")
    
    print("\nNext steps:")
    print("1. Run: python initialize_database.py")
    print("2. Run: python start_app.py")
    print("3. Open: http://localhost:8501")

if __name__ == "__main__":
    main()
