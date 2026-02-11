#!/usr/bin/env python3
"""
Startup script for Medical Prescription Analyzer
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✓ Python version: {sys.version.split()[0]}")

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'flask',
        'ibm_watsonx_ai',
        'pandas',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f"✗ {package} is missing")
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    return True

def check_environment():
    """Check environment variables"""
    required_vars = ['WATSONX_API_KEY', 'WATSONX_PROJECT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("The application will run without Watsonx.ai integration")
        print("To enable Watsonx.ai, set these variables in your .env file")
    else:
        print("✓ Environment variables are set")
    
    return len(missing_vars) == 0

def initialize_database():
    """Initialize the drug database if it doesn't exist"""
    db_file = Path("drug_database.json")
    
    if not db_file.exists():
        print("Initializing drug database...")
        try:
            from initialize_database import initialize_drug_database
            initialize_drug_database()
            print("✓ Drug database initialized")
        except Exception as e:
            print(f"✗ Error initializing database: {e}")
            return False
    else:
        print("✓ Drug database exists")
    
    return True

def run_tests():
    """Run the test suite"""
    print("\nRunning tests...")
    try:
        result = subprocess.run([sys.executable, "test_analyzer.py"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ All tests passed")
            return True
        else:
            print("✗ Some tests failed")
            print(result.stdout)
            print(result.stderr)
            return False
    except Exception as e:
        print(f"✗ Error running tests: {e}")
        return False

def start_application():
    """Start the Flask application"""
    print("\nStarting Medical Prescription Analyzer...")
    print("=" * 50)
    
    try:
        # Import and run the app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nApplication stopped by user")
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

def main():
    """Main function"""
    print("Medical Prescription Analyzer - Startup Check")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Check dependencies
    if not check_dependencies():
        print("\nPlease install missing dependencies and try again")
        sys.exit(1)
    
    # Check environment
    watsonx_available = check_environment()
    
    # Initialize database
    if not initialize_database():
        print("\nDatabase initialization failed, but continuing...")
    
    # Ask if user wants to run tests
    if input("\nRun tests before starting? (y/N): ").lower().startswith('y'):
        if not run_tests():
            if input("Tests failed. Continue anyway? (y/N): ").lower().startswith('y'):
                pass
            else:
                sys.exit(1)
    
    # Start application
    start_application()

if __name__ == "__main__":
    main()
