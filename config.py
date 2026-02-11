#!/usr/bin/env python3
"""
Configuration settings for Medical Prescription Analyzer
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class"""
    
    # IBM Watsonx.ai Configuration
    WATSONX_API_KEY = os.getenv('WATSONX_API_KEY')
    WATSONX_PROJECT_ID = os.getenv('WATSONX_PROJECT_ID')
    WATSONX_SPACE_ID = os.getenv('WATSONX_SPACE_ID')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///prescription_analyzer.db')
    DRUG_DATABASE_FILE = os.getenv('DRUG_DATABASE_FILE', 'drug_database.json')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'prescription_analyzer.log')
    
    # Application Configuration
    MAX_PRESCRIPTION_LENGTH = int(os.getenv('MAX_PRESCRIPTION_LENGTH', '10000'))
    
    # Watsonx.ai Model Configuration
    MODEL_ID = os.getenv('WATSONX_MODEL_ID', 'ibm/granite-3-0-0-instruct')
    MAX_TOKENS = int(os.getenv('WATSONX_MAX_TOKENS', '2000'))
    TEMPERATURE = float(os.getenv('WATSONX_TEMPERATURE', '0.1'))
    
    @staticmethod
    def validate_config():
        """Validate that required configuration is present"""
        required_vars = ['WATSONX_API_KEY', 'WATSONX_PROJECT_ID']
        missing_vars = []
        
        for var in required_vars:
            if not getattr(Config, var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"Warning: Missing required environment variables: {', '.join(missing_vars)}")
            print("The application will run without Watsonx.ai integration.")
            return False
        
        return True

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
