#!/usr/bin/env python3
"""
Setup script for Medical Prescription Analyzer
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print("Medical Prescription Analyzer - Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✓ Python version: {sys.version.split()[0]}")
    
    # Create virtual environment if it doesn't exist
    venv_path = Path("venv")
    if not venv_path.exists():
        print("\nCreating virtual environment...")
        if not run_command("python -m venv venv", "Virtual environment creation"):
            sys.exit(1)
    
    # Determine activation script path
    if os.name == 'nt':  # Windows
        activate_script = "venv\\Scripts\\activate"
        python_executable = "venv\\Scripts\\python"
        pip_executable = "venv\\Scripts\\pip"
    else:  # Unix/Linux/MacOS
        activate_script = "venv/bin/activate"
        python_executable = "venv/bin/python"
        pip_executable = "venv/bin/pip"
    
    # Install dependencies
    print("\nInstalling dependencies...")
    if not run_command(f"{pip_executable} install -r requirements.txt", "Dependency installation"):
        print("Warning: Some dependencies may not have installed correctly")
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("\nCreating .env file...")
        env_content = """# Medical Prescription Analyzer Configuration

# IBM Watsonx.ai Configuration (optional - app will work without these)
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_SPACE_ID=your_space_id_here

# Flask Configuration
SECRET_KEY=dev-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=True

# Logging Configuration
LOG_LEVEL=INFO
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✓ Created .env file with default values")
        print("  Note: Update .env file with your Watsonx.ai credentials for AI features")
    
    # Initialize database
    print("\nInitializing drug database...")
    if not run_command(f"{python_executable} initialize_database.py", "Database initialization"):
        print("Warning: Database initialization may have failed")
    
    # Run tests
    print("\nRunning tests...")
    if not run_command(f"{python_executable} test_analyzer.py", "Test suite"):
        print("Warning: Some tests may have failed")
    
    print("\n" + "=" * 50)
    print("SETUP COMPLETE!")
    print("=" * 50)
    
    print("\nNext steps:")
    print("1. Update .env file with your Watsonx.ai credentials (optional)")
    print("2. Run the demo: python demo.py")
    print("3. Start the web app: python app.py")
    print("4. Open http://localhost:5000 in your browser")
    
    print("\nAvailable commands:")
    print("  python demo.py          - Run demonstration")
    print("  python app.py           - Start web application")
    print("  python test_analyzer.py - Run test suite")
    print("  python run.py           - Run with startup checks")

if __name__ == "__main__":
    main()
